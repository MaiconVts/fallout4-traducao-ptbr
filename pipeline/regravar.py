"""Regrava só as falas "refazer" (config/triagem.json), um pedido por voz, no modelo que a voz já usou.

Uso:
  python pipeline/regravar.py --seco       lista pedidos, falas, modelo e tamanho; não chama a API (padrão)
  python pipeline/regravar.py --executar   GASTA COTA: grava, corta e confere (gasta cota)
  python pipeline/regravar.py --conferir   corta e confere o que já foi gravado; sem API
  --so-gravar (com --executar): só envia e salva os brutos; o corte e a conferência ficam para o --conferir
  --gpu (com --executar ou --conferir): transcreve na placa, como o cortar.py (Python de .venv-asr, trava ~/gpu.lock)
- estado em dublagem/regravar-estado.json: retoma de onde parou; fala gravada uma vez nunca volta a ser enviada,
  passando ou não (pedido recusado duas vezes também não);
- não toca config/agenda.json: o pedido de regravação não entra na agenda nem na contagem;
- pedido grande vai em no máximo duas metades, cada uma com o seu wav (dublagem/regravadas/brutos/);
- a fala só substitui a antiga se passar: texto confirmado pela transcrição e duração dentro dos limites
  (pipeline/sanidade.py). O que não passa fica em inglês;
- usa o fila.lock (nunca ao mesmo tempo que a fila) e o mesmo tratamento de cota do dublar_fila.py.
"""
import argparse
import datetime as dt
import json
import os
import sys
import time
import urllib.error
import urllib.request

from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comum  # noqa: E402
import gerar_voz as gv  # noqa: E402
from audio import cortes, gravar_wav, ler_wav, preparar_trecho  # noqa: E402
from cortar import Ouvido, TravaGPU, falas_do_pedido, numeros  # noqa: E402
from dublar_fila import dormir, segundos_ate_cota, travar  # noqa: E402
from sanidade import Originais, aparar, energia, janela, limites, motivo_anomalia, pontas_certas  # noqa: E402
from triar import igual, negacao, norm, sim  # noqa: E402


def alvos(tri):
    """som das falas a regravar: "refazer" da sanidade e, sem decisão dela, "refazer" da triagem."""
    sao = tri.get('sanidade', {})
    return ({s for s, v in sao.items() if v[0] == 'refazer'}
            | {s for s, v in tri['falas'].items() if v[0] == 'refazer' and s not in sao})


def falas_da_agenda():
    """som -> (fala, modelo)."""
    out = {}
    for p in comum.ler_json(comum.RAIZ / 'config' / 'agenda.json')['pedidos']:
        for f in falas_do_pedido(p):
            out[f['som'].lower()] = (f, p['modelo'])
    return out


def planejar(estado, falas, fx, pps):
    """Pedidos que faltam: [{id, voz, modelo, soms, linhas}]. Já enviado (gravado ou recusado) fica de fora."""
    enviadas = {s for p in estado['pedidos'].values() if p['status'] in ('gravado', 'recusado') for s in p['soms']}
    enviadas |= set(estado['falas'])
    quer = alvos(comum.ler_json(comum.RAIZ / 'config' / 'triagem.json')) - enviadas
    grupos = {}
    for som, (f, modelo) in falas.items():  # na ordem da agenda
        if som in quer:
            grupos.setdefault((f['voz'], modelo), []).append((f['voz'], f))
    out, usados = [], set(estado['pedidos'])
    for (voz, modelo), linhas in sorted(grupos.items()):
        if not gv.ficha_completa(fx['personagens'].get(voz)):
            sys.exit(f'{voz}: sem ficha completa em config/vozes.json; não envio')
        if modelo.startswith('gemini-3.1'):
            sys.exit(f'{voz}: modelo {modelo} não tem speech_metadata; regravação não prevista')
        grande = (gv.tamanho(corpo_de(modelo, fx, linhas)) > gv.LIMITE_ENTRADA
                  or sum(len(x['texto'].split()) for _, x in linhas) / pps > gv.LIMITE_AUDIO_S)
        for parte in ([gv.metade(linhas, 1), gv.metade(linhas, 2)] if grande and len(linhas) > 1 else [linhas]):
            k = 1
            while f're-{voz}-{k}' in usados:
                k += 1
            pid = f're-{voz}-{k}'
            usados.add(pid)
            out.append({'id': pid, 'voz': voz, 'modelo': modelo, 'linhas': parte,
                        'soms': [x['som'].lower() for _, x in parte]})
    return out


