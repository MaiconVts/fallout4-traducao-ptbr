"""Sanidade do áudio de cada fala, contra o texto e a duração da fala original em inglês. Sem API, sem modelo.

Uso: python pipeline/sanidade.py              confere o que entraria no .fuz (antes e depois das regras); só lê
- as decisões são tomadas dentro de pipeline/triar.py e gravadas em config/triagem.json ("sanidade"), valendo sobre
  "aceitar" e sobre falas sem decisão; o fuz.py obedece;
- a duração original vem dos .fuz dos BA2 de voz do jogo (só leitura; arquivo solto na pasta Data não conta);
- fala anômala: "aparar" (a fala certa está no áudio: recorta até a pausa e prova pela transcrição salva; o áudio vai
  para dublagem/aparadas/), "ingles" (só interjeição ou grunhido) ou "refazer" (pipeline/regravar.py).
"""
import struct
import sys
import wave
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comum  # noqa: E402
import jogo  # noqa: E402
from audio import gravar_wav, preparar_trecho  # noqa: E402
from ba2 import BA2  # noqa: E402
from cortar import numeros  # noqa: E402
from triar import igual, negacao, norm, sim  # noqa: E402

ALUCINACOES = {'inscreva', 'canal', 'legendas', 'assistir'}  # o que o ASR "ouve" em ruído


def limites(original, texto):
    """(mínimo, máximo) em segundos. Calibrado em 28/12 nas 146.209 falas: o português dura em
    média 1,09x o inglês (p99 2,2x) e fala 14 caracteres por segundo (p5 8, p95 21)."""
    n = len(texto)
    minimo = 0.45 * min(original, n / 15) if n >= 8 else 0.0
    return minimo, max(2 * original, n / 10) + 2


class Originais:
    """Duração (s) da fala original, lida do cabeçalho xWMA (bloco dpds) sem carregar o áudio."""

    def __init__(self):
        self.onde = {}
        for arq in jogo.pacotes_de_voz():
            b = BA2(arq)
            self.onde.update({n: b for n in b.arquivos if n.endswith('.fuz')})
        if not self.onde:
            sys.exit('pacotes de voz do jogo não encontrados (FALLOUT4_DIR)')

    def duracao(self, som):
        nome = 'sound\\voice\\' + som.lower()
        b = self.onde.get(nome)
        if not b:
            return None
        desloc, comp, real = b.arquivos[nome]
        if comp:
            raise ValueError(f'{nome}: .fuz comprimido no BA2 não é suportado')
        f = b.f
        f.seek(desloc)
        p = desloc + 12 + struct.unpack('<4sII', f.read(12))[2] + 12  # depois do lip e de "RIFF....XWMA"
        fmt = None
        while p < desloc + real:
            f.seek(p)
            bloco, tam = struct.unpack('<4sI', f.read(8))
            if bloco == b'fmt ':
                fmt = struct.unpack('<HHIIHH', f.read(16))
            elif bloco == b'dpds':
                f.seek(p + 8 + tam - 4)
                return struct.unpack('<I', f.read(4))[0] / (2 * fmt[1] * fmt[2])
            p += 8 + tam + (tam & 1)
        return None


