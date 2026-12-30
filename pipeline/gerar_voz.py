"""Um pedido da agenda ao Gemini TTS (só biblioteca padrão). Chamado por dublar_fila.py.

Uso: python pipeline/gerar_voz.py <id-do-pedido> <saida.wav> [--metade 1|2] [--enxuto] [--seco]
  O pedido vem de config/agenda.json (pipeline/planejar.py): modelo e partes [{voz, bloco}]. Uma parte = um bloco de
  uma voz; duas partes = duas vozes pequenas, cada uma inteira, no modo de dois falantes do Gemini (máximo da API).
  Cada fala vai com speech_metadata: ficha do personagem + ritmo global + direção da fala (situação, momento, emoção,
  nota do roteiro). Envio grande demais: a ficha vai uma vez só (ver montar_corpo). Modelos 3.8 usam a API Interactions; o 3.1 usa generateContent, uma voz, direção entre colchetes
  (pedidos curtos: fatias de max_falas, ver config/projeto.json).
  --metade: envia só a primeira ou a segunda metade das falas (quem junta é dublar_fila.py).
  --seco: monta o pedido e mostra o tamanho; não chama a API.
Chave: GEMINI_API_KEY ou ~/.config/gemini/api-N.key (nunca impressa). Escreve uma linha JSON de métricas no stdout.
"""
import argparse
import base64
import json
import re
import struct
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comum  # noqa: E402

URL = 'https://generativelanguage.googleapis.com/v1beta/interactions'
LIMITE_ENTRADA = 24000  # caracteres (texto + estilo); desde 19/12 a API recusa boa parte do que passa disso
LIMITE_AUDIO_S = 655  # saída documentada do modelo: 16.384 tokens a 25 por segundo


def sanear_estilo(estilo):
    """Troca o que dá defeito no TTS: "sussurro" vira sopro (sem altura) e "pausa" vira silêncio longo."""
    e = re.sub(r'(?i)\bsussurr\w*', 'voz baixa e próxima, em voz plena', estilo)
    return re.sub(r'(?i)\b(faça uma |com )?pausa\w*( de [^,;.]*)?', '', e).strip(' ;,')


def descricao_ficha(f, fx):
    return (f"Personagem: {f['nome']}. {f['personalidade']} O que distingue esta voz: {f['diferencial']} "
            f"{f['idadeAparente']}, {f['sexo']}; tom {f['tom']}; timbre {f['timbre']}; ritmo {f['ritmo']}. "
            f"{fx.get('ritmoGlobal', '')}. Pronúncia: {fx.get('pronuncia', '')}. Fala em português do Brasil.")


def ficha_completa(f):
    return bool(f) and len(f.get('personalidade', '')) >= 80 and len(f.get('diferencial', '')) >= 40 and f.get('voiceName')


def falas_da_parte(p):
    fl = comum.ler_json(comum.RAIZ / p['bloco'])['falas']
    return fl[p.get('inicio', 0):p.get('fim', len(fl))]


def montar_corpo_31(pedido, fx):
    """3.1 (generateContent): sem speech_metadata (HTTP 400 no FO3); a direção vai no texto, entre colchetes."""
    f = fx['personagens'][pedido['partes'][0]['voz']]
    cab = (f"Leia o roteiro em português do Brasil, com uma única voz do início ao fim. {descricao_ficha(f, fx)} "
           "Não leia o que está entre colchetes: é direção de cena.")
    linhas = [(f"[{sanear_estilo(x['estilo'])}] " if x.get('estilo') else '') + x['texto'] for x in falas_da_parte(pedido['partes'][0])]
    return {'contents': [{'parts': [{'text': cab + '\n\n' + '\n\n'.join(linhas)}]}],
            'generationConfig': {'responseModalities': ['AUDIO'], 'speechConfig': {
                'voiceConfig': {'prebuiltVoiceConfig': {'voiceName': f['voiceName']}}}}}


def linhas_do_pedido(pedido):
    return [(p['voz'], x) for p in pedido['partes'] for x in falas_da_parte(p)]


def metade(linhas, n):
    """Metade 1 ou 2 do pedido, cortada na fala que mais equilibra o tamanho."""
    tam = [len(x['texto']) + len(x.get('estilo') or '') for _, x in linhas]
    corte = min(range(1, len(linhas)), key=lambda i: abs(2 * sum(tam[:i]) - sum(tam)))
    return linhas[:corte] if n == 1 else linhas[corte:]


def tamanho(corpo):
    """Caracteres enviados: texto + estilo."""
    return sum(len(t['text']) + len(t['annotations'][0]['style']) for t in corpo['input'][0]['content'])


RE_MISSAO = re.compile(r'momento da história: missão "[^"]*"(; )?')
RE_NOTA = re.compile(r'(; )?direção do roteiro original \(em inglês, não ler\): "[^"]*(""[^"]*)*"?')


