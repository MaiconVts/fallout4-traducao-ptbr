"""Instala e desinstala a dublagem no Fallout 4 como arquivos soltos. Sem --executar só mostra o que faria.

Uso:
  python pipeline/instalar.py instalar [--executar]      copia os .fuz de dublagem/fuz/Data e liga os arquivos soltos
  python pipeline/instalar.py desinstalar [--executar]   volta ao estado de antes da primeira instalação
  python pipeline/instalar.py situacao
  [--jogo pasta] [--ini pasta do Fallout4Custom.ini]     padrão: FALLOUT4_DIR e Documentos/My Games/Fallout4
- o que é tocado: Data/Sound/Voice/<plugin>/<voz>/<nome>.fuz (os .ba2 do jogo não mudam) e, no Fallout4Custom.ini,
  [Archive] bInvalidateOlderFiles=1 e sResourceDataDirsFinal= (sem isso o jogo pode ignorar arquivo solto);
- backup/mod-voz/ guarda o manifesto, os arquivos que já existiam e o ini original. O manifesto é gravado antes
  de qualquer cópia: instalação interrompida também se desfaz. Apagar essa pasta impede a volta automática;
- instalar de novo acrescenta as falas novas e tira as que saíram do pacote, sem perder o original guardado;
- arquivo que outro programa mudou depois da instalação não é apagado nem sobrescrito na desinstalação: é avisado.
"""
import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comum  # noqa: E402
import jogo  # noqa: E402

CHAVES = {'binvalidateolderfiles': 'bInvalidateOlderFiles=1', 'sresourcedatadirsfinal': 'sResourceDataDirsFinal='}
INI = 'Fallout4Custom.ini'


def documentos():
    """Pasta Documentos de verdade (pode estar no OneDrive)."""
    if os.name == 'nt':
        import ctypes
        buf = ctypes.create_unicode_buffer(260)
        if ctypes.windll.shell32.SHGetFolderPathW(None, 5, None, 0, buf) == 0:
            return Path(buf.value)
    return Path.home() / 'Documents'


