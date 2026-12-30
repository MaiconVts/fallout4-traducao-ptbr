"""Triagem das falas em que o ouvido (ASR) diverge da legenda: aceitar, ajustar o corte ou refazer. Só CPU, sem API.

Uso: python pipeline/triar.py --ouvir [--parte 0/2]   (segunda transcrição das falas suspeitas; retoma de onde parou)
     python pipeline/triar.py                          (decide e grava; o critério está em decidir())
     python pipeline/triar.py --recortar               (refaz o corte dos pedidos em "recortar"; só com o corte parado)
- no fim de cada pedido roda pipeline/sanidade.py (duração e áudio desandado), que vale sobre a decisão acima;
- lê dublagem/brutos/<id>.wav e .asr.json e os corte-<id>.json de cortar.py; não altera nada disso;
- o corte é recalculado em memória com o alinhamento atual, e a decisão vale para esse corte;
- sai: config/triagem.json (fala -> [decisão, ini, fim]; sem texto do jogo; lido pelo fuz.py), a lista "recortar"
  no mesmo arquivo e dublagem/triagem/detalhe.json (com texto, fora do git).
Depois que o corte terminar, rodar as duas formas de novo.
"""
import argparse
import bisect
import collections
import difflib
import json
import os
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comum  # noqa: E402
from audio import cortes, ler_wav  # noqa: E402
import cortar  # noqa: E402
from cortar import falas_do_pedido, numeros  # noqa: E402

INTERJ = set('a ah ahn ahm aham ahem eh ehh hm hmm hmpf hum humm hunf hunh huh uh uhh uhum uhm ugh uf ufa oh ooh argh '
             'aargh arg grr grrr gah nuh nrgh ngh mm mmm ha haha he hehe heh ih oi ui ai opa eca tsc psiu shh ssh xi '
             'aff urgh ung unh hnn hng hrm aaa aah afe agh yah yaah unf'.split())
TROCAS = {'dr': 'doutor', 'dra': 'doutora', 'sr': 'senhor', 'sra': 'senhora', 'srta': 'senhorita', 'okay': 'ok',
          'num': 'em um', 'numa': 'em uma', 'cem': 'sem', 'senao': 'se nao', 'voltec': 'vault tec'}  # "cem" e "sem" soam igual


def norm(s):
    t = []
    for w in comum.toks(numeros(s)):
        t += TROCAS.get(w, w).split()
    return [w for w in t if w not in INTERJ and not re.fullmatch(r'(.)\1+|[ahgrnmu]*(rr|hh|nn|aa)[ahgrnmu]*|[^aeiou]+|[a-z]*(rgh|eee|aaa|eagh)[a-z]*', w)]


def fon(tokens):
    """Forma sonora aproximada, para grafias diferentes do mesmo som não contarem como erro."""
    s = re.sub(r'c(?=[ei])', 's', ''.join(tokens))
    for a, b in (('ss', 's'), ('z', 's'), ('x', 's'), ('ch', 's'), ('rr', 'r'), ('y', 'i'), ('w', 'u'), ('k', 'c'),
                 ('ph', 'f'), ('h', ''), ('ou', 'o'), ('ei', 'e'), ('qu', 'c'), ('l', 'u'), ('m', 'n')):
        s = s.replace(a, b)
    return re.sub(r'(.)\1+', r'\1', s)


def sim(a, b):
    return difflib.SequenceMatcher(None, fon(a), fon(b), autojunk=False).ratio()


def diferencas(texto, ouvido):
    """(palavras do texto não ouvidas, palavras ouvidas a mais)."""
    falta, extra = [], []
    a, b = [fon([w]) for w in texto], [fon([w]) for w in ouvido]
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op != 'equal':
            falta += texto[i1:i2]
            extra += ouvido[j1:j2]
    return falta, extra


def negacao(texto, ouvido, pergunta=False):
    """Uma frase tem negação e a outra não. Repetir o "não" não muda o sentido, nem o "né?"/"não é?" no fim de
    pergunta; "num" no ouvido pode ser o "não" falado depressa."""
    if pergunta:
        texto, ouvido = (re.sub(r' (nao e|ne|nao)$', '', ' '.join(t)).split() for t in (texto, ouvido))
    a, b = (bool(comum.NEGACOES & set(t)) for t in (texto, ouvido))
    return a != b and not (a and 'num' in ouvido)


def igual(a, b):
    return a == b or fon(a) == fon(b)


