<#
Keeps a read-only copy of the project's documents in one folder on a Windows computer.

GitHub is the only place where anyone writes. This script only reads from it, without a key (the
repositories are public), and writes only inside the folder it is given:

  README.txt         what the folder is
  LAST_COPY.txt      when the last copy ran, what it holds, and any trouble
  <source>\          the documents of one branch, replaced whole when that branch has changed

It refuses a folder that holds other things. How to install, run and remove it:
docs/knowledge/DOCUMENTATION_MAINTENANCE.md, "The copy on the owner's computer".

  powershell -NoProfile -ExecutionPolicy Bypass -File Copy-ProjectRecord.ps1 -Folder "<folder>"

Exit code 0: every source is up to date. 1: at least one could not be read; the older copy stays.
#>
param(
    [Parameter(Mandatory = $true)][string]$Folder,
    [switch]$All
)

$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
[Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor [Net.SecurityProtocolType]::Tls12
Add-Type -AssemblyName System.IO.Compression
Add-Type -AssemblyName System.IO.Compression.FileSystem

$Owner = 'WB-DevWorld'
# Optional: a branch that has been merged and deleted. Its last copy is then taken away.
$Sources = @(
    @{ Name = 'CETECH-ERPNext'; Repo = 'CETECH-ERPNext'; Ref = 'main'; Only = '' },
    @{ Name = 'cetech_pim'; Repo = 'cetech_pim'; Ref = 'main'; Only = '' },
    @{ Name = 'cetech_commerce_bridge'; Repo = 'cetech_commerce_bridge'; Ref = 'main'; Only = '' },
    @{ Name = 'Status - project'; Repo = 'CETECH-ERPNext'; Ref = 'claude/project-thread-fnelpr'; Only = 'docs/status/PROJECT_STATUS.md'; Optional = $true },
    @{ Name = 'Status - launch'; Repo = 'CETECH-ERPNext'; Ref = 'claude/launch-status'; Only = 'docs/status/LAUNCH_STATUS.md'; Optional = $true }
)
$Kinds = @('.md', '.yaml', '.yml', '.txt')
$Mark = '.cetech-project-record'

function Test-Wanted([string]$Path, [string]$Only) {
    if ($Only -and -not $Path.StartsWith($Only)) { return $false }
    $kind = [IO.Path]::GetExtension($Path).ToLowerInvariant()
    if ($kind -eq '.md') { return $true }
    return ($Kinds -contains $kind) -and $Path.StartsWith('docs/')
}

function Get-Status($Problem) {
    $response = $Problem.Exception.Response
    if ($response) { return [int]$response.StatusCode }
    return 0
}

function Get-Commit($Source) {
    $ref = [Uri]::EscapeDataString($Source.Ref)
    $answer = Invoke-WebRequest -UseBasicParsing -TimeoutSec 60 -Uri "https://api.github.com/repos/$Owner/$($Source.Repo)/commits/$ref" -Headers @{ Accept = 'application/vnd.github.sha' }
    $text = $answer.Content
    if ($text -is [byte[]]) { $text = [Text.Encoding]::ASCII.GetString($text) }
    $text = "$text".Trim()
    if ($text -notmatch '^[0-9a-f]{40}$') { throw 'GitHub gave no commit.' }
    return $text
}

function Copy-Source($Source, [string]$Commit, [string]$Root) {
    $fresh = Join-Path $Root ('.new-' + $Source.Name)
    $final = Join-Path $Root $Source.Name
    $zip = Join-Path $Root '.download.zip'
    if (Test-Path -LiteralPath $fresh) { Remove-Item -LiteralPath $fresh -Recurse -Force }
    Invoke-WebRequest -UseBasicParsing -TimeoutSec 300 -Uri "https://codeload.github.com/$Owner/$($Source.Repo)/zip/$Commit" -OutFile $zip
    [void](New-Item -ItemType Directory -Path $fresh)
    $inside = [IO.Path]::GetFullPath($fresh) + [IO.Path]::DirectorySeparatorChar
    $count = 0
    $archive = [IO.Compression.ZipFile]::OpenRead($zip)
    try {
        foreach ($entry in $archive.Entries) {
            $cut = $entry.FullName.IndexOf('/')
            if ($cut -lt 0 -or $entry.FullName.EndsWith('/')) { continue }
            $path = $entry.FullName.Substring($cut + 1)
            if (-not (Test-Wanted $path $Source.Only)) { continue }
            $goal = [IO.Path]::GetFullPath((Join-Path $fresh $path))
            if (-not $goal.StartsWith($inside)) { throw "Refused a file outside the folder: $path" }
            [void][IO.Directory]::CreateDirectory([IO.Path]::GetDirectoryName($goal))
            [IO.Compression.ZipFileExtensions]::ExtractToFile($entry, $goal, $true)
            $count++
        }
    }
    finally { $archive.Dispose() }
    Remove-Item -LiteralPath $zip -Force
    if ($count -eq 0) { throw 'The download held no documents.' }
    if (Test-Path -LiteralPath $final) { Remove-Item -LiteralPath $final -Recurse -Force }
    Move-Item -LiteralPath $fresh -Destination $final
    return $count
}

# The folder: new, empty, or made by this script. Anything else is left alone.
$Folder = [IO.Path]::GetFullPath($Folder)
if (-not (Test-Path -LiteralPath $Folder)) { [void](New-Item -ItemType Directory -Path $Folder) }
$markFile = Join-Path $Folder $Mark
if (-not (Test-Path -LiteralPath $markFile)) {
    if (@(Get-ChildItem -LiteralPath $Folder -Force).Count -gt 0) {
        Write-Output "STOPPED: $Folder holds other things and was not made by this script."
        exit 2
    }
    Set-Content -LiteralPath $markFile -Value '{}' -Encoding ASCII
}

$known = @{}
try {
    $saved = Get-Content -LiteralPath $markFile -Raw | ConvertFrom-Json
    foreach ($property in $saved.PSObject.Properties) { $known[$property.Name] = $property.Value }
}
catch { $known = @{} }

$lines = @(); $faults = 0
foreach ($source in $Sources) {
    $name = $source.Name
    $final = Join-Path $Folder $name
    try {
        $commit = Get-Commit $source
        if (-not $All -and $known[$name] -eq $commit -and (Test-Path -LiteralPath $final)) {
            $lines += "OK      $name   $($source.Ref) at $($commit.Substring(0, 7))   no change"
            continue
        }
        $count = Copy-Source $source $commit $Folder
        $known[$name] = $commit
        $lines += "OK      $name   $($source.Ref) at $($commit.Substring(0, 7))   $count files copied"
    }
    catch {
        if ($source.Optional -and (@(404, 422) -contains (Get-Status $_))) {
            if (Test-Path -LiteralPath $final) { Remove-Item -LiteralPath $final -Recurse -Force }
            $known.Remove($name)
            $lines += "GONE    $name   the branch no longer exists; its pages are on main, under CETECH-ERPNext\docs\status"
            continue
        }
        $faults++
        $have = if ($known[$name]) { "the copy of $($known[$name].Substring(0, 7)) stays" } else { 'there is no copy yet' }
        $lines += "FAILED  $name   $have   $($_.Exception.Message)"
    }
}

# main holds an older launch status than its own branch. Two different ones would mislead, so the
# newest one stands in both places.
$page = 'docs/status/LAUNCH_STATUS.md'
$newest = Join-Path (Join-Path $Folder 'Status - launch') $page
$older = Join-Path (Join-Path $Folder 'CETECH-ERPNext') $page
if ((Test-Path -LiteralPath $newest) -and (Test-Path -LiteralPath $older)) {
    Copy-Item -LiteralPath $newest -Destination $older -Force
}

$known | ConvertTo-Json | Set-Content -LiteralPath $markFile -Encoding ASCII
$now = (Get-Date).ToUniversalTime().ToString('yyyy-MM-dd HH:mm') + ' UTC'
$head = if ($faults) { "BEHIND: $faults of $($Sources.Count) sources could not be read" } else { 'IN STEP with GitHub' }
@("Last copy: $now", $head, '') + $lines | Set-Content -LiteralPath (Join-Path $Folder 'LAST_COPY.txt') -Encoding UTF8
@'
THE PROJECT'S DOCUMENTS, COPIED FROM GITHUB

Do not write here: each copy replaces what changed. Write on GitHub, or ask an agent to.

Start with:   CETECH-ERPNext\PROJECT_KNOWLEDGE_INDEX.md
Today's state: "Status - project" and "Status - launch"
How fresh:    LAST_COPY.txt

Only documents are copied, so a link to a code file does not open here. It does on GitHub.
What this is and how to remove it: CETECH-ERPNext\docs\knowledge\DOCUMENTATION_MAINTENANCE.md
'@ | Set-Content -LiteralPath (Join-Path $Folder 'README.txt') -Encoding UTF8
Write-Output $head
$lines | ForEach-Object { Write-Output $_ }
if ($faults) { exit 1 }
exit 0
