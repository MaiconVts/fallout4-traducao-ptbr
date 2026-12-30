"""Dossiê de cada voz (voice type) do Fallout 4, para escrever a ficha e planejar os pedidos ao Gemini.

Uso: python pipeline/personagens.py          (depois de pipeline/mapear.py)

No Fallout 4 o áudio é gravado por voz (voice type), não por NPC: uma voz única (Piper, Nick Valentine) é um personagem;
uma voz genérica (maleboston, femalerough) é dividida por dezenas de NPCs e ganha uma ficha só, de "tipo".
Saídas:
  extraido/personagens/<voz>.md       dossiê com amostra de falas (texto do jogo: fica fora do Git)
  extraido/personagens/indice.json    dados de todas as vozes (usados por pipeline/fichas.py)
  docs/levantamento/vozes-fo4.md      tabela geral, sem falas do jogo
"""
import collections
import csv
import math
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comum  # noqa: E402
import jogo  # noqa: E402

MAPA = comum.RAIZ / 'extraido' / 'mapa'
DOSSIES = comum.RAIZ / 'extraido' / 'personagens'
TABELA = comum.RAIZ / 'docs' / 'levantamento' / 'vozes-fo4.md'
AMOSTRA = 40
RE_UNICA = re.compile(r'^(npc[mf]|dlc0\d(npc)?(male|female)?unique|dlc\d\d(male|female)(?!.*\d\d$))')
GENERICAS = re.compile(r'(eventoned|rough|boston|old|ghoul|child|teen|drunk|bandit|guard|raider|gunner|synth|'
                       r'supermutant|trapper|minutemen|brotherhood|institute|railroad|operator|pack|disciple)')
SUBTIPOS = {'HIT_': 'combate', 'ATCK': 'combate', 'BLOC': 'combate', 'DETH': 'combate', 'POIS': 'combate',
            'BASH': 'combate', 'PWAT': 'combate', 'COLO': 'combate', 'FLEE': 'combate', 'TRAN': 'combate',
            'ALTN': 'combate', 'LOST': 'combate', 'NOTA': 'combate', 'NORM': 'combate', 'AVTH': 'combate',
            'DFDA': 'combate', 'GREE': 'saudação', 'HELO': 'saudação', 'GBYE': 'despedida', 'IDLE': 'à toa',
            'CUST': 'conversa e cena', 'SCEN': 'conversa e cena', 'MurD': 'crime', 'ASSA': 'crime',
            'PICK': 'crime', 'TRES': 'crime', 'STEA': 'crime', 'AGRE': 'reação', 'REFU': 'reação', 'OBSE': 'reação'}


# ordem das missões principais (jogo base e DLCs), para a fila seguir a ordem em que o jogador ouve cada voz
ORDEM_MQ = ['MQ101', 'MQ00MamaMurphy', 'MQ103', 'MQ104', 'MQ105', 'MQ106', 'MQ201', 'MQ202', 'MQ203', 'MQ204',
            'MQ205', 'MQ206', 'MQ207', 'MQ302', 'DLC01MQ', 'DLC03MQ', 'DLC04MQ', 'DLC06MQ']


def ordem_de_jogo(missao):
    for i, prefixo in enumerate(ORDEM_MQ):
        if missao.startswith(prefixo):
            return i
    return len(ORDEM_MQ)


def ler_falas():
    csv.field_size_limit(10**8)
    with open(MAPA / 'falas.tsv', encoding='utf8') as f:
        for r in csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE, escapechar='\\'):
            if r['situacao'] == 'ok' and int(r['palavras_en']) > 0:
                yield r


def categoria(voz, nomes):
    if voz.startswith('playervoice'):
        return 'jogador'
    if voz.startswith(('robot', 'dlc01robot')) or 'robot' in voz or 'protectron' in voz or 'eyebot' in voz:
        return 'robô'
    if voz.startswith('announcer') or 'radio' in voz or 'vault' in voz and 'overseer' not in voz:
        return 'locução'
    if RE_UNICA.match(voz) or len(nomes) <= 2 and not GENERICAS.search(voz):
        return 'única'
    return 'genérica'


