# Captures real screenshots of the running app with headless Edge.
# Starts its own server on port 8765 and stops ONLY the processes it started (never other Edge/Python/Node processes).
# Usage: powershell -NoProfile -File scripts/shoot.ps1
$root = Split-Path -Parent $PSScriptRoot
$edge = "C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
if (-not (Test-Path $edge)) { $edge = "C:\Program Files\Microsoft\Edge\Application\msedge.exe" }
$out = Join-Path $root "docs\screenshots"
New-Item -ItemType Directory -Force $out | Out-Null
$port = [int](python -c "import socket;s=socket.socket();s.bind(('127.0.0.1',0));print(s.getsockname()[1]);s.close()")
$profileDir = Join-Path $root (".release-qa\shot-profile-" + [guid]::NewGuid().ToString("N"))
New-Item -ItemType Directory -Force $profileDir | Out-Null
$srv = Start-Process -FilePath python -ArgumentList "-m","uvicorn","scamlens.api:app","--app-dir","backend","--host","127.0.0.1","--port","$port","--log-level","warning" -WorkingDirectory $root -WindowStyle Hidden -PassThru
$base = "http://127.0.0.1:$port"
$ok = $false
for ($i = 0; $i -lt 30 -and -not $ok; $i++) {
  Start-Sleep -Milliseconds 500
  $h = python -c "import urllib.request,json,sys;print(json.load(urllib.request.urlopen(sys.argv[1],timeout=2)).get('engine'))" "$base/api/health" 2>$null
  if ($h -eq "scamlens-rules") { $ok = $true }
}
if (-not $ok) { & taskkill /PID $srv.Id /T /F 2>$null | Out-Null; throw "ScamLens server did not answer on port $port; refusing to take screenshots of something else." }
"ScamLens server verified on port $port"
$shots = @(
  @{ n = "01-empty-desktop";     u = "$base/";                                 w = 1366; h = 820 },
  @{ n = "02-high-risk-desktop"; u = "$base/?sample=refund&auto=1";            w = 1366; h = 2000 },
  @{ n = "03-hindi-desktop";     u = "$base/?sample=hindi_otp&auto=1&lang=hi"; w = 1366; h = 2000 },
  @{ n = "04-genuine-urgent";    u = "$base/?sample=legit_urgent&auto=1";      w = 1366; h = 1500 },
  @{ n = "05-link-risk";         u = "$base/?sample=kyc&auto=1";               w = 1366; h = 2400 },
  @{ n = "06-mobile-result";     u = "$base/?sample=hinglish&auto=1";          w = 500;  h = 2600 },
  @{ n = "07-practice";          u = "$base/?tab=practice&sim=0";              w = 1366; h = 1000 },
  @{ n = "08-practice-feedback"; u = "$base/?tab=practice&sim=0&pick=0";       w = 1366; h = 1200 },
  @{ n = "09-about-evaluation";  u = "$base/?tab=about";                       w = 1366; h = 1300 },
  @{ n = "10-mobile-empty";      u = "$base/";                                 w = 500;  h = 1100 }
)
try {
  foreach ($s in $shots) {
    if ($env:SHOOT_ONLY_MISSING -and (Test-Path (Join-Path $out ($s.n + ".png")))) { continue }
    $file = Join-Path $out ($s.n + ".png")
    $candidate = Join-Path $profileDir ($s.n + ".png")
    $p = Start-Process -FilePath $edge -ArgumentList "--headless","--disable-gpu","--no-sandbox","--disable-extensions","--hide-scrollbars","--user-data-dir=$profileDir","--virtual-time-budget=8000","--screenshot=$candidate","--window-size=$($s.w),$($s.h)",$s.u -PassThru -WindowStyle Hidden
    $null = $p.WaitForExit(60000)
    if (-not $p.HasExited) { & taskkill /PID $p.Id /T /F | Out-Null }
    if ($p.ExitCode -eq 0 -and (Test-Path -LiteralPath $candidate)) { Copy-Item -LiteralPath $candidate -Destination $file -Force }
    else { throw "Screenshot failed for $($s.n). Existing image preserved." }
    "{0}: captured" -f $s.n
  }
} finally {
  & taskkill /PID $srv.Id /T /F 2>$null | Out-Null
}
