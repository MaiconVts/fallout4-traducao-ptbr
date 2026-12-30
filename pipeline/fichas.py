"""Rascunho de ficha para cada voz ainda sem ficha em config/vozes.json. Não chama API.

Uso: python pipeline/fichas.py      grava config/fichas-rascunho.json
Preenche o que sai dos dados (nome, sexo, idade e timbre sugeridos pelo nome da voz e pela raça, voiceName sugerido em
rodízio por sexo, quantos pedidos) e deixa "personalidade" e "diferencial" vazios: escrevê-los é trabalho de leitura
do dossiê (extraido/personagens/<voz>.md). gerar_voz.py recusa ficha sem esses dois campos.
Ao completar uma ficha, mova-a para config/vozes.json -> personagens.
"""
import collections
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comum  # noqa: E402

# 30 vozes prontas do Gemini, pelo timbre de base (masculino/feminino)
VOZES_M = ['Puck', 'Charon', 'Fenrir', 'Orus', 'Enceladus', 'Iapetus', 'Umbriel', 'Algieba', 'Algenib', 'Rasalgethi',
           'Alnilam', 'Schedar', 'Achird', 'Zubenelgenubi', 'Sadachbia', 'Sadaltager']
VOZES_F = ['Zephyr', 'Kore', 'Leda', 'Aoede', 'Callirrhoe', 'Autonoe', 'Despina', 'Erinome', 'Laomedeia', 'Achernar',
           'Gacrux', 'Pulcherrima', 'Vindemiatrix', 'Sulafat']
DICAS = [  # (trecho do nome da voz ou da raça, idade, timbre)
    ('child', 'criança, cerca de 10 anos', 'agudo, infantil'), ('kid', 'criança', 'agudo, infantil'),
    ('teen', 'adolescente', 'jovem'), ('old', 'idoso', 'envelhecido'), ('ghoul', 'indefinida (necrótico)', 'rouco e rasgado'),
    ('supermutant', 'adulto (supermutante)', 'muito grave e gutural'), ('robot', 'sem idade (robô)', 'metálico, efeito aplicado depois'),
    ('synth', 'adulto (sintético)', 'liso e controlado'), ('raider', 'adulto', 'áspero'), ('drunk', 'adulto', 'pastoso, embriagado')]


def main():
    sys.stdout.reconfigure(encoding='utf8')
    indice = comum.ler_json(comum.caminho('personagens') / 'indice.json')
    feitas = comum.config('vozes.json')['personagens']
    uso = collections.Counter(f['voiceName'] for f in feitas.values())
    rascunho = {}
    for voz, i in sorted(indice.items(), key=lambda kv: -kv[1]['palavras_pt']):
        if voz in feitas or i['pedidos'] == 0:
            continue
        s = i['sexo']
        fem = s.get('F', 0) > s.get('M', 0) or 'female' in voz or voz.startswith('npcf')
        if 'male' in voz and 'female' not in voz:
            fem = False
        chave = (voz + ' ' + ' '.join(i['racas'])).lower()
        idade, timbre = 'adulto', ''
        for trecho, a, t in DICAS:
            if trecho in chave:
                idade, timbre = a, t
                break
        pool = VOZES_F if fem else VOZES_M
        nome_voz = min(pool, key=lambda v: (uso[v], pool.index(v)))
        uso[nome_voz] += 1
        quem = ', '.join(i['personagens'][:6])
        rascunho[voz] = {
            'nome': (i['personagens'][0] if i['categoria'] == 'única' and i['personagens'] else
                     f'voz genérica {voz}' + (f' ({quem})' if quem else '')),
            'voiceName': nome_voz, 'modelo': comum.config()['modelos']['voz_principal'],
            'sexo': 'feminino' if fem else 'masculino', 'idadeAparente': idade, 'tom': '', 'timbre': timbre,
            'ritmo': 'natural de conversa', 'personalidade': '', 'diferencial': '',
            '_categoria': i['categoria'], '_pedidos': i['pedidos'], '_palavras': i['palavras_pt'],
            '_dossie': f'extraido/personagens/{voz}.md'}
    comum.gravar_json(rascunho, comum.RAIZ / 'config' / 'fichas-rascunho.json')
    print(f'{len(rascunho)} rascunhos; {len(feitas)} fichas completas em config/vozes.json')
    print('uso dos voiceNames:', dict(uso.most_common()))


if __name__ == '__main__':
    main()
