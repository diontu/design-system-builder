# Checks what the design-system skill needs, before anything else runs. Windows.
# macOS and Linux use preflight.sh. Needs nothing but Windows PowerShell 5.1 or PowerShell 7.
#
#   powershell -NoProfile -ExecutionPolicy Bypass -File preflight.ps1
#
# Prints one line per requirement. Ends with
#   READY python=<command> browser=<path>    (exit 0)
# or NOT READY, after an install command for each missing item (exit 1). Node is not needed.

$missing = $false
function Say($tag, $text) { Write-Output ("  {0,-8} {1}" -f $tag, $text) }
Write-Output "design-system requirements (Windows)"

# ---- Python 3.9+ (standard library only). "py" is the python.org launcher; "python" may be
# the Microsoft Store stub, which fails the version test below without installing anything.
$py = $null
foreach ($cand in @(@('py', '-3'), @('python'), @('python3'))) {
    $exe = $cand[0]
    $pyArgs = @($cand | Select-Object -Skip 1)
    if (-not (Get-Command $exe -ErrorAction SilentlyContinue)) { continue }
    & $exe @pyArgs -c "import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)" 2>$null | Out-Null
    if ($LASTEXITCODE -eq 0) {
        $py = ($cand -join ' ')
        $ver = & $exe @pyArgs -c "import platform; print(platform.python_version())"
        break
    }
}
if ($py) { Say 'ok' "Python $ver ($py)" }
else {
    $missing = $true
    Say 'MISSING' 'Python 3.9 or newer'
    Say '' 'install: winget install -e --id Python.Python.3.12   (then open a new terminal)'
    Say '' '     or: download it from https://www.python.org/downloads/windows/'
}

# ---- a browser that can render headless: Chromium family first (Edge ships with Windows), then Firefox
$browser = $null
if ($env:DS_BROWSER -and (Test-Path $env:DS_BROWSER)) { $browser = $env:DS_BROWSER }
$roots = @($env:ProgramFiles, ${env:ProgramFiles(x86)}, $env:LOCALAPPDATA) | Where-Object { $_ }
$apps = @('Google\Chrome\Application\chrome.exe', 'Chromium\Application\chrome.exe',
          'Microsoft\Edge\Application\msedge.exe', 'BraveSoftware\Brave-Browser\Application\brave.exe',
          'Mozilla Firefox\firefox.exe')
foreach ($app in $apps) {
    foreach ($r in $roots) {
        $p = Join-Path $r $app
        if (-not $browser -and (Test-Path $p)) { $browser = $p }
    }
}
if ($browser) { Say 'ok' "browser: $browser" }
else {
    $missing = $true
    Say 'MISSING' 'a Chromium browser (Chrome, Edge or Brave) or Firefox'
    Say '' 'install: winget install -e --id Google.Chrome'
}

# ---- network: the build downloads fonts, icons and React
try {
    Invoke-WebRequest -UseBasicParsing -Method Head -TimeoutSec 8 -Uri 'https://cdn.jsdelivr.net/npm/react@18.3.1/package.json' | Out-Null
    Say 'ok' 'network: jsDelivr reachable'
} catch {
    Say 'WARNING' "network: can't reach cdn.jsdelivr.net; fonts, icons and React download during the build (check the connection or proxy)"
}
Say 'ok' 'Node: not needed'

if (-not $missing) { Write-Output "READY python=$py browser=$browser"; exit 0 }
Write-Output "NOT READY: install what's missing above, then run this check again."
exit 1
