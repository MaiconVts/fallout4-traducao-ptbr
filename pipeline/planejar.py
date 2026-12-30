"""Agenda de dublagem: que voz vai em que modelo, em que pedido e em que dia. Não chama API.

Uso: python pipeline/planejar.py       (depois de personagens.py, falas.py --todas e fichas.py)

Regras:
- uma voz, um modelo, por inteiro: todos os blocos de uma voz no mesmo modelo;
- o modelo melhor (cotas[0] em config/projeto.json) fica com os mais importantes: jogador, elenco com ficha pronta em
  config/vozes.json, personagens únicos da história principal, demais únicos e por fim as genéricas (por volume),
  até ficar com metade dos pedidos; o resto vai para cotas[1]. Com um 3º modelo em cotas, as vozes de menor impacto
  (fora do elenco e da história, menos de modelos.nivel3_ate_palavras palavras) vão para ele, em fatias de max_falas;
  Assim os dois modelos terminam juntos;
- voz pequena (um bloco só) vai em dupla (se modelos.duplas não for false; o modo de dois falantes deu 503 no 3.8-lite) com outra do mesmo modelo, no modo de dois falantes da API, desde que as
  duas somadas caibam num pedido e tenham voiceName diferente. Cada personagem continua inteiro dentro de um pedido;
- ordem: a do jogo (primeira missão principal em que a voz aparece), depois as vozes com mais fala;
- dia: cotas[i].pedidos_dia pedidos por modelo por dia.
Saídas: config/agenda.json (lida por dublar_fila.py e gerar_voz.py), o campo "modelo" de cada ficha em
config/vozes.json e config/fichas-rascunho.json, e docs/levantamento/agenda-gemini.md.
"""
import collections
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comum  # noqa: E402

AGENDA = comum.RAIZ / 'config' / 'agenda.json'
TABELA = comum.RAIZ / 'docs' / 'levantamento' / 'agenda-gemini.md'


