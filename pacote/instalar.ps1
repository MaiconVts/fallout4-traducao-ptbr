# Fallout 4 - dublagem PT-BR: instalador e desinstalador (Windows). Chamado por INSTALAR.bat / DESINSTALAR.bat.
# Uso: powershell -ExecutionPolicy Bypass -File instalar.ps1 [-Desinstalar] [-Jogo "<pasta>"] [-Ini "<pasta do ini>"] [-SemPausa]
# Toca so em Data\Sound\Voice, nas duas chaves de [Archive] do Fallout4Custom.ini e na propria pasta de backup.
param([switch]$Desinstalar, [string]$Jogo = '', [string]$Ini = '', [switch]$SemPausa)
$ErrorActionPreference = 'Stop'
$Pacote = Split-Path -Parent $MyInvocation.MyCommand.Path
$NomeBackup = 'backup-dublagem-ptbr'
$NomeIni = 'Fallout4Custom.ini'
$Chaves = [ordered]@{ 'binvalidateolderfiles' = 'bInvalidateOlderFiles=1'; 'sresourcedatadirsfinal' = 'sResourceDataDirsFinal=' }
$Sha = [Security.Cryptography.SHA256]::Create()
$SemBom = New-Object Text.UTF8Encoding($false)

function Fim($msg, $cod) {
    Write-Host ''
    Write-Host $msg
    if (-not $SemPausa) { Read-Host 'Aperte Enter para fechar' | Out-Null }
    exit $cod
}

trap {
    Write-Host ''
    Write-Host "ERRO: $($_.Exception.Message)"
    Fim 'A operacao parou no meio. Corrija o problema e rode de novo (ou DESINSTALAR.bat para voltar).' 4
}

function HashArquivo($p) {
    $s = [IO.File]::OpenRead($p)
    try { return [BitConverter]::ToString($Sha.ComputeHash($s)).Replace('-', '').ToLower() } finally { $s.Dispose() }
}
function HashBytes([byte[]]$b) { return [BitConverter]::ToString($Sha.ComputeHash($b)).Replace('-', '').ToLower() }

function EhJogo($p) { return [bool]($p -and (Test-Path -LiteralPath (Join-Path $p 'Fallout4.exe'))) }

