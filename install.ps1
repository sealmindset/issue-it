# install.ps1 -- install or update /issue-it in Claude Code (Windows; also runs under pwsh elsewhere)
#
#   From a clone:     .\install.ps1
#   Without a clone:  irm https://raw.githubusercontent.com/sealmindset/issue-it/main/install.ps1 | iex
#   Replace files you changed after installing:  .\install.ps1 --overwrite
#     (under irm | iex there are no arguments: set $env:ISSUE_IT_OVERWRITE = "1" first)
#   Only check (what `/issue-it update` runs first; changes nothing):  .\install.ps1 --check
#     (under irm | iex: set $env:ISSUE_IT_CHECK = "1" first, and remove it afterwards)
#     exit 0 every installed file matches the latest, 2 an update is there, 1 the check could not be made
#
# Installs ~\.claude\commands\issue-it.md and ~\.claude\issue-it-support\ (scripts, references), plus copies of install.ps1, VERSION and CHANGELOG.md.
# Your config, state and lessons in ~\.claude\issue-it\ are never read, written, moved or removed here.
# The background job is macOS only for now; this installer does not turn it on anywhere.

$ErrorActionPreference = "Stop"

$Repo    = "sealmindset/issue-it"
$UserDir = if ($env:USERPROFILE) { $env:USERPROFILE } else { $HOME }
$Claude  = Join-Path $UserDir ".claude"
$CmdDir  = Join-Path $Claude "commands"
$Cmd     = Join-Path $CmdDir "issue-it.md"
$Sup     = Join-Path $Claude "issue-it-support"
$Rec     = Join-Path $Sup "INSTALLED"   # sha256 and path (relative to ~/.claude) of every file this installer wrote
# An argument this version does not know (a typo, or a flag from a newer version) is refused, never ignored:
# an ignored --check would install.
foreach ($a in $args) {
    if ($a -notin "--overwrite", "--check") { Write-Host "issue-it: unknown argument '$a' (known: --overwrite, --check). Nothing was changed."; exit 1 }
}
$Overwrite = ($args -contains "--overwrite") -or ($env:ISSUE_IT_OVERWRITE -eq "1")
$CheckOnly = ($args -contains "--check") -or ($env:ISSUE_IT_CHECK -eq "1")

