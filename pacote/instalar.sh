#!/usr/bin/env bash
# Fallout 4 - dublagem PT-BR: instalador e desinstalador para Linux (Steam/Proton, Wine, Heroic, Lutris) e CrossOver.
# Uso: bash instalar.sh [--jogo "<pasta do jogo>"] [--ini "<pasta do Fallout4Custom.ini>"] [--desinstalar]
# Toca so em Data/Sound/Voice, nas duas chaves de [Archive] do Fallout4Custom.ini e na propria pasta de backup.
# Os arquivos sao conferidos e copiados em lotes (um processo por pasta, nao um por arquivo).
set -eo pipefail  # sem -u: o bash 3.2 do macOS acusa array vazio
export LC_ALL=C
AQUI="$(cd "$(dirname "$0")" && pwd)"
JOGO=""; PASTA_INI=""; DESINSTALAR=0
while [ $# -gt 0 ]; do
  case "$1" in
    --jogo) JOGO="${2:-}"; shift 2;;
    --ini) PASTA_INI="${2:-}"; shift 2;;
    --desinstalar) DESINSTALAR=1; shift;;
    *) echo "Argumento desconhecido: $1"; exit 2;;
  esac
done

eh_jogo() { [ -n "$1" ] && [ -d "$1" ] && [ -n "$(find "$1/" -maxdepth 1 -iname Fallout4.exe 2>/dev/null)" ]; }

candidatos() {
  local h="$HOME" s vdf p m
  for s in "$h/.steam/steam" "$h/.steam/root" "$h/.local/share/Steam" "$h/.var/app/com.valvesoftware.Steam/.local/share/Steam" \
           "$h/snap/steam/common/.local/share/Steam" "$h/Library/Application Support/Steam"; do
    echo "$s/steamapps/common/Fallout 4"
    vdf="$s/steamapps/libraryfolders.vdf"
    if [ -f "$vdf" ]; then
      grep -o '"path"[[:space:]]*"[^"]*"' "$vdf" | sed 's/.*"\([^"]*\)"$/\1/' | while read -r p; do echo "$p/steamapps/common/Fallout 4"; done
    fi
  done
  for p in "$h/.wine/drive_c" "$h/Games" "$h/.local/share/lutris" "$h/Library/Application Support/CrossOver/Bottles"; do
    [ -d "$p" ] && find "$p" -maxdepth 7 -iname 'Fallout4.exe' 2>/dev/null | while read -r m; do dirname "$m"; done
  done
  dirname "$AQUI"; echo "$AQUI"; pwd
}

if [ -n "$JOGO" ]; then
  eh_jogo "$JOGO" || { echo "A pasta informada nao e a do Fallout 4 (falta Fallout4.exe): $JOGO"; exit 2; }
else
  ACHADOS=()
  while IFS= read -r c; do
    eh_jogo "$c" || continue
    c="$(cd "$c" && pwd -P)"
    case "|$(IFS='|'; echo "${ACHADOS[*]}")|" in *"|$c|"*) ;; *) ACHADOS+=("$c");; esac
  done < <(candidatos | awk '!v[$0]++')
  if [ "${#ACHADOS[@]}" -eq 1 ]; then JOGO="${ACHADOS[0]}"
  elif [ "${#ACHADOS[@]}" -gt 1 ]; then
    echo "Achei mais de uma instalacao do Fallout 4:"
    for i in "${!ACHADOS[@]}"; do echo "  [$((i + 1))] ${ACHADOS[$i]}"; done
    read -r -p "Digite o numero da que quer usar: " r
    case "$r" in ''|*[!0-9]*) echo "Escolha invalida. Nada foi alterado."; exit 2;; esac
    [ "$r" -ge 1 ] && [ "$r" -le "${#ACHADOS[@]}" ] || { echo "Escolha invalida. Nada foi alterado."; exit 2; }
    JOGO="${ACHADOS[$((r - 1))]}"
  else
    echo "Nao achei o Fallout 4 sozinho."
    read -r -p "Cole aqui o caminho da pasta do jogo (a que tem Fallout4.exe): " JOGO
    JOGO="${JOGO%\"}"; JOGO="${JOGO#\"}"
    eh_jogo "$JOGO" || { echo "Essa pasta nao e a do Fallout 4. Nada foi alterado."; exit 2; }
  fi