def carregar(dub):
    """Falas já cortadas, pedido a pedido, com o corte recalculado e o que o ASR do bruto ouviu em cada uma."""
    agenda = comum.ler_json(comum.RAIZ / 'config' / 'agenda.json')['pedidos']
    for p in agenda:
        arqs = [dub / x['voz'] / f"corte-{p['id']}.json" for x in p['partes']]
        bruto = dub / 'brutos' / f"{p['id']}.wav"
        if not all(a.exists() for a in arqs):
            continue
        try:
            velho = {r['som']: r for a in arqs for r in comum.ler_json(a)}
            asr = comum.ler_json(bruto.with_suffix('.asr.json'))
        except (ValueError, OSError):  # o cortar.py pode estar gravando este agora
            continue
        falas = falas_do_pedido(p)
        x, sr = ler_wav(bruto)
        A, first, last, acerto, falt = comum.alinhar([[numeros(w), a, b] for w, a, b in asr],
                                                     [(f['som'], numeros(f['texto'])) for f in falas])
        cut = cortes(x, sr, A, first, last)
        ws = sorted(asr, key=lambda w: w[1] + w[2])
        meio = [(w[1] + w[2]) / 2 for w in ws]
        lista = []
        for i, f in enumerate(falas):
            v = velho.get(f['som'])
            if not v:
                continue
            ini, fim = round(cut[i], 2), round(cut[i + 1], 2)
            h = ' '.join(w[0].strip() for w in ws[bisect.bisect_left(meio, ini):bisect.bisect_left(meio, fim)])
            T, H = norm(f['texto']), norm(h)
            mudou = abs(v['ini'] - ini) > 0.15 or abs(v['fim'] - fim) > 0.15
            suspeita = v['revisar'] or acerto[i] < 0.6 or (negacao(T, H, f['texto'].rstrip().endswith('?')) and not igual(T, H))
            lista.append({'pid': p['id'], 'som': f['som'].lower(), 'voz': f['voz'], 'ini': ini, 'fim': fim, 'seg': round(fim - ini, 2),
                          'dur': v['seg'], 'asr': v['asr'],
                          'texto': f['texto'], 'ouvido': h, 'T': T, 'H': H, 'mudou': mudou, 'suspeita': bool(suspeita),
                          'chave': f"{p['id']}|{f['som'].lower()}|{ini}|{fim}"})
        yield p, x, sr, lista, ws


def precisa_ouvir(lista, j):
    """Só onde o primeiro ouvido sozinho não aceita com prova: o segundo não muda um "aceitar"."""
    if not lista[j]['suspeita']:
        return False
    d, motivo = decidir(lista[j], lista, j, None)
    return d != 'aceitar' or motivo == 'curta, sem prova'


def ouvidas(pasta):
    out = {}
    for arq in pasta.glob('ouvido2*.jsonl'):
        for linha in arq.read_text(encoding='utf8').splitlines():
            try:
                d = json.loads(linha)
            except ValueError:  # linha pela metade (outro processo gravando ou interrompido)
                continue
            out[d['k']] = d['t']
    return out


def ouvir(dub, pasta, parte, threads):
    os.environ['HF_HUB_OFFLINE'] = '1'
    from faster_whisper import WhisperModel
    i, n = parte
    m = WhisperModel(comum.config()['asr']['modelo'], device='cpu', compute_type='int8', cpu_threads=threads)
    pasta.mkdir(parents=True, exist_ok=True)
    feitas, k, total = ouvidas(pasta), 0, 0
    with open(pasta / f'ouvido2-{i}.jsonl', 'a', encoding='utf8') as g:
        for _, x, sr, lista, _ in carregar(dub):
            for r in [r for j, r in enumerate(lista) if precisa_ouvir(lista, j)]:
                total += 1
                if total % n != i or r['chave'] in feitas:
                    continue
                t = x[int(r['ini'] * sr):int(r['fim'] * sr)]
                y = np.interp(np.arange(0, len(t), sr / 16000), np.arange(len(t)), t).astype(np.float32) / 32768
                segs, _ = m.transcribe(y, language='pt', beam_size=5, condition_on_previous_text=False, vad_filter=False)
                g.write(json.dumps({'k': r['chave'], 't': ' '.join(s.text.strip() for s in segs)}, ensure_ascii=False) + '\n')
                g.flush()
                k += 1
                if k % 50 == 0:
                    print(k, flush=True)
    print(f'fim: {k} ouvidas', flush=True)


def vizinha_tem(r, lista, j, ouvidos):
    """A palavra que falta aqui está sobrando na fala ao lado (ou o contrário): o erro é do corte."""
    faltam, extras = set(), set()
    for H in ouvidos:
        f, e = diferencas(r['T'], H)
        faltam |= set(f)
        extras |= set(e)
    for k in (j - 1, j + 1):
        if not 0 <= k < len(lista):
            continue
        vf, ve = diferencas(lista[k]['T'], lista[k]['H'])
        for minhas, dela in ((faltam, set(ve)), (extras, set(vf))):
            comuns = {w for w in minhas & dela if len(w) > 2}
            if comuns and len(minhas & dela) >= len(minhas) // 2 + 1:
                return True
    return False


