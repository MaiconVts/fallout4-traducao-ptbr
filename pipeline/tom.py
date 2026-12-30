"""Tom de voz (F0) das falas: compara cada dublada com a original em inglês e sobe o das gravações que saíram graves.

Uso:
  python pipeline/tom.py conferir-medidor [--n 60]   compara o medidor rápido com o pyin do librosa
  python pipeline/tom.py medir [--jobs 12]           F0 de toda fala pronta, dublada e original, em dublagem/tom/medidas.tsv
  python pipeline/tom.py planejar [--jobs 12]        quanto cada fala sobe, em dublagem/tom/plano.json (não gera áudio)
  python pipeline/tom.py aplicar [--jobs 12]         gera os wav ajustados em dublagem/tom/; o corte original fica intacto
  python pipeline/tom.py conferir [--jobs 12]        mede os ajustados: tom antes e depois, duração e volume
  python pipeline/tom.py desfazer                    volta a usar os cortes originais
Depois de aplicar ou desfazer: fuz.py empacotar --refazer, fuz.py conferir e empacotar.py.

Regra (vozes femininas e de criança ou adolescente, que sem ela soam como homem adulto): gravação em que a mediana fica
mais de LIMIAR semitons abaixo da fala original sobe até ALVO, no máximo TETO; fala isolada muito grave sobe até o nível
da personagem. Homem adulto não muda. Duração não muda (o lip vale).
O ajuste é o PSOLA do Praat (praat-parselmouth): na gravação que subiu muito, os formantes sobem junto até FORMANTE.
"""
import argparse
import csv
import os
import subprocess
import sys
import tempfile
import wave
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from scipy.signal import resample_poly

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comum  # noqa: E402
import fuz  # noqa: E402

SR = 8000  # a F0 da fala fica bem abaixo de 4 kHz
JANELA, PASSO, NFFT = 320, 160, 1024
F_MIN, F_MAX = 65, 400
LOTE = 40  # originais por processo do ffmpeg
CAMPOS = ['som', 'voz', 'tomada', 'hz_dub', 'quadros_dub', 'hz_orig', 'quadros_orig']
LIMIAR, ALVO, TETO = -3.0, -1.0, 10.0  # semitons em relação à fala original
FORMANTE = 0.1  # voz que soava como homem precisa também do trato vocal mais curto de mulher ou criança
JOELHO, TOPO = 0.85, 0.98  # limitador de pico


def f0(x):
    """(mediana da F0 em Hz, quadros com voz) de um áudio mono em SR. Autocorrelação normalizada por quadro."""
    if len(x) < JANELA:
        return 0.0, 0
    q = np.lib.stride_tricks.sliding_window_view(x, JANELA)[::PASSO].astype(float)
    q = q - q.mean(1, keepdims=True)
    energia = (q * q).sum(1)
    q = q[energia > max(np.percentile(energia, 95) * 0.03, 1e-9)]
    if not len(q):
        return 0.0, 0
    lmin, lmax = SR // F_MAX, SR // F_MIN + 1
    e = np.fft.rfft(q, NFFT)
    ac = np.fft.irfft((e * e.conj()).real, NFFT)[:, :lmax + 1]
    ac = ac / ac[:, :1] * (JANELA / (JANELA - np.arange(lmax + 1)))
    meio = ac[:, lmin:lmax]
    pico = (meio >= ac[:, lmin - 1:lmax - 1]) & (meio > ac[:, lmin + 1:lmax + 1])
    maior = np.where(pico, meio, 0).max(1)
    # o primeiro pico quase tão alto quanto o maior: o maior sozinho costuma cair uma oitava abaixo
    bom = pico & (meio >= 0.85 * maior[:, None]) & (maior > 0.45)[:, None]
    linhas = np.flatnonzero(bom.any(1))
    if not len(linhas):
        return 0.0, 0
    lag = bom[linhas].argmax(1) + lmin
    a, b, c = ac[linhas, lag - 1], ac[linhas, lag], ac[linhas, lag + 1]
    d = a - 2 * b + c
    ajuste = np.where(d < 0, 0.5 * (a - c) / np.where(d < 0, d, 1), 0)
    return float(np.median(SR / (lag + ajuste))), len(linhas)