fi
JOGO="$(cd "$JOGO" && pwd -P)"
echo "=== Fallout 4: dublagem em portugues do Brasil ==="
echo "Jogo: $JOGO"
if command -v tasklist >/dev/null 2>&1; then ABERTO="$(tasklist //FI 'IMAGENAME eq Fallout4.exe' 2>/dev/null | grep -c 'Fallout4\.exe' || true)"
else ABERTO="$(pgrep -f 'Fallout4\.exe' | wc -l || true)"; fi
[ "$((ABERTO))" = 0 ] || { echo "Feche o Fallout 4 antes. Nada foi alterado."; exit 3; }

if command -v sha256sum >/dev/null 2>&1; then SHA=(sha256sum); else SHA=(shasum -a 256); fi
GUARDA="$JOGO/backup-dublagem-ptbr"; ESTADO="$GUARDA/manifesto.tsv"; ORIG="$GUARDA/originais"; INI_ORIG="$GUARDA/ini-original"
NOME_INI="Fallout4Custom.ini"
T="$(mktemp -d)"; trap 'rm -rf "$T"' EXIT
TAB="$(printf '\t')"

# ---- funcoes em lote ----
em_lote() { [ -s "$1" ] || return 0; local lista="$1"; shift; tr '\n' '\0' < "$lista" | xargs -0 "$@"; }

# hashes de uma lista de caminhos relativos a uma base: "sha<TAB>caminho" (so os que existem)
hashes() {  # base lista saida
  : > "$3"
  [ -s "$2" ] && [ -d "$1" ] || return 0
  (cd "$1" && tr '\n' '\0' < "$2" | xargs -0 "${SHA[@]}" 2>/dev/null || true) |
    awk -v OFS='\t' '{h=substr($0,1,64); p=substr($0,67); print h, p}' > "$3"
}

