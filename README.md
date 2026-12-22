# FPV Navigator

Fly through a FreeCAD model or Blender scene with an EdgeTX radio over direct USB or the wireless [ELRS Dongle](https://github.com/peburke/ELRS-Dongle). The radio controls the 3D viewport. Your model and Blender render camera stay in place.

[Install on Windows](docs/INSTALL.md) · [First flight and controls](docs/FLYING.md) · [Wireless dongle firmware](https://github.com/peburke/ELRS-Dongle)

## FPV Navigator in action

These scripted flights use FPV Navigator's viewport controls to circle each model while changing altitude and bank angle.

| FreeCAD | Blender |
| --- | --- |
| ![Banking around a curved CAD part and descending toward the ground grid](docs/images/freecad-flight.gif) | ![Flying a full circuit around a motorcycle mesh in Blender](docs/images/blender-flight.gif) |

### FreeCAD

![Banked FPV view of a curved CAD part above the ground grid, with the RadioMaster dock open](docs/images/freecad.png)

The RadioMaster dock shows the quad’s altitude, throttle and wireless channel inputs as you fly around a part.

### Blender

![FPV pass beside a blue motorcycle mesh with the RadioMaster Acro sidebar open](docs/images/blender.png)

The FPV sidebar shows altitude and throttle during a close pass. Use **Stop and restore view** to return to your original viewport.

## What you can do

- Fly in Acro mode with body-relative roll, pitch and yaw, thrust, gravity and drag.
- Land on the XY ground plane at Z = 0 or on visible geometry. Slide along walls and take off again.
- Switch between a 10° FPV camera uptilt and a level camera mount.
- Use FreeCAD's orbit mode for precise CAD inspection.

| Tested host | Integration | Collision surfaces |
| --- | --- | --- |
| FreeCAD 1.1, Windows x64 | Python macro and startup module | Tessellated CAD faces, mesh triangles and standalone curves |
| Blender 5.2, Windows x64 | 3D Viewport sidebar add-on | Visible evaluated meshes |

## Direct USB with EdgeTX

**Use any EdgeTX radio that supports the standard [Classic Joystick format](https://github.com/EdgeTX/edgetx-user-manual/blob/2.12/edgetx-how-to/joystick-mapping-information-for-game-developers.md).** No ELRS module or receiver is needed for wired flight.

1. Connect the radio's USB data port to the PC with a data cable. Choose **USB Joystick** and use **Classic** if offered.
2. Set channels 1�4 to TAER (throttle, aileron, elevator, rudder). Assign three-position switches to channels 5 and 6. See the [flight guide](docs/FLYING.md).
3. Look for **EdgeTX USB** in the FreeCAD dock or the Blender FPV sidebar during flight.

The RadioMaster GX10 and Boxer have been tested over USB. Other models are expected to work when they expose the same USB ID and report layout. Custom Advanced layouts and generic gamepads are outside the supported configuration.

## Wireless flight with the ELRS Dongle

**Any EdgeTX radio with a compatible internal or external ExpressLRS module should work through the dongle.** The RadioMaster GX10 is the tested example. Other models have not been individually verified.

FPV Navigator identifies the dongle as `RadioMaster Wireless Joystick` regardless of the transmitter brand. Bind a compatible receiver to your transmitter and configure the receiver for CRSF output. Map CH1–4 to throttle, aileron, elevator and rudder (TAER). Assign CH5 to speed and pause and CH6 to camera angle and reset.

Some [ExpressLRS switch configurations](https://www.expresslrs.org/software/switch-config/) transmit only two positions on CH5. In that case, normal speed and pause work, but the middle position for precision mode is unavailable.

[![ELRS Dongle](https://github.com/user-attachments/assets/eb5f7429-112b-47e9-9832-870cd60de492)](https://github.com/peburke/ELRS-Dongle)

See the [ELRS-Dongle project](https://github.com/peburke/ELRS-Dongle) for wiring, firmware and printable enclosure files.

## Quick start

1. [Download the ZIP](https://github.com/peburke/FPV-Navigator/archive/refs/heads/main.zip), extract it, close both applications and open PowerShell in the directory containing `install.ps1`.
2. Run `.\install.ps1` with Python and pip available. See the [installation guide](docs/INSTALL.md) for single-app installation and manual setup.
3. Open a model. In FreeCAD, check **FPV quad | Acro**. In Blender, enable **RadioMaster FPV** in Preferences, then press **N** in the 3D Viewport and choose **FPV → Start FPV**.
4. Set channels 5 and 6 low. Focus the viewport and lower throttle fully. Raise it just above halfway to lift off.

Acro holds attitude when you release the sticks. Apply opposite stick input to level out. To recover, move channel 6 high, lower throttle and return channel 6 low.

This is a model exploration tool with scene-scaled physics. The collision hull is a sphere. It does not simulate individual propellers, damage or a calibrated real aircraft.
