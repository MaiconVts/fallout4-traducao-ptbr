"""Empacota as falas cortadas em .fuz do Fallout 4 (lip + xwm). Lê o jogo, nunca grava nele.

Uso:
  python pipeline/fuz.py testar [--n 200]        reempacota falas originais e exige bytes idênticos
  python pipeline/fuz.py empacotar [voz...]      empacota o que está pronto (sem voz: todas); pode rodar de novo
                        [--lip original|nenhum] [--so arquivo1,arquivo2] [--com-revisar] [--refazer] [--jobs 8]
                        [--efeito leve|metalico|nenhum]
  python pipeline/fuz.py conferir [--n 200] [--efeito ...]   reabre os .fuz e confere lip, áudio e duração
- pronta: fala listada num corte-<id>.json (pipeline/cortar.py; o pedido passou na API), com wav em
  dublagem/<voz>/falas-audio/<plugin>/. Fica de fora (o jogo segue com o áudio em inglês) a marcada "revisar"
  (--com-revisar inclui; "aceitar" de config/triagem.json também), a de triagem "refazer" ou "corte", a anômala de
  pipeline/sanidade.py (a "aparar" entra com o wav de dublagem/aparadas; a regravada que passou, com o de regravadas), a menor que 0,3 s e a sem nenhuma palavra reconhecida;
- wav -> xwm com o xWMAEncode (DirectX SDK June 2010): variável XWMAENCODE, ferramentas-locais/ ou PATH. O ffmpeg
  não serve: o WMAv2 dele não tem o formato que o xWMA do jogo espera;
- lip: um <nome>.lip ao lado do wav (gerado fora, ver docs/pipeline-tecnico.md) tem prioridade; senão o da fala original
  (--lip original: a boca acompanha o inglês) ou nenhum;
- sem API (config/grupo-dlc.json), a partir das falas prontas: robô "processed" do Automatron (efeito_local) = a voz
  "default" dublada com efeito de ffmpeg (--efeito; padrão "efeito_robo" de config/projeto.json, senão leve), em
  dublagem/derivadas/, com o lip da própria fala processed; e as cópias (copia_local) = o áudio da fala de origem.
  Sem a origem pronta, a fala derivada não sai e o jogo segue em inglês;
- também sem API: a fala sem áudio próprio que tem uma gêmea pronta (mesma voz, mesmo texto em inglês e em
  português) usa o áudio da gêmea;
- sai: dublagem/fuz/Data/Sound/Voice/<plugin>/<voz>/<nome>.fuz. Instalar é pipeline/instalar.py, passo à parte.
"""
import argparse
import collections
import csv
import hashlib
import os
import shutil
import struct
import subprocess
import sys
import wave
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comum  # noqa: E402
import jogo  # noqa: E402
import pendentes  # noqa: E402
from cortar import arquivo_da_fala  # noqa: E402
from sanidade import caminho_aparada  # noqa: E402
from ba2 import BA2  # noqa: E402


def ler(dados):
    """.fuz -> (lip, audio). Cabeçalho: 'FUZE', versão 1, tamanho do lip."""
    magia, versao, n = struct.unpack_from('<4sII', dados)
    if magia != b'FUZE' or versao != 1 or 12 + n > len(dados):
        raise ValueError('não é .fuz versão 1')
    return dados[12:12 + n], dados[12 + n:]


def montar(lip, audio):
    if audio[:4] != b'RIFF' or audio[8:12] != b'XWMA':
        raise ValueError('o áudio do .fuz precisa ser xWMA (RIFF XWMA)')
    return struct.pack('<4sII', b'FUZE', 1, len(lip)) + lip + audio


def originais():
    """caminho interno em minúsculas -> (pacote, nome)."""
    out = {}
    for arq in jogo.pacotes_de_voz():
        b = BA2(arq)
        out.update({n: b for n in b.arquivos if n.endswith('.fuz')})
    return out


