"""Lista os cortes que o ASR não tem como garantir: fala muito curta ou sem nenhuma palavra casada (resmungo, "Hunf").

Uso: python pipeline/conferir_curtos.py [pasta-da-dublagem] [--min 0.3]
Só lê os <voz>/corte-<id>.json feitos por pipeline/cortar.py. cortar.py só marca "revisar" por negação sumida ou
3+ palavras faltando, então uma interjeição cortada no lugar errado passa sem aviso: esta lista é para ouvir.
"""
import argparse
import json
import sys
from pathlib import Path


def main(argv=None):
    sys.stdout.reconfigure(encoding='utf8')
    ap = argparse.ArgumentParser(allow_abbrev=False)
    ap.add_argument('pasta', nargs='?', default=Path(__file__).resolve().parent.parent / 'dublagem', type=Path)
    ap.add_argument('--min', type=float, default=0.3)
    a = ap.parse_args(argv)
    total = achados = 0
    for arq in sorted(a.pasta.glob('*/corte-*.json')):
        for r in json.loads(arq.read_text(encoding='utf8')):
            total += 1
            ouvido_zero = r.get('auditoria', r['asr']) == 0
            if r['seg'] < a.min or ouvido_zero:
                achados += 1
                print(f"{r['voz']}\t{r['som'].split(chr(92))[-1]}\t{r['seg']} s\t{'sem palavra casada' if ouvido_zero else 'curta'}")
    print(f'{achados} de {total} cortes para ouvir')


if __name__ == '__main__':
    main()
