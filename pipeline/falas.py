"""Roteiro de dublagem de uma voz: texto oficial PT-BR + direção de cada fala, em blocos que cabem num pedido.

Uso:
  python pipeline/falas.py <voz> [<voz> ...]     grava dublagem/<voz>/bloco-NN.json
  python pipeline/falas.py --todas               todas as vozes do índice (pipeline/personagens.py)
Não chama API nenhuma.

Regras:
- texto = PT-BR oficial do jogo (a legenda que o jogador lê), sem as rubricas {..} [..] e sem efeitos *..*;
- fala que é só efeito (*grunhido*, *rosnado*) ou sem palavra fica fora: o jogo mantém o áudio original;
- fala sem PT-BR oficial (raro) fica fora e vai para dublagem/<voz>/sem-pt.json, para decidir à parte;
- blocos de até voz.palavras_por_pedido palavras, cortados entre missões sempre que possível, para cada pedido ter
  contexto contínuo; a voz inteira usa a mesma ficha, voiceName e modelo em todos os blocos;
- estilo de cada fala = emoção marcada no jogo + nota de direção do roteiro original (em inglês: o modelo entende,
  e a nota não é lida em voz alta).
"""
import collections
import csv
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comum  # noqa: E402

EMOCOES = {'Neutral': 'neutro', 'Irritated': 'irritado', 'Question': 'perguntando, curioso', 'Confident': 'confiante',
           'Friendly': 'amigável', 'Concerned': 'preocupado', 'Angry': 'com raiva', 'Stern': 'firme e severo',
           'Worried': 'aflito', 'Happy': 'alegre', 'Amused': 'divertido', 'Sad': 'triste', 'Surprised': 'surpreso',
           'Fear': 'com medo', 'Disgusted': 'enojado', 'Flirty': 'sedutor, flertando', 'InPain': 'com dor',
           'Sarcastic': 'sarcástico', 'Puzzled': 'confuso', 'Determined': 'determinado', 'Excited': 'empolgado',
           'Smug': 'convencido', 'Tired': 'cansado', 'Scared': 'assustado', 'Disappointed': 'decepcionado'}
RE_RUBRICA = re.compile(r'\{[^}]*\}|\[[^\]]*\]|<[^>]*>')
RE_EFEITO = re.compile(r'\*[^*]*\*')
RE_PALAVRA = re.compile(r"[^\W_]+")


def texto_falado(pt):
    t = RE_EFEITO.sub(' ', RE_RUBRICA.sub(' ', pt))
    return re.sub(r'\s+([,.;:!?])', r'\1', re.sub(r'\s+', ' ', t)).strip(' -')


# direção pela situação do tópico no jogo (subtipo do DIAL)
SITUACOES = {
    'combate': 'em pleno combate: voz projetada e tensa, frase curta, fôlego de quem está lutando',
    'saudação': 'cumprimentando alguém que se aproxima, de passagem',
    'despedida': 'encerrando a conversa',
    'à toa': 'falando sozinho ou comentando algo de passagem, sem interlocutor direto',
    'crime': 'flagrando alguém em algo errado: alerta, desconfiado',
    'reação': 'reagindo na hora ao que o jogador acabou de fazer'}
SUBTIPOS = {'HIT_': 'combate', 'ATCK': 'combate', 'BLOC': 'combate', 'DETH': 'combate', 'POIS': 'combate',
            'BASH': 'combate', 'PWAT': 'combate', 'COLO': 'combate', 'FLEE': 'combate', 'TRAN': 'combate',
            'ALTN': 'combate', 'LOST': 'combate', 'NOTA': 'combate', 'NORM': 'combate', 'AVTH': 'combate',
            'DFDA': 'combate', 'GREE': 'saudação', 'HELO': 'saudação', 'GBYE': 'despedida', 'IDLE': 'à toa',
            'MurD': 'crime', 'ASSA': 'crime', 'PICK': 'crime', 'TRES': 'crime', 'STEA': 'crime',
            'AGRE': 'reação', 'REFU': 'reação', 'OBSE': 'reação'}
RE_INTERNO = re.compile(r'^\[|Missão (Manipulativa|manipulativa)|Script|Quest|^DLC\d|^MQ\d')