def ler(caminho):
    """WAV mono 16 bits -> amostras em SR."""
    with wave.open(str(caminho)) as w:
        x, sr = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float), w.getframerate()
    return x if sr == SR else resample_poly(x, SR, sr)


def decodificar(audios, pasta):
    """[(nome, bytes xwm)] -> {nome: amostras em SR}, vários por processo do ffmpeg."""
    out = {}
    for i in range(0, len(audios), LOTE):
        parte = audios[i:i + LOTE]
        cmd, saidas = ['ffmpeg', '-y', '-v', 'error', '-nostdin'], []
        for n, (_, dados) in enumerate(parte):
            (pasta / f'{n}.xwm').write_bytes(dados)
            cmd += ['-i', str(pasta / f'{n}.xwm')]
            saidas += ['-map', f'{n}:a', '-ar', str(SR), '-ac', '1', '-f', 's16le', str(pasta / f'{n}.raw')]
        subprocess.run(cmd + saidas, check=True)
        for n, (nome, _) in enumerate(parte):
            out[nome] = np.fromfile(pasta / f'{n}.raw', np.int16).astype(float)
    return out


def tomadas(dub):
    """som -> gravação de onde a fala saiu (o nome do corte; a regravada tem a sua)."""
    out = {}
    for arq in sorted(dub.glob('*/corte-*.json'), key=lambda p: p.stat().st_mtime):
        try:
            out.update({r['som'].lower(): arq.stem.removeprefix('corte-') for r in comum.ler_json(arq)})
        except ValueError:
            continue
    return out


def falas_prontas(dub):
    """[{som, voz, wav, tomada}] das falas dubladas por voz; as derivadas (robô e cópias) seguem a de origem."""
    falas = fuz.prontas(dub, ajustar=False)[0]
    de = tomadas(dub)
    regravadas = dub / 'regravadas'
    for f in falas:
        nova = regravadas in f['wav'].parents
        f['tomada'] = de.get(f['som'], f['voz']) + ('-regravada' if nova else '')
    return falas


def originais_de(sons):
    """som -> bytes xwm da fala original em inglês."""
    orig = fuz.originais()
    out = []
    for som in sons:
        nome = 'sound\\voice\\' + som
        if nome in orig:
            out.append((som, fuz.ler(orig[nome].ler(nome))[1]))
    return out


def medir_parte(parte):
    """Uma voz (ou pedaço dela): [(fala, xwm original)] -> linhas de medidas.tsv."""
    with tempfile.TemporaryDirectory() as tmp:
        orig = decodificar([(f['som'], xwm) for f, xwm in parte if xwm], Path(tmp))
    out = []
    for f, _ in parte:
        hd, qd = f0(ler(f['wav']))
        ho, qo = f0(orig[f['som']]) if f['som'] in orig else (0.0, 0)
        out.append([f['som'], f['voz'], f['tomada'], f'{hd:.1f}', qd, f'{ho:.1f}', qo])
    return out


def medir(dub, jobs):
    falas = falas_prontas(dub)
    xwm = dict(originais_de([f['som'] for f in falas]))
    pares = [(f, xwm.get(f['som'])) for f in falas]
    partes = [pares[i:i + 400] for i in range(0, len(pares), 400)]
    pasta = dub / 'tom'
    pasta.mkdir(exist_ok=True)
    feitas = 0
    with open(pasta / 'medidas.tsv', 'w', encoding='utf8', newline='') as arq, ProcessPoolExecutor(jobs) as ex:
        w = csv.writer(arq, delimiter='\t')
        w.writerow(CAMPOS)
        for linhas in ex.map(medir_parte, partes):
            w.writerows(linhas)
            feitas += len(linhas)
            if feitas % 20000 < 400:
                print(f'{feitas} de {len(pares)}', flush=True)
    print(f'{feitas} falas medidas ({sum(1 for _, x in pares if not x)} sem original) em {pasta / "medidas.tsv"}')


def semitons(a, b):
    return 12 * np.log2(a / b)


