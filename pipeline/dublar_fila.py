"""Fila de dublagem: segue config/agenda.json (pipeline/planejar.py), um pedido por vez (só biblioteca padrão).

Uso:
  python pipeline/dublar_fila.py [--dia N]               mostra os pedidos e o estado (padrão; não chama a API)
  python pipeline/dublar_fila.py --seco [--dia N]        monta cada pedido e mostra o tamanho; não chama a API
  python pipeline/dublar_fila.py --executar [--dia N] [--so VOZ]    GASTA COTA da API
- pedido com voz sem ficha completa em config/vozes.json fica de fora (aparece na lista com o motivo);
- UM pedido por vez, voz.intervalo_s entre pedidos, rodízio das chaves (api-1, api-2...);
- 503/500/rede (serviço instável): espera 2 e 4 min; no 3º erro seguido larga o pedido e tenta o próximo (3 pedidos
  largados = o modelo fica de fora da rodada, e segue com o outro); só dorme 10 min se todos os modelos pendentes estiverem instáveis. Nunca conta como falha;
- cota (429, RESOURCE_EXHAUSTED ou erro que fale em quota/limit, mesmo como 400): espera 60 s e tenta de novo (rodízio de chaves).
  Só dá o modelo como esgotado após 5 429 seguidos em até 5 min no mesmo pedido; a fila só para um modelo nesse caso; com todas esgotadas NAQUELE modelo, segue só com os pedidos do outro modelo; com os
  dois esgotados, espera e sonda a cada 30 min (a cota volta às 05:10 de Brasília) e retoma sozinho. Os blocos de uma voz ficam no mesmo modelo;
- uma fila só (dublagem/fila.lock); o PC não suspende enquanto ela vive; quem a reergue após reinício/queda é a tarefa
  agendada "Fallout4-Dublagem" (pipeline/dublar_guardiao.ps1, uma vez por dia);
- pedido que não cabe inteiro (LIMITE_ENTRADA / LIMITE_AUDIO_S em gerar_voz.py), ou recusado inteiro, vai em DUAS
  metades, nunca mais que isso. As metades ficam em dublagem/metades/, são juntadas em
  brutos/<id>.wav e apagadas: a agenda não muda e a contagem segue por pedido;
- ordem: primeiro os que vão inteiros, por último os de duas metades;
- recusa 400: o pedido volta depois dos não tentados, com --enxuto; recusado duas vezes, é
  sondado a cada 6 h;
- retoma de onde parou (dublagem/fila-estado.json); pedido com bruto ok/suspeito não é refeito;
- saída: dublagem/brutos/<id>.wav, métricas em fila-estado.json e fila.log (chave só pelo nome do arquivo).
Áudio com menos de 60% do esperado (palavras / palavras_por_segundo) fica "suspeito". Nunca refaz sozinho.
"""
import argparse
import collections
import datetime as dt
import json
import os
import subprocess
import sys
import time
import wave
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comum  # noqa: E402
from gerar_voz import LIMITE_AUDIO_S, LIMITE_ENTRADA, ficha_completa, montar_corpo, tamanho  # noqa: E402

BRT = dt.timezone(dt.timedelta(hours=-3))
GERAR = Path(__file__).resolve().parent / 'gerar_voz.py'


def segundos_ate_cota(agora=None):
    agora = agora or dt.datetime.now(BRT)
    alvo = agora.replace(hour=5, minute=10, second=0, microsecond=0)
    if alvo <= agora:
        alvo += dt.timedelta(days=1)
    return (alvo - agora).total_seconds(), alvo


def dormir(segundos):
    """Dorme pelo relógio de parede, em fatias de 60 s: se o PC suspender e voltar, acorda no horário certo."""
    fim = time.time() + segundos
    while (resto := fim - time.time()) > 0:
        time.sleep(min(60, resto))


def travar(caminho):
    """Só uma fila por vez: trava o arquivo enquanto o processo viver (o SO solta sozinho se ele morrer)."""
    f = open(caminho, 'a+')
    try:
        if os.name == 'nt':
            import msvcrt
            msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        sys.exit('já existe uma fila rodando (fila.lock); saindo')
    return f


