# Installs every GameDev skill (gamedev-*/SKILL.md) into the user skill folders of Claude Code, Codex,
# Gemini CLI and Antigravity. Only gamedev-* folders are replaced; other skills are left alone.
#
# The install is transactional: every skill is staged and verified first, then swapped in by rename.
# Any failure restores the previous folders in every root already changed.
#
# Run with: powershell -ExecutionPolicy Bypass -File .\install.ps1 [-DryRun] [-Target claude,codex,agents,gemini,gemini-config|all]
param(
    [switch]$DryRun,
    [string[]]$Target = @('all')
)
$ErrorActionPreference = 'Stop'
# powershell -File passes "a,b" as one string, so split on commas here.
$Target = @($Target | ForEach-Object { $_ -split ',' } | ForEach-Object { $_.Trim() } | Where-Object { $_ })
foreach ($Name in $Target) {
    if (@('all', 'claude', 'codex', 'agents', 'gemini', 'gemini-config') -notcontains $Name) {
        throw "Unknown target: $Name. Use claude, codex, agents, gemini, gemini-config or all."
    }
}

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

$RootsByName = [ordered]@{
    'gemini-config' = (Join-Path $BaseDir '.gemini\config\skills')
    'gemini'        = (Join-Path $BaseDir '.gemini\skills')
    'claude'        = (Join-Path $ClaudeDir 'skills')
    'agents'        = (Join-Path $BaseDir '.agents\skills')
    'codex'         = (Join-Path $CodexDir 'skills')
}
$TargetRoots = New-Object System.Collections.Generic.List[string]
foreach ($Name in $Target) {
    $Names = if ($Name -eq 'all') { @($RootsByName.Keys) } else { @($Name) }
    foreach ($Each in $Names) {
        if (-not $TargetRoots.Contains($RootsByName[$Each])) { $TargetRoots.Add($RootsByName[$Each]) }
    }
}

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

# Leftovers from an interrupted run hold the only copy of a previous install: never delete them here.
foreach ($Root in $TargetRoots) {
    if (Test-Path -LiteralPath $Root -PathType Container) {
        $Leftover = @(Get-ChildItem -LiteralPath $Root -Directory -Force |
            Where-Object { $_.Name -like '.gamedev-staging-*' -or $_.Name -like '.gamedev-backup-*' })
        if ($Leftover.Count -gt 0) {
            throw ("An interrupted install left $($Leftover[0].FullName). Restore any gamedev-* folder inside a " +
                ".gamedev-backup-* directory to $Root, then remove both leftovers.")
        }
    }
}

function Test-IsLink([string]$Path) {
    $Item = Get-Item -LiteralPath $Path -Force -ErrorAction SilentlyContinue
    return ($null -ne $Item -and ($Item.Attributes -band [System.IO.FileAttributes]::ReparsePoint) -ne 0)
}

if ($DryRun) {
    foreach ($Root in $TargetRoots) {
        Write-Host "Would sync $($SkillFolders.Count) GameDev skills to: $Root"
        foreach ($Folder in $SkillFolders) {
            $Path = Join-Path $Root $Folder
            if (Test-IsLink $Path) { Write-Host "  replace link  $Folder" }
            elseif (Test-Path -LiteralPath $Path) { Write-Host "  replace       $Folder" }
            else { Write-Host "  install       $Folder" }
        }
    }
    Write-Host 'Dry run: nothing was changed.'
    exit 0
}

# Not Get-FileHash: when PowerShell 7 starts Windows PowerShell 5.1, the inherited PSModulePath can hide that cmdlet.
function Get-Sha256([string]$Path) {
    $Algorithm = [System.Security.Cryptography.SHA256]::Create()
    $Stream = [System.IO.File]::OpenRead($Path)
    try {
        return [System.BitConverter]::ToString($Algorithm.ComputeHash($Stream)).Replace('-', '')
    } finally {
        $Stream.Dispose()
        $Algorithm.Dispose()
    }
}

