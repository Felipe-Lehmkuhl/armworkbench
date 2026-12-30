# Felipe Arm V4 — printable mechanical prototype

Use this pack instead of V1/V2. Units: millimetres. Import STLs at 100% scale.
This is a first assembled prototype, not a guaranteed payload-rated product.
Your V3 servo interfaces passed physical fit and powered rotation tests. New
bearing supports, full arm clearance and stability still need physical assembly.

## What you are building

Two S3003s: base yaw and shoulder. Three positional SG90s: elbow, wrist pitch,
and geared two-jaw gripper. Do not install the continuous-rotation SG90.
Upper joint pitch 70 mm; forearm pitch 55 mm. Wide 176 x 146 mm floor,
supported 88 mm turntable, nominal shoulder height 84 mm above the table
including the 3 mm floor feet.
The base cannot be paper-thin: the upright S3003 and stock horn require height.

Nearly all NEW fasteners are printable Phillips screws and matching nuts.
Retain the five ORIGINAL horn-centre screws already supplied with the servos.
Do not put printed screws in the output shafts. Do not glue the bare splines.
This version requires no purchase of additional metal fasteners, but is not
honestly a zero-metal-screw arm. Servos themselves also contain metal parts.

## Print in this order

1. New moving/support parts first: 09, 10, 11, 12, 13, 15 (two), 16 (two),
   17, 18, 19, 20, 21 and 22 (two). Trial-assemble the bearing supports and
   gripper BEFORE spending filament on the large floor. Tested V3 clamps can
   be reused: two Futaba bars, three SG90 bars total are required.
2. Base parts01–08, with quantities in PRINT_LIST.md, then final assembly.
   Print ONE post02 and ONE post03 first to check side-entry nut seating
   before duplicating them four times each.
3. Optional shims ONLY if needed. They are adjustment stock, not all required.

There are no new servo spline adapters. Stock horns carry torque. The gripper
uses the round SG90 horn <=17 mm diameter (from your supplied horn set).
Its clamp is turned 90 degrees relative to the arm clamps so its bolts do not
hit the other gear. Teeth are pre-phased in the CAD: do not rotate a jaw by an
additional half-tooth while mounting.

## K1 Max / Hyper PLA starting settings

- Structure: 0.16 mm layer, 4 walls, 5 top/bottom layers, 25–35% gyroid.
- Links, jaws, pins and bearing sleeve: 5 walls, 50–100% infill. Small pieces
  naturally become almost solid. Avoid high-speed profiles on moving fits.
- Screws/nuts: repeat your SUCCESSFUL test profile. If starting from scratch,
  0.10–0.12 mm layers, 100% infill, outer walls 15–20 mm/s; screw heads on bed.
- Leave horizontal expansion at the value used on successful calibration.
- Temperatures: use your existing successful Hyper PLA profile, not a new
  blanket temperature assumption. Keep plastic away from hot motors/sunlight.
- STL orientation is already bed-aligned. Parts09 and10 stand on their feet;
  part16 is on its side; part17 stands on its end flange; part18 is on its
  rear wall. Use local supports at aperture/bore roofs and palm axle tower.
- Add a brim to screws and thin side-printed bearing brackets if adhesion
  needs it. No supports inside screw threads or Phillips recesses.

## Before powering

Read ASSEMBLY.md. Hand-check clearance without forcibly turning servo outputs.
Connect one motor at a time. Do not run a generic 0–180 degree sweep on the
assembled arm. Centre each servo unloaded, install the horn in the desired
neutral pose, then calibrate conservative individual travel limits.

Use a suitable regulated servo supply and common ground with the ESP32.
Do not feed five servos through the ESP32 board or breadboard power tracks.
Battery type and regulator have NOT been specified here: identify your actual
power hardware before wiring the full arm. Universal tray slots avoid locking
you to an unmeasured battery/board enclosure.

Begin empty and slow. Then try only a very light object (approximately 5 g),
close to the base. No payload is guaranteed. Stop for buzzing, slipping,
heating, flexing, or tipping. Printed screw fit is not proof of fatigue/load
capacity. Support bearings reduce bending load; they do NOT amplify torque.

Sources used for dimensions/torque (stall, not continuous lifting ratings):
https://futabausa.com/wp-content/uploads/2023/08/3pl-2_4ghz-fhss-manual.pdf
https://towerpro.com.tw/product/sg90-7/
https://torqpro.com/product/sg90-analog/

See PRINT_LIST.md for print quantities; FASTENER_MAP.md for assembly counts;
parts_manifest.json and verification.json for actual checks and limitations.