def main():
    sys.stdout.reconfigure(encoding='utf8')
    cfg = comum.config()
    limite = cfg['voz']['palavras_por_pedido']
    cotas = [c for c in cfg['modelos']['cotas'] if not c.get('testar_antes')]  # modelo sem teste aprovado fica fora
    indice = comum.ler_json(comum.caminho('personagens') / 'indice.json')
    vozes_p = comum.RAIZ / 'config' / 'vozes.json'
    rasc_p = comum.RAIZ / 'config' / 'fichas-rascunho.json'
    vozes, rasc = comum.ler_json(vozes_p), comum.ler_json(rasc_p)
    fichas = {**rasc, **vozes['personagens']}
    dub = comum.caminho('dublagem')

    blocos = {}
    for v, i in indice.items():
        arqs = sorted((dub / v).glob('bloco-*.json'))
        if i['pedidos'] and arqs:
            blocos[v] = [(a, sum(len(x['texto'].split()) for x in comum.ler_json(a)['falas'])) for a in arqs]
    palavras = {v: sum(w for _, w in b) for v, b in blocos.items()}

    # ----- modelo de cada voz -----
    na_historia = lambda v: indice[v]['ordem_de_jogo'] < 18  # aparece numa missão principal (jogo base ou DLC)  # noqa: E731
    elenco = set(vozes.get('elenco') or vozes['personagens'])  # elenco principal fixo: juntar fichas não muda a agenda
    prioridade = sorted(blocos, key=lambda v: (not v.startswith('playervoice'), v not in elenco,
                                               not (indice[v]['categoria'] == 'única' and na_historia(v)),
                                               indice[v]['categoria'] != 'única', -palavras[v]))
    # custo em pedidos: voz grande = seus blocos; voz pequena = meio pedido (vai em dupla)
    meio = 0.5 if cfg['modelos'].get('duplas', True) else 1  # voz pequena: meio pedido em dupla, um pedido sozinha
    custo = {v: len(b) if len(b) > 1 or palavras[v] > limite / 2 else meio for v, b in blocos.items()}
    modelo = {}
    if len(cotas) > 2:  # 3º nível: vozes de menor impacto (fora do elenco e da história, pouca fala)
        teto = cfg['modelos']['nivel3_ate_palavras']
        for v in prioridade:
            if not v.startswith('playervoice') and v not in elenco and palavras[v] < teto \
                    and not (indice[v]['categoria'] == 'única' and na_historia(v)):
                modelo[v] = cotas[2]['modelo']
    total = sum(c for v, c in custo.items() if v not in modelo)
    acum = 0
    for v in prioridade:
        if v in modelo:
            continue
        melhor = acum < total / 2 or v.startswith('playervoice') or v in elenco
        modelo[v] = cotas[0]['modelo'] if melhor else cotas[1]['modelo']
        if melhor:
            acum += custo[v]

    # ----- pedidos: blocos de vozes grandes; duplas de vozes pequenas -----
    ordem = lambda v: (indice[v]['ordem_de_jogo'], not v.startswith('playervoice'), -palavras[v], v)  # noqa: E731
    pedidos = []
    for c in cotas:
        m = c['modelo']
        minhas = sorted((v for v in blocos if modelo[v] == m), key=ordem)
        sozinhas = []
        if c.get('max_falas'):  # modelo que só aceita pedido curto: cada voz em fatias, sem dupla
            n = c['max_falas']
            for v in minhas:
                for a, _ in blocos[v]:
                    fl = comum.ler_json(a)['falas']
                    for i in range(0, len(fl), n):
                        pedidos.append({'modelo': m, 'partes': [{'voz': v, 'bloco': a.relative_to(comum.RAIZ).as_posix(),
                                                                 'inicio': i, 'fim': min(i + n, len(fl))}],
                                        'palavras': sum(len(x['texto'].split()) for x in fl[i:i + n]), '_ordem': ordem(v)})
            continue
        for v in minhas:
            if len(blocos[v]) > 1 or palavras[v] > limite / 2:
                pedidos += [{'modelo': m, 'partes': [{'voz': v, 'bloco': a.relative_to(comum.RAIZ).as_posix()}],
                             'palavras': w, '_ordem': ordem(v)} for a, w in blocos[v]]
            else:
                sozinhas.append(v)
        while sozinhas:  # a primeira da ordem pega a maior parceira que caiba, com voiceName diferente
            v = sozinhas.pop(0)
            par = None if not cfg['modelos'].get('duplas', True) else max((u for u in sozinhas if palavras[u] + palavras[v] <= limite
                       and fichas.get(u, {}).get('voiceName') != fichas.get(v, {}).get('voiceName')),
                      key=lambda u: palavras[u], default=None)
            grupo = [v] + ([par] if par else [])
            if par:
                sozinhas.remove(par)
            pedidos.append({'modelo': m, 'partes': [{'voz': u, 'bloco': blocos[u][0][0].relative_to(comum.RAIZ).as_posix()}
                                                    for u in grupo],
                            'palavras': sum(palavras[u] for u in grupo), '_ordem': ordem(v)})

    # ----- dias -----
    por_dia = {c['modelo']: c['pedidos_dia'] for c in cotas}
    cont = collections.Counter()
    pedidos.sort(key=lambda p: (p['modelo'] != cotas[0]['modelo'], p['_ordem']))
    for p in pedidos:
        p['dia'] = cont[p['modelo']] // por_dia[p['modelo']] + 1
        cont[p['modelo']] += 1
    pedidos.sort(key=lambda p: (p['dia'], p['modelo'] != cotas[0]['modelo'], p['_ordem']))
    for n, p in enumerate(pedidos, 1):  # id pelo conteúdo: refazer a agenda não troca o áudio de pedido já gravado
        p['n'] = n
        p['id'] = '+'.join(f"{x['voz']}-{Path(x['bloco']).stem.replace('bloco-', 'b')}" + (f"-{x['inicio']}" if 'inicio' in x else '')
                           for x in p['partes'])
        del p['_ordem']
    if AGENDA.exists():  # pedido já fatiado pela fila (pipeline/fatiar.py) continua fatiado
        fatias = collections.defaultdict(list)
        for p in comum.ler_json(AGENDA)['pedidos']:
            if 'de' in p:
                fatias[p['de']].append(p)
        pedidos = [q for p in pedidos for q in ([dict(f, n=p['n'], dia=p['dia']) for f in fatias[p['id']]]
                                                if p['id'] in fatias else [p])]
    comum.gravar_json({'_nota': 'gerado por pipeline/planejar.py; refazer ao mudar fichas, blocos ou cotas',
                       'pedidos': pedidos}, AGENDA)

    for v, m in modelo.items():
        if v in vozes['personagens']:
            vozes['personagens'][v]['modelo'] = m
        elif v in rasc:
            rasc[v]['modelo'] = m
    vozes['fila'] = sorted(modelo, key=ordem)
    comum.gravar_json(vozes, vozes_p)
    comum.gravar_json(rasc, rasc_p)

    # ----- tabela -----
    dias = max(p['dia'] for p in pedidos)
    pps = cfg['voz']['palavras_por_segundo']
    TABELA.parent.mkdir(parents=True, exist_ok=True)
    with open(TABELA, 'w', encoding='utf8') as f:
        f.write('# Agenda do Gemini (gerada por `pipeline/planejar.py`)\n\n')
        f.write(f"{len(pedidos)} pedidos em {dias} dias; até {limite} palavras (~{limite / pps / 60:.0f} min) por pedido. "
                + '; '.join(f"{c['modelo']}: {cont[c['modelo']]} pedidos, {c['pedidos_dia']}/dia" for c in cotas) + '.\n\n')
        for c in cotas:
            vs = [v for v in modelo if modelo[v] == c['modelo']]
            f.write(f"**{c['modelo']}** ({len(vs)} vozes, {sum(palavras[v] for v in vs)} palavras)\n\n")
        for d in range(1, dias + 1):
            f.write(f'## Dia {d}\n')
            for c in cotas:
                ps = [p for p in pedidos if p['dia'] == d and p['modelo'] == c['modelo']]
                if not ps:
                    continue
                cont_v = collections.Counter()
                for p in ps:
                    for x in p['partes']:
                        cont_v[x['voz']] += 1
                nomes = []
                for v, n in cont_v.items():
                    nome = fichas.get(v, {}).get('nome', v)
                    nomes.append(f'{nome} [{v}]' + (f' ×{n}' if n > 1 else ''))
                f.write(f"- {c['modelo']} ({len(ps)} pedidos): " + '; '.join(nomes) + '\n')
            f.write('\n')
    print(f'{len(pedidos)} pedidos em {dias} dias: ' + ', '.join(f'{m} {n}' for m, n in cont.items()))
    print(f'duplas: {sum(1 for p in pedidos if len(p["partes"]) == 2)}; tabela em {TABELA}')


if __name__ == '__main__':
    main()
