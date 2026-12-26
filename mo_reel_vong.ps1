$root = "D:\meo_nhabep"
$stateFile = Join-Path $root "state\reel_idx.txt"
$logFile = Join-Path $root ("logs\reel_vong_" + (Get-Date -Format "yyyyMMdd") + ".log")
$batchSize = 1

$src = Join-Path $root "reel_vong.txt"
if (-not (Test-Path $src)) {
    Add-Content $logFile "[$(Get-Date -Format 'HH:mm:ss')] NO_LINK_FILE reel_vong.txt"
    exit 0
}

$links = Get-Content $src -Encoding UTF8 |
    ForEach-Object { $_.Trim() } |
    Where-Object { $_ -match '^https?://' } |
    Select-Object -Unique

if (-not $links -or $links.Count -eq 0) {
    Add-Content $logFile "[$(Get-Date -Format 'HH:mm:ss')] EMPTY_LINKS in reel_vong.txt"
    exit 0
}

$idx = 0
if (Test-Path $stateFile) { [int]::TryParse((Get-Content $stateFile -Raw).Trim(), [ref]$idx) | Out-Null }
if ($idx -ge $links.Count -or $idx -lt 0) { $idx = 0 }

$end = [Math]::Min($idx + $batchSize - 1, $links.Count - 1)
for ($i = $idx; $i -le $end; $i++) {
    $chrome = "C:\Program Files\Google\Chrome\Application\chrome.exe"; if (-not (Test-Path $chrome)) { $chrome = "$env:LOCALAPPDATA\Google\Chrome\Application\chrome.exe" }; Start-Process -FilePath $chrome -ArgumentList '--profile-directory="Profile 3"', '--autoplay-policy=no-user-gesture-required', $links[$i] | Out-Null
    Start-Sleep -Seconds 2
}

$next = ($end + 1) % $links.Count
Set-Content -Path $stateFile -Value $next -NoNewline -Encoding ASCII
Add-Content $logFile "[$(Get-Date -Format 'HH:mm:ss')] OPEN $($idx+1)..$($end+1)/$($links.Count) from reel_vong.txt | next=$next"