function Candidatos {
    $c = New-Object System.Collections.Generic.List[string]
    $c.Add((Split-Path -Parent $Pacote)); $c.Add($Pacote); $c.Add((Get-Location).Path)
    $steams = @()
    foreach ($k in 'HKCU:\Software\Valve\Steam', 'HKLM:\SOFTWARE\WOW6432Node\Valve\Steam', 'HKLM:\SOFTWARE\Valve\Steam') {
        try { $v = Get-ItemProperty -Path $k -ErrorAction Stop; if ($v.SteamPath) { $steams += $v.SteamPath }; if ($v.InstallPath) { $steams += $v.InstallPath } } catch {}
    }
    $steams += "${env:ProgramFiles(x86)}\Steam", "$env:ProgramFiles\Steam"
    foreach ($s in ($steams | Select-Object -Unique)) {
        if (-not $s) { continue }
        $c.Add((Join-Path $s 'steamapps\common\Fallout 4'))
        $vdf = Join-Path $s 'steamapps\libraryfolders.vdf'
        if (Test-Path -LiteralPath $vdf) {
            foreach ($m in [regex]::Matches((Get-Content -LiteralPath $vdf -Raw), '"path"\s+"([^"]+)"')) {
                $c.Add(($m.Groups[1].Value -replace '\\\\', '\').TrimEnd('\') + '\steamapps\common\Fallout 4')
            }
        }
    }
    foreach ($k in 'HKLM:\SOFTWARE\WOW6432Node\GOG.com\Games\*', 'HKLM:\SOFTWARE\GOG.com\Games\*') {
        try { Get-ItemProperty -Path $k -ErrorAction Stop | Where-Object { $_.gameName -like 'Fallout 4*' } | ForEach-Object { $c.Add($_.path) } } catch {}
    }
    foreach ($d in 'C:\GOG Games\Fallout 4 GOTY', 'C:\GOG Games\Fallout 4', "${env:ProgramFiles(x86)}\GOG Galaxy\Games\Fallout 4 GOTY",
                   "$env:ProgramFiles\GOG Galaxy\Games\Fallout 4 GOTY") { $c.Add($d) }
    return $c
}

function AcharJogo {
    if ($Jogo) { if (EhJogo $Jogo) { return (Resolve-Path -LiteralPath $Jogo).Path.TrimEnd('\') }; Fim "A pasta informada nao e a do Fallout 4 (falta Fallout4.exe): $Jogo" 2 }
    $vistos = @{}
    $achados = @(Candidatos | Where-Object { try { EhJogo $_ } catch { $false } } | ForEach-Object { (Resolve-Path -LiteralPath $_).Path.TrimEnd('\') } |
                 Where-Object { $k = $_.ToLower(); if ($vistos.ContainsKey($k)) { $false } else { $vistos[$k] = 1; $true } })
    if ($achados.Count -eq 1) { return $achados[0] }
    if ($SemPausa) { Fim "Achei $($achados.Count) instalacoes do Fallout 4: indique a pasta com -Jogo." 2 }
    if ($achados.Count -gt 1) {
        Write-Host 'Achei mais de uma instalacao do Fallout 4:'
        for ($i = 0; $i -lt $achados.Count; $i++) { Write-Host "  [$($i + 1)] $($achados[$i])" }
        $r = Read-Host 'Digite o numero da que quer usar'
        if ($r -match '^\d+$' -and [int]$r -ge 1 -and [int]$r -le $achados.Count) { return $achados[[int]$r - 1] }
        Fim 'Escolha invalida. Nada foi alterado.' 2
    }
    Write-Host 'Nao achei o Fallout 4 sozinho.'
    $p = (Read-Host 'Cole aqui o caminho da pasta do jogo (a que tem Fallout4.exe)').Trim('"', ' ')
    if (EhJogo $p) { return (Resolve-Path -LiteralPath $p).Path.TrimEnd('\') }
    Fim 'Essa pasta nao e a do Fallout 4. Nada foi alterado.' 2
}

# ---- Fallout4Custom.ini: mexe so em duas chaves de [Archive], preservando codificacao e o resto ----
function LerTexto([byte[]]$b) {
    if ($b.Length -ge 2 -and $b[0] -eq 255 -and $b[1] -eq 254) { $enc = [Text.Encoding]::Unicode; $bom = [byte[]](255, 254) }
    elseif ($b.Length -ge 2 -and $b[0] -eq 254 -and $b[1] -eq 255) { $enc = [Text.Encoding]::BigEndianUnicode; $bom = [byte[]](254, 255) }
    elseif ($b.Length -ge 3 -and $b[0] -eq 239 -and $b[1] -eq 187 -and $b[2] -eq 191) { $enc = $SemBom; $bom = [byte[]](239, 187, 191) }
    else { $enc = [Text.Encoding]::GetEncoding(1252); $bom = [byte[]]@() }
    $t = $enc.GetString($b, $bom.Length, $b.Length - $bom.Length)
    $linhas = New-Object System.Collections.Generic.List[string]
    if ($t.Length) {
        $linhas.AddRange([string[]][regex]::Split($t, "\r\n|\r|\n"))
        if ($t.EndsWith("`n") -or $t.EndsWith("`r")) { $linhas.RemoveAt($linhas.Count - 1) }
    }
    $fim = if ($t.Contains("`r`n") -or -not $t.Length) { "`r`n" } else { "`n" }
    return @{ enc = $enc; bom = $bom; linhas = $linhas; fim = $fim }
}
function ChaveDaLinha($l) { if ($l.Contains('=')) { return $l.Split('=')[0].Trim().ToLower() }; return '' }

function AjustarIni([byte[]]$dados, $valores) {
    $d = LerTexto $dados; $linhas = $d.linhas
    $ini = -1
    for ($i = 0; $i -lt $linhas.Count; $i++) { if ($linhas[$i].Trim().ToLower() -eq '[archive]') { $ini = $i; break } }
    if ($ini -lt 0) {
        if (-not (@($valores.Values) | Where-Object { $_ -ne $null })) { return , $dados }
        $linhas.Add('[Archive]'); $ini = $linhas.Count - 1
    }
    $f = $linhas.Count
    for ($i = $ini + 1; $i -lt $linhas.Count; $i++) { if ($linhas[$i].Trim().StartsWith('[')) { $f = $i; break } }
    $corpo = New-Object System.Collections.Generic.List[string]
    $falta = [ordered]@{}; foreach ($k in $valores.Keys) { $falta[$k] = $valores[$k] }
    for ($i = $ini + 1; $i -lt $f; $i++) {
        $k = ChaveDaLinha $linhas[$i]
        if (-not $valores.Contains($k)) { $corpo.Add($linhas[$i]) }
        elseif ($falta.Contains($k)) { if ($falta[$k] -ne $null) { $corpo.Add($falta[$k]) }; $falta.Remove($k) }
    }
    $saida = New-Object System.Collections.Generic.List[string]
    for ($i = 0; $i -le $ini; $i++) { $saida.Add($linhas[$i]) }
    foreach ($v in $falta.Values) { if ($v -ne $null) { $saida.Add($v) } }
    $saida.AddRange($corpo)
    for ($i = $f; $i -lt $linhas.Count; $i++) { $saida.Add($linhas[$i]) }
    $corpoB = $d.enc.GetBytes(($saida -join $d.fim) + $d.fim)
    $r = New-Object byte[] ($d.bom.Length + $corpoB.Length)
    [Array]::Copy($d.bom, $r, $d.bom.Length); [Array]::Copy($corpoB, 0, $r, $d.bom.Length, $corpoB.Length)
    return , $r
}

function LinhasArchive([byte[]]$dados) {
    $out = @{}; $secao = ''
    foreach ($l in (LerTexto $dados).linhas) {
        if ($l.Trim().StartsWith('[')) { $secao = $l.Trim().ToLower() }
        elseif ($secao -eq '[archive]' -and $Chaves.Contains((ChaveDaLinha $l))) { $out[(ChaveDaLinha $l)] = $l }
    }
    return $out
}

function GravarIni($arq, [byte[]]$dados) {
    # somente leitura ou oculto fazem a escrita falhar: tira o atributo e repoe
    $attr = $null
    if ([IO.File]::Exists($arq)) {
        $atual = [IO.File]::ReadAllBytes($arq)
        if ($atual.Length -eq $dados.Length -and (HashBytes $atual) -eq (HashBytes $dados)) { return }
        $attr = [IO.File]::GetAttributes($arq); [IO.File]::SetAttributes($arq, 'Normal')
    }
    try { [IO.File]::WriteAllBytes($arq, $dados) }
    finally { if ($attr -ne $null) { [IO.File]::SetAttributes($arq, $attr) } }
}
function TestarEscrita($arq) {
    if (-not [IO.File]::Exists($arq)) { return }
    $attr = [IO.File]::GetAttributes($arq); [IO.File]::SetAttributes($arq, 'Normal')
    try { [IO.File]::Open($arq, 'Open', 'ReadWrite').Dispose() }
    catch { Fim "Nao consigo alterar $arq (protegido ou em uso). Nada foi alterado." 1 }
    finally { [IO.File]::SetAttributes($arq, $attr) }
}
function EspacoLivre($p) {
    try { return (New-Object IO.DriveInfo ([IO.Path]::GetPathRoot($p))).AvailableFreeSpace } catch { return [long]::MaxValue }
}

# ---- manifesto ----
function NovoEstado($pastaIni) {
    return @{ pastaIni = $pastaIni; ini = $null; pastas = New-Object System.Collections.Generic.List[string]
              arquivos = New-Object 'System.Collections.Generic.Dictionary[string,object]' ([StringComparer]::OrdinalIgnoreCase) }
}
function LerEstado($arq) {
    $m = NovoEstado ''
    foreach ($l in [IO.File]::ReadAllLines($arq, $SemBom)) {
        $c = $l.Split("`t")
        switch ($c[0]) {
            'I' { $m.pastaIni = $c[1] }
            'G' { $m.ini = @{ havia = $c[1] -eq '1'; sha = $c[2]; mudado = $c[3] -eq '1' } }
            'D' { $m.pastas.Add($c[1]) }
            'A' { $m.arquivos[$c[4]] = @{ sha = $c[1]; ant = $c[2]; havia = $c[3] -eq '1' } }
        }
    }
    return $m
}
function Salvar {
    $s = New-Object Text.StringBuilder
    [void]$s.Append("I`t$($m.pastaIni)`n")
    if ($m.ini) { [void]$s.Append("G`t$([int]$m.ini.havia)`t$($m.ini.sha)`t$([int]$m.ini.mudado)`n") }
    foreach ($p in $m.pastas) { [void]$s.Append("D`t$p`n") }
    foreach ($kv in $m.arquivos.GetEnumerator()) { $r = $kv.Value; [void]$s.Append("A`t$($r.sha)`t$($r.ant)`t$([int]$r.havia)`t$($kv.Key)`n") }
    [IO.File]::WriteAllText("$ArqEstado.tmp", $s.ToString(), $SemBom)
    if ([IO.File]::Exists($ArqEstado)) { [IO.File]::Replace("$ArqEstado.tmp", $ArqEstado, [NullString]::Value) }
    else { [IO.File]::Move("$ArqEstado.tmp", $ArqEstado) }
}

function CriarPastas($pastas) {
    # registra antes de criar o que nao existia, para a desinstalacao tirar so o que foi criado aqui
    $novas = New-Object System.Collections.Generic.HashSet[string] ([StringComparer]::OrdinalIgnoreCase)
    foreach ($p in $pastas) {
        $q = $p
        while ($q -and -not [IO.Directory]::Exists($q) -and $novas.Add($q)) { $q = [IO.Path]::GetDirectoryName($q) }
    }
    if (-not $novas.Count) { return }
    $ja = New-Object System.Collections.Generic.HashSet[string] ($m.pastas, [StringComparer]::OrdinalIgnoreCase)
    foreach ($p in $novas) { if (-not $ja.Contains($p)) { $m.pastas.Add($p) } }
    Salvar
    foreach ($p in $pastas) { [void][IO.Directory]::CreateDirectory($p) }
}

function Apagar($p) {
    if ([IO.File]::Exists($p)) {
        try { [IO.File]::Delete($p) } catch { [IO.File]::SetAttributes($p, 'Normal'); [IO.File]::Delete($p) }
    }
}
function CopiarInteiro($de, $para) {
    # copia para um temporario e renomeia: interrompida, nunca deixa arquivo pela metade
    [IO.File]::Copy($de, "$para.tmp", $true)
    Apagar $para
    [IO.File]::Move("$para.tmp", $para)
}

function Retirar($rel) {
    # desfaz um arquivo; $false se outro programa o mudou (fica no lugar)
    $reg = $m.arquivos[$rel]; $alvo = Join-Path $jogo $rel; $copia = Join-Path $Originais $rel
    Apagar "$alvo.tmp"
    if ([IO.File]::Exists($alvo)) {
        $atual = HashArquivo $alvo
        if ($reg.havia -and [IO.File]::Exists($copia) -and $atual -eq (HashArquivo $copia)) { return $true }
        if ($atual -ne $reg.sha -and $atual -ne $reg.ant) { Write-Host "aviso: mudado por fora, fica como esta: $rel"; return $false }
    }
    if ($reg.havia) {
        [void][IO.Directory]::CreateDirectory([IO.Path]::GetDirectoryName($alvo))
        CopiarInteiro $copia $alvo
    } else { Apagar $alvo }
    return $true
}

# ---- inicio ----
Write-Host '=== Fallout 4: dublagem em portugues do Brasil ==='
$jogo = AcharJogo
Write-Host "Jogo: $jogo"
if (Get-Process -Name 'Fallout4' -ErrorAction SilentlyContinue) { Fim 'Feche o Fallout 4 antes. Nada foi alterado.' 3 }
$Guarda = Join-Path $jogo $NomeBackup
$Originais = Join-Path $Guarda 'originais'
$ArqEstado = Join-Path $Guarda 'manifesto.tsv'
$IniOriginal = Join-Path $Guarda 'ini-original'
$m = $null
if ([IO.File]::Exists($ArqEstado)) { $m = LerEstado $ArqEstado }
$relogio = [Diagnostics.Stopwatch]::StartNew()

if ($Desinstalar) {
    if (-not $m) { Fim 'A dublagem nao esta instalada nesta pasta. Nada foi alterado.' 1 }
    Write-Host "Desfazendo $($m.arquivos.Count) arquivos..."
    $ficaram = 0; $n = 0
    foreach ($rel in @($m.arquivos.Keys)) {
        if (-not (Retirar $rel)) { $ficaram++ }
        if (++$n % 5000 -eq 0) { Write-Host "  $n..." }
    }
    if ($m.ini -and [IO.Directory]::Exists($m.pastaIni)) {
        $arqIni = Join-Path $m.pastaIni $NomeIni
        $orig = [byte[]]@()
        if ($m.ini.havia) { $orig = [IO.File]::ReadAllBytes($IniOriginal) }
        $mudou = $false
        if ([IO.File]::Exists($arqIni)) {
            $atual = [IO.File]::ReadAllBytes($arqIni)
            $mudou = ($m.ini.mudado -or (HashBytes $atual) -ne $m.ini.sha) -and ((HashBytes $atual) -ne (HashBytes $orig))
        }
        if ($mudou) {
            $velhas = LinhasArchive $orig
            $voltar = [ordered]@{}; foreach ($k in $Chaves.Keys) { $voltar[$k] = $velhas[$k] }
            GravarIni $arqIni (AjustarIni $atual $voltar)
            Write-Host "aviso: o $NomeIni mudou depois da instalacao; so as duas chaves voltaram, o resto ficou"
        } elseif ($m.ini.havia) { GravarIni $arqIni $orig }
        else { Apagar $arqIni }
    }
    if ($m.ini) {
        # o jogo pode estar lendo outro ini hoje (OneDrive ligado depois, Documentos movido)
        $hoje = $Ini
        if (-not $hoje) { $hoje = Join-Path ([Environment]::GetFolderPath('MyDocuments')) 'My Games\Fallout4' }
        $hoje = [IO.Path]::GetFullPath($hoje).TrimEnd('\')
        $arqHoje = Join-Path $hoje $NomeIni
        if ($hoje -ne $m.pastaIni -and [IO.File]::Exists($arqHoje)) {
            $atual = [IO.File]::ReadAllBytes($arqHoje)
            $linhas = LinhasArchive $atual
            $nossas = @($Chaves.Keys | Where-Object { $linhas[$_] -ceq $Chaves[$_] }).Count -eq $Chaves.Count
            if ($nossas) {
                $orig = [byte[]]@()
                if ($m.ini.havia) { $orig = [IO.File]::ReadAllBytes($IniOriginal) }
                if ((HashBytes $atual) -eq $m.ini.sha) {
                    if ($m.ini.havia) { GravarIni $arqHoje $orig } else { Apagar $arqHoje }
                } else {
                    $velhas = LinhasArchive $orig
                    $voltar = [ordered]@{}; foreach ($k in $Chaves.Keys) { $voltar[$k] = $velhas[$k] }
                    GravarIni $arqHoje (AjustarIni $atual $voltar)
                }
                Write-Host "aviso: o ini em uso mudou de pasta; tambem foi desfeito: $arqHoje"
            }
        }
    }
    foreach ($p in ($m.pastas | Sort-Object { $_.Length } -Descending)) {
        if ([IO.Directory]::Exists($p) -and -not [Linq.Enumerable]::Any([IO.Directory]::EnumerateFileSystemEntries($p))) { [IO.Directory]::Delete($p) }
    }
    if ($ficaram) {
        $k = 1; while (Test-Path -LiteralPath "$Guarda-desfeito-$k") { $k++ }
        Rename-Item -LiteralPath $Guarda -NewName "$NomeBackup-desfeito-$k"
        Fim "$ficaram arquivos foram mudados por fora e ficaram. Backup e manifesto em $Guarda-desfeito-$k" 0
    }
    if ([IO.Directory]::Exists($Originais)) { Remove-Item -LiteralPath $Originais -Recurse -Force }
    Apagar $IniOriginal; Apagar "$ArqEstado.tmp"; Apagar $ArqEstado
    if (-not [Linq.Enumerable]::Any([IO.Directory]::EnumerateFileSystemEntries($Guarda))) { [IO.Directory]::Delete($Guarda) }
    Fim ("Desinstalado em {0:N0} s. O jogo voltou ao estado de antes." -f $relogio.Elapsed.TotalSeconds) 0
}

# ---- instalar ----
$lista = Join-Path $Pacote 'arquivos.tsv'
if (-not [IO.File]::Exists($lista)) { Fim 'Nao achei arquivos.tsv ao lado do instalador. Monte o pacote antes: python pipeline/empacotar.py' 1 }
$fontes = New-Object 'System.Collections.Generic.Dictionary[string,string]' ([StringComparer]::OrdinalIgnoreCase)
$faltam = 0
# pacote dentro da pasta do jogo: origem e destino seriam o mesmo arquivo (vale para juncao e nome curto)
$sonda = ".ptbr-sonda-$([guid]::NewGuid().ToString('N'))"
$deData = Join-Path $Pacote 'Data'
if ([IO.Directory]::Exists($deData)) {
    [IO.File]::WriteAllText((Join-Path $deData $sonda), 'x')
    $mesmo = [IO.File]::Exists((Join-Path (Join-Path $jogo 'Data') $sonda))
    [IO.File]::Delete((Join-Path $deData $sonda))
    if ($mesmo) { Fim 'O pacote esta dentro da pasta do jogo. Rode o instalador de uma pasta fora do jogo. Nada foi alterado. Nao mova a pasta Data do jogo.' 1 }
}
Write-Host 'Conferindo o pacote...'
foreach ($l in [IO.File]::ReadAllLines($lista, $SemBom)) {
    if (-not $l -or $l[0] -eq '#') { continue }
    $c = $l.Split("`t")   # sha, bytes, caminho
    $rel = $c[2].Replace('/', '\')
    if (-not $rel.StartsWith('Data\Sound\Voice\') -or $rel.Contains('..')) { Fim "arquivos.tsv invalido: $rel" 1 }
    $i = New-Object IO.FileInfo([IO.Path]::Combine($Pacote, $rel))
    if (-not $i.Exists -or $i.Length -ne [long]$c[1] -or (HashArquivo $i.FullName) -ne $c[0]) { $faltam++; continue }
    $fontes[$rel] = $c[0]
}
if ($faltam) { Fim "Faltam $faltam arquivos do pacote (ou sao de outra versao). Monte o pacote de novo: python pipeline/empacotar.py. Nada foi alterado." 1 }
if (-not $fontes.Count) { Fim 'O pacote esta vazio. Nada foi alterado.' 1 }

$pastaIni = $Ini
if (-not $pastaIni) {
    if ($m) { $pastaIni = $m.pastaIni }
    else { $pastaIni = Join-Path ([Environment]::GetFolderPath('MyDocuments')) 'My Games\Fallout4' }
}
$pastaIni = [IO.Path]::GetFullPath($pastaIni).TrimEnd('\')
if ($m -and $m.pastaIni -ne $pastaIni) { Fim "A instalacao registrada usa o ini de $($m.pastaIni): desinstale antes de trocar." 1 }
$novo = -not $m
if ($novo) { $m = NovoEstado $pastaIni }

Write-Host "Conferindo $($fontes.Count) arquivos..."
$copiar = New-Object System.Collections.Generic.List[string]
$existentes = New-Object System.Collections.Generic.HashSet[string] ([StringComparer]::OrdinalIgnoreCase)
$noDisco = New-Object 'System.Collections.Generic.Dictionary[string,string]' ([StringComparer]::OrdinalIgnoreCase)
foreach ($kv in $fontes.GetEnumerator()) {
    $rel = $kv.Key; $alvo = [IO.Path]::Combine($jogo, $rel)
    if ([IO.File]::Exists($alvo)) {
        $atual = HashArquivo $alvo
        $noDisco[$rel] = $atual
        if ($m.arquivos.ContainsKey($rel)) {
            $reg = $m.arquivos[$rel]
            if ($atual -eq $kv.Value) { if ($reg.sha -eq $kv.Value) { continue } }
            elseif ($atual -ne $reg.sha -and $atual -ne $reg.ant) {
                # instalacao interrompida antes de copiar: ainda e o original guardado
                $copia = Join-Path $Originais $rel
                if (-not ($reg.havia -and [IO.File]::Exists($copia) -and $atual -eq (HashArquivo $copia))) {
                    Write-Host "aviso: mudado por fora, fica como esta: $rel"; continue
                }
            }
        } elseif ($atual -ne $kv.Value) { [void]$existentes.Add($rel) }
    }
    $copiar.Add($rel)
}
$sairam = @($m.arquivos.Keys | Where-Object { -not $fontes.ContainsKey($_) })
Write-Host "$($copiar.Count) a copiar ($($existentes.Count) ja existiam e vao para o backup), $($sairam.Count) a retirar."

$preciso = [long]50MB
foreach ($rel in $copiar) {
    $tam = (New-Object IO.FileInfo([IO.Path]::Combine($Pacote, $rel))).Length
    $alvo = [IO.Path]::Combine($jogo, $rel)
    if (-not $existentes.Contains($rel) -and [IO.File]::Exists($alvo)) { $tam -= (New-Object IO.FileInfo($alvo)).Length }
    $preciso += [long][Math]::Ceiling($tam / 4096) * 4096
}
$livre = EspacoLivre $jogo
if ($copiar.Count -and $livre -lt $preciso) {
    Fim ("Falta espaco no disco do jogo: preciso de {0:N1} GB, ha {1:N1} GB livres. Nada foi alterado." -f ($preciso / 1GB), ($livre / 1GB)) 1
}
$arqIni = Join-Path $pastaIni $NomeIni
$lido = [byte[]]@()
if ([IO.File]::Exists($arqIni)) { $lido = [IO.File]::ReadAllBytes($arqIni) }
if ((HashBytes $lido) -ne (HashBytes (AjustarIni $lido $Chaves))) { TestarEscrita $arqIni }

[void][IO.Directory]::CreateDirectory($Guarda)
if ($novo) { Salvar }
# 1) guarda o que ja existe e registra tudo; 2) so entao escreve no jogo
foreach ($rel in $existentes) {
    $copia = Join-Path $Originais $rel
    [void][IO.Directory]::CreateDirectory([IO.Path]::GetDirectoryName($copia))
    [IO.File]::Copy((Join-Path $jogo $rel), $copia, $true)
}
foreach ($rel in $copiar) {
    $h = $fontes[$rel]
    # ant = o que esta de fato no disco (a atualizacao pode ser interrompida mais de uma vez)
    if ($m.arquivos.ContainsKey($rel)) { $r = $m.arquivos[$rel]; $r.ant = if ($noDisco.ContainsKey($rel)) { $noDisco[$rel] } else { $r.sha }; $r.sha = $h }
    else { $m.arquivos[$rel] = @{ sha = $h; ant = '-'; havia = $existentes.Contains($rel) } }
}
Salvar
$dirs = New-Object System.Collections.Generic.HashSet[string] ([StringComparer]::OrdinalIgnoreCase)
foreach ($rel in $copiar) { [void]$dirs.Add([IO.Path]::GetDirectoryName([IO.Path]::Combine($jogo, $rel))) }
CriarPastas @($dirs)
$n = 0
foreach ($rel in $copiar) {
    CopiarInteiro ([IO.Path]::Combine($Pacote, $rel)) ([IO.Path]::Combine($jogo, $rel))
    if (++$n % 5000 -eq 0) { Write-Host "  $n de $($copiar.Count)..." }
}
foreach ($rel in $sairam) { if (Retirar $rel) { [void]$m.arquivos.Remove($rel) } }
Salvar

$arqIni = Join-Path $pastaIni $NomeIni
$antes = [byte[]]@()
$havia = [IO.File]::Exists($arqIni)
if ($havia) { $antes = [IO.File]::ReadAllBytes($arqIni) }
$depois = AjustarIni $antes $Chaves
if (-not $havia -or (HashBytes $antes) -ne (HashBytes $depois)) {
    if (-not $m.ini) {
        if ($havia) { [IO.File]::WriteAllBytes($IniOriginal, $antes) }
        $m.ini = @{ havia = $havia; sha = HashBytes $depois; mudado = $false }
    } else {
        if ((HashBytes $antes) -ne $m.ini.sha) { $m.ini.mudado = $true }
        $m.ini.sha = HashBytes $depois
    }
    Salvar
    CriarPastas @($pastaIni)
    GravarIni $arqIni $depois
}
Fim ("Instalado em {0:N0} s: {1} arquivos de fala. Para voltar ao original, rode DESINSTALAR.bat." -f $relogio.Elapsed.TotalSeconds, $fontes.Count) 0
