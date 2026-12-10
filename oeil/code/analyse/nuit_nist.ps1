# Œil — tirage de nuit pour la batterie NIST (29-30/11/2026). Écrit par Claude.
# Attend 23 h, tire 1 024 blocs V5 complets (8 192 bits bruts chacun = 1 Mo) avec « flux », un contrôle avant et après,
# empêche la mise en veille pendant le tirage (sans toucher aux réglages de Windows), calcule l'empreinte SHA-256,
# puis, SEULEMENT avec l'option -Arret (à confirmer avec Bran chaque soir), programme l'arrêt du PC dans 30 min.
param([string]$Port = "COM13", [datetime]$Debut = (Get-Date).Date.AddHours(23), [int]$Blocs = 1024, [datetime]$Limite = (Get-Date).Date.AddDays(1).AddHours(6), [switch]$Arret, [int]$DelaiArret = 1800, [switch]$Garde, [string]$Commande = "flux", [string]$Version = "0.2.0", [string]$Prefixe = "nist-v5")
$ErrorActionPreference = "Stop"
$dir = Split-Path -Parent $MyInvocation.MyCommand.Path
$journal = Join-Path $dir "journal-nuit.txt"
function Note($m) { $l = "{0}  {1}" -f (Get-Date -Format "yyyy-MM-dd HH:mm:ss"), $m; Add-Content -Path $journal -Value $l -Encoding UTF8; $l }

Add-Type -Namespace Veille -Name Api -MemberDefinition '[DllImport("kernel32.dll")] public static extern uint SetThreadExecutionState(uint f);'
$ES_CONTINUOUS = [uint32]2147483648; $ES_SYSTEM_REQUIRED = [uint32]1

Note "Script démarré ; attente jusqu'à $Debut"
while ((Get-Date) -lt $Debut) { Start-Sleep 30 }
[void][Veille.Api]::SetThreadExecutionState($ES_CONTINUOUS -bor $ES_SYSTEM_REQUIRED)

$ok = $false; $nom = $null
try {
  $t0 = Get-Date
  while (-not ([System.IO.Ports.SerialPort]::GetPortNames() -contains $Port)) {
    if (((Get-Date) - $t0).TotalMinutes -gt 30) { throw "Port $Port absent depuis 30 min : Œil débranché ?" }
    Start-Sleep 30
  }
  $p = New-Object System.IO.Ports.SerialPort $Port,115200
  $p.NewLine = "`n"; $p.DtrEnable = $true; $p.ReadTimeout = 60000
  $p.Open(); Start-Sleep 2; $p.DiscardInBuffer()
  $nom = Join-Path $dir ((Get-Date).ToString("'$Prefixe-'yyyy-MM-dd-HHmm'.jsonl'"))
  $w = New-Object System.IO.StreamWriter($nom, $false, (New-Object System.Text.UTF8Encoding($false)))
  $ent = @{ t = "entete"; debut = (Get-Date).ToString("yyyy-MM-ddTHH:mm:ss.ffffffzzz"); but = "tirage long, bits bruts de la commande $Commande (firmware $Version)"; blocs = $Blocs; enregistreur = "nuit_nist.ps1" } | ConvertTo-Json -Compress
  $w.Write($ent + "`n")
  function Cmd($c, $fin) {   # envoie une commande, écrit chaque ligne reçue, s'arrête sur la ligne de fin
    $p.WriteLine($c)
    while ($true) { $l = $p.ReadLine().Trim(); if (-not $l) { continue }; $w.Write($l + "`n"); $w.Flush(); if ($l -match $fin) { return $l } }
  }
  $i = Cmd "i" '"t":"i"'
  if ($i -notmatch ('"oeil":"' + [regex]::Escape($Version) + '"')) { throw "Version inattendue : $i" }
  Note ("Contrôle de départ : " + (Cmd "controle" '"t":"k"'))
  $n = 0
  while ($n -lt $Blocs) {
    if ((Get-Date) -gt $Limite) { Note "Heure limite atteinte : arrêt à $n blocs"; break }
    $lot = [Math]::Min(16, $Blocs - $n)
    $p.WriteLine("$Commande $lot"); $recu = 0
    while ($recu -lt $lot) {
      $l = $p.ReadLine().Trim(); if (-not $l) { continue }
      $w.Write($l + "`n"); $w.Flush()
      if ($l -match '"t":"f"') { $recu++; $n++ } elseif ($l -match '"t":"e"') { throw "Erreur de la carte : $l" }
    }
    if ($n % 128 -eq 0) { Note "$n blocs sur $Blocs" }
  }
  Note ("Contrôle de fin : " + (Cmd "controle" '"t":"k"'))
  $w.Close(); $p.Close()
  $h = (Get-FileHash $nom -Algorithm SHA256).Hash.ToLower()
  Set-Content -Path ($nom + ".sha256") -Value ("{0}  {1}" -f $h, (Split-Path -Leaf $nom)) -Encoding ASCII
  Note "Fini : $n blocs, $nom, SHA-256 $h"
  $ok = $true
} catch {
  Note ("ÉCHEC : " + $_.Exception.Message)
  try { if ($w) { $w.Close() } } catch {}
  try { if ($p -and $p.IsOpen) { $p.Close() } } catch {}
} finally {
  if ($Arret) { & shutdown.exe /s /t $DelaiArret /c "Microcontroland : tirage NIST de l'Oeil termine. Arret du PC dans 30 min (shutdown /a pour annuler)."
  Note "Arrêt du PC programmé dans $DelaiArret s (annulable : shutdown /a)" } else { Note "Pas d'arrêt du PC (option -Arret absente)" }
  if ($Arret -and $Garde) {   # 05/12 : un processus séparé garde le PC éveillé jusqu'à l'arrêt, et ce script se termine aussitôt (pour prévenir Claude)
    $cmd = "Add-Type -Namespace V -Name A -MemberDefinition '[DllImport(""kernel32.dll"")] public static extern uint SetThreadExecutionState(uint f);'; [void][V.A]::SetThreadExecutionState([uint32]2147483649); Start-Sleep $($DelaiArret + 300)"
    Start-Process powershell.exe -ArgumentList '-NoProfile','-WindowStyle','Hidden','-Command',$cmd -WindowStyle Hidden | Out-Null
    Note "Garde-éveil lancée jusqu'à l'arrêt"
  } elseif ($Arret) { Start-Sleep ($DelaiArret + 100) }   # garde le PC éveillé jusqu'à l'arrêt
  [void][Veille.Api]::SetThreadExecutionState($ES_CONTINUOUS)
}
