"""Leitor de ESM do Fallout 3 (formato TES4, cabeçalho de 24 bytes), só biblioteca padrão. Somente leitura.

Uso: python pipeline/esm.py <arquivo.esm>      (mestres e contagem de registros por tipo)

registros(caminho, tipos) devolve Registro(tipo, formid, dial, subs):
  dial = FormID do tópico quando o registro está no grupo de filhos de um DIAL (caso dos INFO);
  subs = [(tipo, bytes)] na ordem do arquivo.
"""
import collections
import struct
import sys
import zlib
from pathlib import Path

F_COMPRIMIDO = 0x00040000
F_APAGADO = 0x00000020
Registro = collections.namedtuple('Registro', 'tipo formid flags dial subs')


def subregistros(d):
    i, n, grande = 0, len(d), None
    while i + 6 <= n:
        tipo = d[i:i + 4].decode('latin1')
        tam = struct.unpack_from('<H', d, i + 4)[0]
        i += 6
        if tipo == 'XXXX':  # o próximo subregistro tem mais de 65535 bytes
            grande = struct.unpack_from('<I', d, i)[0]
            i += tam
            continue
        if grande is not None:
            tam, grande = grande, None
        yield tipo, d[i:i + tam]
        i += tam


def texto(b):
    return b.split(b'\0')[0].decode('cp1252', 'replace')


def formid(b):
    return struct.unpack_from('<I', b)[0]


def mestres(caminho):
    with open(caminho, 'rb') as f:
        cab = f.read(24)
        if cab[:4] != b'TES4':
            raise ValueError(f'{caminho}: não é um ESM/ESP')
        dados = f.read(struct.unpack_from('<I', cab, 4)[0])
    return [texto(v) for t, v in subregistros(dados) if t == 'MAST']


def registros(caminho, tipos=None):
    with open(caminho, 'rb') as f:
        d = f.read()
    quero = {t.encode() for t in tipos} if tipos else None
    pos, n, pilha = 0, len(d), []  # pilha de (fim do grupo, FormID do DIAL ou None)
    while pos + 24 <= n:
        while pilha and pos >= pilha[-1][0]:
            pilha.pop()
        tipo = d[pos:pos + 4]
        tam, a, b = struct.unpack_from('<III', d, pos + 4)
        if tipo == b'GRUP':
            # a = rótulo, b = tipo do grupo (7 = filhos de tópico)
            pilha.append((pos + tam, a if b == 7 else None))
            pos += 24
            continue
        flags, fid = a, b
        if quero is None or tipo in quero:
            dados = d[pos + 24:pos + 24 + tam]
            if flags & F_COMPRIMIDO:
                dados = zlib.decompress(dados[4:])
            yield Registro(tipo.decode('latin1'), fid, flags, pilha[-1][1] if pilha else None, list(subregistros(dados)))
        pos += 24 + tam


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    arq = Path(sys.argv[1])
    print('mestres:', mestres(arq) or '-')
    c = collections.Counter(r.tipo for r in registros(arq))
    print(', '.join(f'{t} {n}' for t, n in c.most_common()))


if __name__ == '__main__':
    main()
