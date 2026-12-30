"""Corta os brutos gravados em um WAV por fala (por ASR) e confere. Não chama a API do Gemini: trabalha sobre o que já existe.

Uso: python pipeline/cortar.py [--so id1,id2] [--limite N] [--auditar] [--refazer] [--threads 4] [--gpu]
- entra: dublagem/brutos/<id>.wav dos pedidos ok/suspeito da agenda (bruto + lista de falas na mesma ordem);
- ASR (faster-whisper, config "asr", CPU) com tempo por palavra, guardado em brutos/<id>.asr.json; trechos com voz que o
  ASR pulou são retranscritos; o corte é no ponto de menor energia entre falas;
- sai: dublagem/<voz>/falas-audio/<plugin>/<arquivo>.wav e dublagem/<voz>/corte-<id>.json (acerto e faltas por fala);
- --auditar: retranscreve cada fala isolada e marca negação sumida ou 3+ palavras faltando (lento, mais confiável);
- já cortado é pulado (--refazer corta de novo, reaproveitando o ASR). Requer numpy, ffmpeg e faster-whisper.

--gpu: as chaves de config "asr.gpu" valem por cima de "asr" (openai-whisper no PyTorch ROCm; rodar com o Python de
.venv-asr). Só usa a placa com a trava ~/gpu.lock e a solta a cada "soltar_min" minutos (descarregando o modelo).
Um arquivo dublagem/cortar.parar encerra entre dois pedidos; 3 falhas seguidas também encerram.
"""
import argparse
import os
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comum  # noqa: E402
from audio import buracos, cortes, gravar_wav, ler_wav, preparar_trecho  # noqa: E402

U = ['zero', 'um', 'dois', 'três', 'quatro', 'cinco', 'seis', 'sete', 'oito', 'nove', 'dez', 'onze', 'doze', 'treze',
     'catorze', 'quinze', 'dezesseis', 'dezessete', 'dezoito', 'dezenove']
D = ['', '', 'vinte', 'trinta', 'quarenta', 'cinquenta', 'sessenta', 'setenta', 'oitenta', 'noventa']
C = ['', 'cento', 'duzentos', 'trezentos', 'quatrocentos', 'quinhentos', 'seiscentos', 'setecentos', 'oitocentos', 'novecentos']