# copia "de<TAB>para" (caminhos absolutos ou relativos a pasta atual). $2=1: passa por uma pasta temporaria e renomeia
copiar_lote() {
  [ -s "$1" ] || return 0
  awk -F'\t' -v atomico="$2" '
    function q(s) { gsub(/\047/, "\047\\\047\047", s); return "\047" s "\047" }
    function base(s) { sub(/.*\//, "", s); return s }
    function pasta(s) { sub(/\/[^\/]*$/, "", s); return s }
    function solta(d,   alvo) {
      if (!n[d]) return
      if (atomico) { alvo = d "/.ptbr-tmp"; print "mkdir -p " q(alvo) " && cp -p -- " buf[d] " " q(alvo "/") " && mv -f -- " q(alvo) "/*.* " q(d "/") " && rmdir " q(alvo) }
      else print "cp -p -- " buf[d] " " q(d "/")
      buf[d] = ""; n[d] = 0
    }
    {
      d = pasta($2)
      if (base($1) != base($2)) { if (atomico) print "cp -p -- " q($1) " " q($2 ".tmp") " && mv -f -- " q($2 ".tmp") " " q($2); else print "cp -p -- " q($1) " " q($2); next }
      buf[d] = buf[d] " " q($1); if (++n[d] == 60) solta(d)
    }
    END { for (d in n) solta(d) }
  ' "$1" > "$T/copiar.sh"
  bash -e "$T/copiar.sh"
}

pastas_de() { awk '{ if (sub(/\/[^\/]*$/, "")) print }' "$1" | awk '!v[$0]++'; }

# ---- Fallout4Custom.ini: mexe so em duas chaves de [Archive], preservando codificacao e o resto ----
# ajustar_ini entrada saida linha_binvalidate linha_sresource   ("-" tira a chave)
ajustar_ini() {
  local bom crlf=1 ini="$1" sai="$2"
  bom="$(head -c 3 "$ini" | od -An -tx1 | tr -d ' \n')"
  : > "$T/bom"
  case "$bom" in
    fffe*) printf '\377\376' > "$T/bom"; tail -c +3 "$ini" | iconv -f UTF-16LE -t UTF-8 > "$T/ini.txt";;
    feff*) printf '\376\377' > "$T/bom"; tail -c +3 "$ini" | iconv -f UTF-16BE -t UTF-8 > "$T/ini.txt";;
    efbbbf) printf '\357\273\277' > "$T/bom"; tail -c +4 "$ini" > "$T/ini.txt";;
    *) cat "$ini" > "$T/ini.txt";;
  esac
  if [ -s "$T/ini.txt" ] && ! awk -v BINMODE=3 '/\r$/ {a=1} END {exit !a}' "$T/ini.txt"; then crlf=0; fi
  V1="$3" V2="$4" awk -v BINMODE=3 -v crlf="$crlf" '
    function chave(l,   k) { if (index(l, "=") == 0) return ""; k = substr(l, 1, index(l, "=") - 1); gsub(/^[ \t]+|[ \t]+$/, "", k); return tolower(k) }
    function limpo(l) { gsub(/^[ \t]+|[ \t]+$/, "", l); return l }
    { sub(/\r$/, ""); L[++n] = $0 }
    END {
      k1 = "binvalidateolderfiles"; k2 = "sresourcedatadirsfinal"
      v1 = ENVIRON["V1"]; v2 = ENVIRON["V2"]   # -v comeria a barra invertida
      val[k1] = v1; val[k2] = v2; ORS = crlf ? "\r\n" : "\n"
      for (i = 1; i <= n; i++) if (tolower(limpo(L[i])) == "[archive]") { ini = i; break }
      if (!ini) { if (v1 == "-" && v2 == "-") exit 9; L[++n] = "[Archive]"; ini = n }
      f = n + 1
      for (i = ini + 1; i <= n; i++) if (index(limpo(L[i]), "[") == 1) { f = i; break }
      falta[k1] = 1; falta[k2] = 1
      for (i = ini + 1; i < f; i++) {
        k = chave(L[i])
        if (!(k in val)) C[++c] = L[i]
        else if (k in falta) { if (val[k] != "-") C[++c] = val[k]; delete falta[k] }
      }
      for (i = 1; i <= ini; i++) print L[i]
      if ((k1 in falta) && v1 != "-") print v1
      if ((k2 in falta) && v2 != "-") print v2
      for (i = 1; i <= c; i++) print C[i]
      for (i = f; i <= n; i++) print L[i]
    }' "$T/ini.txt" > "$T/ini.novo" || { [ $? = 9 ] && { cp "$ini" "$sai"; return 0; }; return 1; }
  case "$bom" in
    fffe*) { cat "$T/bom"; iconv -f UTF-8 -t UTF-16LE "$T/ini.novo"; } > "$sai";;
    feff*) { cat "$T/bom"; iconv -f UTF-8 -t UTF-16BE "$T/ini.novo"; } > "$sai";;
    *) cat "$T/bom" "$T/ini.novo" > "$sai";;
  esac
}
linha_archive() {  # arquivo chave
  local f="$1"
  case "$(head -c 2 "$f" | od -An -tx1 | tr -d ' \n')" in
    fffe|feff) iconv -f UTF-16 -t UTF-8 "$f" > "$T/le.txt"; f="$T/le.txt";;
  esac
  awk -v BINMODE=3 -v q="$2" '
    { sub(/\r$/, ""); sub(/^\357\273\277/, ""); l = $0; gsub(/^[ \t]+|[ \t]+$/, "", l) }
    index(l, "[") == 1 { s = tolower(l); next }
    s == "[archive]" && index($0, "=") { k = substr($0, 1, index($0, "=") - 1); gsub(/^[ \t]+|[ \t]+$/, "", k); if (tolower(k) == q) r = $0 }
    END { print r == "" ? "-" : r }' "$f"
}
sha_um() { "${SHA[@]}" < "$1" | cut -c1-64; }
# grava o ini mesmo somente leitura (e repoe); nao regrava conteudo identico
gravar_ini() {  # origem destino
  local ro=0
  if [ -f "$2" ]; then
    ! cmp -s "$1" "$2" || return 0
    [ -w "$2" ] || { chmod u+w "$2"; ro=1; }
  fi
  cat "$1" > "$2"
  [ "$ro" = 0 ] || chmod a-w "$2"
}
apagar_ini() { if [ -f "$1" ]; then chmod u+w "$1" 2>/dev/null || true; rm -f "$1"; fi; }
desfazer_chaves() {  # arquivo_atual original
  ajustar_ini "$1" "$T/volta.ini" "$(linha_archive "$2" binvalidateolderfiles)" "$(linha_archive "$2" sresourcedatadirsfinal)"
  gravar_ini "$T/volta.ini" "$1"
}
# pasta do ini que o jogo le, deduzida da pasta dele (Proton, Wine; no Windows, Documentos)
ini_padrao() {
  local pfx u
  case "$JOGO" in
    */steamapps/common/*) pfx="${JOGO%/common/*}/compatdata/377160/pfx/drive_c/users/steamuser"; [ ! -d "$pfx" ] || echo "$pfx/Documents/My Games/Fallout4";;
    */drive_c/*) for u in "${JOGO%%/drive_c/*}"/drive_c/users/*; do [ -d "$u/Documents" ] && [ "${u##*/}" != Public ] && echo "$u/Documents/My Games/Fallout4"; done | tail -1;;
  esac
}

