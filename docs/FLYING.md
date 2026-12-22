# Flying with the GX10

[Overview](../README.md) · [Installation](INSTALL.md)

## Radio setup

Use a dedicated simulator model with no aircraft connected. Select USB joystick mode on the wired GX10 or connect a bound [ELRS dongle](https://github.com/peburke/ELRS-Dongle). Use one connection at a time. The software checks wireless first.

Set up TAER channel order with two three-position switches. The switch names depend on the radio model configuration. The midpoint of each switch should read near 0% in the FreeCAD panel, with endpoints near −100% and +100%.

| Channel | Input | Low / negative | High / positive |
| --- | --- | --- | --- |
| 1 | Left vertical | Minimum thrust | Maximum thrust |
| 2 | Right horizontal | Roll left | Roll right |
| 3 | Right vertical | Nose up | Nose down |
| 4 | Left horizontal | Yaw left | Yaw right |
| 5 | Flight speed | Normal | Pause |
| 6 | Camera and reset | 10° uptilt | Return to ground start |

Channel 5 in the middle runs at quarter speed. Channel 6 in the middle sets the camera mount to 0° relative to the quad. The horizon still banks with the aircraft. FreeCAD orbit mappings do not remap Acro channels.

## First flight

1. Frame the model from outside it. Start with space around the launch point and above the XY plane. The starting view determines flight scale and heading.
2. Set both switches low, lower throttle fully and activate flight as described in the [installation guide](INSTALL.md). Click the viewport. Lower throttle below 4% to enable thrust.
3. Raise throttle just above 50%. Once airborne, return near 50% for level hover. This is about 0% on the bipolar axis display. Momentum carries the quad upward until you reduce thrust briefly.
4. Nudge pitch forward, then counter with backward pitch to level out. Apply a small opposite tilt to brake. Add thrust during banking to maintain height.
5. To circle a model, roll slightly sideways and yaw toward the model as you move. Use channel 5 in the middle for a slower pass.
6. Level out and reduce thrust to descend. Lower throttle after touchdown. Raise it again to take off from a platform.

## Pause, reset and exit

- Move channel 5 high to freeze flight. The simulation also pauses when the application loses focus. Returning resumes motion, so check stick positions first.
- Reset with channel 5 low and channel 6 high. Lower throttle, then return channel 6 low. Blender also has **Reset to ground**.
- In FreeCAD, uncheck **FPV quad | Acro** to restore the saved view and use orbit controls. Channel 6 now selects orbit, zoom with pitch, or fit all. Use **Disable navigation** to stop radio input.
- In Blender choose **FPV → Stop and restore view**. Flight only moves the viewport.

## Collisions

Z = 0 is the floor. The displayed altitude is measured at the bottom of the quad. A spherical hull with radius 1.8% of the initial view scale surrounds the camera. Contact removes inward velocity and allows sliding. A contact message identifies the surface.

FreeCAD approximates faces and curves with triangles and line segments. Reference images and datum axes are passable. Blender uses visible mesh geometry including evaluated modifiers. The first flight or geometry edits may briefly pause navigation while collision data rebuilds. Extremely narrow gaps, starting inside geometry and moving obstacles can produce unexpected contacts. Reset outside the obstacle or restart with a different framing.

## Radio checks and recovery

- Run `joy.cpl` in Windows and check stick movement. If the dongle appears but the channels stay still, check the receiver link and transmitter model.
- The wireless device must identify as **RadioMaster Wireless Joystick** (303A:1001), or the wired device as **RadioMaster GX10 Joystick** (1209:4F54). Both use 19-byte input reports with three button bytes followed by eight little-endian 16-bit axes in the range 0–2047. Other TinyUSB layouts require adaptation.
- If controls are reversed, correct the corresponding output direction in the simulator model. Center trims and check channels 5 and 6 before takeoff.
- If motion stops, check focus, pause switch, throttle and radio connection. After reconnecting, lower throttle again. If necessary, stop and restart flight.
