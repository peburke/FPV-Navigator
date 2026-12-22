[CmdletBinding()]
param(
    [ValidateSet('Both','FreeCAD','Blender')][string]$Target='Both',
    [string]$AppDataRoot=$env:APPDATA
)
$ErrorActionPreference='Stop'
function Install-HidDriver([string]$Destination,[string]$Version) {
    python -m pip install --disable-pip-version-check --only-binary=:all: --no-deps --platform win_amd64 --implementation cp --python-version $Version --target $Destination 'hidapi==0.16.0'
    if ($LASTEXITCODE -ne 0) { throw "Driver installation failed for Python $Version" }
}
function Publish-FpvFolder([string]$Source,[string]$Destination) {
    New-Item -ItemType Directory -Force -Path (Split-Path $Destination) | Out-Null
    if (Test-Path -LiteralPath $Destination) {
        $backup=Join-Path $backupRoot (Split-Path $Destination -Leaf)
        New-Item -ItemType Directory -Force -Path $backupRoot | Out-Null
        Move-Item -LiteralPath $Destination -Destination $backup
        Write-Host "Previous version saved at $backup"
    }
    Copy-Item -LiteralPath $Source -Destination $Destination -Recurse
    Write-Host "Installed $Destination"
}
$token=[guid]::NewGuid().ToString()
$stage=Join-Path ([IO.Path]::GetTempPath()) "fpv-$token"
$backupRoot=Join-Path $AppDataRoot "FPV-Navigator-backups/$token"
New-Item -ItemType Directory -Path $stage | Out-Null
if ($Target -ne 'Blender') {
    Install-HidDriver "$stage/RadioMasterLib" '3.11'
}
if ($Target -ne 'FreeCAD') {
    Copy-Item "$PSScriptRoot/blender/gx_fpv" $stage -Recurse
    Install-HidDriver "$stage/gx_fpv/driver" '3.13'
}
if ($Target -ne 'Blender') {
    $fc=Join-Path $AppDataRoot 'FreeCAD/v1-1'
    Publish-FpvFolder "$stage/RadioMasterLib" "$fc/Macro/RadioMasterLib"
    Publish-FpvFolder "$PSScriptRoot/freecad/RadioMaster.FCMacro" "$fc/Macro/RadioMaster.FCMacro"
    Publish-FpvFolder "$PSScriptRoot/freecad/GX10Navigation" "$fc/Mod/GX10Navigation"
}
if ($Target -ne 'FreeCAD') {
    Publish-FpvFolder "$stage/gx_fpv" (Join-Path $AppDataRoot 'Blender Foundation/Blender/5.2/scripts/addons/gx_fpv')
}