def encoder():
    local = comum.RAIZ / 'ferramentas-locais' / 'xWMAEncode.exe'
    exe = os.environ.get('XWMAENCODE') or (str(local) if local.exists() else shutil.which('xWMAEncode'))
    if not exe:
        sys.exit('falta o xWMAEncode (DirectX SDK June 2010); ver docs/pipeline-tecnico.md')
    return exe


EFEITOS = {  # filtros das amostras aprovadas (dublagem/amostras-automatron)
    'leve': 'highpass=f=180,lowpass=f=7500,flanger=delay=3:depth=1:speed=0.1:regen=40,aecho=0.8:0.8:7:0.35',
    'metalico': 'highpass=f=250,lowpass=f=6500,aecho=0.8:0.75:4|8:0.55|0.4,tremolo=f=55:d=0.35,'
                'acrusher=bits=10:mix=0.25',
    'nenhum': None,
}
VOLUME = 'loudnorm=I=-14:TP=-1.5'
LOTE = 40  # arquivos por processo do ffmpeg


def efeito_padrao():
    return comum.config().get('efeito_robo', 'leve')


# chave dos filtros que geraram as pastas derivadas/<efeito>; filtro ou volume diferente vai para <efeito>-<chave>
FILTRO_DA_PASTA = {'leve': 'd22a1f', 'metalico': '93078d'}


def pasta_efeito(efeito):
    chave = hashlib.sha256(f'{EFEITOS[efeito]},{VOLUME}'.encode()).hexdigest()[:6]
    return efeito if chave == FILTRO_DA_PASTA.get(efeito) else f'{efeito}-{chave}'


def pares_grupo():
    """(efeito_local, copia_local) como listas de (som, origem) de config/grupo-dlc.json."""
    arq = comum.RAIZ / 'config' / 'grupo-dlc.json'
    grupos = comum.ler_json(arq).get('grupo_DLC', {}).values() if arq.exists() else []

    return [[(f['som'].lower(), f['origem'].lower()) for g in grupos for v in g.get(tipo, {}).values()
             for f in v['falas']] for tipo in ('efeito_local', 'copia_local')]


def repetidas(tem):
    """(som, origem) das falas sem áudio próprio que têm uma gêmea pronta: mesma voz e mesmo texto, em inglês e em
    português. Entre várias gêmeas, vale a de mesma emoção."""
    arq = comum.caminho('mapa') / 'falas.tsv'
    if not arq.exists():
        return []
    csv.field_size_limit(10**8)
    grupos = collections.defaultdict(list)
    with open(arq, encoding='utf8') as f:
        for r in csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE, escapechar='\\'):
            if r['situacao'] == 'ok' and r['pt'].strip():
                som = r['arquivo'].lower().removeprefix('sound\\voice\\')
                grupos[(r['voz'].lower(), r['en'].strip(), r['pt'].strip())].append((som, r['emocao']))
    out = []
    for g in grupos.values():
        prontas_ = [x for x in g if x[0] in tem]
        if prontas_:
            out += [(som, next((s for s, e in prontas_ if e == emocao), prontas_[0][0]))
                    for som, emocao in g if som not in tem]
    return out


def derivadas(dub, falas, efeito):
    """Falas feitas sem API a partir das prontas: {som, voz, wav, base, origem[, lip_original]}. Não gera áudio.
    origem é o som da fala pronta que dá o áudio."""
    robos, copias = pares_grupo()
    tem = {f['som']: f for f in falas}
    out = {som: {**tem[origem], 'som': som, 'base': tem[origem]['wav'], 'origem': origem}
           for som, origem in repetidas(tem)}
    for som, origem in robos:
        o = tem.get(origem) or out.get(origem)
        if not o or som in tem:
            continue
        plugin, voz, nome = som.split('\\')
        wav = o['wav'] if EFEITOS[efeito] is None else dub / 'derivadas' / pasta_efeito(efeito) / voz / plugin / (Path(nome).stem + '.wav')
        out[som] = {'som': som, 'voz': voz, 'wav': wav, 'base': o['wav'], 'origem': origem,
                    'lip_original': True}
    for som, origem in copias:  # depois do robô: a cópia pode vir de uma fala processed
        o = out.get(origem) or tem.get(origem)
        if o and som not in tem:
            out[som] = {'base': o['wav'], 'origem': origem, **o, 'som': som, 'voz': som.split('\\')[1]}
    return list(out.values())


