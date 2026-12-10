# Œil — après le tirage (06-07/12/2026, écrit par Claude) : garde le PC éveillé, attend la fin du tirage,
# lance l'analyse selon le critère du 30/11, puis éteint le PC (demande de Bran du 06/12 à 21 h 27 : « après le test arrête le pc »).
param([int]$PidTirage, [string]$Prefixe = "nist-s4-montage2", [int]$DelaiArret = 300)
$dir = Split-Path -Parent $MyInvocation.MyCommand.Path
$journal = Join-Path $dir "journal-nuit.txt"
function Note($m) { Add-Content -Path $journal -Value ("{0}  {1}" -f (Get-Date -Format "yyyy-MM-dd HH:mm:ss"), $m) -Encoding UTF8 }
Add-Type -Namespace V2 -Name A -MemberDefinition '[DllImport("kernel32.dll")] public static extern uint SetThreadExecutionState(uint f);'
[void][V2.A]::SetThreadExecutionState([uint32]2147483649)   # ES_CONTINUOUS | ES_SYSTEM_REQUIRED
Note "Après-tirage : attente de la fin du tirage (PID $PidTirage)"
while (Get-Process -Id $PidTirage -ErrorAction SilentlyContinue) { Start-Sleep 30 }
try {
  $f = Get-ChildItem $dir -Filter "$Prefixe-*.jsonl" | Sort-Object LastWriteTime | Select-Object -Last 1
  Set-Location $env:USERPROFILE
  $env:PYTHONIOENCODING = "utf-8"; & python (Join-Path $dir "analyse_nuit.py") $f.FullName | Out-File ($f.FullName + ".analyse.txt") -Encoding utf8
  Note ("Analyse écrite : " + (Get-Content ($f.FullName + ".analyse.txt") -Encoding UTF8 | Select-Object -Last 1))
} catch { Note ("Analyse impossible : " + $_.Exception.Message) }
& shutdown.exe /s /t $DelaiArret /c "Microcontroland : tirage de l'Oeil termine et analyse. Arret du PC dans 5 min (shutdown /a pour annuler)."
Note "Arrêt du PC programmé dans $DelaiArret s (annulable : shutdown /a)"
Start-Sleep ($DelaiArret + 120)