def estilo(r):
    """Direção de cena da fala, como se fala a um ator: situação, momento da história, emoção e nota do roteiro."""
    partes = []
    sit = SUBTIPOS.get(r['subtipo'])
    if sit:
        partes.append(SITUACOES[sit])
    if r['missao_pt'] and not RE_INTERNO.search(r['missao_pt']):
        partes.append(f'momento da história: missão "{r["missao_pt"]}"')
    e = r['emocao'].replace('AnimFaceArchetype', '')
    if e and e != 'Neutral':
        partes.append('emoção: ' + EMOCOES.get(e, e))
    if r['nota']:
        partes.append(f'direção do roteiro original (em inglês, não ler): "{r["nota"]}"')
    return '; '.join(partes) or 'conforme o sentido e a emoção da fala, em conversa natural'


def ler_por_voz(vozes):
    csv.field_size_limit(10**8)
    out = collections.defaultdict(list)
    with open(comum.caminho('mapa') / 'falas.tsv', encoding='utf8') as f:
        for r in csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE, escapechar='\\'):
            if r['voz'] in vozes and r['situacao'] == 'ok':
                out[r['voz']].append(r)
    return out


def blocos(falas, limite):
    """Agrupa por missão (na ordem do jogo) e corta em blocos de até `limite` palavras."""
    por_missao = collections.OrderedDict()
    for x in sorted(falas, key=lambda x: (x['plugin'] != 'fallout4.esm', x['plugin'], x['missao'], x['formid'], int(x['parte']))):
        por_missao.setdefault((x['plugin'], x['missao']), []).append(x)
    saida, atual, n = [], [], 0
    for grupo in por_missao.values():
        w = sum(x['_palavras'] for x in grupo)
        if atual and n + w > limite:
            saida.append(atual)
            atual, n = [], 0
        for x in grupo:  # missão maior que um bloco: corta dentro dela
            if atual and n + x['_palavras'] > limite:
                saida.append(atual)
                atual, n = [], 0
            atual.append(x)
            n += x['_palavras']
    if atual:
        saida.append(atual)
    return saida


def gerar(voz, falas, limite):
    pasta = comum.caminho('dublagem') / voz
    pasta.mkdir(parents=True, exist_ok=True)
    for velho in pasta.glob('bloco-*.json'):
        velho.unlink()
    validas, sem_pt, efeitos = [], [], 0
    for r in falas:
        if not r['pt'].strip():
            if r['en'].strip():
                sem_pt.append({'arquivo': r['arquivo'], 'en': r['en']})
            continue
        t = texto_falado(r['pt'])
        if not RE_PALAVRA.search(t):
            efeitos += 1
            continue
        r['_texto'], r['_palavras'] = t, len(t.split())
        validas.append(r)
    partes = blocos(validas, limite)
    for i, b in enumerate(partes, 1):
        comum.gravar_json({'voz': voz, 'bloco': i, 'de': len(partes), 'falas': [
            {'som': x['arquivo'].split('\\', 2)[2], 'texto': x['_texto'], 'estilo': estilo(x),
             'missao': x['missao_pt'] or x['missao']} for x in b]}, pasta / f'bloco-{i:02}.json')
    if sem_pt:
        comum.gravar_json(sem_pt, pasta / 'sem-pt.json')
    return len(validas), sum(x['_palavras'] for x in validas), len(partes), efeitos, len(sem_pt)


def main():
    sys.stdout.reconfigure(encoding='utf8')
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    limite = comum.config()['voz']['palavras_por_pedido']
    indice = comum.ler_json(comum.caminho('personagens') / 'indice.json')
    vozes = list(indice) if sys.argv[1] == '--todas' else sys.argv[1:]
    faltam = [v for v in vozes if v not in indice]
    if faltam:
        sys.exit(f'vozes fora do índice: {faltam}')
    dados = ler_por_voz(set(vozes))
    for v in vozes:
        if indice[v].get('mesmas_falas_que') and indice[v]['pedidos'] == 0:
            print(f'{v}: mesmas falas de {indice[v]["mesmas_falas_que"]} com filtro; sem roteiro próprio')
            continue
        n, w, b, ef, sp = gerar(v, dados[v], limite)
        print(f'{v}: {n} falas, {w} palavras, {b} bloco(s); só efeito (mantém original): {ef}; sem PT-BR: {sp}')


if __name__ == '__main__':
    main()