def aplicar_efeito(itens, efeito, jobs):
    """Gera os wav com efeito que faltam ou cuja origem mudou (o wav leva a data da origem), vários por ffmpeg."""
    faz = {f['wav']: f['base'] for f in itens if f['wav'] != f['base']}
    faz = [(wav, base, base.stat().st_mtime_ns) for wav, base in faz.items()]
    faz = [x for x in faz if not x[0].exists() or x[0].stat().st_mtime_ns != x[2]]
    if faz and not shutil.which('ffmpeg'):
        sys.exit('falta o ffmpeg no PATH')

    def lote(parte):
        cmd, filtros, saidas = ['ffmpeg', '-y', '-v', 'error', '-nostdin'], [], []
        for i, (wav, base, _) in enumerate(parte):
            wav.parent.mkdir(parents=True, exist_ok=True)
            cmd += ['-i', str(base)]
            filtros.append(f'[{i}:a]{EFEITOS[efeito]},{VOLUME}[o{i}]')
            saidas += ['-map', f'[o{i}]', '-ar', '44100', '-ac', '1', str(wav.with_name(wav.stem + '.tmp.wav'))]
        subprocess.run(cmd + ['-filter_complex', ';'.join(filtros)] + saidas, check=True)
        for wav, _, data in parte:
            tmp = wav.with_name(wav.stem + '.tmp.wav')
            os.utime(tmp, ns=(data, data))
            wav.with_suffix('.xwm').unlink(missing_ok=True)
            os.replace(tmp, wav)

    with ThreadPoolExecutor(jobs) as ex:
        list(ex.map(lote, [faz[i:i + LOTE] for i in range(0, len(faz), LOTE)]))
    return len(faz)


def codificar(wav, exe):
    """.xwm ao lado do wav (reaproveitado se for mais novo que ele); grava num temporário para nunca deixar metade."""
    xwm = wav.with_suffix('.xwm')
    if not xwm.exists() or xwm.stat().st_mtime < wav.stat().st_mtime:
        tmp = wav.with_name(wav.stem + '.tmp.xwm')
        subprocess.run([exe, '-b', '32000', str(wav), str(tmp)], check=True, capture_output=True)
        os.replace(tmp, xwm)
    return xwm


