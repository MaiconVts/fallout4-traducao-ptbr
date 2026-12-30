"""Mapeia toda a fala do Fallout 4 (jogo base e DLCs). Só biblioteca padrão; não altera o jogo.

Uso: python pipeline/mapear.py        (pasta do jogo: variável FALLOUT4_DIR ou a instalação padrão da Steam)

Saídas (em extraido/mapa/, fora do Git: contêm texto do jogo):
  falas.tsv    um registro por .fuz: plugin, voz, missão, subtipo do tópico, FormID, parte, segundos, palavras,
               emoção, nota de direção do roteiro, quem fala, texto em inglês e texto oficial em PT-BR
  atores.tsv   cada NPC/ativador falante: plugin, FormID, EDID, nome EN/PT, sexo, raça, voz
  mapa.json    agregados (usados por pipeline/personagens.py)
"""
import collections
import csv
import json
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import esm  # noqa: E402
import jogo  # noqa: E402
import strings  # noqa: E402
from ba2 import BA2  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
SAIDA = RAIZ / 'extraido' / 'mapa'
RE_VOZ = re.compile(r'^sound\\voice\\([^\\]+)\\([^\\]+)\\([0-9a-f]{8})_(\d+)\.fuz$')
RE_PALAVRA = re.compile(r"[^\W_]+(?:['’-][^\W_]+)*")
GET_IS_ID = 72
FEMEA = 0x1
TRACOS = 0x1  # flag de modelo "Traits": a voz vem do modelo


def palavras(t):
    """Palavras faladas: ignora marcações {..}, <..>, (..), [..] e efeitos *..* (grunhido, rosnado)."""
    return len(RE_PALAVRA.findall(re.sub(r"\{[^}]*\}|<[^>]*>|\([^)]*\)|\[[^\]]*\]|\*[^*]*\*", " ", t)))


def limpo(t):
    return t.replace('\r', ' ').replace('\n', ' ').replace('\t', ' ').strip()


def segundos_fuz(d):
    """Duração do xWMA dentro do .fuz: último valor da tabela dpds / bytes de PCM por segundo."""
    if d[:4] != b'FUZE':
        return 0.0
    x = d[12 + struct.unpack_from('<I', d, 8)[0]:]
    if x[:4] != b'RIFF':
        return 0.0
    i, taxa, canais, total, media, dados = 12, 0, 1, 0, 0, 0
    while i + 8 <= len(x):
        cid, tam = x[i:i + 4], struct.unpack_from('<I', x, i + 4)[0]
        if cid == b'fmt ':
            _, canais, taxa, media = struct.unpack_from('<HHII', x, i + 8)
        elif cid == b'dpds' and tam >= 4:
            total = struct.unpack_from('<I', x, i + 8 + tam - 4)[0]
        elif cid == b'data':
            dados = tam
        i += 8 + tam + (tam & 1)
    if total and taxa:
        return total / (taxa * canais * 2)
    return dados / media if media else 0.0