# ---- estado ----
M_INI_PASTA=""; G=""   # G = "havia sha mudado"
: > "$T/reg"; : > "$T/pastas"
if [ -f "$ESTADO" ]; then
  M_INI_PASTA="$(awk -F'\t' '$1=="I"{print $2}' "$ESTADO")"
  G="$(awk -F'\t' '$1=="G"{print $2" "$3" "$4}' "$ESTADO")"
  awk -F'\t' -v OFS='\t' '$1=="A"{print $2,$3,$4,$5}' "$ESTADO" > "$T/reg"     # sha, ant, havia, caminho
  awk -F'\t' '$1=="D"{print $2}' "$ESTADO" > "$T/pastas"
fi
salvar() {
  mkdir -p "$GUARDA"
  {
    printf 'I\t%s\n' "$M_INI_PASTA"
    [ -z "$G" ] || { set -- $G; printf 'G\t%s\t%s\t%s\n' "$1" "$2" "$3"; }
    awk '{print "D\t" $0}' "$T/pastas"
    awk '{print "A\t" $0}' "$T/reg"
  } > "$ESTADO.tmp"
  mv -f "$ESTADO.tmp" "$ESTADO"
}

# registra as pastas que ainda nao existem e so depois cria
criar_pastas() {  # lista (relativas ao jogo ou absolutas)
  : > "$T/novas"
  while IFS= read -r d; do
    while [ -n "$d" ] && [ "$d" != / ] && [ "$d" != . ]; do
      case "$d" in /*|?:*) a="$d";; *) a="$JOGO/$d";; esac
      [ -d "$a" ] && break
      printf '%s\n' "$d" >> "$T/novas"
      case "$d" in */*) d="${d%/*}";; *) d="";; esac
    done
  done < "$1"
  [ -s "$T/novas" ] || return 0
  awk '!v[$0]++' "$T/novas" > "$T/novas2"
  awk 'NR==FNR {v[$0]=1; print; next} !($0 in v)' "$T/pastas" "$T/novas2" > "$T/pastas2"; mv "$T/pastas2" "$T/pastas"
  salvar
  (cd "$JOGO" && em_lote "$1" mkdir -p --)
}

# desfaz os arquivos de uma lista "sha ant havia caminho"; grava em $T/ficaram os que outro programa mudou
retirar() {
  : > "$T/ficaram"
  [ -s "$1" ] || return 0
  cut -f4 "$1" > "$T/r.lista"
  sed 's/$/.tmp/' "$T/r.lista" > "$T/r.tmps"; (cd "$JOGO" && em_lote "$T/r.tmps" rm -f --)
  hashes "$JOGO" "$T/r.lista" "$T/r.atual"
  hashes "$ORIG" "$T/r.lista" "$T/r.orig"
  : > "$T/r.apagar"; : > "$T/r.voltar"
  ORIG="$ORIG" JOGO="$JOGO" T="$T" awk -F'\t' -v OFS='\t' '
    BEGIN { orig = ENVIRON["ORIG"]; jogo = ENVIRON["JOGO"]; T = ENVIRON["T"] }
    FILENAME == ARGV[1] { atual[$2] = $1; next }
    FILENAME == ARGV[2] { guardado[$2] = $1; next }
    {
      sha = $1; ant = $2; havia = $3; p = $4
      if (p in atual) {
        if (havia == 1 && atual[p] == guardado[p]) next
        if (atual[p] != sha && atual[p] != ant) { print "aviso: mudado por fora, fica como esta: " p; print > (T "/ficaram"); next }
      }
      if (havia == 1) print orig "/" p, jogo "/" p > (T "/r.voltar")
      else if (p in atual) print p > (T "/r.apagar")
    }' "$T/r.atual" "$T/r.orig" "$1"
  (cd "$JOGO" && em_lote "$T/r.apagar" rm -f --)
  if [ -s "$T/r.voltar" ]; then
    cut -f2 "$T/r.voltar" > "$T/r.dest"; pastas_de "$T/r.dest" > "$T/r.dirs"; em_lote "$T/r.dirs" mkdir -p --
    copiar_lote "$T/r.voltar" 1
  fi
}