def juntar(metades, saida):
    """Une as duas metades num WAV só (grava ao lado e renomeia, para nunca deixar bruto pela metade)."""
    partes = []
    for m in metades:
        with wave.open(str(m), 'rb') as w:
            partes.append((w.getparams()[:3], w.readframes(w.getnframes())))
    canais, largura, taxa = partes[0][0]
    if partes[1][0] != partes[0][0]:
        raise ValueError(f'metades com formatos diferentes: {partes[0][0]} e {partes[1][0]}')
    saida.parent.mkdir(parents=True, exist_ok=True)
    tmp = saida.with_suffix('.tmp')
    with wave.open(str(tmp), 'wb') as w:
        w.setnchannels(canais); w.setsampwidth(largura); w.setframerate(taxa)
        w.writeframes(partes[0][1] + partes[1][1])
    tmp.replace(saida)
    for m in metades:
        m.unlink()
    return round(sum(len(q) for _, q in partes) / (canais * largura * taxa), 1)


def main(argv=None):
    sys.stdout.reconfigure(encoding='utf8')
    ap = argparse.ArgumentParser(allow_abbrev=False)
    ap.add_argument('--executar', action='store_true', help='chama a API e gasta cota (gasta cota)')
    ap.add_argument('--seco', action='store_true', help='monta os pedidos sem chamar a API')
    ap.add_argument('--dia', type=int, help='só os pedidos deste dia da agenda')
    ap.add_argument('--so', metavar='VOZ', help='só os pedidos que têm esta voz')
    args = ap.parse_args(argv)
    cfg = comum.config(); fx = comum.config('vozes.json')
    agenda_p = comum.RAIZ / 'config' / 'agenda.json'
    pedidos = comum.ler_json(agenda_p)['pedidos']
    dub = comum.caminho('dublagem', cfg)
    estado_p, log_p = dub / 'fila-estado.json', dub / 'fila.log'
    intervalo, pps = cfg['voz']['intervalo_s'], cfg['voz']['palavras_por_segundo']
    estado = comum.ler_json(estado_p) if estado_p.exists() else {}
    if args.dia:
        pedidos = [p for p in pedidos if p['dia'] == args.dia]
    if args.so:
        pedidos = [p for p in pedidos if any(x['voz'] == args.so for x in p['partes'])]
    prontos, fora = [], []
    for p in pedidos:
        sem = [x['voz'] for x in p['partes'] if not ficha_completa(fx['personagens'].get(x['voz']))]
        (fora if sem else prontos).append((p, sem))

    if not args.executar:
        for p, sem in fora:
            print(f"{p['id']} dia {p['dia']:2} {p['modelo']:26} FORA, sem ficha: {', '.join(sem)}")
        for p, _ in prontos:
            vozes = '+'.join(x['voz'] for x in p['partes'])
            linha = (f"{p['n']:4} {p['id']} dia {p['dia']:2} {p['modelo']:26} {vozes:50} {p['palavras']:5} palavras "
                     f"~{p['palavras'] / pps / 60:4.1f} min  {estado.get(p['id'], {}).get('status', 'a gerar')}")
            if args.seco:
                r = subprocess.run([sys.executable, str(GERAR), p['id'], os.devnull, '--seco'],
                                   capture_output=True, text=True, encoding='utf8')
                linha += '  ' + (r.stdout.strip() or r.stderr.strip()[-200:])
            print(linha)
        print(f'{len(prontos)} pedidos prontos, {len(fora)} esperando ficha. Nada foi enviado à API.')
        return

    def log(msg):
        linha = f'{dt.datetime.now():%Y-%m-%d %H:%M:%S} {msg}'
        print(linha, flush=True)
        with open(log_p, 'a', encoding='utf8') as f:
            f.write(linha + '\n')

    dub.mkdir(parents=True, exist_ok=True)
    trava = travar(dub / 'fila.lock')  # noqa: F841 (segura a trava até o fim)
    if os.name == 'nt':  # o PC não suspende enquanto a fila vive (nem durante a espera pela cota)
        import ctypes
        ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)  # ES_CONTINUOUS | ES_SYSTEM_REQUIRED
    chaves = comum.carregar_chaves()
    if not chaves:
        sys.exit('nenhuma chave (GEMINI_API_KEY ou ~/.config/gemini/api-N.key)')
    vez = estado.get('_proxima_chave', 0)
    primeiro = True
    esgotados = set()  # modelos sem cota hoje; só zera ao voltar a cota (05:10)
    SONDA_RECUSADOS_S = 6 * 3600  # com só recusados na lista, tenta o menor deles a cada 6 h

    def recusado(p):  # só a recusa do formato atual (formato 2); a anterior a 22/12 é tentada de novo
        v = estado.get(p['id'], {})
        return v.get('status') == 'recusado' and v.get('formato') == 2

    def em_duas(p):
        return recusado(p) or p['palavras'] / pps > LIMITE_AUDIO_S or tamanho(montar_corpo(p, fx)) > LIMITE_ENTRADA

    while True:
        falta_total = [p for p, _ in prontos if not ((dub / 'brutos' / f"{p['id']}.wav").exists()
                                                      and estado.get(p['id'], {}).get('status') in ('ok', 'suspeito'))
                       and estado.get(p['id'], {}).get('falhas', 0) < 2]
        if not falta_total:
            break
        # inteiros primeiro, depois os de duas metades, cada grupo do menor ao maior; o recusado (400) fica para o fim
        ordem = lambda p: (em_duas(p), p['palavras'])
        falta = sorted((p for p in falta_total if not recusado(p)), key=ordem)
        if not falta:
            falta = sorted((p for p in falta_total if estado[p['id']].get('recusas', 1) < 2), key=ordem)
        if not falta:
            espera = estado.get('_sonda_recusados', 0) + SONDA_RECUSADOS_S - time.time()
            if espera > 0:
                log(f'só restam {len(falta_total)} pedidos recusados pela API (400); próxima sondagem em {espera / 3600:.1f} h')
                dormir(espera)
            estado['_sonda_recusados'] = time.time(); comum.gravar_json(estado, estado_p)
            falta = [min(falta_total, key=lambda p: p['palavras'])]  # sonda o menor recusado
            primeiro = True
        instaveis, ped_instaveis = set(), collections.Counter()  # modelos / pedidos com o serviço instável nesta rodada
        for p in falta:
            m, saida = p['modelo'], dub / 'brutos' / f"{p['id']}.wav"
            if m in esgotados or m in instaveis:
                continue
            marcas429, instavel = [], 0  # horários dos 429 seguidos neste pedido
            duas = em_duas(p)
            metades = [dub / 'metades' / f"{p['id']}-{n}.wav" for n in (1, 2)]
            while True:
                n = next((n for n in (1, 2) if not metades[n - 1].exists()), None) if duas else None
                destino, extra = (metades[n - 1], ['--metade', str(n)]) if n else (saida, [])
                if recusado(p):  # já recusado: a metade que ainda passar do limite vai com a direção encurtada
                    extra = [*extra, '--enxuto']
                if duas and n is None:  # as duas prontas: vira um áudio só, na contagem do pedido
                    feitas = estado.get('_metades', {}).pop(p['id'], {}).values()
                    audio_s = juntar(metades, saida)
                    baixo = any(x['audio_s'] < 0.6 * x['palavras'] / pps for x in feitas) or audio_s < 0.6 * p['palavras'] / pps
                    estado[p['id']] = {'pedido': p['id'], 'modelo': m, 'vozes': [x['voz'] for x in p['partes']], 'em_duas': True,
                                       'falas': sum(x['falas'] for x in feitas), 'palavras': p['palavras'], 'audio_s': audio_s,
                                       'geracao_s': round(sum(x['geracao_s'] for x in feitas), 1),
                                       'status': 'suspeito' if baixo else 'ok', 'quando': f'{dt.datetime.now():%Y-%m-%d %H:%M}'}
                    comum.gravar_json(estado, estado_p)
                    log(f"{p['id']}: {estado[p['id']]['status']}, {audio_s} s (duas metades juntadas)")
                    break
                if not primeiro:
                    time.sleep(intervalo / len(chaves))  # intervalo_s vale por chave; com o rodízio, cada chave segue no mesmo ritmo
                primeiro = False
                rot, valor = chaves[vez % len(chaves)]
                vez += 1; estado['_proxima_chave'] = vez % len(chaves)
                log(f"{p['id']} ({'+'.join(x['voz'] for x in p['partes'])}){f' metade {n}/2' if n else ''}: pedindo ({m}, {rot})")
                r = subprocess.run([sys.executable, str(GERAR), p['id'], str(destino), *extra], capture_output=True, text=True,
                                   encoding='utf8', errors='replace',  # UTF-8 no filho: erro do Windows com acento não se perde
                                   env=dict(os.environ, GEMINI_API_KEY=valor, PYTHONUTF8='1'))
                if r.returncode == 0:
                    met = json.loads(r.stdout.strip().splitlines()[-1])
                    if n:
                        estado.setdefault('_metades', {}).setdefault(p['id'], {})[str(n)] = met
                        comum.gravar_json(estado, estado_p)
                        log(f"{p['id']}: metade {n}/2 gravada, {met['audio_s']} s ({met['falas']} falas)")
                        marcas429 = []
                        continue
                    met['status'] = 'ok' if met['audio_s'] >= 0.6 * met['palavras'] / pps else 'suspeito'
                    met['chave'] = rot; met['quando'] = f'{dt.datetime.now():%Y-%m-%d %H:%M}'
                    estado[p['id']] = met; comum.gravar_json(estado, estado_p)
                    log(f"{p['id']}: {met['status']}, {met['audio_s']} s ({met['falas']} falas) em {met['geracao_s']} s")
                    break
                erro = (r.stderr or r.stdout).strip()[-400:].replace(valor, '***')
                eh429 = ('429' in erro or 'RESOURCE_EXHAUSTED' in erro or 'quota' in erro.lower() or 'rate limit' in erro.lower()
                         or 'limit exceeded' in erro.lower())  # cota (às vezes vem como 400)
                if not eh429:
                    marcas429 = []  # só conta 429 seguidos
                if eh429:
                    agora = time.time()
                    marcas429 = [t for t in marcas429 if agora - t <= 300] + [agora]
                    if len(marcas429) >= 5:  # 5 429 seguidos em até 5 min neste pedido: aí sim, cota do dia esgotada
                        esgotados.add(m)
                        log(f'{m}: 5 erros 429 seguidos em até 5 min (último na {rot}); tratado como cota esgotada; sigo com o outro modelo')
                        break
                    log(f"{p['id']}: 429 na {rot} ({m}), {len(marcas429)}/5 em 5 min; espero 60 s e tento de novo ({erro})")
                    primeiro = True; time.sleep(60)  # 5 tentativas espaçadas de 60 s cabem em 5 min
                    continue
                if any(c in erro for c in ('HTTP 503', 'HTTP 500', 'HTTP 502', 'HTTP 504', 'UNAVAILABLE', 'high demand',
                                           'timed out', 'Connection', 'urlopen error', 'WinError', 'Remote end closed')):
                    # instabilidade do serviço: não conta como falha do pedido; espera e tenta de novo, com folga crescente
                    if instavel >= 2:  # 3 erros seguidos: larga este pedido; com 3 pedidos largados, larga o modelo
                        ped_instaveis[m] += 1
                        if ped_instaveis[m] >= 3:
                            instaveis.add(m)
                        log(f"{p['id']}: instável em 3 tentativas ({m}); passo ao próximo pedido e volto depois")
                        break
                    espera = 120 * 2 ** instavel
                    instavel += 1
                    log(f"{p['id']}: serviço instável ({erro[:60]}...); nova tentativa em {espera // 60} min")
                    time.sleep(espera)
                    continue
                if 'HTTP 400' in erro and 'invalid_request' in erro:  # a API recusou o pedido (visto em 19/12): tenta de novo depois
                    recusas = estado[p['id']].get('recusas', 1) + 1 if recusado(p) else 1
                    estado[p['id']] = {'status': 'recusado', 'formato': 2, 'recusas': recusas, 'palavras': p['palavras'],
                                       'erro': erro[:200], 'quando': f'{dt.datetime.now():%Y-%m-%d %H:%M}'}
                    log(f"{p['id']}: API recusou (400 invalid_request), {recusas}x; vai para o fim da fila")
                    comum.gravar_json(estado, estado_p)
                    primeiro = True; time.sleep(3)  # 400 não gasta cota: não precisa esperar o intervalo inteiro
                    break
                tent = estado.setdefault(p['id'], {}).get('falhas', 0) + 1
                estado[p['id']].update(falhas=tent, status='falhou', erro=erro); comum.gravar_json(estado, estado_p)
                log(f"{p['id']}: falhou ({tent}x): {erro}")
                if tent >= 2:
                    log(f"{p['id']}: desisto por agora, segue a fila")
                    break
        comum.gravar_json(estado, estado_p)
        if instaveis:
            pendentes = {p['modelo'] for p in falta} - esgotados
            if pendentes <= instaveis:
                log(f'TODOS os modelos pendentes instáveis ({", ".join(sorted(instaveis))}); nova rodada em 10 min')
            time.sleep(600)
            primeiro = True
        elif esgotados:
            s, alvo = segundos_ate_cota()
            s = min(s, 1800)  # sonda a cada 30 min: se o 429 foi limite passageiro ou a cota voltou antes, não perde nada
            log(f'cotas esgotadas ({", ".join(sorted(esgotados))}); nova sondagem em {s / 60:.0f} min (cota volta {alvo:%d/%m %H:%M})')
            dormir(s)
            esgotados.clear()
            primeiro = True
        # sem else: o topo do laço encerra quando não falta nada (inclui os recusados)
    log('fila terminada')


if __name__ == '__main__':
    main()