def corpo_de(modelo, fx, linhas, enxuto=False):
    return gv.montar_corpo({'modelo': modelo, 'partes': []}, fx, linhas, enxuto)


def enviar(corpo, chave):
    req = urllib.request.Request(gv.URL, data=json.dumps(corpo).encode(),
                                 headers={'Content-Type': 'application/json', 'x-goog-api-key': chave})
    try:
        r = json.load(urllib.request.urlopen(req, timeout=1800))
    except urllib.error.HTTPError as e:
        raise RuntimeError(f'HTTP {e.code} {e.read()[:400].decode("utf8", "replace")}') from None
    aud = gv.extrair_audio(r)
    if not aud:
        raise RuntimeError('SEM AUDIO ' + json.dumps(r)[:400])
    return gv.para_wav(aud)


def gravar(plano, estado, salvar, pasta, fx, log):
    chaves = comum.carregar_chaves()
    if not chaves:
        sys.exit('nenhuma chave (GEMINI_API_KEY ou ~/.config/gemini/api-N.key)')
    intervalo = comum.config()['voz']['intervalo_s']
    vez, esgotados, falhas = 0, set(), {}
    fila = list(plano)
    while fila:
        instaveis = []
        for p in list(fila):
            if p['modelo'] in esgotados:
                continue
            destino = pasta / 'brutos' / f"{p['id']}.wav"
            estado['pedidos'][p['id']] = {'voz': p['voz'], 'modelo': p['modelo'], 'soms': p['soms'], 'status': 'enviando'}
            salvar()
            marcas429, instavel, enxuto = [], 0, False
            while True:
                rot, valor = chaves[vez % len(chaves)]
                vez += 1
                log(f"{p['id']}: pedindo {len(p['soms'])} falas ({p['modelo']}, {rot})")
                try:
                    aud = enviar(corpo_de(p['modelo'], fx, p['linhas'], enxuto), valor)
                except Exception as e:  # rede, HTTP ou resposta sem áudio
                    erro = f'{type(e).__name__}: {e}'.replace(valor, '***')[:400]
                    baixo = erro.lower()
                    if any(c in baixo for c in ('429', 'resource_exhausted', 'quota', 'rate limit', 'limit exceeded')):
                        marcas429 = [t for t in marcas429 if time.time() - t <= 300] + [time.time()]
                        if len(marcas429) >= 5:
                            esgotados.add(p['modelo'])
                            log(f"{p['modelo']}: 5 erros 429 seguidos; cota esgotada")
                            break
                        log(f"{p['id']}: 429 na {rot}; espero 60 s ({erro})")
                        time.sleep(60)
                        continue
                    marcas429 = []
                    if any(c in erro for c in ('HTTP 503', 'HTTP 500', 'HTTP 502', 'HTTP 504', 'UNAVAILABLE', 'high demand',
                                               'timed out', 'Connection', 'urlopen error', 'WinError', 'Remote end closed')):
                        if instavel >= 2:
                            instaveis.append(p)
                            log(f"{p['id']}: instável; volto depois")
                            break
                        time.sleep(120 * 2 ** instavel)
                        instavel += 1
                        continue
                    if 'HTTP 400' in erro and 'invalid_request' in erro:
                        if not enxuto:
                            enxuto = True
                            time.sleep(3)
                            continue
                        estado['pedidos'][p['id']]['status'] = 'recusado'
                        log(f"{p['id']}: recusado duas vezes; fica em inglês")
                        fila.remove(p)
                    else:
                        falhas[p['id']] = falhas.get(p['id'], 0) + 1
                        log(f"{p['id']}: falhou ({falhas[p['id']]}x): {erro}")
                        if falhas[p['id']] >= 2:
                            fila.remove(p)  # fica para a próxima execução
                    salvar()
                    break
                destino.parent.mkdir(parents=True, exist_ok=True)
                tmp = destino.with_suffix('.tmp')
                tmp.write_bytes(aud)
                os.replace(tmp, destino)
                estado['pedidos'][p['id']].update(status='gravado', quando=f'{dt.datetime.now():%Y-%m-%d %H:%M}')
                salvar()
                log(f"{p['id']}: gravado, {(len(aud) - 44) / 48000:.1f} s")
                fila.remove(p)
                time.sleep(intervalo / len(chaves))
                break
        if not fila:
            break
        if esgotados and all(p['modelo'] in esgotados for p in fila):
            s, alvo = segundos_ate_cota()
            log(f'cotas esgotadas; nova sondagem em até 30 min (cota volta {alvo:%d/%m %H:%M})')
            dormir(min(s, 1800))
            esgotados.clear()
        elif instaveis:
            time.sleep(600)


