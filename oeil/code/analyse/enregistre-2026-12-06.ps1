# Équivalent de « releve.py enregistre » (pyserial absent) : même format de fichier .jsonl.
param([string]$Port = "COM13", [string[]]$Cmds = @("p","n","b","r"), [string]$Dir = ".")
if (-not ([System.IO.Ports.SerialPort]::GetPortNames() -contains $Port)) { "PORT $Port ABSENT"; exit 1 }
$p = New-Object System.IO.Ports.SerialPort $Port,115200
$p.NewLine = "`n"; $p.DtrEnable = $true; $p.ReadTimeout = 5000
$p.Open(); Start-Sleep 2; $p.DiscardInBuffer()
$nom = Join-Path $Dir ((Get-Date).ToString("'releve-'yyyy-MM-dd-HHmm'.jsonl'"))
$ent = @{ t = "entete"; debut = (Get-Date).ToString("yyyy-MM-ddTHH:mm:ss.ffffffzzz"); commandes = $Cmds; enregistreur = "enregistre.ps1 (équivalent de releve.py 0.1)" } | ConvertTo-Json -Compress
$w = New-Object System.IO.StreamWriter($nom, $false, (New-Object System.Text.UTF8Encoding($false)))
$w.Write($ent + "`n")
foreach ($c in @("i") + $Cmds) {
  $p.WriteLine($c); $vide = 0
  $max = 2; if ($c -eq "b") { $max = 5 }      # b peut se taire jusqu'à 20 s avant son message d'erreur (garde-fou 0.1.2)
  $attendu = 0
  if ($c -match '^d(\s+(\d+)\s+(\d+))?$') { $max = 120; $attendu = 64; if ($Matches[3]) { $attendu = [int]$Matches[3] } }   # d : on attend ses N blocs (ou une erreur)
  $finLigne = $null; if ($c -eq "controle") { $max = 24; $finLigne = '"t":"k"' }   # contrôle : silencieux 20 à 40 s
  $recu = 0
  while ($vide -lt $max) {
    try { $l = $p.ReadLine().Trim() } catch [System.TimeoutException] { $l = "" }
    if (-not $l) { $vide++; continue }
    $w.Write($l + "`n"); $w.Flush()
    if ($finLigne -and $l -match $finLigne) { break }
    if ($attendu) {
      if ($l -match '"t":"d"') { $recu++ }
      if ($recu -ge $attendu -or $l -match '"t":"e"') { break }
    }
  }
}
$w.Close(); $p.Close()
"écrit : $nom"