def ler_medidas(dub):
    with open(dub / 'tom' / 'medidas.tsv', encoding='utf8') as f:
        return [{**r, 'hz_dub': float(r['hz_dub']), 'hz_orig': float(r['hz_orig']),
                 'quadros_dub': int(r['quadros_dub']), 'quadros_orig': int(r['quadros_orig'])}
                for r in csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE)]


def tratadas():
    """Vozes que o ajuste alcança: femininas e de criança ou adolescente."""
    fichas = comum.ler_json(comum.RAIZ / 'config' / 'vozes.json')['personagens']
    return {v for v, p in fichas.items()
            if p.get('sexo') == 'feminino' or p.get('idadeAparente', '').startswith(('criança', 'adolescente'))}


def pyin(caminho):
    """F0 mediana pelo librosa: segunda opinião para a fala que o ajuste trataria fora da regra da gravação."""
    import librosa
    x = ler(caminho)
    f, voz, _ = librosa.pyin(x / 32768, sr=SR, fmin=F_MIN, fmax=F_MAX, frame_length=512, hop_length=PASSO)
    return float(np.nanmedian(f[voz])) if voz.sum() >= 20 else 0.0


def planejar(dub, jobs):
    """Grava dublagem/tom/plano.json: {som: [semitons a subir, razão dos formantes]}."""
    alvos = tratadas()
    medidas = [r for r in ler_medidas(dub) if r['voz'] in alvos]
    voz, grav, orig, dubl = {}, {}, {}, {}
    for r in medidas:
        if r['quadros_orig'] >= 10:
            orig.setdefault(r['voz'], []).append(r['hz_orig'])
        if r['quadros_dub'] >= 20:
            dubl.setdefault(r['voz'], []).append(r['hz_dub'])
        if r['quadros_dub'] >= 10 and r['quadros_orig'] >= 10:
            d = semitons(r['hz_dub'], r['hz_orig'])
            voz.setdefault(r['voz'], []).append(d)
            grav.setdefault((r['voz'], r['tomada']), []).append(d)
    orig = {v: float(np.median(x)) for v, x in orig.items()}
    dubl = {v: float(np.median(x)) for v, x in dubl.items()}

    def regra(r):
        """(semitons, F0 da fala pede segunda opinião)."""
        v, hz = r['voz'], r['hz_dub'] if r['quadros_dub'] >= 20 else 0.0
        if v not in voz:
            return 0.0, False
        g = grav.get((v, r['tomada']), [])
        d = float(np.median(g if len(g) >= 8 else voz[v]))  # gravação com poucas falas: vale a da personagem
        alvo = orig[v] * 2 ** (ALVO / 12)
        if d < LIMIAR:
            s = ALVO - d
            if hz:  # a fala já aguda não passa de ALVO + 5 semitons; a muito grave não fica para trás
                baixo, alto = semitons(0.75 * alvo, hz), semitons(1.35 * alvo, hz)
                duvida = baixo > s + 1.5
                s = min(max(s, baixo), alto)
                return float(np.clip(s, 0, TETO)), duvida
            return float(np.clip(s, 0, TETO)), False
        nivel = dubl.get(v, 0.0)
        if hz and nivel and hz < 0.72 * nivel and r['quadros_orig'] >= 20 and r['hz_orig'] >= 0.85 * orig[v]:
            return float(np.clip(semitons(nivel, hz), 0, TETO)), True
        return 0.0, False

    plano = {r['som']: regra(r) for r in medidas}
    duvidas = [r for r in medidas if plano[r['som']][1]]
    if duvidas:
        wavs = {f['som']: f['wav'] for f in falas_prontas(dub)}
        with ProcessPoolExecutor(jobs) as ex:
            segunda = list(ex.map(pyin, [wavs[r['som']] for r in duvidas], chunksize=8))
        for r, hz in zip(duvidas, segunda):
            r = {**r, 'hz_dub': max(hz, r['hz_dub']), 'quadros_dub': r['quadros_dub'] if hz else 0}
            plano[r['som']] = (regra(r)[0], False)
    plano = {som: round(s, 1) for som, (s, _) in plano.items() if s >= 0.5}
    por_gravacao = {}
    for r in medidas:
        if r['som'] in plano:
            por_gravacao.setdefault((r['voz'], r['tomada']), []).append(plano[r['som']])
    # uma razão por gravação, para o timbre não variar de uma fala para outra: 0 até 4 semitons, cheia a partir de 8
    razao = {g: round(1 + FORMANTE * float(np.clip((np.median(x) - 4) / 4, 0, 1)), 3) for g, x in por_gravacao.items()}
    comum.gravar_json({r['som']: [plano[r['som']], razao[r['voz'], r['tomada']]] for r in medidas if r['som'] in plano},
                      dub / 'tom' / 'plano.json')
    vozes = {som.split('\\')[1] for som in plano}
    print(f'{len(plano)} falas de {len(vozes)} vozes de mulher e de criança sobem (mediana {np.median(list(plano.values())):.1f} '
          f'semitons); {len(duvidas)} conferidas com o pyin')