def ler_plugins():
    """FormIDs viram (plugin de origem, 24 bits), para valer entre plugins."""
    infos, topicos, missoes, vozes, atores, listas, palavras_chave, racas = {}, {}, {}, {}, {}, {}, {}, {}
    for plugin in jogo.PLUGINS:
        arq = jogo.DADOS / plugin
        origem = [m.lower() for m in esm.mestres(arq)] + [plugin.lower()]
        en, pt = strings.tabelas(plugin, 'en'), strings.tabelas(plugin, 'ptbr')
        print(f'{plugin}: {len(en)} textos EN, {len(pt)} PT-BR', flush=True)

        def gid(f):
            return origem[min(f >> 24, len(origem) - 1)], f & 0xFFFFFF

        def lstr(v):
            sid = esm.formid(v) if len(v) >= 4 else 0
            return limpo(en.get(sid, '')), limpo(pt.get(sid, ''))

        for r in esm.registros(arq, ['INFO', 'DIAL', 'QUST', 'VTYP', 'NPC_', 'TACT', 'LVLN', 'KYWD', 'RACE']):
            s = {}
            for t, v in r.subs:
                s.setdefault(t, v)
            chave = gid(r.formid)
            edid = esm.texto(s.get('EDID', b''))
            if r.tipo == 'INFO':
                respostas, atual, falantes = {}, None, set()
                for t, v in r.subs:
                    if t == 'TRDA':
                        atual = {'emocao': gid(esm.formid(v)) if esm.formid(v) != 0xFFFFFFFF else None, 'nota': ''}
                        respostas[v[4]] = atual
                    elif t == 'NAM1' and atual is not None:
                        atual['en'], atual['pt'] = lstr(v)
                    elif t == 'NAM2' and atual is not None:
                        atual['nota'] = limpo(esm.texto(v))
                    elif (t == 'CTDA' and len(v) >= 24 and struct.unpack_from('<H', v, 8)[0] == GET_IS_ID
                          and v[0] >> 5 == 0 and struct.unpack_from('<f', v, 4)[0] == 1.0
                          and struct.unpack_from('<I', v, 20)[0] == 0):
                        # GetIsID(X) == 1 sobre quem fala (subject), não sobre o alvo ou um apelido
                        falantes.add(gid(struct.unpack_from('<I', v, 12)[0]))
                if 'ANAM' in s:
                    falantes = {gid(esm.formid(s['ANAM']))}
                infos[(plugin.lower(), chave[1], chave[0])] = {
                    'respostas': respostas, 'dial': gid(r.dial) if r.dial else None, 'falantes': falantes}
            elif r.tipo == 'DIAL':
                anterior = topicos.get(chave, {})
                topicos[chave] = {
                    'missao': gid(esm.formid(s['QNAM'])) if 'QNAM' in s else anterior.get('missao'),
                    'subtipo': esm.texto(s['SNAM'][:4]) if 'SNAM' in s else anterior.get('subtipo', '')}
            elif r.tipo == 'QUST':
                nome = lstr(s['FULL']) if 'FULL' in s else ('', '')
                missoes[chave] = {'edid': edid or missoes.get(chave, {}).get('edid', ''), 'pt': nome[1]}
            elif r.tipo == 'VTYP':
                vozes[chave] = edid.lower()
            elif r.tipo == 'KYWD':
                palavras_chave[chave] = edid
            elif r.tipo == 'RACE':
                racas[chave] = edid
            elif r.tipo in ('NPC_', 'TACT'):
                campo_voz = 'VNAM' if r.tipo == 'TACT' else 'VTCK'
                acbs = s.get('ACBS', b'')
                flags = struct.unpack_from('<I', acbs, 0)[0] if len(acbs) >= 4 else 0
                modelo_flags = struct.unpack_from('<H', acbs, 14)[0] if len(acbs) >= 16 else 0
                nome = lstr(s['FULL']) if 'FULL' in s else ('', '')
                atores[chave] = {
                    'tipo': r.tipo, 'plugin': plugin, 'formid': f'{r.formid:08x}', 'edid': edid,
                    'en': nome[0], 'pt': nome[1], 'femea': bool(flags & FEMEA) if r.tipo == 'NPC_' else None,
                    'raca': gid(esm.formid(s['RNAM'])) if 'RNAM' in s else None,
                    'voz': gid(esm.formid(s[campo_voz])) if campo_voz in s else None,
                    'modelo': gid(esm.formid(s['TPLT'])) if 'TPLT' in s and (modelo_flags & TRACOS or campo_voz not in s) else None}
            elif r.tipo == 'LVLN':
                listas[chave] = [gid(esm.formid(v[4:8])) for t, v in r.subs if t == 'LVLO' and len(v) >= 8]
    return infos, topicos, missoes, vozes, atores, listas, palavras_chave, racas


def resolver(chave, atores, listas, campo, visto=None):
    """Segue modelos e listas niveladas até achar o campo (voz, sexo, raça)."""
    visto = visto or set()
    if chave in visto:
        return set()
    visto.add(chave)
    if chave in listas:
        return set().union(set(), *(resolver(c, atores, listas, campo, visto) for c in listas[chave]))
    a = atores.get(chave)
    if not a:
        return set()
    if a['modelo'] and (campo == 'voz' or a[campo] is None):
        r = resolver(a['modelo'], atores, listas, campo, visto)
        if r:
            return r
    return {a[campo]} if a[campo] is not None else set()