def prontas(dub, vozes=(), so=None, com_revisar=False, sanidade=True, ajustar=True):
    """(falas prontas, contagem). Cada fala: {som, voz, wav}. Se a fala está em dois cortes, vale o mais novo.
    sanidade=False ignora as aparadas, regravadas e anômalas (só para a contagem "antes" de sanidade.py).
    ajustar=False ignora o ajuste de tom de tom.py (é a fala como saiu do corte)."""
    falas = {}
    for arq in sorted(dub.glob('*/corte-*.json'), key=lambda p: p.stat().st_mtime):
        if vozes and arq.parent.name not in vozes:
            continue
        try:
            linhas = comum.ler_json(arq)
        except ValueError:  # o cortar.py pode estar gravando este agora; entra na próxima rodada
            continue
        falas.update({r['som'].lower(): r for r in linhas})
    arq = comum.RAIZ / 'config' / 'triagem.json'
    dados = comum.ler_json(arq) if arq.exists() else {}
    triagem = dados.get('falas', {})
    sao = dados.get('sanidade', {}) if sanidade else {}
    arq = dub / 'regravar-estado.json'
    novas = comum.ler_json(arq)['falas'] if sanidade and arq.exists() else {}
    out = []
    n = {'sanidade': 0, 'triagem': 0, 'revisar': 0, 'curta': 0, 'sem palavra reconhecida': 0, 'sem wav': 0}
    for r in falas.values():
        wav = arquivo_da_fala(dub, r)
        if so and wav.stem not in so:
            continue
        som = r['som'].lower()
        nova = novas.get(som, {})
        if nova.get('status') == 'passou':  # a regravação conferida substitui o corte antigo
            out.append({'som': som, 'voz': r['voz'], 'wav': dub / nova['wav']})
            continue
        if acao := sao.get(som):
            mesmo = abs(r['ini'] - acao[1]) <= 0.15 and abs(r['fim'] - acao[2]) <= 0.15
            apara = caminho_aparada(dub, r['voz'], r['som'])
            if acao[0] == 'aparar' and mesmo and apara.exists():
                out.append({'som': som, 'voz': r['voz'], 'wav': apara})
            else:
                n['sanidade'] += 1
            continue
        d, ini, fim = triagem.get(som, (None, 0, 0))
        mesmo_corte = abs(r['ini'] - ini) <= 0.15 and abs(r['fim'] - fim) <= 0.15  # decisão vale para aquele corte
        if d in ('refazer', 'corte'):
            n['triagem'] += 1
        elif r['revisar'] and not com_revisar and not (d == 'aceitar' and mesmo_corte):
            n['revisar'] += 1
        elif r['seg'] < 0.3:
            n['curta'] += 1
        elif r.get('auditoria', r['asr']) == 0:
            n['sem palavra reconhecida'] += 1
        elif not wav.exists():
            n['sem wav'] += 1
        else:
            out.append({'som': r['som'].lower(), 'voz': r['voz'], 'wav': wav})
    arq = dub / 'tom' / 'aplicado.json'
    if ajustar and arq.exists():  # pipeline/tom.py: o wav com o tom ajustado vale no lugar do corte, se for dele
        feitos = comum.ler_json(arq)
        for f in out:
            x = feitos.get(f['som'])
            if x and x['base'] == f['wav'].stat().st_mtime_ns:
                f['wav'] = dub / x['wav']
    return out, n


def destino_da_fala(dub, som):
    """som = "plugin\\voz\\arquivo.fuz"."""
    return dub.joinpath('fuz', 'Data', 'Sound', 'Voice', *som.split('\\'))


def lip_da_fala(f, orig, lip_de):
    proprio = f['wav'].with_suffix('.lip')
    if not f.get('lip_original') and proprio.exists():
        return proprio.read_bytes()
    nome = 'sound\\voice\\' + f['som']
    if lip_de == 'original' and nome in orig:
        return ler(orig[nome].ler(nome))[0]
    return b''


