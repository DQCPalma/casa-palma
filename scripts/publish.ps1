# Casa Palma: create/reuse a PRIVATE GitHub repository and publish the complete archive.
# Run from the extracted repository: powershell -ExecutionPolicy Bypass -File .\scripts\publish.ps1
[CmdletBinding()]
param(
    [string]$GithubOwner = 'DQCPalma',
    [string]$RepoName = 'casa-palma',
    [switch]$ManualRepo
)
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
function Check-Exit([string]$Step) {
    if ($LASTEXITCODE -ne 0) { throw "$Step failed (exit code $LASTEXITCODE)." }
}
$root = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
Set-Location $root
if (-not (Get-Command git -ErrorAction SilentlyContinue)) { throw 'Git is required: https://git-scm.com/download/win' }
if (-not (Get-Command python -ErrorAction SilentlyContinue)) { throw 'Python 3 is required: https://www.python.org/downloads/' }
$fullRepo = "$GithubOwner/$RepoName"
$remote = "https://github.com/$fullRepo.git"
Write-Host 'Checking SHA-256 integrity of archived files...'
python scripts/verify_assets.py
Check-Exit 'Asset verification'
$tooLarge = @(Get-ChildItem -Path assets -Recurse -File | Where-Object { $_.Length -ge 100MB })
if ($tooLarge.Count -gt 0) { throw 'Found files >=100 MB; GitHub rejects these without LFS.' }

$gh = Get-Command gh -ErrorAction SilentlyContinue
if ($gh -and -not $ManualRepo) {
    gh auth status *> $null
    if ($LASTEXITCODE -ne 0) { throw 'Authenticate on this computer first: gh auth login' }
    $visibility = & gh repo view $fullRepo --json visibility --jq '.visibility' 2>$null
    if ($LASTEXITCODE -ne 0) {
        Write-Host "Creating PRIVATE repository $fullRepo..."
        & gh repo create $fullRepo --private --description 'Casa Palma | Architecture, interiors and 3D project archive'
        Check-Exit 'Create private repository'
        $visibility = & gh repo view $fullRepo --json visibility --jq '.visibility'
        Check-Exit 'Check repository visibility'
    }
    if ($visibility.Trim() -ne 'PRIVATE') { throw "Repository $fullRepo is not PRIVATE; publishing cancelled." }
} else {
    Write-Host 'GitHub CLI is unavailable or ManualRepo was selected.'
    Write-Host "Create an EMPTY PRIVATE repository named '$RepoName' under '$GithubOwner' at https://github.com/new"
    $confirmation = Read-Host "After confirming PRIVATE visibility on GitHub, type PRIVATE to publish"
    if ($confirmation -cne 'PRIVATE') { throw 'Publishing cancelled: private repository not confirmed.' }
}
if (-not (Test-Path '.git')) {
    git init -b main
    Check-Exit 'Initialize Git'
}
$branch = (& git branch --show-current).Trim()
if ($branch -ne 'main') { throw "The active branch is '$branch', not 'main'; resolve it before publishing." }
$origin = & git remote get-url origin 2>$null
if ($LASTEXITCODE -ne 0 -or [string]::IsNullOrWhiteSpace($origin)) {
    git remote add origin $remote
    Check-Exit 'Add origin'
} elseif ($origin -ne $remote -and $origin -ne "git@github.com:$fullRepo.git") {
    throw "An unrelated remote is configured: $origin. Nothing was pushed."
}
git add --all
Check-Exit 'Stage files'
$staged = & git diff --cached --name-only
Check-Exit 'Inspect staged changes'
if ($staged) {
    git commit -m 'chore: archive Casa Palma plans, decisions, history and viewer starter'
    Check-Exit 'Create commit'
} else {
    Write-Host 'No new changes to commit.'
}
git push -u origin main
Check-Exit 'Push main'
Write-Host "SUCCESS: https://github.com/$fullRepo"
