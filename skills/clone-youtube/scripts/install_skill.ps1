$ErrorActionPreference = "Stop"
$RepoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path

$Targets = @(
    (Join-Path $env:USERPROFILE ".gemini\config\skills\clone-youtube"),
    (Join-Path $env:USERPROFILE ".claude\skills\clone-youtube")
)

foreach ($Dst in $Targets) {
    $Parent = Split-Path -Parent $Dst
    if (-not (Test-Path $Parent)) {
        New-Item -ItemType Directory -Force -Path $Parent | Out-Null
    }
    if (Test-Path $Dst) {
        $Item = Get-Item $Dst -Force
        if ($Item.FullName -eq $RepoRoot) {
            Write-Host "[SKIP] Repo is already located directly at $Dst"
            continue
        }
        Remove-Item -Recurse -Force $Dst
    }
    New-Item -ItemType Junction -Path $Dst -Target $RepoRoot | Out-Null
    Write-Host "[INSTALLED] Linked Junction: $Dst -> $RepoRoot"
}