def empacotar(vozes, lip_de, so, dub, com_revisar=False, refazer=False, jobs=8, efeito=None):
    efeito = efeito or efeito_padrao()
    falas, fora = prontas(dub, vozes, so, com_revisar)
    origens = prontas(dub, com_revisar=com_revisar)[0] if vozes or so else falas  # a origem pode ser outra voz
    selecionadas = {f['wav'] for f in falas}  # o que deriva delas entra junto, senão fica velho
    extras = [f for f in derivadas(dub, origens, efeito)
              if f['base'] in selecionadas
              or (not vozes or f['voz'] in vozes) and (not so or f['som'].rsplit('\\', 1)[1][:-4] in so)]
    if not falas and not extras:
        sys.exit('nada pronto (rode pipeline/cortar.py)')
    exe = encoder()
    orig = originais() if lip_de == 'original' else {}
    if lip_de == 'original' and not orig:
        sys.exit('pacotes de voz não encontrados (FALLOUT4_DIR)')
    com_efeito = aplicar_efeito(extras, efeito, jobs)
    falas += extras
    fazer = []
    for f in falas:
        d = destino_da_fala(dub, f['som'])
        novas = [p.stat().st_mtime for p in (f['wav'], f['wav'].with_suffix('.lip')) if p.exists()]
        # derivada é sempre regravada: trocar o efeito não muda a data de nada, e montar é barato
        if refazer or 'base' in f or not d.exists() or d.stat().st_mtime < max(novas):
            fazer.append((f, d, lip_da_fala(f, orig, lip_de)))  # o BA2 é lido só aqui, fora das threads

    def um(item):
        f, d, lip = item
        d.parent.mkdir(parents=True, exist_ok=True)
        tmp = d.with_suffix('.tmp')
        tmp.write_bytes(montar(lip, f['wav'].with_suffix('.xwm').read_bytes()))
        os.replace(tmp, d)

    with ThreadPoolExecutor(jobs) as ex:
        # primeiro codifica cada wav uma vez (cópia e origem dividem o mesmo), depois monta
        list(ex.map(lambda w: codificar(w, exe), {f['wav'] for f, _, _ in fazer}))
        list(ex.map(um, fazer))
    sobras = 0
    if not so:  # o que deixou de estar pronto (recorte, marca de revisar) sai do pacote
        quer = {destino_da_fala(dub, f['som']).resolve() for f in falas}
        pasta = dub / 'fuz' / 'Data' / 'Sound' / 'Voice'
        das_vozes = set()  # derivadas em outras vozes cuja origem é de uma voz pedida
        if vozes:
            robos, copias = pares_grupo()
            raiz = dict(robos)
            proprias = {f['som'] for f in origens}
            das_vozes = {destino_da_fala(dub, som).resolve() for som, o in robos + [(s, raiz.get(o, o)) for s, o in copias]
                         if o.split('\\')[1] in vozes and som not in proprias}
        for d in pasta.glob('*/*/*.fuz'):
            if (not vozes or d.parent.name in vozes or d.resolve() in das_vozes) and d.resolve() not in quer:
                d.unlink()
                sobras += 1
    sem_lip = sum(not lip for _, _, lip in fazer)
    print(f'{len(extras)} sem API (efeito {efeito}: {com_efeito} wav gerados agora)')
    print(f'{len(falas)} falas prontas de {len({f["voz"] for f in falas})} vozes; {len(fazer)} .fuz gravados agora '
          f'({sem_lip} sem lip), {sobras} removidos; de fora: ' + ', '.join(f'{k} {v}' for k, v in fora.items()))
    pendentes.main()  # tira do mapeamento de pendências o que acabou de ser empacotado


def desatualizados(pasta, todos, falas):
    """sons cujo .fuz não acompanha a origem: wav mais novo, ou derivada de outro corte ou de outro filtro."""
    out = []
    for d in todos:
        som = '\\'.join(d.relative_to(pasta).parts).lower()
        f = falas.get(som)
        if not f:
            continue
        try:
            wav = f['wav'].stat()
            velho = d.stat().st_mtime < wav.st_mtime
            if 'base' in f and f['wav'] != f['base']:
                velho |= wav.st_mtime_ns != f['base'].stat().st_mtime_ns
                velho |= f['wav'].with_suffix('.xwm').stat().st_mtime < wav.st_mtime
        except FileNotFoundError:
            velho = True
        if velho:
            out.append(som)
    return out


