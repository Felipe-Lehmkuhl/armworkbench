# Physical project and provenance

The original physical project used thin wood and direct potentiometer control
as an initial demonstrator. The subsequent printed version used individually
replaceable base, links, servo holders, wrist, gears and gripper. The reported
web interface let the builder move joints and replay saved positions. A
documented pick-and-place sequence moved a red object onto a white one.

The prior V4 design archive specifies two Futaba S3003 servos (base and
shoulder), three SG90 positional servos (elbow, wrist and jaws), 70/55 mm
link pitches, and custom printed small fasteners. Its design notes distinguish
mechanical fit checks from unverified load capacity. The original horn-center
screws remain essential. Printed fasteners can strip or snap.

The new software is not the recovered Arduino firmware. It is a clean,
purpose-built offline model developed after the prototype. Actual zero
positions, offsets, gearing, pulse limits, friction and collision constraints
still need measurement. Do not infer actuator settings from mathematical angles.
