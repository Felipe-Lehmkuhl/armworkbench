# Design checks — V4 prototype

## What passed digitally

- 42 individual STL types: valid single-solid BREP and closed, paired-edge binary meshes.
- Same calibrated servo openings and mounting pitches: Futaba40.9 x20.3 /47 mm; SG90 23.5 x12.8 /26.75 mm.
- Original horn clamp centres and centre clearances retained; no new printed splines.
- 26 sampled gear angles across0–25 degrees: no tooth, jaw or clamp-tab solid overlap.
- Cropped tooth regions interfere for +/-3 degree phase error but clear at correct phase: gear engagement, not two non-touching discs.
- Raised assembled pose: no detected collisions, including selected critical screw/head/nut envelopes.
- 10 base-yaw samples: -60,-30,0,+30,+60 degrees in raised and table-reaching poses.
- Six samples along the transition from raised to table-reaching geometry.
- A table-reaching pose puts the lowest jaw tip about 0.38 mm above the table, without other parts entering the table.
- Shoulder deck-foot screw tips stay1 mm above the underside bearing surface. Do NOT use longer screws there.

## Size and mass

- Base floor176 x146 mm, with removable3 mm feet and two low universal trays.
- Turntable88 mm diameter; main bearing height53 mm above table including feet.
- Shoulder axis84 mm above table; link pitches70 and55 mm.
- Straight theoretical tip reach is roughly220 mm from the shoulder; not all positions in that radius are reachable.
- Full mandatory print quantities, including spare fasteners: about 292 g of SOLID CAD PLA. Slicer use will differ; supports/brims add material and infill removes it.
- Estimated empty horizontal gravity torque: shoulder1.024 kg-cm, elbow0.458 kg-cm. Includes approximate distal-fastener allowance.
- Published servo torque figures are STALL values, not continuous lifting ratings. These calculations establish no payload rating.

## What the numbers do NOT prove

No FEA, fatigue, printed screw strength, servo heat/current test, cable forces, dynamic stability or physical full-arm test was performed. Only user-tested calibration interfaces have physical validation.
Servo envelopes omit or simplify horns, flanges, wires and some hardware. Output-to-mount distances are nominal adjustable datums, not invented precise measurements. Joint supports must align physically before power.
Sampled collision checks are not an exhaustive continuous sweep. Do not run arbitrary0–180 degree motion. Establish safe motor limits and horn-neutral offsets on your actual assembly.
Empty-arm balance is a static estimate on a level non-slip surface, with no payload, battery, acceleration or cable drag. Secure electronics/battery low and test tipping resistance.

## Provenance

User physical measurements, successful V3 mount/clamp tests, original printed-thread tests and powered servo-coupling test are the primary fit evidence.
Manufacturer body dimensions were cross-checked using Futaba T3PL manual S3003 ratings and TowerPro SG90 specifications; mounting ears and slot centres use the successful actual parts, not body-size guesses.
https://futabausa.com/wp-content/uploads/2023/08/3pl-2_4ghz-fhss-manual.pdf
https://torqpro.com/product/sg90-analog/

The five original servo horn-centre screws remain. All additional assembly fasteners are printable. No additional metal-screw purchase is assumed.
