"""Peças comuns do pipeline (só biblioteca padrão): raiz do projeto, config, tokenização, alinhamento texto x ASR.

Raiz do projeto = pasta acima de pipeline/ (ou a variável LOC_RAIZ). Config = config/projeto.json
(ou LOC_CONFIG). Nenhum caminho absoluto da máquina vive no código.
"""
import difflib
import json
import os
import re
import unicodedata
from pathlib import Path

RAIZ = Path(os.environ.get('LOC_RAIZ') or Path(__file__).resolve().parent.parent)
NEGACOES = {'nao', 'nunca', 'nem', 'nada', 'ninguem', 'sem', 'jamais', 'nenhum', 'nenhuma'}


def ler_json(p):
    with open(p, encoding='utf8') as f:
        return json.load(f)


def gravar_json(obj, p):
    Path(p).parent.mkdir(parents=True, exist_ok=True)
    with open(p, 'w', encoding='utf8') as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)


def config(nome='projeto.json'):
    """Lê config/<nome> (projeto.json por padrão; LOC_CONFIG troca o projeto.json)."""
    if nome == 'projeto.json' and os.environ.get('LOC_CONFIG'):
        return ler_json(os.environ['LOC_CONFIG'])
    return ler_json(RAIZ / 'config' / nome)


def caminho(chave, cfg=None):
    """Caminho (relativo à raiz) de config['caminhos'][chave]."""
    cfg = cfg or config()
    return RAIZ / cfg['caminhos'][chave]


def carregar_chaves():
    """Chaves do Gemini: GEMINI_API_KEY, senão ~/.config/gemini/api*.key. Devolve [(rotulo, valor)]. Nunca imprimir o valor."""
    v = os.environ.get('GEMINI_API_KEY', '').strip()
    if v:
        return [('GEMINI_API_KEY', v)]
    pasta = Path.home() / '.config' / 'gemini'
    out = []
    for p in sorted(pasta.glob('api*.key')):
        t = p.read_text(encoding='utf8').strip()
        if t:
            out.append((p.name, t))
    return out


def toks(texto):
    """Minúsculas, sem acento, partido em tudo que não for [a-z0-9]."""
    w = unicodedata.normalize('NFKD', texto.lower())
    w = ''.join(c for c in w if not unicodedata.combining(c))
    return [t for t in re.split(r'[^a-z0-9]+', w) if t]


def alinhar(asr, linhas):
    """asr: [[palavra, ini, fim]]; linhas: [(id, texto)].
    Devolve (A, first, last, acerto, faltando): A = [(token, ini, fim)], first/last = índice em A da
    primeira/última palavra casada de cada linha, acerto (0..1) por linha e tokens do texto não ouvidos."""
    A = [(t, a[1], a[2]) for a in asr for t in toks(a[0])]
    tw, own = [], []
    for i, (_, t) in enumerate(linhas):
        for p in toks(t):
            tw.append(p); own.append(i)
    mt = [None] * len(tw)
    for a, b, n in difflib.SequenceMatcher(None, tw, [x[0] for x in A], autojunk=False).get_matching_blocks():
        for k in range(n):
            mt[a + k] = b + k
    L = len(linhas)
    first = [None] * L; last = [None] * L; hit = [0] * L; tot = [0] * L; falt = [[] for _ in range(L)]
    for j, i in enumerate(own):
        tot[i] += 1
        if mt[j] is None:
            falt[i].append(tw[j])
        else:
            hit[i] += 1
            if first[i] is None:
                first[i] = mt[j]
            last[i] = mt[j]
    bordas(A, tw, own, mt, first, last)
    return A, first, last, [hit[i] / max(tot[i], 1) for i in range(L)], falt


def bordas(A, tw, own, mt, first, last):
    """Palavra da borda grafada diferente pelo ASR ('Maxon' por 'Maxson') fica sem par, e o corte entre as falas
    poderia passar no meio dela: estende first/last quando o texto sem par da borda se parece com o que está no vão."""
    antes, depois = [[] for _ in first], [[] for _ in first]
    for j, i in enumerate(own):
        if mt[j] is not None:
            depois[i] = []
        elif all(mt[k] is None for k in range(j, -1, -1) if own[k] == i):
            antes[i].append(tw[j])
        else:
            depois[i].append(tw[j])

    def acha(texto, vao, pontas):
        """(semelhança, k): quantas palavras da ponta do vão dizem `texto`."""
        alvo = ''.join(texto)
        cand = [(difflib.SequenceMatcher(None, alvo, ''.join(pontas(vao, k)), autojunk=False).ratio(), k)
                for k in range(1, min(len(vao), len(texto) + 2) + 1)] if texto else []
        s, k = max(cand, key=lambda c: (c[0], -c[1]), default=(0.0, 0))
        return (s, k) if s >= 0.5 else (0.0, 0)

    for i in range(len(first) - 1):
        if last[i] is None or first[i + 1] is None or first[i + 1] - last[i] < 2:
            continue
        vao = [a[0] for a in A[last[i] + 1:first[i + 1]]]
        sa, ka = acha(depois[i], vao, lambda v, k: v[:k])
        sb, kb = acha(antes[i + 1], vao, lambda v, k: v[-k:])
        if ka + kb > len(vao):
            ka, kb = (ka, 0) if sa >= sb else (0, kb)
        last[i] += ka
        first[i + 1] -= kb


def suspeita(faltando, limite=3):
    """Regra da auditoria: negação faltando ou `limite`+ palavras faltando."""
    return bool(NEGACOES & set(faltando)) or len(faltando) >= limite
