"""Levantamento das falas de DLC que têm voz no jogo e estão fora da agenda: o grupo "DLC", para depois do jogo base.

Uso: python pipeline/grupo_dlc.py      (depois de mapear.py e falas.py; só lê o jogo, não chama API)
Grava só config/grupo-dlc.json. A fila (dublar_fila.py) e o gerar_voz.py leem config/agenda.json, nunca este arquivo;
ele não cria blocos em dublagem/, então o planejar.py também não o vê.

Cada fala fora da agenda recebe um motivo (MOTIVOS). Só entram no grupo as que têm algo a fazer:
  efeito_local  voz "processed" do Automatron: sai da gravação da voz "default" (mesma fala), sem API
  copia_local   INFO que reaproveita a resposta de outro (DNAM): arquivo próprio recebe o áudio do alvo, sem API
  api           sobra com fala e sem alvo gravável: candidata a pedido (comportamento do jogo não provado)
"""
import collections
import csv
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comum  # noqa: E402
import esm  # noqa: E402
import falas  # noqa: E402
import jogo  # noqa: E402
import mapear  # noqa: E402
from ba2 import BA2  # noqa: E402

SAIDA = comum.RAIZ / 'config' / 'grupo-dlc.json'
MOTIVOS = {
    'variante_processed': 'voz "processed" (efeito de robô) de fala já na agenda',
    'sem_info': 'nenhum INFO com esse FormID nos plugins: áudio órfão',
    'resposta_cortada': 'o INFO existe mas não tem essa resposta',
    'dnam_alvo_na_agenda': 'INFO reaproveita (DNAM) resposta que já está na agenda',
    'dnam_alvo_processed': 'INFO reaproveita (DNAM) resposta da voz processed',
    'dnam_sem_alvo_com_fala': 'DNAM cujo alvo não tem arquivo nesta voz, e o alvo tem fala',
    'dnam_sem_fala': 'DNAM sem alvo nesta voz ou não verbal, sem fala a dublar',
    'nao_verbal': 'sem palavra falada (grunhido, bipe, efeito, texto vazio)',
    'take_alternativo': 'sufixo _alt/_all: fora do padrão ID_resposta.fuz',
    'subpasta': 'arquivo em subpasta (english): fora do caminho que o jogo monta',
    'nome_fora_do_padrao': 'nome de arquivo fora do padrão ID_resposta.fuz',
}


def som_de(arquivo):
    return arquivo.split('\\', 2)[2]


def ler_agenda():
    """som (minúsculo) das falas da agenda e o modelo de cada voz."""
    sons, modelo, cache = set(), {}, {}
    for p in comum.ler_json(comum.RAIZ / 'config' / 'agenda.json')['pedidos']:
        for x in p['partes']:
            bloco = cache.get(x['bloco']) or cache.setdefault(x['bloco'], comum.ler_json(comum.RAIZ / x['bloco']))
            sons.update(f['som'].lower() for f in bloco['falas'][x.get('inicio', 0):x.get('fim')])
            modelo[x['voz']] = p['modelo']
    return sons, modelo


def ler_dnam():
    """(plugin, FormID 24 bits) do INFO sem resposta própria -> (plugin, FormID 24 bits) do alvo."""
    out = {}
    for plugin in jogo.PLUGINS[1:]:
        arq = jogo.DADOS / plugin
        origem = [m.lower() for m in esm.mestres(arq)] + [plugin.lower()]
        gid = lambda f: (origem[min(f >> 24, len(origem) - 1)], f & 0xFFFFFF)  # noqa: E731
        for r in esm.registros(arq, ['INFO']):
            s = dict(r.subs)
            if 'DNAM' in s and 'TRDA' not in s:
                out[gid(r.formid)] = gid(esm.formid(s['DNAM']))
    return out


