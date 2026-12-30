# Roda a fila de dublagem em primeiro plano; a tarefa agendada "Fallout4-Dublagem" a dispara uma vez por dia,
# às 05:10 (a cota da API volta nesse horário). Sem repetição e sem gatilho de logon.
# Instância nova é ignorada enquante esta viver, e a fila tem trava própria.
$repo = Split-Path -Parent $PSScriptRoot
$py = (Get-Command python -ErrorAction SilentlyContinue).Source
if (-not $py) { $py = Join-Path $env:LOCALAPPDATA 'Programs\Python\Python313\python.exe' }
Set-Location $repo
New-Item -ItemType Directory -Force (Join-Path $repo 'dublagem') | Out-Null
$log = Join-Path $repo 'dublagem\guardiao.log'
"$(Get-Date -Format 'yyyy-MM-dd HH:mm:ss') guardião: iniciando fila" | Add-Content $log -Encoding utf8
& $py -X utf8 pipeline\dublar_fila.py --executar *>> $log
"$(Get-Date -Format 'yyyy-MM-dd HH:mm:ss') guardião: fila saiu (código $LASTEXITCODE)" | Add-Content $log -Encoding utf8