def energia(x, sr):
    """RMS a cada 10 ms."""
    fr = sr // 100
    return np.sqrt((x[:len(x) // fr * fr].reshape(-1, fr) ** 2).mean(1))


def confirmada(T, ouvidos):
    return any(sim(T, H) >= 0.75 for H in ouvidos if H)


def janela(T, asr, palavras):
    """((ini, fim) das palavras que dizem o texto, ou None; quantas palavras sobram fora dessa janela)."""
    if not T or asr < 0.6:
        return None, 0
    s, i, j = melhor_janela(T, palavras)
    if s < 0.75:
        return None, 0
    fora = sum(len(norm(w[0])) for w in palavras[:i] + palavras[j:]) if s >= 0.85 else 0
    return (palavras[i][1], palavras[j - 1][2]), fora


def motivo_anomalia(r, rms, original):
    """Por que a fala é anômala (ou None). r tem T, H, texto, dur (s do wav), asr, ini, fim, janela (palavras casadas),
    fora (palavras fora da janela) e, se houver, ouvidos (as transcrições; padrão [H])."""
    minimo, maximo = limites(original, r['texto'])
    T, H = r['T'], r['H']
    if r['dur'] > maximo:
        return 'longa demais'
    if T and r['dur'] < minimo:
        return 'curta demais'
    if ALUCINACOES & set(H) - set(T):
        return 'alucinação do ouvido'
    if len(H) >= len(T) + 5 and len(H) >= 1.8 * len(T) or r['fora'] >= 3:
        return 'fala a mais'
    if T and r['dur'] < 0.75 * original and not any(sim(T[-1:], h[-1:]) >= 0.6 or sim(T, h) >= 0.9
                                                   for h in r.get('ouvidos', [H])):  # 0.9: sigla ("I.T.C.")
        return 'fim faltando'
    if T and r['asr'] >= 0.6 and r['janela'] and r['dur'] > 1.5 * max(original, len(r['texto']) / 15) + 1.5:
        ini, fim = r['janela']
        v = rms[int(r['ini'] * 100):int(r['fim'] * 100)]
        if len(v):
            com_voz = v > 0.04 * np.percentile(v, 95) + 200
            a, b = max(int((ini - r['ini'] - 0.3) * 100), 0), max(int((fim - r['ini'] + 0.5) * 100), 0)
            if (com_voz[:a].sum() + com_voz[b:].sum()) / 100 > 2.5:
                return 'sobra de voz fora do texto'
    return None


def pausa(quieto, de, ate, passo):
    """Primeiro trecho de 0,25 s quieto a partir de `de` (índices de 10 ms) andando `passo` (1 ou -1) até `ate`."""
    n = 0
    for k in range(de, ate, passo):
        n = n + 1 if 0 <= k < len(quieto) and quieto[k] else 0
        if n >= 25:
            return k - passo * 24  # onde o silêncio começa, no sentido da busca
    return None


def melhor_janela(T, palavras):
    """(semelhança, i, j) do trecho de palavras do ASR que melhor diz o texto; empate: o primeiro."""
    toks = [norm(w[0]) for w in palavras]
    melhor = (0.0, 0, 0)
    for i in range(len(palavras)):
        if not toks[i]:
            continue
        h = []
        for j in range(i, len(palavras)):
            h += toks[j]
            if len(h) > len(T) + 2:
                break
            if toks[j] and (s := sim(T, h)) > melhor[0]:
                melhor = (s, i, j + 1)
    return melhor


def pontas_certas(T, H):
    """A primeira e a última palavra do texto são ouvidas nas pontas ("que" não vale por "é")."""
    return bool(H) and (igual(T, H) or sim(T[:1], H[:1]) >= 0.75 and sim(T[-1:], H[-1:]) >= 0.75)


def aparar(x, sr, rms, r, palavras, original, sr_dest):
    """A fala certa está dentro do trecho: (ini, fim, pcm) recortado na pausa, provado pela transcrição; senão None.
    palavras: as do ASR dentro do corte, em ordem."""
    T = r['T']
    s, i, j = melhor_janela(T, palavras)
    if s < 0.85:
        return None
    cru = comum.toks(numeros(r['texto']))  # com as interjeições: "Opa! Você ganhou" não pode perder o "Opa"
    while i and cru and not norm(cru[0]) and not norm(palavras[i - 1][0]) and palavras[i][1] - palavras[i - 1][2] < 1:
        i -= 1
    while j < len(palavras) and cru and not norm(cru[-1]) and not norm(palavras[j][0]) and palavras[j][1] - palavras[j - 1][2] < 1:
        j += 1
    jan = palavras[i:j]
    ditas = [t for w in jan for t in comum.toks(numeros(w[0]))]
    if 2 * len(ditas) < len(cru) or sim(cru, ditas) < 0.8:  # "Da, ha, ha, ha" não vira só "da"
        return None
    H = [t for w in jan for t in norm(w[0])]
    if (negacao(T, H, r['texto'].rstrip().endswith('?')) or not pontas_certas(T, H)
            or any(b[1] - a[2] > 2.5 for a, b in zip(jan, jan[1:]))):
        return None
    comeco, ultimo, final = jan[0][1], jan[-1][1], jan[-1][2]
    v = rms[int(comeco * 100):int(min(final, ultimo + 1.5) * 100) + 1]
    quieto = rms < max(200.0, 0.04 * np.percentile(v, 95) if len(v) else 0)
    k = pausa(quieto, max(int((min(final, ultimo + 1.5) - 0.1) * 100), 0), int(min(r['fim'], final + 2) * 100) + 25, 1)
    if k is not None:
        b = min(k / 100 + 0.12, r['fim'])
    elif r['fim'] - final <= 0.6:
        b = r['fim']
    else:
        return None
    if j < len(palavras) and ultimo + 0.1 < palavras[j][1] < b:  # a sobra vem colada: só corta ali se houver silêncio
        b = palavras[j][1]
        if not quieto[max(int(b * 100) - 8, 0):int(b * 100) + 8].any():
            return None
    if i == 0 and comeco - r['ini'] <= 1.5:
        a = r['ini']
    else:
        k = pausa(quieto, int((comeco + 0.05) * 100), int(max(r['ini'], comeco - 2) * 100) - 25, -1)
        if k is not None:
            a = max(k / 100 - 0.12, r['ini'])
        elif comeco - r['ini'] <= 0.6:
            a = r['ini']
        else:
            return None
    pc = preparar_trecho(x[int(a * sr):int(b * sr)], sr, sr_dest)
    minimo, maximo = limites(original, r['texto'])
    dentro = [t for w in palavras if a <= (w[1] + w[2]) / 2 < b for t in norm(w[0])]
    piso = max(minimo, 0.3, len(r['texto']) / 30)  # recorte mais rápido que 30 caracteres/s engoliu fala
    if not piso <= round(len(pc) / sr_dest, 2) <= maximo or sim(T, dentro) < 0.85 or len(dentro) > len(T) + 2:
        return None
    return round(a, 2), round(b, 2), pc


def caminho_aparada(dub, voz, som):
    plugin, *_, nome = som.split('\\')
    return dub / 'aparadas' / voz / plugin / (Path(nome).stem + '.wav')


def pedido(dub, x, sr, lista, palavras, h2, originais, sr_dest):
    """Decisões das falas anômalas de um pedido: {som: [ação, ini, fim, motivo, (a, b se aparar)]}. lista e palavras
    vêm de triar.carregar (palavras em ordem de meio). Grava o wav das aparadas."""
    rms = energia(x, sr)
    meios = [(w[1] + w[2]) / 2 for w in palavras]
    itens = []
    for r in lista:
        original = originais.duracao(r['som'])
        if original is None:
            sys.exit(f"{r['som']}: sem fala original no jogo")
        dentro = [w for w, m in zip(palavras, meios) if r['ini'] <= m < r['fim']]
        ouvidos = [r['H']] + ([norm(h2[r['chave']])] if r['chave'] in h2 else [])
        jan, fora = janela(r['T'], r['asr'], dentro)
        r = dict(r, janela=jan, fora=fora, ouvidos=ouvidos)
        itens.append((r, original, dentro, ouvidos, motivo_anomalia(r, rms, original)))
    # trecho desandado: fala sem confirmação cercada de duas ou mais falas anômalas ou mudas
    ruim = [bool(m) or bool(r['T'] and r['asr'] == 0) for r, _, _, _, m in itens]
    out = {}
    for n, (r, original, dentro, ouvidos, motivo) in enumerate(itens):
        if not motivo and sum(ruim[max(n - 3, 0):n]) + sum(ruim[n + 1:n + 4]) >= 2 and not confirmada(r['T'], ouvidos):
            motivo = 'trecho desandado'
        if not motivo:
            continue
        base = [r['ini'], r['fim'], motivo]
        if not r['T']:
            out[r['som']] = ['ingles', *base]
            continue
        corte = aparar(x, sr, rms, r, dentro, original, sr_dest)
        if not corte:
            out[r['som']] = ['refazer', *base]
            continue
        a, b, pc = corte
        destino = caminho_aparada(dub, r['voz'], r['som'])
        destino.parent.mkdir(parents=True, exist_ok=True)
        gravar_wav(destino, pc, sr_dest)
        out[r['som']] = ['aparar', *base, a, b]
    return out


def conferir(dub):
    """Conta, no que entraria no .fuz, quantas falas violam os limites: sem as regras e com elas."""
    import fuz
    from cortar import falas_do_pedido
    textos = {f['som'].lower(): f['texto'] for p in comum.ler_json(comum.RAIZ / 'config' / 'agenda.json')['pedidos']
              for f in falas_do_pedido(p)}
    tri = comum.ler_json(comum.RAIZ / 'config' / 'triagem.json')
    san = tri.get('sanidade', {})
    originais, cache = Originais(), {}
    violou = {}
    for nome, com in (('antes', False), ('depois', True)):
        falas, fora = fuz.prontas(dub, sanidade=com, ajustar=False)
        longas, curtas = set(), set()
        for f in falas:
            if f['som'] not in textos:  # fora da agenda (nisha.py)
                continue
            if f['wav'] not in cache:
                with wave.open(str(f['wav'])) as w:
                    cache[f['wav']] = round(w.getnframes() / w.getframerate(), 2)  # como no corte-<id>.json
            som, dur = f['som'], cache[f['wav']]
            minimo, maximo = limites(originais.duracao(som), textos[som])
            if dur > maximo:
                longas.add(som)
            elif norm(textos[som]) and dur < minimo:
                curtas.add(som)
        marcadas = {f['som'] for f in falas if san.get(f['som'], [''])[0] in ('refazer', 'ingles')}
        violou[nome] = len(longas) + len(curtas)
        print(f'{nome:6}: {len(falas)} no .fuz | longas demais {len(longas)} | curtas demais {len(curtas)} | '
              f'marcadas anômalas {len(marcadas)} | de fora {sum(fora.values())}')
    return violou['depois']


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf8')
    sys.exit(1 if conferir(comum.caminho('dublagem')) else 0)
