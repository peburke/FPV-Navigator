# Installation

[Overview](../README.md) · [Flight guide](FLYING.md)

## Requirements

Use 64-bit Windows with FreeCAD 1.1 (embedded Python 3.11), Blender 5.2 (embedded Python 3.13), or both. FreeCAD needs the bundled VTK Python modules. Use a separate Windows Python with pip to download the two application-specific drivers. The installer selects wheels for the host applications, regardless of the installer Python version.

## Install

1. Download and extract the [source ZIP](https://github.com/peburke/FPV-Navigator/archive/refs/heads/main.zip). Close the applications you are updating.
2. Open PowerShell in the extracted project root. Check that `python -m pip --version` works.
3. Review [install.ps1](../install.ps1) and run **one** of these commands.

```powershell
.\install.ps1
.\install.ps1 -Target FreeCAD
.\install.ps1 -Target Blender
```

The first command installs both integrations. It downloads hidapi 0.16.0 from the configured pip index into application-specific folders. Existing project files at the destinations below are moved to a unique folder under `%APPDATA%\FPV-Navigator-backups`. No administrator access is required for standard per-user paths.

### FreeCAD

Restart FreeCAD and open a document. The RadioMaster dock loads automatically. Choose **FPV quad | Acro** and check that the button reads **Disable navigation**, meaning navigation is on. If the panel is hidden, run **Macro → Macros → RadioMaster.FCMacro → Execute**. Check the live axis values before flying.

### Blender

Restart Blender. Open **Edit → Preferences → Add-ons**, search for **RadioMaster FPV** and enable it. Save preferences if auto-save is disabled. In a regular perspective 3D Viewport press **N**, choose **FPV**, then **Start FPV**. Use **Stop and restore view** before changing files or editing your scene.

## Manual installation

If PowerShell scripts are restricted or your user configuration paths differ, copy the files yourself. Close the relevant app first. Back up existing destinations. The paths below are relative to `%APPDATA%`.

| Source | Destination |
| --- | --- |
| `freecad/RadioMaster.FCMacro` | `FreeCAD\v1-1\Macro\RadioMaster.FCMacro` |
| `freecad/GX10Navigation` folder | `FreeCAD\v1-1\Mod\GX10Navigation` |
| `blender/gx_fpv` folder | `Blender Foundation\Blender\5.2\scripts\addons\gx_fpv` |

Run the corresponding command in PowerShell for each installed host. Use fresh dependency folders.

```powershell
python -m pip install --only-binary=:all: --no-deps --platform win_amd64 --implementation cp --python-version 3.11 --target "$env:APPDATA\FreeCAD\v1-1\Macro\RadioMasterLib" hidapi==0.16.0
python -m pip install --only-binary=:all: --no-deps --platform win_amd64 --implementation cp --python-version 3.13 --target "$env:APPDATA\Blender Foundation\Blender\5.2\scripts\addons\gx_fpv\driver" hidapi==0.16.0
```

## Update or uninstall

To update, close the host and rerun the installer for that host. To uninstall, disable the Blender add-on, close the host, and remove only the applicable destinations listed above. For FreeCAD also remove the dedicated `Macro\RadioMasterLib` folder. To roll back, restore the previous files from the backup directory to their corresponding destinations. Keep your other macros and add-ons intact.

## Troubleshooting

- **Missing hid or DLL load failed** — Check that the FreeCAD driver filename contains cp311 and the Blender driver contains cp313. Avoid mixing 32-bit and 64-bit packages.
- **FreeCAD dock missing** — Check **View → Panels → Report view** for startup errors. Confirm the macro and startup folder are in the versioned user directory.
- **Blender add-on missing** — Confirm that `gx_fpv\__init__.py` is directly inside the add-ons directory, without an extra folder from ZIP extraction.
- **Connected but no motion** — See [radio checks and recovery](FLYING.md#radio-checks-and-recovery).
