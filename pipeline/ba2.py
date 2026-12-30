"""Leitor de BA2 (BTDX, tipo GNRL) do Fallout 4, só biblioteca padrão. Abre o arquivo somente para leitura.

Uso:
  python pipeline/ba2.py listar <arquivo.ba2> [filtro]
  python pipeline/ba2.py extrair <arquivo.ba2> <pasta-destino> <filtro>
filtro = trecho do caminho interno, em minúsculas (ex.: strings\\fallout4_ptbr).
Aceita as versões 1, 7 e 8 (edição original e atualização de 2024). Texturas (DX10) não são lidas.
"""
import struct
import sys
import zlib
from pathlib import Path


class BA2:
    def __init__(self, caminho):
        self.caminho = Path(caminho)
        self.f = open(caminho, 'rb')
        magia, versao, tipo, narqs, nomes_em = struct.unpack('<4sI4sIQ', self.f.read(24))
        if magia != b'BTDX' or versao not in (1, 7, 8):
            raise ValueError(f'{caminho}: esperado BA2 v1/v7/v8, veio {magia!r} v{versao}')
        if tipo != b'GNRL':
            raise ValueError(f'{caminho}: tipo {tipo!r} não suportado (só GNRL)')
        entradas = [struct.unpack('<I4sIIQIII', self.f.read(36)) for _ in range(narqs)]
        self.f.seek(nomes_em)
        nomes = []
        for _ in range(narqs):
            n = struct.unpack('<H', self.f.read(2))[0]
            nomes.append(self.f.read(n).decode('cp1252').lower().replace('/', '\\'))
        # caminho interno -> (deslocamento, tamanho comprimido, tamanho real)
        self.arquivos = {nomes[i]: (e[4], e[5], e[6]) for i, e in enumerate(entradas)}

    def ler(self, nome):
        desloc, comp, real = self.arquivos[nome]
        self.f.seek(desloc)
        if comp:
            return zlib.decompress(self.f.read(comp))
        return self.f.read(real)

    def ler_inicio(self, nome, n):
        """Primeiros n bytes (sem descomprimir tudo quando o arquivo vem cru)."""
        desloc, comp, real = self.arquivos[nome]
        if comp:
            return self.ler(nome)[:n]
        self.f.seek(desloc)
        return self.f.read(min(n, real))


def main():
    if len(sys.argv) < 3 or sys.argv[1] not in ('listar', 'extrair'):
        sys.exit(__doc__)
    b = BA2(sys.argv[2])
    if sys.argv[1] == 'listar':
        filtro = sys.argv[3].lower() if len(sys.argv) > 3 else ''
        for n in b.arquivos:
            if filtro in n:
                print(n)
        return
    destino, filtro = Path(sys.argv[3]).resolve(), sys.argv[4].lower()
    n = 0
    for nome in b.arquivos:
        if filtro in nome:
            alvo = (destino / nome.replace('\\', '/')).resolve()
            if not alvo.is_relative_to(destino):
                sys.exit(f'caminho fora do destino: {nome}')
            alvo.parent.mkdir(parents=True, exist_ok=True)
            alvo.write_bytes(b.ler(nome))
            n += 1
    print(f'{n} arquivos em {destino}')


if __name__ == '__main__':
    main()