def decidir(r, lista, j, h2):
    """(decisão, motivo)."""
    T = r['T']
    if not T:
        return 'aceitar', 'só interjeição'
    ouvidos = [r['H']] + ([norm(h2)] if h2 is not None else [])
    if any(igual(T, H) for H in ouvidos):
        return 'aceitar', 'um dos ouvidos igual ao texto'
    if r['seg'] < 0.35:
        return 'corte', 'curto demais para o texto'
    q = r['texto'].rstrip().endswith('?')
    if vizinha_tem(r, lista, j, ouvidos):
        return 'corte', 'palavra na fala vizinha'
    if all(negacao(T, H, q) for H in ouvidos):
        return 'refazer', 'negação trocada nos dois'
    if any(sim(T, H) >= 0.85 and not negacao(T, H, q) for H in ouvidos):
        return 'aceitar', 'quase igual'
    falta = min(len(diferencas(T, H)[0]) for H in ouvidos)
    if len(T) < 3 and falta == len(T):
        return 'aceitar', 'curta, sem prova'
    if 1 - falta / len(T) >= 0.6 or falta < 2:
        return 'aceitar', 'divergência pequena'
    if len(T) < 3:
        return 'aceitar', 'curta, sem prova'
    return 'refazer', 'texto não ouvido pelos dois'


def main(argv=None):
    sys.stdout.reconfigure(encoding='utf8')
    ap = argparse.ArgumentParser(allow_abbrev=False)
    ap.add_argument('--ouvir', action='store_true'); ap.add_argument('--parte', default='0/1')
    ap.add_argument('--threads', type=int, default=4)
    ap.add_argument('--recortar', action='store_true')
    a = ap.parse_args(argv)
    if a.recortar:  # reaproveita o ASR guardado: não carrega modelo
        ids = comum.ler_json(comum.RAIZ / 'config' / 'triagem.json')['recortar']
        return cortar.main(['--refazer', '--so', ','.join(ids)]) if ids else print('nada a recortar')
    dub = comum.caminho('dublagem')
    pasta = dub / 'triagem'
    if a.ouvir:
        return ouvir(dub, pasta, tuple(map(int, a.parte.split('/'))), a.threads)
    import sanidade  # aqui: ele usa norm/sim/negacao deste módulo
    h2 = ouvidas(pasta)
    originais, sr_dest = sanidade.Originais(), comum.config()['voz']['saida_sr']
    falas, detalhe, recortar, sao = {}, [], [], {}
    n, motivos = collections.Counter(), collections.Counter()
    for p, x, sr, lista, palavras in carregar(dub):
        sao.update(sanidade.pedido(dub, x, sr, lista, palavras, h2, originais, sr_dest))
        n['pedidos'] += 1
        n['falas'] += len(lista)
        if any(r['mudou'] for r in lista):
            recortar.append(p['id'])
        feitas = []
        for j, r in enumerate(lista):
            if not r['suspeita']:
                continue
            if precisa_ouvir(lista, j) and r['chave'] not in h2:
                n['sem segunda audição'] += 1
                continue
            feitas.append((j, *decidir(r, lista, j, h2.get(r['chave']))))
        ruins = {j for j, d, _ in feitas if d == 'refazer'}
        for j, d, motivo in feitas:
            if j in ruins and any(all(k + i in ruins for i in range(3)) for k in (j - 2, j - 1, j)):
                d, motivo = 'corte', '3 ou mais seguidas: alinhamento deslocado'
            r = lista[j]
            falas[r['som']] = [d, r['ini'], r['fim']]
            n[d] += 1
            motivos[f'{d}: {motivo}'] += 1
            detalhe.append({k: r[k] for k in ('pid', 'voz', 'som', 'ini', 'fim', 'texto', 'ouvido', 'mudou')}
                           | {'ouvido2': h2.get(r['chave']), 'decisao': d, 'motivo': motivo})
    conta = collections.Counter(v[0] for v in sao.values())
    regravar = {s for s, v in falas.items() if v[0] == 'refazer' and s not in sao} | {s for s, v in sao.items() if v[0] == 'refazer'}
    resumo = dict(n) | {'recortar_pedidos': len(recortar), 'sanidade': dict(conta), 'regravar': len(regravar)}
    comum.gravar_json({'_criterio': 'pipeline/triar.py', 'resumo': resumo, 'recortar': recortar, 'falas': falas,
                       'sanidade': sao},
                      comum.RAIZ / 'config' / 'triagem.json')
    comum.gravar_json(detalhe, pasta / 'detalhe.json')
    print(json.dumps(resumo, ensure_ascii=False))
    for k, v in sorted(collections.Counter(f'sanidade {v[0]}: {v[3]}' for v in sao.values()).items()):
        print(f'{v:6}  {k}')
    for k, v in sorted(motivos.items()):
        print(f'{v:6}  {k}')


if __name__ == '__main__':
    main()