def volume(x):
    return float(np.sqrt(np.mean(x * x))) if len(x) else 0.0


def ajustar(item):
    """(wav de origem, wav de saída, semitons, razão dos formantes): grava o ajustado; devolve a origem se o Praat falhar."""
    import parselmouth
    from parselmouth.praat import call
    base, destino, st, razao = item
    with wave.open(str(base)) as w:
        x, sr = np.frombuffer(w.readframes(w.getnframes()), np.int16) / 32768, w.getframerate()
    y, falhou = x, None
    try:
        som = parselmouth.Sound(x, sr)
        meio = call(som.to_pitch_ac(pitch_floor=F_MIN, pitch_ceiling=F_MAX), 'Get quantile', 0, 0, 0.5, 'Hertz')
        if meio == meio:  # nan: nenhum quadro com voz
            y = call(som, 'Change gender', F_MIN, F_MAX, razao, meio * 2 ** (st / 12), 1.0, 1.0).values[0]
    except parselmouth.PraatError:
        falhou = str(base)
    y = np.pad(y[:len(x)], (0, max(len(x) - len(y), 0)))  # mesma duração da origem
    if volume(y):  # volume da origem; o pico que passaria do limite é arredondado, sem baixar a fala toda
        y = y * (volume(x) / volume(y))
        sobra = np.maximum(np.abs(y) - JOELHO, 0)
        y = np.where(sobra > 0, np.sign(y) * (JOELHO + (TOPO - JOELHO) * np.tanh(sobra / (TOPO - JOELHO))), y)
    destino.parent.mkdir(parents=True, exist_ok=True)
    novo = destino.with_name(destino.stem + '.tmp.wav')
    with wave.open(str(novo), 'wb') as w:
        w.setnchannels(1), w.setsampwidth(2), w.setframerate(sr)
        w.writeframes(np.round(y * 32767).astype('<i2').tobytes())
    os.replace(novo, destino)
    return falhou


def destino_ajustado(dub, f):
    plugin, voz, nome = f['som'].split('\\')
    return dub / 'tom' / voz / plugin / (Path(nome).stem + '.wav')


def aplicar(dub, jobs):
    plano = comum.ler_json(dub / 'tom' / 'plano.json')
    falas = {f['som']: f for f in falas_prontas(dub)}
    registro = dub / 'tom' / 'aplicado.json'
    antes = comum.ler_json(registro) if registro.exists() else {}
    depois, fazer = {}, []
    for som, (st, razao) in plano.items():
        f = falas[som]
        destino = destino_ajustado(dub, f)
        depois[som] = {'st': st, 'formante': razao, 'base': f['wav'].stat().st_mtime_ns,
                       'wav': destino.relative_to(dub).as_posix()}
        if depois[som] != antes.get(som) or not destino.exists():
            fazer.append((f['wav'], destino, st, razao))
    with ProcessPoolExecutor(jobs) as ex:
        falhas = [x for x in ex.map(ajustar, fazer, chunksize=16) if x]
    for som in antes.keys() - depois.keys():  # saiu do plano
        for ext in ('.wav', '.xwm'):
            (dub / antes[som]['wav']).with_suffix(ext).unlink(missing_ok=True)
    comum.gravar_json(depois, registro)
    print(f'{len(fazer)} wav gerados agora; {len(depois)} falas ajustadas no total')
    if falhas:
        print(f'{len(falhas)} o Praat não processou e ficaram sem ajuste, por exemplo {falhas[0]}')


