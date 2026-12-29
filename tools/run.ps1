# Build, then restart the private DuckStation on the result.  run.ps1 [-Version 0.8.0] [-Wait 6000]
param([string]$Version = '0.8.0', [int]$Wait = 6000)
$duck = 'E:\Emu\DuckStationAI\duck.py'; $root = Split-Path $PSScriptRoot
py -3.11 $duck stop | Out-Null
python "$root\tools\build.py" --version $Version; if ($LASTEXITCODE) { exit 1 }
py -3.11 $duck start "$root\work\output\Angelique Duet (English v$Version).cue" --wait $Wait
