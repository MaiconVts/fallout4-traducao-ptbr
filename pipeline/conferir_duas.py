"""Confere os pedidos gravados em duas metades, depois do corte. Só lê (estado, log e corte-<id>.json).

Uso: python pipeline/conferir_duas.py
A emenda fica na duração da metade 1 (fila.log). Passa (OK) quando a primeira fala da metade 2 começa a até 3 s da
emenda, cada metade tem acerto médio de 0,8 ou mais e nenhuma das 2 falas de cada lado da emenda ficou "revisar".
Metades: "duas metades juntadas" no log. Sem corte ainda: rodar cortar.py antes.
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comum  # noqa: E402
from cortar import falas_do_pedido  # noqa: E402


def conferir(linhas, k, emenda):
    """linhas: cortes na ordem do pedido; k: falas na metade 1; emenda: duração da metade 1 (s). Lista de problemas."""
    erros = []
    if abs(linhas[k]['ini'] - emenda) > 3:
        erros.append(f"corte da metade 2 em {linhas[k]['ini']} s, emenda em {emenda} s")
    for n, parte in ((1, linhas[:k]), (2, linhas[k:])):
        media = sum(r['asr'] for r in parte) / len(parte)
        if media < 0.8:
            erros.append(f'metade {n} com acerto médio {media:.2f}')
    ruins = sum(r['revisar'] for r in linhas[max(k - 2, 0):k + 2])
    if ruins:
        erros.append(f'{ruins} fala(s) a revisar junto da emenda')
    return erros


def main():
    sys.stdout.reconfigure(encoding='utf8')
    dub = comum.caminho('dublagem')
    estado = comum.ler_json(dub / 'fila-estado.json')
    log = (dub / 'fila.log').read_text(encoding='utf8')
    duas = [p for p in comum.ler_json(comum.RAIZ / 'config' / 'agenda.json')['pedidos']
            if estado.get(p['id'], {}).get('em_duas')]
    for p in duas:
        arqs = [dub / x['voz'] / f"corte-{p['id']}.json" for x in p['partes']]
        m = re.findall(rf"{re.escape(p['id'])}: metade 1/2 gravada, ([\d.]+) s \((\d+) falas\)", log)
        if not m or not all(a.exists() for a in arqs):
            print(f"{p['id']}: falta {'cortar' if m else 'a metade 1 no log'}")
            continue
        por_som = {r['som']: r for a in arqs for r in comum.ler_json(a)}
        linhas = [por_som[f['som']] for f in falas_do_pedido(p)]
        erros = conferir(linhas, int(m[-1][1]), float(m[-1][0]))
        print(f"{p['id']}: {'VER: ' + '; '.join(erros) if erros else 'OK'}")
    print(f'{len(duas)} pedidos em duas metades')


if __name__ == '__main__':
    main()
