"""Pente-fino sem jogar no que entra no .fuz: fala sem áudio, muda ou com duração muito diferente da original.
Só lê. Uso: python pipeline/pente.py   (lista em dublagem/pente.json)
"""
import sys
import wave
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comum  # noqa: E402
import fuz  # noqa: E402
from sanidade import Originais  # noqa: E402


def main():
    sys.stdout.reconfigure(encoding='utf8')
    dub = comum.caminho('dublagem')
    originais = Originais()
    falas = fuz.prontas(dub)[0]
    mudas, longe, sem_fuz = [], [], []
    for f in falas:
        with wave.open(str(f['wav'])) as w:
            dur, x = w.getnframes() / w.getframerate(), np.frombuffer(w.readframes(w.getnframes()), np.int16)
        if not len(x) or np.abs(x.astype(np.int32)).max() < 600:  # pico abaixo de -35 dBFS
            mudas.append(f['som'])
        o = originais.duracao(f['som'])
        if o and (dur > 3 * o + 2 or dur < o / 3 and o > 1.5):
            longe.append([f['som'], round(dur, 2), round(o, 2)])
        if not fuz.destino_da_fala(dub, f['som']).exists():
            sem_fuz.append(f['som'])
    comum.gravar_json({'mudas': mudas, 'duracao': longe, 'sem_fuz': sem_fuz}, dub / 'pente.json')
    print(f'{len(falas)} prontas | mudas {len(mudas)} | duração muito diferente {len(longe)} | sem .fuz {len(sem_fuz)}')


if __name__ == '__main__':
    main()