def montar_corpo(pedido, fx, linhas=None, enxuto=False):
    """Corpo da API Interactions: uma parte de texto por fala, com speech_metadata.

    A ficha vai em toda fala. Se o envio passar de LIMITE_ENTRADA, vai uma vez por voz (na primeira fala) e as
    demais levam só a direção da fala. Com enxuto (só depois de uma recusa 400) e ainda acima do limite, a missão
    passa a ir só quando muda e, por último, sai a nota em inglês do roteiro.
    """
    linhas = linhas or linhas_do_pedido(pedido)
    for nivel in range(4 if enxuto else 2):
        curto = nivel > 0
        partes, falantes, missao = [], {}, {}
        for voz, x in linhas:
            f = fx['personagens'][voz]
            estilo = x.get('estilo') or ''
            if nivel >= 2 and (m := RE_MISSAO.search(estilo)):
                atual = m[0].rstrip('; ')
                if missao.get(voz) == atual:
                    estilo = (estilo[:m.start()] + estilo[m.end():]).strip('; ')
                missao[voz] = atual
            if nivel >= 3:
                estilo = RE_NOTA.sub('', estilo).strip('; ')
            ficha = '' if curto and voz in falantes else descricao_ficha(f, fx) + ' '
            falantes[voz] = f['voiceName']  # rótulo simples (sem espaço nem parênteses); o nome vai na ficha
            partes.append({'type': 'text', 'text': x['texto'] + '\n', 'annotations': [{
                'type': 'speech_metadata', 'speaker': voz,
                'style': f"{ficha}Nesta fala: {sanear_estilo(estilo)}."}]})
        if len(falantes) == 1:
            voz_cfg = [{'voice': next(iter(falantes.values()))}]
        else:
            voz_cfg = {'speakers': [{'speaker': k, 'voice': v} for k, v in falantes.items()]}
        corpo = {'model': pedido['modelo'], 'input': [{'type': 'user_input', 'content': partes}],
                 'response_format': {'type': 'audio'},
                 'generation_config': {'temperature': fx.get('temperatura', 0.3), 'speech_config': voz_cfg}}
        if tamanho(corpo) <= LIMITE_ENTRADA:
            break
    return corpo


def extrair_audio(resposta):
    pedacos = []

    def walk(o):
        if isinstance(o, dict):
            if o.get('type') == 'audio' and isinstance(o.get('data'), str):
                pedacos.append(base64.b64decode(o['data']))
            elif isinstance(o.get('inlineData'), dict):
                pedacos.append(base64.b64decode(o['inlineData']['data']))
            else:
                [walk(v) for v in o.values()]
        elif isinstance(o, list):
            [walk(v) for v in o]
    walk(resposta)
    return b''.join(pedacos)


def para_wav(aud, sr=24000):
    """Se não for RIFF, é PCM 16 bits mono (24 kHz no Gemini): põe o cabeçalho WAV."""
    if aud[:4] == b'RIFF':
        return aud
    return (b'RIFF' + struct.pack('<I', 36 + len(aud)) + b'WAVEfmt ' + struct.pack('<IHHIIHH', 16, 1, 1, sr, sr * 2, 2, 16)
            + b'data' + struct.pack('<I', len(aud)) + aud)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('pedido'); ap.add_argument('saida'); ap.add_argument('--seco', action='store_true')
    ap.add_argument('--metade', type=int, choices=(1, 2))
    ap.add_argument('--enxuto', action='store_true', help='pedido já recusado: encurta a direção se passar do limite')
    a = ap.parse_args(argv)
    agenda = comum.ler_json(comum.RAIZ / 'config' / 'agenda.json')
    pedido = next((p for p in agenda['pedidos'] if p['id'] == a.pedido), None)
    if not pedido:
        sys.exit(f'pedido fora da agenda: {a.pedido}')
    fx = comum.config('vozes.json')
    sem = [p['voz'] for p in pedido['partes'] if not ficha_completa(fx['personagens'].get(p['voz']))]
    if sem:  # regra absoluta: cada voz com ficha própria
        sys.exit(f'{a.pedido}: sem ficha completa em config/vozes.json: {sem}; não envio')
    v31 = pedido['modelo'].startswith('gemini-3.1')
    linhas = linhas_do_pedido(pedido)
    if a.metade:
        linhas = metade(linhas, a.metade)
    corpo = montar_corpo_31(pedido, fx) if v31 else montar_corpo(pedido, fx, linhas, a.enxuto)
    falas = [x for _, x in linhas]
    palavras = sum(len(x['texto'].split()) for x in falas)
    url = (f"https://generativelanguage.googleapis.com/v1beta/models/{pedido['modelo']}:generateContent" if v31 else URL)
    if a.seco:
        print(json.dumps({'seco': True, 'pedido': a.pedido, 'modelo': pedido['modelo'], 'falas': len(falas),
                          'palavras': palavras, 'bytes': len(json.dumps(corpo).encode())}, ensure_ascii=False))
        return
    chaves = comum.carregar_chaves()
    if not chaves:
        sys.exit('sem chave: defina GEMINI_API_KEY ou crie ~/.config/gemini/api-1.key (fora do repo)')
    req = urllib.request.Request(url, data=json.dumps(corpo).encode(),
                                 headers={'Content-Type': 'application/json', 'x-goog-api-key': chaves[0][1]})
    t = time.time()
    try:
        r = json.load(urllib.request.urlopen(req, timeout=1800))
    except urllib.error.HTTPError as e:
        sys.exit(f'HTTP {e.code} {e.read()[:600].decode("utf8", "replace")}')
    dt = time.time() - t
    if v31 and (r.get('candidates') or [{}])[0].get('finishReason') != 'STOP':
        sys.exit(f"RECUSADO ou cortado: {json.dumps(r.get('promptFeedback', {}))} {(r.get('candidates') or [{}])[0].get('finishReason')}")
    aud = extrair_audio(r)
    if not aud:
        sys.exit('SEM AUDIO ' + json.dumps(r)[:1500])
    aud = para_wav(aud)
    Path(a.saida).parent.mkdir(parents=True, exist_ok=True)
    Path(a.saida).write_bytes(aud)
    print(json.dumps({'pedido': a.pedido, 'modelo': pedido['modelo'], 'vozes': [p['voz'] for p in pedido['partes']],
                      'falas': len(falas), 'palavras': palavras, 'geracao_s': round(dt, 1),
                      'audio_s': round((len(aud) - 44) / 48000, 1)}, ensure_ascii=False))


if __name__ == '__main__':
    main()
