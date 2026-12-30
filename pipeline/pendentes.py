"""Recalcula o que ainda falta: o mapeamento menos o que já está empacotado em .fuz. Não muda nada que a fila lê.

Uso: python pipeline/pendentes.py      (o fuz.py empacotar já chama no fim)
- entra: extraido/mapa/falas.tsv (intacto) e os .fuz de dublagem/fuz/Data;
- sai, em extraido/mapa/: pendentes.tsv (as linhas de falas.tsv a dublar que ainda não têm .fuz, com a coluna
  "estado") e pendentes-vozes.tsv (por voz: a dublar, empacotadas, pendentes);
- "a dublar" = mesma regra do falas.py: fala ligada a um texto PT-BR com palavra (só efeito fica com o áudio original);
- estado: "falta gravar", "gravada, falta cortar ou empacotar" ou "cortada, fora do pacote" (revisar, curta);
- apagar as duas saídas desfaz; rodar de novo recria. A agenda e os blocos não mudam: nenhum pedido é repicado.
"""
import collections
import csv
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comum  # noqa: E402
from cortar import falas_do_pedido  # noqa: E402
from falas import RE_PALAVRA, texto_falado  # noqa: E402

FORMATO = dict(delimiter='\t', quoting=csv.QUOTE_NONE, escapechar='\\', quotechar=None)


def gravadas(dub):
    """som das falas de pedidos que a API já gravou."""
    estado = comum.ler_json(dub / 'fila-estado.json')
    out = set()
    for p in comum.ler_json(comum.RAIZ / 'config' / 'agenda.json')['pedidos']:
        if estado.get(p['id'], {}).get('status') in ('ok', 'suspeito'):
            out.update(f['som'].lower() for f in falas_do_pedido(p))
    return out


def cortadas(dub):
    out = set()
    for arq in dub.glob('*/corte-*.json'):
        try:
            out.update(r['som'].lower() for r in comum.ler_json(arq))
        except ValueError:  # o cortar.py pode estar gravando este agora
            continue
    return out


def main():
    sys.stdout.reconfigure(encoding='utf8')
    csv.field_size_limit(10**8)
    dub, mapa = comum.caminho('dublagem'), comum.caminho('mapa')
    base = dub / 'fuz' / 'Data' / 'Sound' / 'Voice'
    prontas = {'\\'.join(p.relative_to(base).parts).lower() for p in base.glob('*/*/*.fuz')}
    grav, cort = gravadas(dub), cortadas(dub)
    vozes = collections.defaultdict(lambda: [0, 0])  # voz -> [a dublar, empacotadas]
    estados = collections.Counter()
    saida = mapa / 'pendentes.tsv'
    with open(mapa / 'falas.tsv', encoding='utf8', newline='') as f, \
            open(saida.with_suffix('.tmp'), 'w', encoding='utf8', newline='') as g:
        linhas = csv.DictReader(f, **FORMATO)
        w = csv.DictWriter(g, [*linhas.fieldnames, 'estado'], **FORMATO)
        w.writeheader()
        for r in linhas:
            if r['situacao'] != 'ok' or not RE_PALAVRA.search(texto_falado(r['pt'])):
                continue
            som = r['arquivo'].split('\\', 2)[2].lower()
            v = vozes[r['voz']]
            v[0] += 1
            if som in prontas:
                v[1] += 1
                continue
            r['estado'] = ('cortada, fora do pacote' if som in cort else
                           'gravada, falta cortar ou empacotar' if som in grav else 'falta gravar')
            estados[r['estado']] += 1
            w.writerow(r)
    os.replace(saida.with_suffix('.tmp'), saida)
    with open(mapa / 'pendentes-vozes.tsv', 'w', encoding='utf8', newline='') as g:
        g.write('voz\ta_dublar\tempacotadas\tpendentes\n')
        for voz, (n, ok) in sorted(vozes.items()):
            g.write(f'{voz}\t{n}\t{ok}\t{n - ok}\n')
    total, ok = (sum(v[i] for v in vozes.values()) for i in (0, 1))
    completas = sum(n == k for n, k in vozes.values())
    print(f'a dublar: {total} falas de {len(vozes)} vozes; empacotadas: {ok}; pendentes: {total - ok} '
          f'({dict(estados)}); vozes sem nada pendente: {completas}')
    if ok != len(prontas):
        print(f'aviso: {len(prontas) - ok} .fuz não casam com o mapeamento')


if __name__ == '__main__':
    main()
