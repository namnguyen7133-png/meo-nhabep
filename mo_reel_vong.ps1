$root      = 'D:\meo_nhabep'
$listPath  = Join-Path $root 'reel_vong.txt'
$statePath = Join-Path $root 'reel_vong_state.json'
$logPath   = Join-Path $root 'nhat_ky_reel_vong.txt'

if (-not (Test-Path -LiteralPath $listPath)) {
    "$(Get-Date -Format 'yyyy-MM-dd HH:mm:ss') | LOI: Khong thay reel_vong.txt" | Out-File -FilePath $logPath -Append -Encoding UTF8
    exit 1
}

$links = @(Get-Content -LiteralPath $listPath -Encoding UTF8 | Where-Object { $_ -match '^https?://' })
if ($links.Count -eq 0) {
    "$(Get-Date -Format 'yyyy-MM-dd HH:mm:ss') | LOI: reel_vong.txt rong" | Out-File -FilePath $logPath -Append -Encoding UTF8
    exit 1
}

$index = 0
if (Test-Path -LiteralPath $statePath) {
    try {
        $st = Get-Content -LiteralPath $statePath -Raw -Encoding UTF8 | ConvertFrom-Json
        if ($null -ne $st.index) { $index = [int]$st.index }
    } catch {}
}

if ($index -ge $links.Count -or $index -lt 0) { $index = 0 }
$url = [string]$links[$index]
$stamp = Get-Date -Format 'yyyy-MM-dd HH:mm:ss'

Start-Process $url
"$stamp | [$($index + 1)/$($links.Count)] $url" | Out-File -FilePath $logPath -Append -Encoding UTF8

$nextIndex = if ($index + 1 -ge $links.Count) { 0 } else { $index + 1 }
@{ index = $nextIndex; last_url = $url; updated = $stamp; total = $links.Count } |
    ConvertTo-Json |
    Set-Content -LiteralPath $statePath -Encoding UTF8