function Sha($p) { (Get-FileHash -LiteralPath $p -Algorithm SHA256).Hash.ToLowerInvariant() }
function Rel($root, $p) { $p.Substring($root.Length + 1).Replace('\', '/') }
function IsLink($p) { $i = Get-Item -LiteralPath $p -Force -ErrorAction SilentlyContinue; $i -and ($i.Attributes -band [IO.FileAttributes]::ReparsePoint) }

$tmp = $null; $new = "$Sup.new.$PID"; $cmdNew = "$Cmd.new.$PID"
try {
    # --- where the files come from: this clone, or a fresh download ---------------------------------
    $src = $null
    if ($PSScriptRoot -and (Test-Path -LiteralPath (Join-Path $PSScriptRoot "commands/issue-it.md")) -and
        (Test-Path -LiteralPath (Join-Path $PSScriptRoot "support/scripts"))) { $src = $PSScriptRoot }
    if (-not $src) {
        $tmp = Join-Path ([IO.Path]::GetTempPath()) "issue-it-$PID"
        New-Item -ItemType Directory -Path $tmp -Force | Out-Null
        try {
            Invoke-WebRequest -UseBasicParsing "https://github.com/$Repo/archive/refs/heads/main.zip" -OutFile (Join-Path $tmp "r.zip")
            Expand-Archive -LiteralPath (Join-Path $tmp "r.zip") -DestinationPath $tmp -Force
        } catch { throw "could not download https://github.com/$Repo. Check the internet connection. Nothing was changed." }
        $src = Join-Path $tmp "issue-it-main"
    }
    $ver = (Get-Content -LiteralPath (Join-Path $src "VERSION") -Raw).Trim()

    # --- --check: compare what is installed with the latest, file by file, and change nothing -------
    # By content, not only by version number: a file edited after installing, or a release that changed a file
    # without a new number, is still a difference.
    if ($CheckOnly) {
        $supVer = Join-Path $Sup "VERSION"
        $have = if (Test-Path -LiteralPath $supVer -PathType Leaf) { (Get-Content -LiteralPath $supVer -Raw).Trim() } else { "none" }
        function Same($a, $b) { (Test-Path -LiteralPath $b -PathType Leaf) -and ((Sha $a) -eq (Sha $b)) }
        $differ = @()
        if (-not (Same (Join-Path $src "commands/issue-it.md") $Cmd)) { $differ += "commands/issue-it.md" }
        foreach ($x in "VERSION", "install.ps1", "CHANGELOG.md") {
            if (-not (Same (Join-Path $src $x) (Join-Path $Sup $x))) { $differ += "issue-it-support/$x" }
        }
        $srcSup = Join-Path $src "support"
        foreach ($f in Get-ChildItem -LiteralPath $srcSup -Recurse -File -Force) {
            $rel = Rel $srcSup $f.FullName
            if ("/$rel" -match '/__pycache__/|\.pyc$|/\.DS_Store$') { continue }
            if (-not (Same $f.FullName (Join-Path $Sup $rel))) { $differ += "issue-it-support/$rel" }
        }
        if ($differ.Count -eq 0) {
            Write-Host "/issue-it $have is up to date: every installed file matches the latest."
            exit 0
        }
        Write-Host "Update available: installed $have, latest $ver. $($differ.Count) installed files are missing or differ from the latest:"
        $differ | Sort-Object -CaseSensitive | ForEach-Object { Write-Host "  $_" }
        $log = Join-Path $src "CHANGELOG.md"
        if ($have -ne "none" -and $have -ne $ver -and (Test-Path -LiteralPath $log -PathType Leaf)) {
            Write-Host "What is new since ${have}:"
            $on = $false
            foreach ($l in Get-Content -LiteralPath $log) {
                if ($l -match '^## (\S+)') { if ($Matches[1] -eq $have) { break }; $on = $true }
                if ($on) { Write-Host $l }
            }
        }
        exit 2
    }

    # --- refuse to overwrite an installed file someone changed ----------------------------------------
    # A file is ours to replace when it is what we installed last time (INSTALLED), or already the new file.
    $known = @{}
    foreach ($m in @($Rec)) {
        if (Test-Path -LiteralPath $m -PathType Leaf) {
            foreach ($line in Get-Content -LiteralPath $m) {
                $f = $line -split '  ', 2
                if ($f.Count -eq 2) { $known["$($f[1])|$($f[0])"] = $true }
            }
        }
    }
    $changed = @()
    function Check($installed, $rel, $from) {
        if (IsLink $installed) { return "$installed (a link)" }
        if (-not (Test-Path -LiteralPath $installed -PathType Leaf)) { return $null }
        $h = Sha $installed
        if ((Test-Path -LiteralPath $from -PathType Leaf) -and ($h -eq (Sha $from))) { return $null }
        if ($known["$rel|$h"]) { return $null }
        return $installed
    }
    $changed += Check $Cmd "commands/issue-it.md" (Join-Path $src "commands/issue-it.md")
    if (IsLink $Sup) { $changed += "$Sup (a link)" }
    elseif (Test-Path -LiteralPath $Sup -PathType Container) {
        # every item, links included (a folder link is listed but not followed), as install.sh's find does
        foreach ($f in Get-ChildItem -LiteralPath $Sup -Recurse -Force) {
            $rel = Rel $Sup $f.FullName
            if ($f.LinkType) { $changed += "$($f.FullName) (a link)"; continue }
            if ($f.PSIsContainer -or $rel -eq "INSTALLED") { continue }
            # written by Python or the Finder, not by anyone
            if ("/$rel" -match '/__pycache__/|\.pyc$|/\.DS_Store$') { continue }
            $from = if ($rel -in "VERSION", "install.ps1", "CHANGELOG.md") { Join-Path $src $rel } else { Join-Path (Join-Path $src "support") $rel }
            $changed += Check $f.FullName "issue-it-support/$rel" $from
        }
    }
    $changed = @($changed | Where-Object { $_ })
    if ($changed.Count -gt 0 -and -not $Overwrite) {
        Write-Host "issue-it: not installed, because these files were changed or added after it was installed:"
        $changed | ForEach-Object { Write-Host "  $_" }
        Write-Host "Nothing was changed. Copy them somewhere if you want to keep them, then run: .\install.ps1 --overwrite"
        exit 1
    }

    # --- the version being replaced: none on a first install, unknown when it cannot be read -----------
    $verFile = Join-Path $Sup "VERSION"
    $before = if (Test-Path -LiteralPath $verFile -PathType Leaf) { "$(Get-Content -LiteralPath $verFile -Raw)".Trim() } elseif (Test-Path -LiteralPath $Sup) { "" } else { "none" }
    if (-not $before) { $before = "unknown" }

    # --- install: build the new copy beside the old one, then swap it in -----------------------------
    New-Item -ItemType Directory -Path $CmdDir -Force | Out-Null
    if (Test-Path -LiteralPath $new) { Remove-Item -LiteralPath $new -Recurse -Force }
    Copy-Item -LiteralPath (Join-Path $src "support") -Destination $new -Recurse
    foreach ($x in "VERSION", "install.ps1", "CHANGELOG.md") { Copy-Item -LiteralPath (Join-Path $src $x) -Destination (Join-Path $new $x) }
    Get-ChildItem -LiteralPath $new -Recurse -Directory -Filter __pycache__ | Remove-Item -Recurse -Force
    Get-ChildItem -LiteralPath $new -Recurse -File -Force | Where-Object { $_.Name -like "*.pyc" -or $_.Name -eq ".DS_Store" } | Remove-Item -Force
    Copy-Item -LiteralPath (Join-Path $src "commands/issue-it.md") -Destination $cmdNew
    $lines = @("$(Sha $cmdNew)  commands/issue-it.md")
    $lines += Get-ChildItem -LiteralPath $new -Recurse -File | ForEach-Object { "$(Sha $_.FullName)  issue-it-support/$(Rel $new $_.FullName)" } | Sort-Object -CaseSensitive
    [IO.File]::WriteAllText((Join-Path $new "INSTALLED"), (($lines -join "`n") + "`n"))
    if (Test-Path -LiteralPath $Sup) { Remove-Item -LiteralPath $Sup -Recurse -Force }
    Move-Item -LiteralPath $new -Destination $Sup
    Move-Item -LiteralPath $cmdNew -Destination $Cmd -Force

    Write-Host "Installed /issue-it $before -> ${ver}: ~\.claude\commands\issue-it.md and ~\.claude\issue-it-support\ (your config in ~\.claude\issue-it\ was not touched). Restart Claude Code, then run /issue-it watch <owner/repo>. The background job (/issue-it on) is macOS only for now."
} catch {
    Write-Host "issue-it: $($_.Exception.Message)"
    exit 1
} finally {
    if (Test-Path -LiteralPath $new) { Remove-Item -LiteralPath $new -Recurse -Force }
    if (Test-Path -LiteralPath $cmdNew) { Remove-Item -LiteralPath $cmdNew -Force }
    if ($tmp -and (Test-Path -LiteralPath $tmp)) { Remove-Item -LiteralPath $tmp -Recurse -Force }
}
