"""Nomes do jogador que o Codsworth fala: ficam no áudio original. Este passo só confere que a dublagem não os toca.

Uso: python pipeline/nomes.py                      confere a lista inteira (só lê; sai com erro se algo falhar)
     python pipeline/nomes.py --amostra abby nick  grava em dublagem/nomes-amostra/ nome original + uma fala dublada
Mecânica: misc/pa.dat (Fallout4 - Misc.ba2) liga o nome digitado a um áudio-base; o jogo toca
sound/voice/fallout4.esm/robotmrhandy/<base>_<m|f>.fuz ("Mr. Abby!" / "Miss Abby!"), fora das falas com FormID.
"""
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comum  # noqa: E402
import fuz  # noqa: E402
import jogo  # noqa: E402
from ba2 import BA2  # noqa: E402

PASTA = 'sound\\voice\\fallout4.esm\\robotmrhandy\\'
RE_FALA = re.compile(r'[0-9a-f]{8}_\d+\.fuz')  # fala com FormID: essa é dublada


def lista(misc):
    """{nome digitado: áudio-base} do pa.dat."""
    linhas = misc.ler('misc\\pa.dat').decode('cp1252').splitlines()
    return {c[0]: c[2].strip().lower() for c in (x.split('\t') for x in linhas) if len(c) >= 3}


def por_cima(raiz, originais):
    """Arquivos soltos em raiz (pasta Data) que tomariam o lugar de um áudio de nome."""
    pasta = raiz / 'Sound' / 'Voice' / 'fallout4.esm' / 'robotmrhandy'
    soltos = {p.stem.lower() for p in pasta.glob('*') if p.suffix.lower() in ('.fuz', '.xwm', '.wav')}
    return sorted(soltos & originais)


def audios():
    """nome do arquivo (sem extensão) -> pacote. Os nomes de lançamento estão no Voices.ba2; os dos patches, no Misc."""
    out = {}
    for arq in [jogo.DADOS / 'Fallout4 - Misc.ba2', *jogo.pacotes_de_voz()]:
        b = BA2(arq)
        out.update({n[len(PASTA):-4]: b for n in b.arquivos
                    if n.startswith(PASTA) and n.endswith('.fuz') and not RE_FALA.fullmatch(n[len(PASTA):])})
    return out


def conferir(misc, dub):
    nomes = lista(misc)
    originais = set(audios())
    assert nomes and originais, 'lista de nomes ou áudios não encontrados'
    sem_audio = sorted({b for b in nomes.values() if not {b + '_m', b + '_f'} & originais})
    pela_metade = sorted({b for b in nomes.values() if len({b + '_m', b + '_f'} & originais) == 1})
    ruins = {'pacote': por_cima(dub / 'fuz' / 'Data', originais), 'jogo': por_cima(jogo.DADOS, originais)}
    print(f'{len(nomes)} nomes na lista -> {len(set(nomes.values()))} áudios-base; {len(originais)} .fuz de nome originais')
    print(f'no original: sem áudio nenhum {sem_audio}; com um sexo só {pela_metade}')
    for onde, v in ruins.items():
        print(f'por cima no {onde}: {len(v)} {v[:5]}')
    if sem_audio or any(ruins.values()):
        sys.exit('FALHOU: há nome sem áudio ou a dublagem sobrescreve áudio de nome')
    print('ok: todo nome da lista segue com o áudio original')


def amostra(misc, dub, pedidos):
    """nome original em inglês + 0,4 s + uma fala curta já dublada do Codsworth, para ouvir a passagem."""
    pt = next((w for w in sorted(dub.glob('robotmrhandy/falas-audio/fallout4.esm/*.wav')) if w.stat().st_size > 90000), None)
    assert pt, 'nenhuma fala cortada do Codsworth'
    nomes = {k.lower(): v for k, v in lista(misc).items()}
    originais = audios()
    saida = dub / 'nomes-amostra'
    saida.mkdir(parents=True, exist_ok=True)
    for nome in pedidos:
        for sexo in 'mf':
            base = f'{nomes[nome.lower()]}_{sexo}'
            if base not in originais:
                continue
            alvo = saida / f'{nome.lower()}-{sexo}.wav'
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'pipe:0', '-i', str(pt), '-filter_complex',
                            '[0:a]aresample=44100,apad=pad_dur=0.4[a];[1:a]aresample=44100[b];[a][b]concat=n=2:v=0:a=1',
                            '-ac', '1', str(alvo)], input=fuz.ler(originais[base].ler(f'{PASTA}{base}.fuz'))[1], check=True)
            print(alvo.relative_to(comum.RAIZ))


def main():
    sys.stdout.reconfigure(encoding='utf8')
    misc, dub = BA2(jogo.DADOS / 'Fallout4 - Misc.ba2'), comum.caminho('dublagem')
    if sys.argv[1:2] == ['--amostra']:
        amostra(misc, dub, sys.argv[2:])
    else:
        conferir(misc, dub)


if __name__ == '__main__':
    main()