def sha(caminho):
    with open(caminho, 'rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def sha_dados(dados):
    return hashlib.sha256(dados).hexdigest()


def chave_da_linha(linha):
    return linha.split('=', 1)[0].strip().lower() if '=' in linha else None


def ajustar_ini(dados, valores):
    """Põe em [Archive] as linhas `valores` ({chave: linha ou None para tirar}), sem mexer no resto."""
    cod = 'utf-16' if dados[:2] in (b'\xff\xfe', b'\xfe\xff') else 'utf-8-sig' if dados[:3] == b'\xef\xbb\xbf' else 'cp1252'
    texto = dados.decode(cod)
    fim = '\r\n' if '\r\n' in texto or not texto else '\n'
    linhas = texto.splitlines()
    ini = next((i for i, l in enumerate(linhas) if l.strip().lower() == '[archive]'), None)
    if ini is None:
        if not any(valores.values()):
            return dados
        linhas += ['[Archive]']
        ini = len(linhas) - 1
    f = next((i for i in range(ini + 1, len(linhas)) if linhas[i].strip().startswith('[')), len(linhas))
    corpo, falta = [], dict(valores)
    for l in linhas[ini + 1:f]:
        k = chave_da_linha(l)
        if k not in valores:
            corpo.append(l)
        elif k in falta:  # repetida: fica só uma
            novo = falta.pop(k)
            if novo is not None:
                corpo.append(novo)
    corpo = [v for v in falta.values() if v is not None] + corpo
    linhas[ini + 1:f] = corpo
    return (fim.join(linhas) + fim).encode(cod)


def linhas_archive(dados):
    """{chave: linha} das CHAVES presentes em [Archive]."""
    cod = 'utf-16' if dados[:2] in (b'\xff\xfe', b'\xfe\xff') else 'utf-8-sig' if dados[:3] == b'\xef\xbb\xbf' else 'cp1252'
    out, secao = {}, ''
    for l in dados.decode(cod).splitlines():
        if l.strip().startswith('['):
            secao = l.strip().lower()
        elif secao == '[archive]' and chave_da_linha(l) in CHAVES:
            out[chave_da_linha(l)] = l
    return out


class Mod:
    def __init__(self, pasta_jogo, pasta_ini, origem, guarda):
        self.jogo, self.pasta_ini = Path(pasta_jogo).resolve(), Path(pasta_ini).resolve()
        self.origem, self.guarda = Path(origem), Path(guarda)
        self.arq = self.guarda / 'manifesto.json'
        self.m = comum.ler_json(self.arq) if self.arq.exists() else None
        if self.m and (self.m['jogo'], self.m['pasta_ini']) != (str(self.jogo), str(self.pasta_ini)):
            sys.exit(f"há uma instalação registrada em {self.m['jogo']}: desinstale de lá antes (ou use --jogo/--ini)")

    def salvar(self):
        self.guarda.mkdir(parents=True, exist_ok=True)
        tmp = self.arq.with_suffix('.tmp')
        tmp.write_text(json.dumps(self.m, ensure_ascii=False), encoding='utf8')
        os.replace(tmp, self.arq)

    def criar_pasta(self, pasta):
        """mkdir anotando o que não existia, para a desinstalação tirar só o que foi criado aqui."""
        novas = []
        p = pasta
        while not p.exists():
            novas.append(str(p))
            p = p.parent
        if novas:
            self.m['pastas'] += [x for x in reversed(novas) if x not in self.m['pastas']]
            self.salvar()
            pasta.mkdir(parents=True)

    def instalar(self, executar):
        if not (self.jogo / 'Fallout4.exe').exists():
            sys.exit(f'Fallout4.exe não está em {self.jogo}')
        fontes = {p.relative_to(self.origem).as_posix().lower(): p for p in self.origem.glob('Sound/Voice/*/*/*.fuz')}
        if not fontes:
            sys.exit(f'nada em {self.origem} (rode python pipeline/fuz.py empacotar)')
        antes = self.m['arquivos'] if self.m else {}
        dados = self.jogo / 'Data'
        novos, existentes, sairam = [], [], [r for r in antes if r not in fontes]
        no_disco = {}  # o que está de fato no jogo: vira o sha_ant de uma atualização
        for rel, p in fontes.items():
            h = sha(p)
            alvo = dados / rel
            if alvo.exists():
                atual = sha(alvo)
                no_disco[rel] = atual
                if atual == h and rel in antes:
                    continue
                if rel not in antes:
                    existentes.append(rel)
                elif atual not in (antes[rel]['sha'], antes[rel].get('sha_ant')):
                    print(f'aviso: mudado por fora, fica como está: {rel}')
                    continue
            novos.append((rel, p, h))
        ini = self.pasta_ini / INI
        ini_antes = ini.read_bytes() if ini.exists() else b''
        ini_depois = ajustar_ini(ini_antes, CHAVES)
        muda_ini = ini_depois != ini_antes
        print(f'jogo: {self.jogo}\n{len(novos)} .fuz a copiar ({len(existentes)} já existiam e vão para o backup), '
              f'{len(sairam)} a retirar; ini {"a alterar" if muda_ini else "já pronto"}: {ini}')
        if not executar:
            print('simulação: nada foi mudado (use --executar)')
            return
        if not self.m:
            self.m = {'jogo': str(self.jogo), 'pasta_ini': str(self.pasta_ini), 'arquivos': {}, 'pastas': [], 'ini': None}
            self.salvar()
        # 1) guarda o que já existe e registra tudo; 2) só então escreve no jogo
        for rel in existentes:
            copia = self.guarda / 'originais' / rel
            copia.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(dados / rel, copia)
        for rel, _, h in novos:
            reg = self.m['arquivos'].get(rel)
            if reg:
                reg['sha_ant'], reg['sha'] = no_disco.get(rel, reg['sha']), h
            else:
                self.m['arquivos'][rel] = {'sha': h, 'havia': rel in existentes}
        self.salvar()
        for rel, p, _ in novos:
            self.criar_pasta((dados / rel).parent)
            tmp = dados / (rel + '.tmp')  # cópia interrompida nunca deixa .fuz pela metade
            shutil.copyfile(p, tmp)
            os.replace(tmp, dados / rel)
        for rel in sairam:
            if self.retirar(rel):
                del self.m['arquivos'][rel]
        self.salvar()
        if muda_ini:
            self.gravar_ini(ini, ini_antes, ini_depois)
        print('instalado')

    def gravar_ini(self, ini, antes, depois):
        if self.m['ini'] is None:
            self.guarda.mkdir(parents=True, exist_ok=True)
            havia = ini.exists()
            if havia:
                (self.guarda / 'ini-original').write_bytes(antes)
            self.m['ini'] = {'havia': havia, 'sha': sha_dados(depois)}
        else:
            if sha_dados(antes) != self.m['ini']['sha']:  # mudou por fora: na volta, mexe só nas duas chaves
                self.m['ini']['mudado'] = True
            self.m['ini']['sha'] = sha_dados(depois)
        self.salvar()
        self.criar_pasta(ini.parent)
        ini.write_bytes(depois)

    def retirar(self, rel):
        """Desfaz um arquivo. False se outro programa o mudou (fica no lugar)."""
        alvo, reg = self.jogo / 'Data' / rel, self.m['arquivos'][rel]
        copia = self.guarda / 'originais' / rel
        if alvo.exists():
            atual = sha(alvo)
            if reg['havia'] and atual == sha(copia):
                return True
            if atual not in (reg['sha'], reg.get('sha_ant')):
                print(f'aviso: mudado por fora, fica como está: {rel}')
                return False
        if reg['havia']:
            alvo.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(copia, alvo)
        else:
            alvo.unlink(missing_ok=True)
        return True

    def desfazer_ini(self):
        reg = self.m['ini']
        if reg is None:
            return
        ini = self.pasta_ini / INI
        original = (self.guarda / 'ini-original').read_bytes() if reg['havia'] else b''
        if ini.exists() and (reg.get('mudado') or sha(ini) != reg['sha']) and ini.read_bytes() != original:
            velhas = linhas_archive(original)
            ini.write_bytes(ajustar_ini(ini.read_bytes(), {k: velhas.get(k) for k in CHAVES}))
            print(f'aviso: o {INI} mudou depois da instalação; só as duas chaves voltaram, o resto ficou')
        elif reg['havia']:
            ini.write_bytes(original)
        else:
            ini.unlink(missing_ok=True)

    def desinstalar(self, executar):
        if not self.m:
            print('nada instalado por este script')
            return
        havia = sum(r['havia'] for r in self.m['arquivos'].values())
        print(f"jogo: {self.jogo}\n{len(self.m['arquivos'])} .fuz a desfazer ({havia} voltam do backup); "
              f"ini {'a restaurar' if self.m['ini'] else 'não foi tocado'}")
        if not executar:
            print('simulação: nada foi mudado (use --executar)')
            return
        ficaram = [r for r in self.m['arquivos'] if not self.retirar(r)]
        self.desfazer_ini()
        for p in sorted(self.m['pastas'], key=len, reverse=True):
            p = Path(p)
            if p.is_dir() and not any(p.iterdir()):
                p.rmdir()
        if ficaram:  # guarda o manifesto e os originais para o dono resolver à mão
            n = 1
            while (fim := self.guarda.with_name(f'{self.guarda.name}-desfeito-{n}')).exists():
                n += 1
            self.guarda.rename(fim)
            print(f'{len(ficaram)} arquivos ficaram; backup e manifesto em {fim}')
        else:  # tira só o que este script criou
            shutil.rmtree(self.guarda / 'originais', ignore_errors=True)
            (self.guarda / 'ini-original').unlink(missing_ok=True)
            self.arq.unlink()
            if not any(self.guarda.iterdir()):
                self.guarda.rmdir()
            print('desinstalado: tudo como antes')


def jogo_aberto():
    if os.name != 'nt':
        return False
    r = subprocess.run(['tasklist', '/FI', 'IMAGENAME eq Fallout4.exe'], capture_output=True)
    return b'Fallout4.exe' in r.stdout


def main(argv=None):
    sys.stdout.reconfigure(encoding='utf8')
    ap = argparse.ArgumentParser(allow_abbrev=False)
    ap.add_argument('acao', choices=['instalar', 'desinstalar', 'situacao'])
    ap.add_argument('--executar', action='store_true')
    ap.add_argument('--jogo', default=jogo.PASTA)
    ap.add_argument('--ini', default=None)
    ap.add_argument('--origem', default=None, help=argparse.SUPPRESS)
    ap.add_argument('--guarda', default=None, help=argparse.SUPPRESS)
    a = ap.parse_args(argv)
    mod = Mod(a.jogo, a.ini or documentos() / 'My Games' / 'Fallout4',
              a.origem or comum.caminho('dublagem') / 'fuz' / 'Data', a.guarda or comum.RAIZ / 'backup' / 'mod-voz')
    if a.acao == 'situacao':
        print(f"instalados: {len(mod.m['arquivos'])} .fuz em {mod.jogo}" if mod.m else 'nada instalado por este script')
        return
    if a.executar and jogo_aberto():
        sys.exit('feche o Fallout 4 antes')
    getattr(mod, a.acao)(a.executar)


if __name__ == '__main__':
    main()
