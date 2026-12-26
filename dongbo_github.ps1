ï»¿
$RepoUrl = "https://github.com/namnguyen7133-png/meo-nhabep.git"
if (-not (Test-Path ".git")) {
    git init
    git branch -M main
}
$remotes = git remote
if ($remotes -notcontains "origin" -and $RepoUrl -ne "") {
    git remote add origin $RepoUrl
}

$targets = @(
    "meo_nhabep.txt",
    "meo_nhabep.json",
    "meo_nhabep.html",
    "gom_bookmark.html",
    "hub_quay_vong.html",
    "reel_vong.txt",
    "mo_reel_vong.ps1",
    "mo_reel_vong.py",
    "mo_reel_vong.bat",
    "dongbo_github.ps1"
) | Where-Object { Test-Path $_ }

git add -- $targets
$status = git status --porcelain
if ($status) {
    $msg = "Cap nhat meo_nhabep " + (Get-Date -Format "yyyy-MM-dd HH:mm")
    git commit -m $msg
    git push -u origin main
    Write-Host "Da day len GitHub thanh cong." -ForegroundColor Green
} else {
    Write-Host "Khong co thay doi moi de day len GitHub." -ForegroundColor Yellow
}