function Get-TreeDigest([string]$Directory) {
    $Base = (Resolve-Path -LiteralPath $Directory).ProviderPath.TrimEnd('\') + '\'
    $Lines = Get-ChildItem -LiteralPath $Directory -Recurse -File -Force |
        Where-Object { $_.FullName -notmatch '\\__pycache__\\' } |
        ForEach-Object { $_.FullName.Substring($Base.Length) + ' ' + (Get-Sha256 $_.FullName) } |
        Sort-Object
    return ($Lines -join "`n")
}

# Windows PowerShell 5.1 Remove-Item -Recurse can follow nested junctions, and the .NET Framework
# recursive delete refuses them. Walk the tree: links are removed as links and never entered.
function Remove-TreeSafe([string]$Path) {
    $Item = Get-Item -LiteralPath $Path -Force -ErrorAction SilentlyContinue
    if ($null -eq $Item) { return }
    if (($Item.Attributes -band [System.IO.FileAttributes]::ReparsePoint) -ne 0) {
        if ($Item.PSIsContainer) { [System.IO.Directory]::Delete($Item.FullName, $false) }
        else { [System.IO.File]::Delete($Item.FullName) }
    } elseif ($Item.PSIsContainer) {
        foreach ($Child in @(Get-ChildItem -LiteralPath $Item.FullName -Force)) { Remove-TreeSafe $Child.FullName }
        [System.IO.Directory]::Delete($Item.FullName, $false)
    } else {
        $Item.Attributes = [System.IO.FileAttributes]::Normal
        [System.IO.File]::Delete($Item.FullName)
    }
}

$Txn = (Get-Date -Format 'yyyyMMddHHmmss') + '-' + $PID
$FailAt = if ($ProfileOverride -and $env:GAMEDEV_TEST_FAIL_AFTER_SWAPS) { [int]$env:GAMEDEV_TEST_FAIL_AFTER_SWAPS } else { -1 }
$Swaps = New-Object System.Collections.Generic.List[object]
$ActiveRoots = New-Object System.Collections.Generic.List[object]  # aliased roots are skipped
$Committed = $false

try {
    # Phase 1: stage and verify every root. Nothing installed is touched yet.
    foreach ($Root in $TargetRoots) {
        New-Item -ItemType Directory -Force -Path $Root | Out-Null
        $ResolvedRoot = (Resolve-Path -LiteralPath $Root).ProviderPath
        $Stage = Join-Path $ResolvedRoot ".gamedev-staging-$Txn"
        if (Test-Path -LiteralPath $Stage) {
            Write-Host "Skipping ${Root}: it is the same folder as a root already staged"
            continue
        }
        New-Item -ItemType Directory -Path $Stage | Out-Null
        $ActiveRoots.Add([pscustomobject]@{ Root = $Root; Resolved = $ResolvedRoot })
        foreach ($Folder in $SkillFolders) {
            $Source = Join-Path $PSScriptRoot $Folder
            $Staged = Join-Path $Stage $Folder
            Copy-Item -Recurse -LiteralPath $Source -Destination $Staged
            @(Get-ChildItem -LiteralPath $Staged -Recurse -Directory -Force -Filter '__pycache__') |
                ForEach-Object { Remove-TreeSafe $_.FullName }
            if ((Get-TreeDigest $Source) -ne (Get-TreeDigest $Staged)) {
                throw "Staged copy of $Folder does not match the source."
            }
            if ($Folder -eq 'gamedev-router') {
                $StagedRegistry = Join-Path $Staged 'registry.json'
                Copy-Item -LiteralPath $Registry -Destination $StagedRegistry
                if ((Get-Sha256 $Registry) -ne (Get-Sha256 $StagedRegistry)) {
                    throw 'Staged registry differs from the source.'
                }
            }
        }
    }

    # Phase 2: swap by rename. Each swap is recorded before it starts so a failure can be undone.
    foreach ($Active in $ActiveRoots) {
        $ResolvedRoot = $Active.Resolved
        $Backup = Join-Path $ResolvedRoot ".gamedev-backup-$Txn"
        New-Item -ItemType Directory -Path $Backup | Out-Null
        foreach ($Folder in $SkillFolders) {
            if ($FailAt -ge 0 -and $Swaps.Count -ge $FailAt) {
                throw "Injected failure after $($Swaps.Count) swaps."
            }
            $DstPath = Join-Path $ResolvedRoot $Folder
            $Swaps.Add([pscustomobject]@{ Root = $ResolvedRoot; Folder = $Folder })
            if ($null -ne (Get-Item -LiteralPath $DstPath -Force -ErrorAction SilentlyContinue)) {
                if (-not (Test-IsLink $DstPath)) {
                    $ResolvedDestination = (Resolve-Path -LiteralPath $DstPath).ProviderPath
                    if ((Split-Path -Parent $ResolvedDestination) -ne $ResolvedRoot) {
                        throw "Refusing to replace a destination outside its skill root: $DstPath"
                    }
                }
                # Renaming a junction or symlink moves the link itself, never the folder it points to.
                [System.IO.Directory]::Move($DstPath, (Join-Path $Backup $Folder))
            }
            [System.IO.Directory]::Move((Join-Path (Join-Path $ResolvedRoot ".gamedev-staging-$Txn") $Folder), $DstPath)
        }
    }
    $Committed = $true
} finally {
    # Runs on errors and on Ctrl+C. A placed folder is ours only if its staged copy has left staging.
    if (-not $Committed) {
        Write-Host 'Install failed; restoring the previous GameDev skills.'
        $Kept = $false
        for ($Index = $Swaps.Count - 1; $Index -ge 0; $Index--) {
            $Swap = $Swaps[$Index]
            $Placed = Join-Path $Swap.Root $Swap.Folder
            $StagedCopy = Join-Path (Join-Path $Swap.Root ".gamedev-staging-$Txn") $Swap.Folder
            $BackedUp = Join-Path (Join-Path $Swap.Root ".gamedev-backup-$Txn") $Swap.Folder
            if (-not (Test-Path -LiteralPath $StagedCopy)) { Remove-TreeSafe $Placed }
            if ($null -ne (Get-Item -LiteralPath $BackedUp -Force -ErrorAction SilentlyContinue)) {
                [System.IO.Directory]::Move($BackedUp, $Placed)
            }
        }
        foreach ($Active in $ActiveRoots) {
            Remove-TreeSafe (Join-Path $Active.Resolved ".gamedev-staging-$Txn")
            $Backup = Join-Path $Active.Resolved ".gamedev-backup-$Txn"
            if (Test-Path -LiteralPath $Backup) {
                if (@(Get-ChildItem -LiteralPath $Backup -Force).Count -eq 0) {
                    [System.IO.Directory]::Delete($Backup, $false)
                } else {
                    Write-Host "Kept $Backup; it still holds part of the previous install."
                    $Kept = $true
                }
            }
        }
        if ($Kept) {
            Write-Host 'Rollback incomplete: restore the folders listed above by hand.'
        } else {
            Write-Host 'Rolled back. No GameDev skill folder was changed.'
        }
    }
}

# Phase 3: the new install is in place everywhere; remove this run's staging and backups.
foreach ($Active in $ActiveRoots) {
    [System.IO.Directory]::Delete((Join-Path $Active.Resolved ".gamedev-staging-$Txn"), $false)
    Remove-TreeSafe (Join-Path $Active.Resolved ".gamedev-backup-$Txn")
    Write-Host "Synced $($SkillFolders.Count) GameDev skills to: $($Active.Root)"
}
Write-Host 'Done. Restart your agent so it picks up the skills.'