def conferir(estado, salvar, dub, pasta, falas, log, gpu=False):
    """Corta cada gravação ainda não julgada; a fala que passa vai para dublagem/regravadas, a outra fica em inglês."""
    falta = [(i, p) for i, p in estado['pedidos'].items()
             if p['status'] in ('gravado', 'recusado') and any(s not in estado['falas'] for s in p['soms'])]
    if not falta:
        return
    cfg = comum.config()
    asr_cfg = dict(cfg.get('asr', {}))
    if gpu:
        asr_cfg.update(asr_cfg.get('gpu', {}))
    sr_dest, ouvido, originais = cfg['voz']['saida_sr'], Ouvido(4, asr_cfg), Originais()
    trava = TravaGPU() if ouvido.gpu else None
    if trava:
        trava.pegar()
    try:
        julgar(falta, estado, salvar, dub, pasta, falas, log, sr_dest, ouvido, originais)
    finally:
        if trava:
            trava.soltar()


def julgar(falta, estado, salvar, dub, pasta, falas, log, sr_dest, ouvido, originais):
    for pid, p in falta:
        if p['status'] == 'recusado':
            estado['falas'].update({s: {'status': 'ingles', 'motivo': 'recusado pela API', 'pid': pid} for s in p['soms']})
            salvar()
            continue
        bruto = pasta / 'brutos' / f'{pid}.wav'
        x, sr = ler_wav(bruto)
        cache = bruto.with_suffix('.asr.json')
        asr = comum.ler_json(cache) if cache.exists() else ouvido.arquivo(x, sr)
        comum.gravar_json(asr, cache)
        fs = [falas[s][0] for s in p['soms']]
        _, first, last, acerto, _ = comum.alinhar([[numeros(w), a, b] for w, a, b in asr],
                                                  [(f['som'], numeros(f['texto'])) for f in fs])
        A = [(t, a, b) for w, a, b in asr for t in comum.toks(numeros(w))]
        cut, rms = cortes(x, sr, A, first, last), energia(x, sr)
        ok = 0
        for n, (som, f) in enumerate(zip(p['soms'], fs)):
            ini, fim = cut[n], cut[n + 1]
            dentro = sorted((w for w in asr if ini <= (w[1] + w[2]) / 2 < fim), key=lambda w: w[1] + w[2])
            T, H = norm(f['texto']), norm(' '.join(w[0].strip() for w in dentro))
            pc = preparar_trecho(x[int(ini * sr):int(fim * sr)], sr, sr_dest)
            jan, fora = janela(T, float(acerto[n]), dentro)
            r = {'texto': f['texto'], 'T': T, 'H': H, 'asr': float(acerto[n]), 'ini': ini, 'fim': fim,
                 'dur': len(pc) / sr_dest, 'janela': jan, 'fora': fora}
            original = originais.duracao(som)
            minimo, maximo = limites(original, f['texto'])
            certa = (bool(T) and (igual(T, H) or sim(T, H) >= 0.85 and not negacao(T, H, f['texto'].rstrip().endswith('?')))
                     and pontas_certas(T, H) and minimo <= r['dur'] <= maximo and not motivo_anomalia(r, rms, original))
            if not certa and T and (corte := aparar(x, sr, rms, r, dentro, original, sr_dest)):
                certa, pc = True, corte[2]
            if certa:
                plugin, *_, nome = f['som'].split('\\')
                destino = pasta / f['voz'] / plugin / (Path(nome).stem + '.wav')
                destino.parent.mkdir(parents=True, exist_ok=True)
                gravar_wav(destino, pc, sr_dest)
                estado['falas'][som] = {'status': 'passou', 'wav': destino.relative_to(dub).as_posix(), 'pid': pid}
                ok += 1
            else:
                estado['falas'][som] = {'status': 'ingles', 'motivo': 'regravação não confirmada', 'pid': pid}
        salvar()
        log(f'{pid}: {ok} de {len(fs)} falas passaram')


