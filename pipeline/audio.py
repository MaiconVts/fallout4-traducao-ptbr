"""Áudio com numpy + ffmpeg: ler e gravar WAV mono 16 bits, achar pontos de corte e preparar trechos (vindo do FO3)."""
import subprocess
import wave

import numpy as np


def ler_wav(caminho):
    with wave.open(str(caminho)) as w:
        assert w.getnchannels() == 1 and w.getsampwidth() == 2, 'esperado WAV mono 16 bits'
        return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float), w.getframerate()


def gravar_wav(caminho, pcm, sr):
    with wave.open(str(caminho), 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes(np.clip(np.round(pcm), -32768, 32767).astype('<i2').tobytes())


def cortes(x, sr, A, first, last):
    """Pontos de corte (s) entre falas: o ponto de menor energia (RMS de 10 ms) entre a última palavra da fala i
    e a primeira da seguinte. Devolve len(first)+1 tempos, de 0 ao fim. Vão menor que 0,15 s é alargado."""
    L = len(first)
    fr = int(sr * 0.01)
    rms = np.sqrt(np.convolve((x[:len(x) // fr * fr].reshape(-1, fr) ** 2).mean(1), np.ones(3) / 3, 'same'))
    cut = [0.0]
    for i in range(L - 1):
        e = A[last[i]][2] if last[i] is not None else cut[-1] + 0.3
        j = i + 1
        while j < L and first[j] is None:
            j += 1
        s = A[first[j]][1] if j < L else len(x) / sr
        if s < e:
            e = s = (e + s) / 2
        a, b = e, s
        if b - a < 0.15:
            a -= 0.15; b += 0.15
            # no máximo o último quarto da palavra anterior e o primeiro da seguinte: a parada de "a-qui" e "en-tão" é
            # silêncio, e o corte caía no meio da palavra
            if last[i] is not None:
                a = max(a, e - 0.25 * (A[last[i]][2] - A[last[i]][1]))
            if j < L:
                b = min(b, s + 0.25 * (A[first[j]][2] - A[first[j]][1]))
        ia, ib = max(int(a * 100), 0), min(int(b * 100) + 1, len(rms))
        k = ia + int(np.argmin(rms[ia:ib])) if ib > ia else ia
        cut.append(max(k / 100, cut[-1] + 0.2))
    cut.append(len(x) / sr)
    return cut


def buracos(x, sr, A, minimo=2.0):
    """Vãos de mais de `minimo` s entre palavras do ASR com mais de 0,6 s de voz (o ASR do arquivo inteiro pula trechos)."""
    fr = int(sr * 0.05)
    db = 20 * np.log10(np.sqrt((x[:len(x) // fr * fr].reshape(-1, fr) ** 2).mean(1)) + 1)
    ref = np.percentile(db, 95)
    marcas = [['', 0, 0]] + A + [['', len(x) / sr, len(x) / sr]]
    return [(a[2], b[1]) for a, b in zip(marcas, marcas[1:])
            if b[1] - a[2] > minimo and (db[int(a[2] / 0.05):int(b[1] / 0.05)] > ref - 30).sum() * 0.05 > 0.6]


def preparar_trecho(seg, sr, sr_destino, limiar=300, margem=0.06, fade_s=0.0025):
    """Trecho (amostras int16 em float) -> PCM em sr_destino: apara as pontas (|x| <= limiar, deixando `margem` s),
    reamostra com ffmpeg (soxr) e aplica fade curto nas pontas."""
    nz = np.where(np.abs(seg) > limiar)[0]
    if len(nz):
        seg = seg[max(nz[0] - int(margem * sr), 0):nz[-1] + int(margem * sr)]
    if sr != sr_destino:
        p = subprocess.run(['ffmpeg', '-v', 'error', '-f', 's16le', '-ar', str(sr), '-ac', '1', '-i', '-',
                            '-af', f'aresample={sr_destino}:resampler=soxr', '-f', 's16le', '-'],
                           input=np.clip(seg, -32768, 32767).astype('<i2').tobytes(), capture_output=True, check=True).stdout
        pc = np.frombuffer(p, '<i2').astype(float)
    else:
        pc = np.array(seg, float)
    f = min(int(fade_s * sr_destino), len(pc) // 2)
    if f:
        pc[:f] *= np.linspace(0, 1, f); pc[-f:] *= np.linspace(1, 0, f)
    return np.round(pc)