def medir_wav(par):
    a, b = ler(par[0]), ler(par[1])
    with wave.open(str(par[0])) as x, wave.open(str(par[1])) as y:
        dif = x.getnframes() - y.getnframes()
    return f0(b), dif, 20 * np.log10(max(volume(b), 1) / max(volume(a), 1))


def conferir(dub, jobs):
    feitos = comum.ler_json(dub / 'tom' / 'aplicado.json')
    falas = {f['som']: f for f in falas_prontas(dub)}
    sons = list(feitos)
    with ProcessPoolExecutor(jobs) as ex:
        novo = dict(zip(sons, ex.map(medir_wav, [(falas[s]['wav'], dub / feitos[s]['wav']) for s in sons], chunksize=16)))
    alvos = tratadas()
    linhas = [r for r in ler_medidas(dub) if r['voz'] in alvos and r['quadros_dub'] >= 20 and r['quadros_orig'] >= 20]
    depois = [novo[r['som']][0][0] or r['hz_dub'] if r['som'] in novo else r['hz_dub'] for r in linhas]
    homem = [sum(1 for r, h in zip(linhas, hz) if h < 145 and r['hz_orig'] > 170)
             for hz in ([r['hz_dub'] for r in linhas], depois)]
    print(f'{len(linhas)} falas de mulher e de criança medidas; com tom de homem (abaixo de 145 Hz, original acima de 170): '
          f'{homem[0]} antes, {homem[1]} depois')
    for nome, hz in (('antes', [r['hz_dub'] for r in linhas]), ('depois', depois)):
        d = semitons(np.array(hz), np.array([r['hz_orig'] for r in linhas]))
        print(f'  {nome}: semitons em relação ao original, percentis 1/10/50/90/99 = '
              f'{np.percentile(d, [1, 10, 50, 90, 99]).round(1)}')
    pior = max(abs(x[1]) for x in novo.values())
    vol = np.abs([x[2] for x in novo.values()])
    print(f'{len(novo)} ajustadas: diferença de duração máxima {pior} amostras; volume difere até '
          f'{np.percentile(vol, 99):.1f} dB em 99% delas')


def conferir_medidor(dub, n):
    import librosa
    falas = falas_prontas(dub)
    falas = falas[::max(len(falas) // n, 1)][:n]
    xwm = originais_de([f['som'] for f in falas])
    with tempfile.TemporaryDirectory() as tmp:
        audios = list(decodificar(xwm, Path(tmp)).values())
    audios += [ler(f['wav']) for f in falas]
    dif = []
    for x in audios:
        rapido, quadros = f0(x)
        ref, voz, _ = librosa.pyin(x / 32768, sr=SR, fmin=F_MIN, fmax=F_MAX, frame_length=512, hop_length=PASSO)
        if quadros >= 10 and voz.sum() >= 10:
            dif.append(12 * np.log2(rapido / np.nanmedian(ref[voz])))
    dif = np.abs(dif)
    print(f'{len(dif)} áudios: diferença mediana {np.median(dif):.2f} semitom, 90% até {np.percentile(dif, 90):.2f}, '
          f'{(dif > 3).sum()} acima de 3 semitons')


def main(argv=None):
    sys.stdout.reconfigure(encoding='utf8')
    ap = argparse.ArgumentParser(allow_abbrev=False)
    sub = ap.add_subparsers(dest='acao', required=True)
    c = sub.add_parser('conferir-medidor'); c.add_argument('--n', type=int, default=60)
    acoes = {'medir': medir, 'planejar': planejar, 'aplicar': aplicar, 'conferir': conferir}
    for nome in acoes:
        sub.add_parser(nome).add_argument('--jobs', type=int, default=12)
    sub.add_parser('desfazer')
    a = ap.parse_args(argv)
    dub = comum.caminho('dublagem')
    if a.acao == 'conferir-medidor':
        conferir_medidor(dub, a.n)
    elif a.acao == 'desfazer':
        (dub / 'tom' / 'aplicado.json').unlink(missing_ok=True)
        print('cortes originais em uso; rode fuz.py empacotar --refazer')
    else:
        acoes[a.acao](dub, a.jobs)


if __name__ == '__main__':
    main()