def main(argv=None):
    sys.stdout.reconfigure(encoding='utf8')
    ap = argparse.ArgumentParser(allow_abbrev=False)
    g = ap.add_mutually_exclusive_group()
    g.add_argument('--seco', action='store_true')
    g.add_argument('--executar', action='store_true', help='chama a API e gasta cota (gasta cota)')
    g.add_argument('--conferir', action='store_true')
    ap.add_argument('--gpu', action='store_true')
    ap.add_argument('--so-gravar', action='store_true')
    a = ap.parse_args(argv)
    cfg, fx = comum.config(), comum.config('vozes.json')
    dub = comum.caminho('dublagem', cfg)
    pasta, estado_p, log_p = dub / 'regravadas', dub / 'regravar-estado.json', dub / 'regravar.log'
    pps = cfg['voz']['palavras_por_segundo']
    estado = comum.ler_json(estado_p) if estado_p.exists() else {'pedidos': {}, 'falas': {}}

    def salvar():
        comum.gravar_json(estado, estado_p.with_suffix('.tmp'))
        os.replace(estado_p.with_suffix('.tmp'), estado_p)

    def log(msg):
        linha = f'{dt.datetime.now():%Y-%m-%d %H:%M:%S} {msg}'
        print(linha, flush=True)
        with open(log_p, 'a', encoding='utf8') as f:
            f.write(linha + '\n')

    if a.executar or a.conferir:
        trava = travar(dub / 'fila.lock')  # noqa: F841 (segura a trava até o fim)
        for pid, p in estado['pedidos'].items():  # caiu depois de gravar o wav e antes de anotar
            if p['status'] == 'enviando' and (pasta / 'brutos' / f'{pid}.wav').exists():
                p['status'] = 'gravado'
    falas = falas_da_agenda()
    plano = planejar(estado, falas, fx, pps)

    if not (a.executar or a.conferir):
        for p in plano:
            corpo = corpo_de(p['modelo'], fx, p['linhas'])
            palavras = sum(len(x['texto'].split()) for _, x in p['linhas'])
            print(f"{p['id']:45} {p['modelo']:26} {len(p['soms']):4} falas {palavras:5} palavras {gv.tamanho(corpo):6} caracteres")
        print(f"{len(plano)} pedidos, {sum(len(p['soms']) for p in plano)} falas, "
              f"{len({p['voz'] for p in plano})} vozes; por modelo: "
              + ', '.join(f"{m} {sum(p['modelo'] == m for p in plano)}" for m in sorted({p['modelo'] for p in plano})))
        print(f"alvo na triagem: {len(alvos(comum.ler_json(comum.RAIZ / 'config' / 'triagem.json')))} falas; "
              f"já gravadas antes: {len(estado['falas'])}. Nada foi enviado à API.")
        return

    if a.executar:
        if os.name == 'nt':
            import ctypes
            ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)  # o PC não suspende enquanto grava
        gravar(plano, estado, salvar, pasta, fx, log)
        if a.so_gravar:
            log('fim do envio; falta cortar e conferir (--conferir)')
            return
    conferir(estado, salvar, dub, pasta, falas, log, a.gpu)
    n = sum(v['status'] == 'passou' for v in estado['falas'].values())
    log(f"fim: {n} regravadas passaram, {len(estado['falas']) - n} ficam em inglês")


if __name__ == '__main__':
    main()