def levantar():
    csv.field_size_limit(10**8)
    with open(comum.caminho('mapa') / 'falas.tsv', encoding='utf8') as f:
        linhas = list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE, escapechar='\\'))
    por_chave = {(r['plugin'], r['voz'], int(r['formid'], 16), int(r['parte'])): r for r in linhas}
    agenda, modelo = ler_agenda()
    dnam = ler_dnam()
    total, faltas = collections.Counter(), []  # falta = (plugin, voz, motivo, som, extra)

    def falta(r, motivo, **extra):
        faltas.append((r['plugin'], r['voz'], motivo, som_de(r['arquivo']), extra))

    def irma_default(r):
        """A mesma fala na voz default (só para a voz processed)."""
        if not r['voz'].endswith('processed'):
            return None
        d = por_chave.get((r['plugin'], r['voz'][:-len('processed')] + 'default', int(r['formid'], 16), int(r['parte'])))
        return d and som_de(d['arquivo']) if d and som_de(d['arquivo']).lower() in agenda else None

    for r in linhas:
        if r['plugin'] == 'fallout4.esm':
            continue
        total[r['plugin']] += 1
        som = som_de(r['arquivo'])
        if som.lower() in agenda:
            continue
        if r['situacao'] == 'sem INFO':
            falta(r, 'sem_info')
        elif r['situacao'] == 'ok':
            # mesma regra do falas.py para "tem o que falar"; EN sem palavra = grunhido/bipe entre parênteses
            if not int(r['palavras_en']) or not falas.RE_PALAVRA.search(falas.texto_falado(r['pt'])):
                falta(r, 'nao_verbal')
            elif origem := irma_default(r):
                falta(r, 'variante_processed', origem=origem)
            else:
                sys.exit(f'fala com texto, fora da agenda e sem motivo conhecido: {som}')
        else:
            alvo = dnam.get((r['plugin'], int(r['formid'], 16)))
            if not alvo:
                falta(r, 'resposta_cortada')
                continue
            t = por_chave.get((alvo[0], r['voz'], alvo[1], int(r['parte'])))
            if t and som_de(t['arquivo']).lower() in agenda:
                falta(r, 'dnam_alvo_na_agenda', origem=som_de(t['arquivo']))
            elif t and (origem := irma_default(t)):
                falta(r, 'dnam_alvo_processed', origem=origem)
            else:
                # o texto é o do alvo, gravado em outra voz (é a legenda que o jogo mostraria)
                outra = t or next((v for (p, _, f, n), v in por_chave.items()
                                   if (p, f, n) == (alvo[0], alvo[1], int(r['parte'])) and v['situacao'] == 'ok'), None)
                if outra and int(outra['palavras_en']) and not outra['en'].startswith('**'):  # **Beep...** é bipe
                    falta(r, 'dnam_sem_alvo_com_fala', texto=falas.texto_falado(outra['pt']), en=outra['en'])
                else:
                    falta(r, 'dnam_sem_fala')

    # arquivos de voz que o mapear.py não lê (nome fora do padrão)
    for pacote in jogo.pacotes_de_voz():
        for nome in BA2(pacote).arquivos:
            partes = nome.split('\\')
            if not nome.startswith('sound\\voice\\dlc') or mapear.RE_VOZ.match(nome):
                continue
            motivo = ('subpasta' if len(partes) > 5 else
                      'take_alternativo' if re.search(r'_(alt\d*|all)\.fuz$', nome) else 'nome_fora_do_padrao')
            total[partes[2]] += 1
            faltas.append((partes[2], partes[3], motivo, som_de(nome), {}))
    return total, faltas, modelo


def main():
    sys.stdout.reconfigure(encoding='utf8')
    total, faltas, modelo = levantar()
    limite = comum.config()['voz']['palavras_por_pedido']
    acao = {'variante_processed': 'efeito_local', 'dnam_alvo_processed': 'efeito_local',
            'dnam_alvo_na_agenda': 'copia_local', 'dnam_sem_alvo_com_fala': 'api'}
    resumo, grupo = {}, {}
    for plugin in sorted(total):
        meus = [f for f in faltas if f[0] == plugin]
        resumo[jogo.NOMES[plugin]] = {'com_voz': total[plugin], 'na_agenda': total[plugin] - len(meus), 'fora': len(meus),
                                      'motivos': dict(sorted(collections.Counter(f[2] for f in meus).items()))}
    for plugin, voz, motivo, som, extra in sorted(faltas, key=lambda f: f[:4]):
        if motivo in acao:
            v = grupo.setdefault(jogo.NOMES[plugin], {}).setdefault(acao[motivo], {}).setdefault(
                voz, {'modelo': modelo.get(voz), 'falas': []})
            if acao[motivo] != 'api':
                v['modelo'] = None  # sem pedido
            v['falas'].append({'som': som, **extra})
    pedidos = collections.Counter()
    for acoes in grupo.values():
        for voz, v in acoes.get('api', {}).items():
            palavras = sum(len(x['texto'].split()) for x in v['falas'])
            v['palavras'], v['pedidos'] = palavras, -(-palavras // limite)
            pedidos[v['modelo']] += v['pedidos']
    # o texto das falas é do jogo: fica em dublagem/ (fora do git), não em config/
    textos = {f['som']: {'texto': f.pop('texto'), 'en': f.pop('en')}
              for acoes in grupo.values() for v in acoes.get('api', {}).values() for f in v['falas']}
    comum.gravar_json(textos, comum.caminho('dublagem') / 'grupo-dlc-textos.json')
    comum.gravar_json({'_nota': 'gerado por pipeline/grupo_dlc.py; a fila NÃO lê este arquivo. Enviar só depois do jogo '
                                'base e das falas de DLC já na agenda.',
                       'motivos': MOTIVOS, 'pedidos_estimados': dict(pedidos), 'resumo': resumo, 'grupo_DLC': grupo}, SAIDA)
    for nome, r in resumo.items():
        assert sum(r['motivos'].values()) == r['fora']
        print(nome, r)
    print('no grupo:', {n: {a: sum(len(v['falas']) for v in vs.values()) for a, vs in g.items()} for n, g in grupo.items()})
    print('pedidos à API:', dict(pedidos))


if __name__ == '__main__':
    main()
