"""Monta pacote/Data a partir de dublagem/fuz/Data e escreve a lista que o instalador lê. Não toca no jogo.

Uso: python pipeline/empacotar.py [--origem pasta/Data] [--pacote pasta]   (opções só para testes)
- pacote/Data: os mesmos .fuz, por hardlink quando dá (não dobra o disco); é refeito do zero a cada vez;
- pacote/arquivos.tsv: sha256, tamanho e caminho de cada fala. É o que o instalador confere antes de copiar.
Rode depois de fuz.py empacotar e conferir, com a fila parada: os .fuz não podem mudar durante o empacotamento.
"""
import argparse
import hashlib
import os
import shutil
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comum  # noqa: E402


def montar_pasta(origem, pacote):
    """pacote/Data = cópia (hardlink) dos .fuz. Devolve [(caminho relativo, arquivo)] em ordem."""
    fontes = sorted(origem.glob('Sound/Voice/*/*/*.fuz'))
    if not fontes:
        sys.exit(f'nada em {origem} (rode python pipeline/fuz.py empacotar)')
    destino = pacote / 'Data'
    if destino.resolve() == origem.resolve():
        sys.exit('origem e destino são a mesma pasta')
    shutil.rmtree(destino, ignore_errors=True)
    criadas, out = set(), []
    for f in fontes:
        rel = f.relative_to(origem)
        d = destino / rel
        if d.parent not in criadas:
            d.parent.mkdir(parents=True, exist_ok=True)
            criadas.add(d.parent)
        try:
            os.link(f, d)
        except OSError:  # outro disco ou sistema sem hardlink
            shutil.copyfile(f, d)
        out.append(('Data/' + rel.as_posix(), d))
    return out


def sha(p):
    with open(p, 'rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def main(argv=None):
    sys.stdout.reconfigure(encoding='utf8')
    ap = argparse.ArgumentParser(allow_abbrev=False)
    ap.add_argument('--origem', type=Path, default=None, help=argparse.SUPPRESS)
    ap.add_argument('--pacote', type=Path, default=comum.RAIZ / 'pacote', help=argparse.SUPPRESS)
    a = ap.parse_args(argv)
    origem = a.origem or comum.caminho('dublagem') / 'fuz' / 'Data'

    arquivos = montar_pasta(origem, a.pacote)
    tamanhos = [p.stat().st_size for _, p in arquivos]
    with ThreadPoolExecutor(8) as ex:
        somas = list(ex.map(sha, [p for _, p in arquivos]))
    with open(a.pacote / 'arquivos.tsv', 'w', encoding='utf8', newline='\n') as f:
        f.write(f'# sha256\tbytes\tcaminho ({len(arquivos)} arquivos)\n')
        f.writelines(f'{h}\t{t}\t{rel}\n' for h, t, (rel, _) in zip(somas, tamanhos, arquivos))
    print(f'{len(arquivos)} arquivos, {sum(tamanhos) / 1e9:.2f} GB em {a.pacote / "Data"}')


if __name__ == '__main__':
    main()
