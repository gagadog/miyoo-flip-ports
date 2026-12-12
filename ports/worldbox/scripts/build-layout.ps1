param(
    [Parameter(Mandatory = $true)][string]$Apk,
    [string]$Out = (Join-Path $PSScriptRoot '..'),
    [switch]$KeepRaw
)

$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.IO.Compression.FileSystem

$root = (Resolve-Path -LiteralPath $Out).Path
$raw = Join-Path $root 'work\raw'
$game = Join-Path $root 'game'

if (-not (Test-Path -LiteralPath $Apk)) { throw "APK not found: $Apk" }

if (Test-Path -LiteralPath $raw) { Remove-Item -LiteralPath $raw -Recurse -Force }
New-Item -ItemType Directory -Force -Path $raw | Out-Null
Write-Host "Extracting $Apk ..."
[IO.Compression.ZipFile]::ExtractToDirectory($Apk, $raw)

if (Test-Path -LiteralPath $game) { Remove-Item -LiteralPath $game -Recurse -Force }
New-Item -ItemType Directory -Force -Path $game | Out-Null
Copy-Item -LiteralPath (Join-Path $raw 'lib') -Destination $game -Recurse -Force
Copy-Item -LiteralPath (Join-Path $raw 'assets') -Destination $game -Recurse -Force

# ad SDK native lib, not needed for the game
Remove-Item -LiteralPath (Join-Path $game 'lib\arm64-v8a\libapplovin-native-crash-reporter.so') -ErrorAction SilentlyContinue

# Unpack Mono assemblies into the standard Unity layout, keep the zips too.
$managed = Join-Path $game 'assets\bin\Data\Managed'
if (Test-Path -LiteralPath $managed) { Remove-Item -LiteralPath $managed -Recurse -Force }
[IO.Compression.ZipFile]::ExtractToDirectory((Join-Path $game 'assets\Mono\Managed.zip'), $managed)
[IO.Compression.ZipFile]::ExtractToDirectory((Join-Path $game 'assets\Mono\mono.zip'), (Join-Path $game 'assets\Mono'))

if (-not $KeepRaw) { Remove-Item -LiteralPath $raw -Recurse -Force }

$dlls = Get-ChildItem -LiteralPath $managed -Filter *.dll -File
$libs = Get-ChildItem -LiteralPath (Join-Path $game 'lib\arm64-v8a') -File -Filter *.so
Write-Host ("Done. libs={0} dlls={1} total={2:N1} MB" -f $libs.Count, $dlls.Count, (($libs | Measure-Object Length -Sum).Sum + ($dlls | Measure-Object Length -Sum).Sum) / 1MB)
Write-Host "Game layout: $game"