def conferir(n, dub, efeito=None):
    """Reabre os .fuz: lip = o esperado, áudio = o xwm, ffprobe lê o áudio e a duração bate com a do wav."""
    pasta = dub / 'fuz' / 'Data' / 'Sound' / 'Voice'
    todos = sorted(pasta.glob('*/*/*.fuz'))
    if not todos:
        sys.exit('nada empacotado')
    falas = prontas(dub, com_revisar=True)[0]
    falas = {f['som']: f for f in falas + derivadas(dub, falas, efeito or efeito_padrao())}
    velhos = desatualizados(pasta, todos, falas)  # todos, não só a amostra: só olha datas
    assert not velhos, f'{len(velhos)} .fuz mais velhos que a origem (rode empacotar): {velhos[:5]}'
    faltam = sum(1 for som, f in falas.items() if 'origem' in f and destino_da_fala(dub, f['origem']).exists()
                 and not destino_da_fala(dub, som).exists())
    if faltam:
        print(f'AVISO: {faltam} derivadas sem .fuz com a origem empacotada (rode empacotar)')
    amostra = todos[::max(len(todos) // n, 1)][:n] if n else todos
    orig = originais()
    maior = 0.0
    lips = {'original': 0, 'próprio': 0, 'nenhum': 0}
    for d in amostra:
        som = '\\'.join(d.relative_to(pasta).parts).lower()
        f = falas[som]
        lip, audio = ler(d.read_bytes())
        assert audio == f['wav'].with_suffix('.xwm').read_bytes(), f'áudio difere: {som}'
        if not lip:
            lips['nenhum'] += 1
        elif not f.get('lip_original') and f['wav'].with_suffix('.lip').exists():
            assert lip == f['wav'].with_suffix('.lip').read_bytes(), f'lip difere: {som}'
            lips['próprio'] += 1
        else:
            assert lip == lip_da_fala(f, orig, 'original'), f'lip difere: {som}'
            lips['original'] += 1
        r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=codec_name,sample_rate,channels:'
                            'format=duration', '-of', 'default=nw=1', '-'], input=audio, capture_output=True, check=True)
        info = dict(x.split('=', 1) for x in r.stdout.decode().split())
        assert (info['codec_name'], info['sample_rate'], info['channels']) == ('wmav2', '44100', '1'), (som, info)
        # o ffprobe não mede duração por pipe: usa o arquivo xwm, já provado igual ao áudio do .fuz
        r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0',
                            str(f['wav'].with_suffix('.xwm'))], capture_output=True, check=True)
        with wave.open(str(f['wav'])) as w:
            dif = float(r.stdout) - w.getnframes() / w.getframerate()
        assert -0.05 < dif < 0.15, f'duração difere {dif:.3f} s: {som}'
        maior = max(maior, abs(dif))
    print(f'{len(amostra)} de {len(todos)} .fuz conferidos: áudio e lip idênticos (lip {lips}); '
          f'wmav2 44,1 kHz mono; maior diferença de duração {maior:.3f} s')


def testar(n):
    orig = originais()
    if not orig:
        sys.exit('pacotes de voz não encontrados (FALLOUT4_DIR)')
    passo = max(len(orig) // n, 1)
    amostra = sorted(orig)[::passo][:n]
    com_lip = 0
    for nome in amostra:
        d = orig[nome].ler(nome)
        lip, audio = ler(d)
        assert montar(lip, audio) == d, nome
        com_lip += bool(lip)
    print(f'{len(amostra)} de {len(orig)} falas originais reempacotadas com bytes idênticos ({com_lip} com lip)')


def main(argv=None):
    sys.stdout.reconfigure(encoding='utf8')
    ap = argparse.ArgumentParser(allow_abbrev=False)
    sub = ap.add_subparsers(dest='acao', required=True)
    t = sub.add_parser('testar'); t.add_argument('--n', type=int, default=200)
    e = sub.add_parser('empacotar'); e.add_argument('vozes', nargs='*'); e.add_argument('--so')
    e.add_argument('--lip', default='original', choices=['original', 'nenhum'])
    e.add_argument('--com-revisar', action='store_true'); e.add_argument('--refazer', action='store_true')
    e.add_argument('--jobs', type=int, default=8)
    c = sub.add_parser('conferir'); c.add_argument('--n', type=int, default=200, help='0 = todos')
    for x in (e, c):
        x.add_argument('--efeito', choices=EFEITOS, help='robô do Automatron (padrão: config ou leve)')
    a = ap.parse_args(argv)
    if a.acao == 'testar':
        testar(a.n)
    elif a.acao == 'conferir':
        conferir(a.n, comum.caminho('dublagem'), a.efeito)
    else:
        empacotar(set(a.vozes), a.lip, set(a.so.split(',')) if a.so else None, comum.caminho('dublagem'),
                  a.com_revisar, a.refazer, a.jobs, a.efeito)


if __name__ == '__main__':
    main()