def escolher_amostra(falas, n=AMOSTRA):
    """Falas variadas: uma de cada missão primeiro (a mais longa com nota), depois as mais longas."""
    por_missao = collections.defaultdict(list)
    for x in falas:
        por_missao[x['missao']].append(x)
    chave = lambda x: (bool(x['nota']), int(x['palavras_en']))  # noqa: E731
    escolha = [max(v, key=chave) for v in sorted(por_missao.values(), key=len, reverse=True)][:n]
    vistas = {id(x) for x in escolha}
    for x in sorted(falas, key=chave, reverse=True):
        if len(escolha) >= n:
            break
        if id(x) not in vistas:
            escolha.append(x)
    return escolha


def main():
    sys.stdout.reconfigure(encoding='utf8')
    cfg = comum.config()['voz']
    ppp, pps = cfg['palavras_por_pedido'], cfg['palavras_por_segundo']
    mapa = comum.ler_json(MAPA / 'mapa.json')
    por_voz = collections.defaultdict(list)
    for r in ler_falas():
        por_voz[r['voz']].append(r)
    DOSSIES.mkdir(parents=True, exist_ok=True)
    indice = {}
    for voz, falas in sorted(por_voz.items()):
        usuarios = mapa['usuarios'].get(voz, [])
        nomes = collections.Counter(u['nome'] for u in usuarios if u['nome'])
        falantes = collections.Counter(n for x in falas for n in x['falante'].split('; ') if n)
        sexo = collections.Counter(u['sexo'] for u in usuarios if u['sexo'])
        racas = collections.Counter(r for u in usuarios for r in u['raca'].split(',') if r)
        palavras_pt = sum(int(x['palavras_pt']) or int(x['palavras_en']) for x in falas)
        missoes = collections.Counter((x['missao_pt'] or x['missao']) for x in falas)
        plugins = collections.Counter(jogo.NOMES.get(x['plugin'], x['plugin']) for x in falas)
        emocoes = collections.Counter(x['emocao'].replace('AnimFaceArchetype', '') for x in falas if x['emocao'])
        notas = collections.Counter(x['nota'] for x in falas if x['nota'])
        subtipos = collections.Counter(SUBTIPOS.get(x['subtipo'], 'outros') for x in falas)
        cat = categoria(voz, nomes)
        item = {
            'voz': voz, 'categoria': cat, 'falas': len(falas), 'palavras_pt': palavras_pt,
            'segundos_original': round(sum(float(x['segundos']) for x in falas)),
            'minutos_pt_estimados': round(palavras_pt / pps / 60, 1),
            'pedidos': max(1, math.ceil(palavras_pt / ppp)),
            'sem_pt': sum(1 for x in falas if not x['pt']),
            # quem fala nas falas (condição GetIsID) e tem mesmo esta voz; sem isso, os NPCs que usam a voz
            'personagens': [n for n, _ in ((collections.Counter({k: v for k, v in falantes.items() if k in nomes})
                                            or nomes).most_common(12))],
            'npcs_com_a_voz': len(nomes), 'sexo': dict(sexo), 'racas': dict(racas.most_common(4)),
            'plugins': dict(plugins), 'missoes': dict(missoes.most_common(10)),
            'emocoes': dict(emocoes.most_common(8)), 'situacoes': dict(subtipos.most_common()),
            'notas_frequentes': [n for n, _ in notas.most_common(25)],
            'ordem_de_jogo': min(ordem_de_jogo(x['missao']) for x in falas),
        }
        indice[voz] = item

        amostra = escolher_amostra(falas)
        with open(DOSSIES / f'{voz}.md', 'w', encoding='utf8') as f:
            f.write(f'# {voz}\n\n')
            f.write(f"Categoria: **{cat}**. {item['falas']} falas, {palavras_pt} palavras em PT-BR, "
                    f"{item['segundos_original'] / 60:.0f} min no original, ~{item['minutos_pt_estimados']} min em PT, "
                    f"{item['pedidos']} pedido(s) de até {ppp} palavras.\n\n")
            f.write(f"- Personagens que falam com esta voz: {', '.join(item['personagens']) or '-'}\n")
            f.write(f"- NPCs com esta voz no jogo: {len(nomes)} ({', '.join(n for n, _ in nomes.most_common(20))})\n")
            f.write(f"- Sexo: {item['sexo']}; raças: {item['racas']}\n- Onde: {item['plugins']}\n")
            f.write(f"- Missões: {item['missoes']}\n- Emoções marcadas: {item['emocoes']}\n")
            f.write(f"- Situações: {item['situacoes']}\n\n## Notas de direção mais frequentes\n")
            f.writelines(f'- {n}\n' for n in item['notas_frequentes'])
            f.write('\n## Amostra de falas (EN | PT-BR oficial | emoção | nota)\n')
            for x in amostra:
                f.write(f"- [{x['missao_pt'] or x['missao']}] {x['en']} | {x['pt']} | "
                        f"{x['emocao'].replace('AnimFaceArchetype', '')} | {x['nota']}\n")

    # vozes com as mesmas falas de outra (versão "processed" com filtro, gravação duplicada): não pedem áudio próprio
    assinatura = collections.defaultdict(list)
    for voz, falas in por_voz.items():
        assinatura[frozenset((x['plugin'], x['formid'], x['parte']) for x in falas)].append(voz)
    for grupo in assinatura.values():
        if len(grupo) > 1:
            base = sorted(grupo, key=lambda v: ('processed' in v, v))[0]
            for v in grupo:
                if v != base:
                    indice[v]['mesmas_falas_que'] = base
                    if 'processed' in v:
                        indice[v]['pedidos'] = 0
    comum.gravar_json(indice, DOSSIES / 'indice.json')

    ordem = sorted(indice.values(), key=lambda i: (-i['palavras_pt']))
    tot = collections.Counter()
    for i in ordem:
        tot[i['categoria'], 'vozes'] += 1
        tot[i['categoria'], 'palavras'] += i['palavras_pt']
        tot[i['categoria'], 'pedidos'] += i['pedidos']
        tot[i['categoria'], 'min'] += i['minutos_pt_estimados']
    TABELA.parent.mkdir(parents=True, exist_ok=True)
    with open(TABELA, 'w', encoding='utf8') as f:
        f.write('# Vozes do Fallout 4 (gerado por `pipeline/personagens.py`)\n\n')
        f.write(f'Um pedido ao Gemini leva até {ppp} palavras (~{ppp / pps / 60:.0f} min de áudio). '
                'Voz com mais de um pedido é gravada em blocos, sempre com a mesma ficha, voiceName e modelo.\n\n')
        f.write('| Categoria | Vozes | Palavras PT | Horas PT (estim.) | Pedidos |\n|---|---|---|---|---|\n')
        for c in ('única', 'genérica', 'jogador', 'robô', 'locução'):
            f.write(f"| {c} | {tot[c, 'vozes']} | {tot[c, 'palavras']} | {tot[c, 'min'] / 60:.1f} | {tot[c, 'pedidos']} |\n")
        f.write(f"| **total** | {len(ordem)} | {sum(i['palavras_pt'] for i in ordem)} | "
                f"{sum(i['minutos_pt_estimados'] for i in ordem) / 60:.1f} | {sum(i['pedidos'] for i in ordem)} |\n\n")
        f.write('| Voz | Categoria | Personagens | Sexo | Falas | Palavras PT | Min PT | Pedidos |\n'
                '|---|---|---|---|---|---|---|---|\n')
        for i in ordem:
            quem = ', '.join(i['personagens'][:4]).replace('|', '/')
            sexo = '/'.join(f'{k}{v}' for k, v in i['sexo'].items())
            if i.get('mesmas_falas_que'):
                quem += f" (mesmo roteiro de {i['mesmas_falas_que']}" + (": filtro, sem pedido)" if not i['pedidos'] else ')')
            f.write(f"| {i['voz']} | {i['categoria']} | {quem} | {sexo} | {i['falas']} | {i['palavras_pt']} | "
                    f"{i['minutos_pt_estimados']} | {i['pedidos']} |\n")
    for c in ('única', 'genérica', 'jogador', 'robô', 'locução'):
        print(f"{c}: {tot[c, 'vozes']} vozes, {tot[c, 'palavras']} palavras, {tot[c, 'pedidos']} pedidos")
    print(f'total: {len(ordem)} vozes, {sum(i["pedidos"] for i in ordem)} pedidos; dossiês em {DOSSIES}')


if __name__ == '__main__':
    main()
