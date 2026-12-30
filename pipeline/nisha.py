"""As 6 falas da Nisha (Nuka-World) fora da agenda (config/grupo-dlc.json): um pedido, uma vez só, e o corte.

Uso: python pipeline/nisha.py   (GASTA 1 pedido de cota; já gravado, só corta de novo, sem API)
Grava dublagem/brutos/<id>.wav e o corte-<id>.json da voz, que o fuz.py empacota como qualquer outro. Usa o fila.lock.
Ficam fora da sanidade: a fala original desses arquivos diz outra coisa.
O texto vem de dublagem/grupo-dlc-textos.json, gravado pelo grupo_dlc.py (texto do jogo não vai para o git).
"""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comum  # noqa: E402
from cortar import Ouvido, cortar  # noqa: E402
from dublar_fila import dormir, segundos_ate_cota, travar  # noqa: E402
from regravar import corpo_de, enviar  # noqa: E402

VOZ, PID = 'dlc04npcfnisha', 'dlc04npcfnisha-x01'


def main():
    sys.stdout.reconfigure(encoding='utf8')
    cfg, fx = comum.config(), comum.config('vozes.json')
    dub = comum.caminho('dublagem', cfg)
    g = comum.ler_json(comum.RAIZ / 'config' / 'grupo-dlc.json')['grupo_DLC']['Nuka-World']['api'][VOZ]
    bloco = dub / VOZ / 'bloco-extra.json'
    textos = comum.ler_json(dub / 'grupo-dlc-textos.json')
    g['falas'] = [{**f, **textos[f['som']]} for f in g['falas']]
    comum.gravar_json({'falas': g['falas']}, bloco)
    pedido = {'id': PID, 'partes': [{'voz': VOZ, 'bloco': bloco.relative_to(comum.RAIZ).as_posix()}]}
    bruto = dub / 'brutos' / f'{PID}.wav'
    trava = travar(dub / 'fila.lock')  # noqa: F841
    if not bruto.exists():
        chaves = comum.carregar_chaves()
        corpo = corpo_de(g['modelo'], fx, [(VOZ, f) for f in g['falas']])
        n = 0
        while True:
            rot, valor = chaves[n % len(chaves)]
            n += 1
            try:
                aud = enviar(corpo, valor)
                break
            except Exception as e:  # rede, HTTP ou resposta sem áudio
                erro = f'{type(e).__name__}: {e}'.replace(valor, '***')[:300]
                print(f'{rot}: {erro}', flush=True)
                if 'invalid_request' in erro or n >= 12:
                    sys.exit('não gravou; fica em inglês')
                if n % (2 * len(chaves)) == 0:
                    dormir(min(segundos_ate_cota()[0], 1800))
                else:
                    time.sleep(60)
        bruto.with_suffix('.tmp').write_bytes(aud)
        bruto.with_suffix('.tmp').replace(bruto)
    res = cortar(pedido, dub, cfg['voz']['saida_sr'], Ouvido(4, cfg.get('asr', {})), False)
    for r in res:
        print(f"{r['som']}: {r['seg']} s, acerto {r['asr']}{' REVISAR' if r['revisar'] else ''}")


if __name__ == '__main__':
    main()
