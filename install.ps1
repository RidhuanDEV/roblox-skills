# Installs every GameDev skill (gamedev-*/SKILL.md) into the user skill folders of Claude Code, Codex,
# Gemini CLI and Antigravity. Only gamedev-* folders are replaced; other skills are left alone.
# Run with: powershell -ExecutionPolicy Bypass -File .\install.ps1
$ErrorActionPreference = 'Stop'

$ProfileOverride = $env:GAMEDEV_PROFILE_ROOT
if ($ProfileOverride) {
    $IsolatedProfile = Get-Item -LiteralPath $ProfileOverride -Force
    if (-not [System.IO.Path]::IsPathRooted($ProfileOverride) -or -not $IsolatedProfile.PSIsContainer -or
        $IsolatedProfile.FullName -eq $IsolatedProfile.PSDrive.Root -or
        ($IsolatedProfile.Attributes -band [System.IO.FileAttributes]::ReparsePoint)) {
        throw 'GAMEDEV_PROFILE_ROOT must be an existing absolute directory.'
    }
    $BaseDir = $IsolatedProfile.FullName
    $ClaudeDir = Join-Path $BaseDir '.claude'
    $CodexDir = Join-Path $BaseDir '.codex'
} else {
    $BaseDir = $HOME
    $ClaudeDir = if ($env:CLAUDE_CONFIG_DIR) { $env:CLAUDE_CONFIG_DIR } else { Join-Path $BaseDir '.claude' }
    $CodexDir = if ($env:CODEX_HOME) { $env:CODEX_HOME } else { Join-Path $BaseDir '.codex' }
}

$SkillFolders = @(
    Get-ChildItem -LiteralPath $PSScriptRoot -Directory -Filter 'gamedev-*' | Where-Object {
        Test-Path -LiteralPath (Join-Path $_.FullName 'SKILL.md') -PathType Leaf
    } | Sort-Object Name | ForEach-Object { $_.Name }
)
if ($SkillFolders.Count -eq 0) {
    throw "No gamedev-* skill folders with SKILL.md found under $PSScriptRoot."
}
$Registry = Join-Path $PSScriptRoot 'registry/registry.json'
if ($SkillFolders -notcontains 'gamedev-router' -or -not (Test-Path -LiteralPath $Registry -PathType Leaf)) {
    throw "The GameDev router and registry are required under $PSScriptRoot."
}

$TargetRoots = @(
    (Join-Path $BaseDir '.gemini\config\skills'),
    (Join-Path $BaseDir '.gemini\skills'),
    (Join-Path $ClaudeDir 'skills'),
    (Join-Path $BaseDir '.agents\skills'),
    (Join-Path $CodexDir 'skills')
)

if ($ProfileOverride) {
    foreach ($Root in $TargetRoots) {
        $Ancestor = $Root
        while ($Ancestor -ne $BaseDir) {
            $Directory = Get-Item -LiteralPath $Ancestor -Force -ErrorAction SilentlyContinue
            if ($Directory -and ($Directory.Attributes -band [System.IO.FileAttributes]::ReparsePoint)) {
                throw "Isolated profile contains a linked directory: $Ancestor"
            }
            $Ancestor = Split-Path -Parent $Ancestor
        }
    }
}
foreach ($Root in $TargetRoots) {
    New-Item -ItemType Directory -Force -Path $Root | Out-Null
    $ResolvedRoot = (Resolve-Path -LiteralPath $Root).ProviderPath
    foreach ($Folder in $SkillFolders) {
        $DstPath = Join-Path $ResolvedRoot $Folder
        $Existing = Get-Item -LiteralPath $DstPath -Force -ErrorAction SilentlyContinue
        if ($null -ne $Existing) {
            if (($Existing.Attributes -band [System.IO.FileAttributes]::ReparsePoint) -ne 0) {
                # A junction or symlink: remove only the link, never the folder it points to.
                [System.IO.Directory]::Delete($Existing.FullName, $false)
            } else {
                $ResolvedDestination = (Resolve-Path -LiteralPath $DstPath).ProviderPath
                if ((Split-Path -Parent $ResolvedDestination) -ne $ResolvedRoot) {
                    throw "Refusing to replace a destination outside its skill root: $DstPath"
                }
                Remove-Item -LiteralPath $DstPath -Recurse -Force
            }
        }
        Copy-Item -Recurse -Force -LiteralPath (Join-Path $PSScriptRoot $Folder) -Destination $DstPath
        if ($Folder -eq 'gamedev-router') {
            Copy-Item -LiteralPath $Registry -Destination (Join-Path $DstPath 'registry.json')
        }
    }
    Write-Host "Synced $($SkillFolders.Count) GameDev skills to: $Root"
}
Write-Host "Done. Restart your agent so it picks up the skills."
