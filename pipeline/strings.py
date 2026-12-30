"""Leitor das tabelas de texto localizadas do Fallout 4 (.STRINGS, .DLSTRINGS, .ILSTRINGS), só biblioteca padrão.

Com a flag "localizado" no cabeçalho do plugin, os campos de texto (FULL, NAM1, DESC...) guardam um número de 4 bytes
que aponta para estas tabelas, uma por idioma, dentro do "<Jogo> - Interface.ba2" ou do "<DLC> - Main.ba2".

Uso: python pipeline/strings.py <plugin> <idioma> [id_hex]     (ex.: Fallout4.esm ptbr 000257a4)
"""
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ba2 import BA2  # noqa: E402
import jogo  # noqa: E402


def decodificar(b):
    try:
        return b.decode('utf8')
    except UnicodeDecodeError:
        return b.decode('cp1252', 'replace')


def ler_tabela(dados, com_tamanho):
    n, _ = struct.unpack_from('<II', dados, 0)
    base = 8 + n * 8
    out = {}
    for i in range(n):
        sid, desl = struct.unpack_from('<II', dados, 8 + i * 8)
        p = base + desl
        if com_tamanho:
            tam = struct.unpack_from('<I', dados, p)[0]
            out[sid] = decodificar(dados[p + 4:p + 4 + tam].rstrip(b'\0'))
        else:
            out[sid] = decodificar(dados[p:dados.index(b'\0', p)])
    return out


def tabelas(plugin, idioma):
    """Dicionário id -> texto, juntando as três tabelas do plugin no idioma pedido."""
    base = Path(plugin).stem.lower()
    pacote = jogo.DADOS / ('Fallout4 - Interface.ba2' if base == 'fallout4' else f'{Path(plugin).stem} - Main.ba2')
    b = BA2(pacote)
    out = {}
    for ext, com_tamanho in (('strings', False), ('dlstrings', True), ('ilstrings', True)):
        nome = f'strings\\{base}_{idioma}.{ext}'
        if nome in b.arquivos:
            out.update(ler_tabela(b.ler(nome), com_tamanho))
    return out


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    sys.stdout.reconfigure(encoding='utf8')
    t = tabelas(sys.argv[1], sys.argv[2])
    if len(sys.argv) > 3:
        print(t.get(int(sys.argv[3], 16), '(não achado)'))
    else:
        print(f'{len(t)} textos')


if __name__ == '__main__':
    main()
