"""Junta as fichas escritas em config/fichas-lote-*.json a config/vozes.json -> personagens. Não chama API.

Uso: python pipeline/juntar_fichas.py
Só entra ficha completa (personalidade >= 80 e diferencial >= 40 caracteres, voiceName); ficha do elenco já
existente em vozes.json não é sobrescrita. O "modelo" vem do rascunho (decidido por planejar.py), não do lote.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comum  # noqa: E402
from gerar_voz import ficha_completa  # noqa: E402

CAMPOS = ['nome', 'voiceName', 'modelo', 'sexo', 'idadeAparente', 'tom', 'timbre', 'ritmo', 'personalidade', 'diferencial']


def main():
    sys.stdout.reconfigure(encoding='utf8')
    p = comum.RAIZ / 'config' / 'vozes.json'
    vozes = comum.ler_json(p)
    rasc = comum.ler_json(comum.RAIZ / 'config' / 'fichas-rascunho.json')
    novas, recusadas = 0, []
    for lote in sorted((comum.RAIZ / 'config').glob('fichas-lote-*.json')):
        for voz, f in comum.ler_json(lote).items():
            if voz in vozes.get('elenco', []):
                continue
            if not ficha_completa(f):
                recusadas.append(voz)
                continue
            f = {k: f[k] for k in CAMPOS if k in f}
            if voz in rasc:
                f['modelo'] = rasc[voz]['modelo']
            novas += voz not in vozes['personagens']
            vozes['personagens'][voz] = f
    comum.gravar_json(vozes, p)
    print(f'{novas} fichas novas; total {len(vozes["personagens"])}; recusadas: {recusadas}')


if __name__ == '__main__':
    main()