def main():
    sys.stdout.reconfigure(encoding='utf8')
    SAIDA.mkdir(parents=True, exist_ok=True)
    infos, topicos, missoes, vozes, atores, listas, palavras_chave, racas = ler_plugins()
    por_info = collections.defaultdict(list)  # (plugin, 24 bits) -> registros; o próprio plugin primeiro
    for (plugin, baixo, origem), i in infos.items():
        por_info[(plugin, baixo)].insert(0 if plugin == origem else 99, i)

    def nome_ator(c):
        a = atores.get(c)
        return (a['pt'] or a['en'] or a['edid']) if a else ''

    linhas, usadas, por_pacote = [], set(), {}
    for pacote in jogo.pacotes_de_voz():
        b = BA2(pacote)
        n = 0
        print(f'lendo {pacote.name} ({len(b.arquivos)} arquivos)', flush=True)
        for nome in sorted(b.arquivos):
            m = RE_VOZ.match(nome)
            if not m:
                continue
            n += 1
            plugin, voz, fid, parte = m[1], m[2], int(m[3], 16) & 0xFFFFFF, int(m[4])
            seg = segundos_fuz(b.ler(nome))
            reg = {'plugin': plugin, 'voz': voz, 'missao': '', 'missao_pt': '', 'subtipo': '', 'formid': f'{fid:08x}',
                   'parte': parte, 'segundos': round(seg, 2), 'palavras_en': 0, 'palavras_pt': 0, 'emocao': '',
                   'nota': '', 'falante': '', 'situacao': 'sem INFO', 'arquivo': nome, 'en': '', 'pt': ''}
            for info in por_info.get((plugin, fid), []):
                reg['situacao'] = 'INFO sem essa parte'
                resp = info['respostas'].get(parte)
                if resp is None:
                    continue
                t = topicos.get(info['dial'], {})
                q = missoes.get(t.get('missao'), {})
                reg.update({'situacao': 'ok', 'missao': q.get('edid', ''), 'missao_pt': q.get('pt', ''),
                            'subtipo': t.get('subtipo', ''), 'en': resp.get('en', ''), 'pt': resp.get('pt', ''),
                            'emocao': palavras_chave.get(resp['emocao'], '') if resp['emocao'] else '',
                            'nota': resp['nota'], 'falante': '; '.join(sorted(filter(None, map(nome_ator, info['falantes']))))})
                reg['palavras_en'], reg['palavras_pt'] = palavras(reg['en']), palavras(reg['pt'])
                usadas.add((plugin, fid, parte))
                break
            linhas.append(reg)
        por_pacote[pacote.name] = n

    with open(SAIDA / 'falas.tsv', 'w', encoding='utf8', newline='') as f:
        w = csv.DictWriter(f, linhas[0].keys(), delimiter='\t', quoting=csv.QUOTE_NONE, escapechar='\\', quotechar=None)
        w.writeheader()
        w.writerows(linhas)

    # ---------- atores e quem usa cada voz ----------
    usuarios = collections.defaultdict(list)
    with open(SAIDA / 'atores.tsv', 'w', encoding='utf8', newline='') as f:
        f.write('plugin\tformid\ttipo\tedid\ten\tpt\tsexo\traca\tvoz\n')
        for chave, a in atores.items():
            vz = sorted(vozes.get(v, '?') for v in resolver(chave, atores, listas, 'voz'))
            if not vz:
                continue
            femea = resolver(chave, atores, listas, 'femea')
            sexo = '' if a['tipo'] == 'TACT' else ('F' if femea == {True} else 'M' if femea == {False} else '?')
            raca = ','.join(sorted(racas.get(x, '?') for x in resolver(chave, atores, listas, 'raca')))
            f.write('\t'.join([a['plugin'], a['formid'], a['tipo'], a['edid'], a['en'], a['pt'], sexo, raca,
                               ','.join(vz)]).replace('\n', ' ') + '\n')
            for v in vz:
                usuarios[v].append({'nome': a['pt'] or a['en'], 'edid': a['edid'], 'sexo': sexo, 'raca': raca})

    sem_audio = collections.Counter()
    for (plugin, baixo, origem), i in infos.items():
        if plugin == origem:
            for parte, r in i['respostas'].items():
                if palavras(r.get('en', '')) and (plugin, baixo, parte) not in usadas:
                    sem_audio[plugin] += 1

    mapa = {'fuz_por_pacote': por_pacote, 'fuz_total': len(linhas), 'info_sem_audio': sem_audio,
            'usuarios': usuarios, 'voice_types_no_esm': sorted(set(vozes.values()))}
    with open(SAIDA / 'mapa.json', 'w', encoding='utf8') as f:
        json.dump(mapa, f, ensure_ascii=False, indent=1)

    sit = collections.Counter(x['situacao'] for x in linhas)
    print(f'.fuz: {len(linhas)} {dict(sit)}; vozes: {len({x["voz"] for x in linhas})}')
    print(f'palavras EN: {sum(x["palavras_en"] for x in linhas)}; PT: {sum(x["palavras_pt"] for x in linhas)}; '
          f'horas: {sum(x["segundos"] for x in linhas) / 3600:.1f}')
    print(f'falas sem PT-BR: {sum(1 for x in linhas if x["situacao"] == "ok" and x["en"] and not x["pt"])}; '
          f'INFO com texto e sem áudio: {sum(sem_audio.values())}')


if __name__ == '__main__':
    main()
