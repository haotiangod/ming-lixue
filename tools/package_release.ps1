# Package the complete mod into an internal test ZIP, or stage a Workshop update.
# Use an existing Workshop package as the metadata and cover template.
param(
    [string]$Python = "python",
    [string]$OutputDirectory,
    [string]$WorkshopTemplate
)

$ErrorActionPreference = "Stop"
$packageArgs = @("package")
if ($OutputDirectory) { $packageArgs += @("--output", $OutputDirectory) }
if ($WorkshopTemplate) { $packageArgs += @("--workshop-template", $WorkshopTemplate) }
& $Python (Join-Path $PSScriptRoot "package_release.py") @packageArgs
exit $LASTEXITCODE