INICIO=$SECONDS
# sobra de copia interrompida (pasta temporaria por pasta de voz): sai antes de instalar ou desinstalar
if [ -f "$ESTADO" ]; then find "$JOGO"/[Dd][Aa][Tt][Aa] -type d -name .ptbr-tmp -prune -exec rm -rf {} + 2>/dev/null || true; fi
if [ "$DESINSTALAR" = 1 ]; then
  [ -f "$ESTADO" ] || { echo "A dublagem nao esta instalada nesta pasta. Nada foi alterado."; exit 1; }
  echo "Desfazendo $(wc -l < "$T/reg" | tr -d ' ') arquivos..."
  retirar "$T/reg"
  if [ -n "$G" ]; then
    set -- $G; HAVIA="$1"; SHA_INI="$2"; MUDADO="$3"
    ARQ_INI="$M_INI_PASTA/$NOME_INI"
    if [ "$HAVIA" = 1 ]; then cat "$INI_ORIG" > "$T/orig.ini"; else : > "$T/orig.ini"; fi
   if [ -d "$M_INI_PASTA" ]; then
    MUDOU=0
    if [ -f "$ARQ_INI" ]; then
      H="$(sha_um "$ARQ_INI")"
      if { [ "$MUDADO" = 1 ] || [ "$H" != "$SHA_INI" ]; } && [ "$H" != "$(sha_um "$T/orig.ini")" ]; then MUDOU=1; fi
    fi
    if [ "$MUDOU" = 1 ]; then
      desfazer_chaves "$ARQ_INI" "$T/orig.ini"
      echo "aviso: o $NOME_INI mudou depois da instalacao; so as duas chaves voltaram, o resto ficou"
    elif [ "$HAVIA" = 1 ]; then gravar_ini "$T/orig.ini" "$ARQ_INI"
    else apagar_ini "$ARQ_INI"; fi
   fi
    # o jogo pode estar lendo outro ini hoje (OneDrive ligado depois, pasta movida)
    HOJE="$PASTA_INI"; [ -n "$HOJE" ] || HOJE="$(ini_padrao)"
    case "$HOJE" in ''|/*|?:*) ;; *) HOJE="$PWD/$HOJE";; esac
    HOJE="${HOJE%/}"; ARQ_HOJE="$HOJE/$NOME_INI"
    if [ -n "$HOJE" ] && [ "$HOJE" != "$M_INI_PASTA" ] && [ -f "$ARQ_HOJE" ] && ! [ "$HOJE" -ef "$M_INI_PASTA" ] \
       && [ "$(linha_archive "$ARQ_HOJE" binvalidateolderfiles)" = 'bInvalidateOlderFiles=1' ] \
       && [ "$(linha_archive "$ARQ_HOJE" sresourcedatadirsfinal)" = 'sResourceDataDirsFinal=' ]; then
      if [ "$(sha_um "$ARQ_HOJE")" != "$SHA_INI" ]; then desfazer_chaves "$ARQ_HOJE" "$T/orig.ini"
      elif [ "$HAVIA" = 1 ]; then gravar_ini "$T/orig.ini" "$ARQ_HOJE"
      else apagar_ini "$ARQ_HOJE"; fi
      echo "aviso: o ini em uso mudou de pasta; tambem foi desfeito: $ARQ_HOJE"
    fi
  fi
  if [ -s "$T/pastas" ]; then
    awk '{ print length($0) "\t" $0 }' "$T/pastas" | sort -rn | cut -f2- > "$T/vazias"
    (cd "$JOGO" && em_lote "$T/vazias" rmdir -- 2>/dev/null) || true
  fi
  if [ -s "$T/ficaram" ]; then
    k=1; while [ -e "$GUARDA-desfeito-$k" ]; do k=$((k + 1)); done
    mv "$GUARDA" "$GUARDA-desfeito-$k"
    echo "$(wc -l < "$T/ficaram" | tr -d ' ') arquivos foram mudados por fora e ficaram. Backup e manifesto em $GUARDA-desfeito-$k"
    exit 0
  fi
  rm -rf "$ORIG"; rm -f "$INI_ORIG" "$ESTADO.tmp" "$ESTADO"; rmdir "$GUARDA" 2>/dev/null || true
  echo "Desinstalado em $((SECONDS - INICIO)) s. O jogo voltou ao estado de antes."
  exit 0
fi

# ---- instalar ----
[ -f "$AQUI/arquivos.tsv" ] || { echo "Nao achei arquivos.tsv ao lado do instalador. Monte o pacote antes: python pipeline/empacotar.py"; exit 1; }
tr -d '\r' < "$AQUI/arquivos.tsv" | awk -F'\t' '!/^#/ && NF==3' > "$T/pacote"    # sha, bytes, caminho
awk -F'\t' '$3 !~ /^Data\/Sound\/Voice\// || $3 ~ /\.\./ { print "arquivos.tsv invalido: " $3; e=1 } END { exit e }' "$T/pacote"
[ -s "$T/pacote" ] || { echo "O pacote esta vazio. Nada foi alterado."; exit 1; }
# pacote dentro da pasta do jogo: origem e destino seriam o mesmo arquivo
for d in "$JOGO"/[Dd][Aa][Tt][Aa]; do
  if [ -d "$AQUI/Data" ] && [ "$AQUI/Data" -ef "$d" ]; then
    echo "O pacote esta dentro da pasta do jogo. Rode o instalador de uma pasta fora do jogo. Nada foi alterado. Nao mova a pasta Data do jogo."
    exit 1
  fi
done
echo "Conferindo o pacote..."
cut -f3 "$T/pacote" > "$T/p.lista"
hashes "$AQUI" "$T/p.lista" "$T/p.sha"
if ! awk -F'\t' '
  FILENAME == ARGV[1] { sha[$2] = $1; next }
  sha[$3] != $1 { f++ }
  END { if (f) { print "Faltam " f " arquivos do pacote (ou sao de outra versao). Monte o pacote de novo: python pipeline/empacotar.py. Nada foi alterado."; exit 1 } }
' "$T/p.sha" "$T/pacote"; then exit 1; fi

# pasta do Fallout4Custom.ini
if [ -z "$PASTA_INI" ]; then PASTA_INI="$M_INI_PASTA"; fi
if [ -z "$PASTA_INI" ]; then
  PASTA_INI="$(ini_padrao)"
fi
[ -n "$PASTA_INI" ] || { echo "Nao achei a pasta do $NOME_INI. Abra o jogo uma vez, ou informe com --ini \".../Documents/My Games/Fallout4\"."; exit 1; }
case "$PASTA_INI" in /*|?:*) ;; *) PASTA_INI="$PWD/$PASTA_INI";; esac
PASTA_INI="${PASTA_INI%/}"
[ -z "$M_INI_PASTA" ] || [ "$M_INI_PASTA" = "$PASTA_INI" ] || { echo "A instalacao registrada usa o ini de $M_INI_PASTA: desinstale antes de trocar."; exit 1; }
M_INI_PASTA="$PASTA_INI"

echo "Conferindo $(wc -l < "$T/pacote" | tr -d ' ') arquivos..."
# o que ja existe no jogo, com a grafia real (no Linux, maiusculas importam)
: > "$T/existe"
D1="$(cd "$JOGO" && find . -maxdepth 1 -type d -iname data | head -1)"
if [ -n "$D1" ]; then
  D1="${D1#./}"; echo "d$TAB$D1" >> "$T/existe"
  D2="$(cd "$JOGO" && find "$D1" -maxdepth 1 -type d -iname sound | head -1)"
  if [ -n "$D2" ]; then
    echo "d$TAB$D2" >> "$T/existe"
    D3="$(cd "$JOGO" && find "$D2" -maxdepth 1 -type d -iname voice | head -1)"
    if [ -n "$D3" ]; then
      (cd "$JOGO" && find "$D3" -type d) | awk '{print "d\t" $0}' >> "$T/existe"
      (cd "$JOGO" && find "$D3" -type f) | awk '{print "f\t" $0}' >> "$T/existe"
    fi
  fi
fi
# caminho do pacote -> caminho no jogo: "sha, caminho_no_pacote, caminho_no_jogo"
awk -F'\t' -v OFS='\t' '
  FILENAME == ARGV[1] { if ($1 == "d") dir[tolower($2)] = $2; else arq[tolower($2)] = $2; next }
  {
    p = $3
    if (tolower(p) in arq) real = arq[tolower(p)]
    else {
      n = split(p, x, "/"); baixo = ""; real = ""
      for (i = 1; i < n; i++) { baixo = baixo (i > 1 ? "/" : "") tolower(x[i]); real = (baixo in dir) ? dir[baixo] : real (i > 1 ? "/" : "") x[i] }
      real = real "/" x[n]
    }
    print $1, p, real
  }' "$T/existe" "$T/pacote" > "$T/plano"
awk -F'\t' '$1 == "f" {print $2}' "$T/existe" > "$T/arqs.jogo"
awk -F'\t' 'FILENAME == ARGV[1] {tem[$0]=1; next} ($3 in tem) {print $3}' "$T/arqs.jogo" "$T/plano" > "$T/h.lista"
hashes "$JOGO" "$T/h.lista" "$T/h.atual"
hashes "$ORIG" "$T/h.lista" "$T/h.orig"
: > "$T/copiar"; : > "$T/existentes"
T="$T" awk -F'\t' -v OFS='\t' '
  BEGIN { T = ENVIRON["T"] }
  FILENAME == ARGV[1] { atual[$2] = $1; next }
  FILENAME == ARGV[2] { guardado[$2] = $1; next }
  FILENAME == ARGV[3] { k = tolower($4); sha[k] = $1; ant[k] = $2; havia[k] = $3; nome[k] = $4; ordem[++n] = k; next }
  {
    h = $1; p = $3; k = tolower(p); noPacote[k] = 1
    if (p in atual) {
      if (k in sha) {
        if (atual[p] == h) { if (sha[k] == h) next }
        else if (atual[p] != sha[k] && atual[p] != ant[k] && !(havia[k] == 1 && atual[p] == guardado[p])) { print "aviso: mudado por fora, fica como esta: " p; next }
      } else if (atual[p] != h) { novoExistente[k] = 1; print p > (T "/existentes") }
    }
    print h, $2, p > (T "/copiar")
    # ant = o que esta de fato no disco (a atualizacao pode ser interrompida mais de uma vez)
    if (k in sha) { ant[k] = (p in atual) ? atual[p] : sha[k]; sha[k] = h }
    else { sha[k] = h; ant[k] = "-"; havia[k] = (k in novoExistente) ? 1 : 0; nome[k] = p; ordem[++n] = k }
  }
  END {
    for (i = 1; i <= n; i++) { k = ordem[i]; print sha[k], ant[k], havia[k], nome[k] > (T (k in noPacote ? "/reg.fica" : "/reg.sai")) }
  }' "$T/h.atual" "$T/h.orig" "$T/reg" "$T/plano"
touch "$T/reg.fica" "$T/reg.sai"
echo "$(wc -l < "$T/copiar" | tr -d ' ') a copiar ($(wc -l < "$T/existentes" | tr -d ' ') ja existiam e vao para o backup), $(wc -l < "$T/reg.sai" | tr -d ' ') a retirar."

# espaco no disco do jogo (arredondado em blocos de 4 KB) e ini gravavel, antes de tocar em qualquer coisa
if [ -s "$T/copiar" ]; then
  cut -f2 "$T/copiar" > "$T/c.lista"
  (cd "$AQUI" && tr '\n' '\0' < "$T/c.lista" | xargs -0 wc -c) > "$T/c.tam"
  : > "$T/v.tam"
  awk -F'\t' 'FILENAME == ARGV[1] {tem[$0]=1; next} FILENAME == ARGV[2] {guarda[$0]=1; next} ($3 in tem) && !($3 in guarda) {print $3}' \
    "$T/arqs.jogo" "$T/existentes" "$T/copiar" > "$T/v.lista"
  [ ! -s "$T/v.lista" ] || (cd "$JOGO" && tr '\n' '\0' < "$T/v.lista" | xargs -0 wc -c) > "$T/v.tam"
  PRECISO="$(awk 'FNR == 1 {arq++} $2 != "total" { kb = int(($1 + 4095) / 4096) * 4; s += (arq == 1 ? kb : -kb) } END { printf "%d", s + 51200 }' "$T/c.tam" "$T/v.tam")"
  LIVRE="$(df -Pk "$JOGO" | awk 'NR == 2 {print $4}')"
  if [ -n "$LIVRE" ] && [ "$LIVRE" -lt "$PRECISO" ]; then
    echo "Falta espaco no disco do jogo: preciso de $((PRECISO / 1024)) MB, ha $((LIVRE / 1024)) MB livres. Nada foi alterado."
    exit 1
  fi
fi
ARQ_INI="$PASTA_INI/$NOME_INI"
if [ -f "$ARQ_INI" ] && [ ! -w "$ARQ_INI" ]; then
  chmod u+w "$ARQ_INI" 2>/dev/null && chmod a-w "$ARQ_INI" || { echo "Nao consigo alterar $ARQ_INI. Nada foi alterado."; exit 1; }
fi
mkdir -p "$GUARDA"
[ -f "$ESTADO" ] || salvar
# 1) guarda o que ja existe e registra tudo; 2) so entao escreve no jogo
if [ -s "$T/existentes" ]; then
  O="$ORIG" J="$JOGO" awk '{print ENVIRON["J"] "/" $0 "\t" ENVIRON["O"] "/" $0}' "$T/existentes" > "$T/bkp"
  cut -f2 "$T/bkp" > "$T/bkp.dest"; pastas_de "$T/bkp.dest" > "$T/bkp.dirs"; em_lote "$T/bkp.dirs" mkdir -p --
  copiar_lote "$T/bkp" 0
fi
cat "$T/reg.fica" "$T/reg.sai" > "$T/reg"
salvar
if [ -s "$T/copiar" ]; then
  cut -f3 "$T/copiar" > "$T/dest"; pastas_de "$T/dest" > "$T/dirs"
  criar_pastas "$T/dirs"
  A="$AQUI" J="$JOGO" awk -F'\t' '{print ENVIRON["A"] "/" $2 "\t" ENVIRON["J"] "/" $3}' "$T/copiar" > "$T/pares"
  copiar_lote "$T/pares" 1
fi
retirar "$T/reg.sai"
cat "$T/reg.fica" "$T/ficaram" > "$T/reg"
salvar

# Fallout4Custom.ini
ARQ_INI="$PASTA_INI/$NOME_INI"
HAVIA=0; if [ -f "$ARQ_INI" ]; then HAVIA=1; cp "$ARQ_INI" "$T/antes.ini"; else : > "$T/antes.ini"; fi
ajustar_ini "$T/antes.ini" "$T/depois.ini" 'bInvalidateOlderFiles=1' 'sResourceDataDirsFinal='
if [ "$HAVIA" = 0 ] || ! cmp -s "$T/antes.ini" "$T/depois.ini"; then
  NOVO_SHA="$(sha_um "$T/depois.ini")"
  if [ -z "$G" ]; then
    [ "$HAVIA" = 0 ] || cat "$ARQ_INI" > "$INI_ORIG"
    G="$HAVIA $NOVO_SHA 0"
  else
    set -- $G; MUDADO="$3"
    [ "$(sha_um "$T/antes.ini")" = "$2" ] || MUDADO=1
    G="$1 $NOVO_SHA $MUDADO"
  fi
  salvar
  printf '%s\n' "$PASTA_INI" > "$T/dir.ini"; criar_pastas "$T/dir.ini"
  gravar_ini "$T/depois.ini" "$ARQ_INI"
fi
echo "Instalado em $((SECONDS - INICIO)) s: $(wc -l < "$T/pacote" | tr -d ' ') arquivos de fala. Para voltar ao original: bash desinstalar.sh"
