# Œil — séquence du 08/12/2026 (écrite par Claude, d'après CONFIRMATION-S6-et-PLAN-B-S7.md, demande de Bran à 8 h 26) :
# 1) tirage de confirmation S6 (firmware 0.3.2 déjà sur la carte) ; 2) analyse ; 3) si concluant : arrêt du PC 30 min après ;
# sinon : téléversement du 0.3.3 (après vérification de la MAC), tirage S7, analyse, puis arrêt du PC 30 min après.
$dir = Split-Path -Parent $MyInvocation.MyCommand.Path
$journal = Join-Path $dir "journal-nuit.txt"
function Note($m) { Add-Content -Path $journal -Value ("{0}  {1}" -f (Get-Date -Format "yyyy-MM-dd HH:mm:ss"), $m) -Encoding UTF8 }
Add-Type -Namespace V3 -Name A -MemberDefinition '[DllImport("kernel32.dll")] public static extern uint SetThreadExecutionState(uint f);'
[void][V3.A]::SetThreadExecutionState([uint32]2147483649)
$cli = (Join-Path $env:LOCALAPPDATA 'Programs\Arduino IDE\resources\app\lib\backend\resources\arduino-cli.exe')   # chemin local remplacé pour la publication
function Tirage($cmd, $ver, $pre) {
  $lim = (Get-Date).AddHours(8).ToString('yyyy-MM-ddTHH:mm:ss')
  & powershell.exe -NoProfile -ExecutionPolicy Bypass -File (Join-Path $dir "nuit_nist.ps1") -Debut (Get-Date).ToString('yyyy-MM-ddTHH:mm:ss') -Limite $lim -Commande $cmd -Version $ver -Prefixe $pre | Out-Null
  $f = Get-ChildItem $dir -Filter "$pre-*.jsonl" | Sort-Object LastWriteTime | Select-Object -Last 1
  Set-Location $env:USERPROFILE
  cmd /c "python -X utf8 `"$(Join-Path $dir 'analyse_nuit.py')`" `"$($f.FullName)`" > `"$($f.FullName).analyse.txt`""
  $r = Get-Content "$($f.FullName).analyse.txt" -Encoding UTF8 | Select-Object -Last 1
  Note "Analyse de $($f.Name) : $r"
  return ($r -match 'PAS CONCLUANT' -or -not ($r -match 'CONCLUANT'))   # vrai = échec
}
try {
  Note "Séquence du 08/12 : tirage de confirmation S6"
  $echec = Tirage "flux6" "0.3.2" "nist-s6-confirmation"
  if ($echec) {
    Note "Confirmation S6 non concluante : plan B S7 (écart n° 8)"
    $e = Get-ChildItem "$env:LOCALAPPDATA\Arduino15\packages\esp32\tools\esptool_py" -Recurse -Filter "esptool.exe" | Select-Object -First 1 -ExpandProperty FullName
    $o = & $e --port COM13 flash-id 2>&1 | Out-String
    if ($o -notmatch "90:70:69:11:ff:60" -or $o -notmatch "Detected flash size: 8MB") { throw "Carte inattendue sur COM13 : pas de téléversement" }
    $u = & $cli upload -p COM13 -b 'esp32:esp32:XIAO_ESP32S3:PSRAM=opi' --input-dir (Join-Path $dir 'build-0.3.3') 2>&1 | Out-String
    if ($u -notmatch 'Hard resetting') { throw "Téléversement du 0.3.3 incertain" }
    Note "Firmware 0.3.3 téléversé (XIAO vérifiée)"
    Start-Sleep 8
    [void](Tirage "flux7" "0.3.3" "nist-s7")
  } else { Note "Confirmation S6 concluante : pas de plan B" }
} catch { Note ("Séquence interrompue : " + $_.Exception.Message) }
& shutdown.exe /s /t 1800 /c "Microcontroland : tirages de l'Oeil termines. Arret du PC dans 30 min (shutdown /a pour annuler)."
Note "Arrêt du PC programmé dans 30 min (annulable : shutdown /a)"
Start-Sleep 1950

