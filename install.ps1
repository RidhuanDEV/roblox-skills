# Installs every GameDev skill (gamedev-*/SKILL.md) into the user skill folders of Claude Code, Codex,
# Gemini CLI and Antigravity. Only gamedev-* folders are replaced; other skills are left alone.
# Run with: powershell -ExecutionPolicy Bypass -File .\install.ps1
$ErrorActionPreference = 'Stop'

$ClaudeDir = if ($env:CLAUDE_CONFIG_DIR) { $env:CLAUDE_CONFIG_DIR } else { Join-Path $HOME '.claude' }
$CodexDir  = if ($env:CODEX_HOME) { $env:CODEX_HOME } else { Join-Path $HOME '.codex' }

$SkillFolders = @(
    Get-ChildItem -LiteralPath $PSScriptRoot -Directory -Filter 'gamedev-*' | Where-Object {
        Test-Path -LiteralPath (Join-Path $_.FullName 'SKILL.md') -PathType Leaf
    } | Sort-Object Name | ForEach-Object { $_.Name }
)
if ($SkillFolders.Count -eq 0) {
    throw "No gamedev-* skill folders with SKILL.md found under $PSScriptRoot."
}

$TargetRoots = @(
    (Join-Path $HOME '.gemini\config\skills'),
    (Join-Path $HOME '.gemini\skills'),
    (Join-Path $ClaudeDir 'skills'),
    (Join-Path $HOME '.agents\skills'),
    (Join-Path $CodexDir 'skills')
)

foreach ($Root in $TargetRoots) {
    New-Item -ItemType Directory -Force -Path $Root | Out-Null
    foreach ($Folder in $SkillFolders) {
        $DstPath = Join-Path $Root $Folder
        $Existing = Get-Item -LiteralPath $DstPath -Force -ErrorAction SilentlyContinue
        if ($null -ne $Existing) {
            if (($Existing.Attributes -band [System.IO.FileAttributes]::ReparsePoint) -ne 0) {
                # A junction or symlink: remove only the link, never the folder it points to.
                [System.IO.Directory]::Delete($Existing.FullName, $false)
            } else {
                Remove-Item -LiteralPath $DstPath -Recurse -Force
            }
        }
        Copy-Item -Recurse -Force -Path (Join-Path $PSScriptRoot $Folder) -Destination $DstPath
    }
    Write-Host "Synced $($SkillFolders.Count) GameDev skills to: $Root"
}
Write-Host "Done. Restart your agent so it picks up the skills."
