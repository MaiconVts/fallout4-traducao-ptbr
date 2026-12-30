"""Onde está o jogo e o que ele tem. Pasta: variável FALLOUT4_DIR ou a instalação padrão da Steam. Nada é gravado lá."""
import os
from pathlib import Path

PASTA = Path(os.environ.get('FALLOUT4_DIR', 'C:/Program Files (x86)/Steam/steamapps/common/Fallout 4'))
DADOS = PASTA / 'Data'
# ordem de carga oficial; os Creation Club (.esl) não têm fala
PLUGINS = ['Fallout4.esm', 'DLCRobot.esm', 'DLCworkshop01.esm', 'DLCCoast.esm', 'DLCworkshop02.esm',
           'DLCworkshop03.esm', 'DLCNukaWorld.esm']
NOMES = {'fallout4.esm': 'jogo base', 'dlcrobot.esm': 'Automatron', 'dlcworkshop01.esm': 'Wasteland Workshop',
         'dlccoast.esm': 'Far Harbor', 'dlcworkshop02.esm': 'Contraptions Workshop',
         'dlcworkshop03.esm': 'Vault-Tec Workshop', 'dlcnukaworld.esm': 'Nuka-World'}


def pacotes_de_voz():
    return sorted(DADOS.glob('* - Voices*.ba2'))