def extenso(n):
    if n < 20:
        return U[n]
    if n < 100:
        return D[n // 10] + ('' if n % 10 == 0 else ' e ' + U[n % 10])
    if n == 100:
        return 'cem'
    if n < 1000:
        return C[n // 100] + ('' if n % 100 == 0 else ' e ' + extenso(n % 100))
    if n < 1_000_000:
        m, r = divmod(n, 1000)
        cab = 'mil' if m == 1 else extenso(m) + ' mil'
        return cab if r == 0 else cab + (' e ' if r < 100 or r % 100 == 0 else ' ') + extenso(r)
    return str(n)


REDUCOES = {'pra': 'para', 'pras': 'para as', 'pro': 'para o', 'pros': 'para os', 'tô': 'estou', 'tá': 'está',
            'tava': 'estava', 'tavam': 'estavam', 'tamos': 'estamos', 'cê': 'você', 'cês': 'vocês'}
RE_REDUCAO = re.compile(r'(?i)\b(' + '|'.join(REDUCOES) + r')\b')


def numeros(t):
    """Iguala texto e ASR: algarismos por extenso ("5" = "cinco") e reduções por inteiro ("tô" = "estou"), para a
    palavra reduzida não sobrar na fala vizinha no corte."""
    t = RE_REDUCAO.sub(lambda m: REDUCOES[m.group().lower()], t)
    return re.sub(r'\d+', lambda m: f' {extenso(int(m.group()))} ', t)


def falas_do_pedido(p):
    out = []
    for x in p['partes']:
        fl = comum.ler_json(comum.RAIZ / x['bloco'])['falas'][x.get('inicio', 0):x.get('fim')]
        out += [dict(f, voz=x['voz']) for f in fl]
    return out


def arquivo_da_fala(dub, f):
    """dublagem/<voz>/falas-audio/<plugin>/<nome>.wav (som = "plugin\\voz\\arquivo.fuz")."""
    plugin, *_, nome = f['som'].split('\\')
    return dub / f['voz'] / 'falas-audio' / plugin / (Path(nome).stem + '.wav')


class TravaGPU:
    """~/gpu.lock: diretório criado por mkdir (atômico), o mesmo combinado dos outros trabalhos de GPU da máquina."""

    def __init__(self):
        self.pasta = Path.home() / 'gpu.lock'
        self.minha = False

    def pegar(self):
        while not self.minha:
            try:
                self.pasta.mkdir()
                self.minha = True
            except FileExistsError:
                time.sleep(30)

    def soltar(self):
        if self.minha:
            self.minha = False
            self.pasta.rmdir()


class Ouvido:
    """ASR da config "asr": motor "faster-whisper" (padrão) ou "openai-whisper" (PyTorch, roda na GPU AMD por ROCm)."""

    def __init__(self, threads, cfg=None):
        self.c = cfg or comum.config().get('asr', {})
        self.idioma = self.c.get('idioma', 'pt')
        self.torch = self.c.get('motor') == 'openai-whisper'
        self.gpu = self.c.get('dispositivo', 'cpu') != 'cpu'
        self.threads = threads
        self.m = None

    def carregar(self):
        if self.m is not None:
            return
        nome, disp = self.c.get('modelo', 'medium'), self.c.get('dispositivo', 'cpu')
        if not self.torch:
            from faster_whisper import WhisperModel
            self.m = WhisperModel(nome, device=disp, compute_type=self.c.get('compute', 'int8'), cpu_threads=self.threads)
            return
        if self.gpu:  # na ROCm/Windows o índice 0 é a GPU integrada; precisa valer antes de importar o torch
            os.environ.setdefault('HIP_VISIBLE_DEVICES', str(self.c.get('indice', 1)))
        import torch
        import whisper
        torch.set_num_threads(self.threads)
        if self.gpu:  # os backends flash e mem-efficient da SDPA dão erro na ROCm/Windows
            torch.backends.cuda.enable_flash_sdp(False)
            torch.backends.cuda.enable_mem_efficient_sdp(False)
        self.m = whisper.load_model(nome, device=disp)

    def descarregar(self):
        self.m = None
        if self.torch and self.gpu and 'torch' in sys.modules:
            sys.modules['torch'].cuda.empty_cache()

    def palavras(self, x, sr, desloc=0.0):
        """[[palavra, ini, fim]] de amostras int16; reamostra para os 16 kHz do Whisper."""
        self.carregar()
        y = np.interp(np.arange(0, len(x), sr / 16000), np.arange(len(x)), x).astype(np.float32) / 32768
        opc = dict(language=self.idioma, word_timestamps=True, beam_size=5, condition_on_previous_text=False)
        if self.torch:
            segs = self.m.transcribe(y, best_of=5, fp16=self.gpu, verbose=None, **opc)['segments']
            return [[w['word'], round(float(w['start']) + desloc, 2), round(float(w['end']) + desloc, 2)]
                    for s in segs for w in s.get('words', [])]
        segs, _ = self.m.transcribe(y, vad_filter=False, **opc)
        return [[w.word, round(w.start + desloc, 2), round(w.end + desloc, 2)] for s in segs for w in s.words]

    def arquivo(self, x, sr):
        A = self.palavras(x, sr)
        for a, b in buracos(x, sr, A):
            ini = max(a - 1.0, 0)
            novas = [w for w in self.palavras(x[int(ini * sr):int((b + 1.0) * sr)], sr, ini) if w[1] >= a - 0.05 and w[2] <= b + 0.05]
            A = sorted(A + novas, key=lambda w: w[1])
        return A


def cortar(pedido, dub, sr_dest, ouvido, auditar):
    bruto = dub / 'brutos' / f"{pedido['id']}.wav"
    x, sr = ler_wav(bruto)
    cache = bruto.with_suffix('.asr.json')
    if cache.exists() and cache.stat().st_mtime >= bruto.stat().st_mtime:
        asr = comum.ler_json(cache)
    else:
        asr = ouvido.arquivo(x, sr)
        comum.gravar_json(asr, cache)
    falas = falas_do_pedido(pedido)
    A, first, last, acerto, falt = comum.alinhar([[numeros(w), a, b] for w, a, b in asr],
                                                [(f['som'], numeros(f['texto'])) for f in falas])
    cut = cortes(x, sr, A, first, last)
    res = []
    with ThreadPoolExecutor(8) as ex:  # cada reamostragem é um ffmpeg; em paralelo para não dominar o tempo
        pcs = list(ex.map(lambda i: preparar_trecho(x[int(cut[i] * sr):int(cut[i + 1] * sr)], sr, sr_dest),
                          range(len(falas))))
    for i, f in enumerate(falas):
        pc = pcs[i]
        destino = arquivo_da_fala(dub, f)
        destino.parent.mkdir(parents=True, exist_ok=True)
        gravar_wav(destino, pc, sr_dest)
        r = {'som': f['som'], 'voz': f['voz'], 'ini': round(cut[i], 2), 'fim': round(cut[i + 1], 2),
             'seg': round(len(pc) / sr_dest, 2), 'asr': round(float(acerto[i]), 2), 'faltando': falt[i]}
        ruim = acerto[i] < 0.6 or comum.suspeita(falt[i])
        if auditar:  # só a fala isolada mostra o "não" que sumiu dentro de um arquivo longo com acerto alto
            ouviu = ' '.join(w[0].strip() for w in ouvido.palavras(pc, sr_dest)) if len(pc) else ''
            _, _, _, ac, fa = comum.alinhar([[numeros(ouviu), 0, 0]], [(f['som'], numeros(f['texto']))])
            r.update(auditoria=round(float(ac[0]), 2), ouvido=ouviu, faltando=fa[0])
            ruim = comum.suspeita(fa[0])
        r['revisar'] = bool(ruim)
        res.append(r)
    for voz in {f['voz'] for f in falas}:
        comum.gravar_json([r for r in res if r['voz'] == voz], dub / voz / f"corte-{pedido['id']}.json")
    return res


def main(argv=None):
    sys.stdout.reconfigure(encoding='utf8')
    ap = argparse.ArgumentParser(allow_abbrev=False)
    ap.add_argument('--so', metavar='IDS'); ap.add_argument('--limite', type=int); ap.add_argument('--auditar', action='store_true')
    ap.add_argument('--refazer', action='store_true'); ap.add_argument('--threads', type=int, default=4)
    ap.add_argument('--gpu', action='store_true')
    a = ap.parse_args(argv)
    cfg = comum.config()
    dub = comum.caminho('dublagem', cfg)
    estado = comum.ler_json(dub / 'fila-estado.json')
    feitos = [p for p in comum.ler_json(comum.RAIZ / 'config' / 'agenda.json')['pedidos']
              if estado.get(p['id'], {}).get('status') in ('ok', 'suspeito') and (dub / 'brutos' / f"{p['id']}.wav").exists()]
    if a.so:
        ids = set(a.so.split(','))
        feitos = [p for p in feitos if p['id'] in ids]
    if not a.refazer:
        feitos = [p for p in feitos if not all((dub / x['voz'] / f"corte-{p['id']}.json").exists() for x in p['partes'])]
    asr = dict(cfg.get('asr', {}))
    if a.gpu:
        asr.update(asr.get('gpu', {}))
    ouvido = Ouvido(a.threads, asr)
    trava = TravaGPU() if ouvido.gpu else None
    soltar_s = 60 * asr.get('soltar_min', 20)
    parar = dub / 'cortar.parar'
    lote = falhas = 0
    fila = feitos[:a.limite]
    print(f'{len(fila)} pedidos a cortar', flush=True)
    try:
        for n, p in enumerate(fila, 1):
            if parar.exists():
                print(f'{parar.name} presente: encerrando', flush=True)
                break
            if trava and trava.minha and time.time() - lote > soltar_s:
                ouvido.descarregar()
                trava.soltar()
                time.sleep(90)  # mais que os 30 s de espera de quem quer a placa
            if trava and not trava.minha:
                trava.pegar()
                lote = time.time()
            t = time.time()
            try:
                res = cortar(p, dub, cfg['voz']['saida_sr'], ouvido, a.auditar)
            except Exception as e:
                falhas += 1
                print(f"ERRO {p['id']}: {type(e).__name__}: {e}", flush=True)
                if falhas >= 3:
                    sys.exit('3 falhas seguidas: encerrando')
                continue
            falhas = 0
            ruins = [r for r in res if r['revisar']]
            print(f"[{n}/{len(fila)}] {p['id']}: {len(res)} falas, acerto médio {np.mean([r['asr'] for r in res]):.2f}, "
                  f"{len(ruins)} a revisar ({time.time() - t:.0f} s)", flush=True)
        print('fim', flush=True)
    finally:
        if trava:
            trava.soltar()


if __name__ == '__main__':
    main()
