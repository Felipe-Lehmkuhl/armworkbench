# ArmWorkbench

**Analytical robot kinematics and joint-space motion planning for compact servo manipulators.**

ArmWorkbench is a dependency-free Python toolkit for experimenting with a yaw–shoulder–elbow–wrist chain before commanding hardware. It computes Cartesian poses, enumerates inverse-kinematic branches, evaluates a position Jacobian, generates rate-limited quintic trajectories, and exports workspace samples.

![Calculated side-view poses](docs/kinematics.png)

## Origin

This software is a new, AI-assisted extension of Felipe's existing tabletop robotic arm project. The physical project progressed from a wooden potentiometer-controlled arm to a 3D-printed, web-controlled prototype using two S3003 and three positional SG90 servos. The final prototype recorded and replayed a pick-and-place sequence. The fifth actuator operates the gripper; it is **not** an independent Cartesian positioning axis.

The prior V4 mechanical design specifies nominal 70 mm upper and 55 mm forearm joint pitches and an 84 mm shoulder height. The 35 mm terminal tool offset in this software is an **illustrative configuration**, not a calibrated dimension. The reduced kinematic model is intentionally not a digital twin of the assembly; real lateral offsets and horn alignment are omitted.



<img src="docs/photos/assembled-arm.png" alt="Completed printed-arm prototype; exact V4 configuration not asserted." width="360">

*Completed printed-arm prototype; exact V4 configuration not asserted.* [More original photos](docs/photos/).

**Mechanical archive:** [V4 CAD, printable parts, design notes and generator](hardware/v4/). The full V4 archive was recovered; its historical design checks were not independently rerun.


## Start here

Python 3.10 or newer. No third-party runtime libraries.

```bash
python -m pip install .
python -m unittest discover -s tests -v
armworkbench forward 0 0 0 0
armworkbench inverse 110 20 110 --pitch 0
armworkbench path --start 0 0.5 0.2 -0.7 --finish 0.3 0.8 -0.4 0.2 > path.csv
armworkbench workspace --steps 5 > workspace.csv
python -m examples.pick_and_place
```

The module can also run directly as `python armworkbench.py`. All angles are in radians, lengths in mm and times in seconds.

## Python API

```python
from armworkbench import Arm, JointLimits, trajectory

arm = Arm(limits=JointLimits((-1.5, -1.2, -1.5, -1.5),
                            (1.5, 1.2, 1.5, 1.5)))
start = (0., .5, .2, -.7)
solutions = arm.inverse((110., 20., 110.), pitch=0., seed=start)
if solutions:
    path = trajectory(start, solutions[0], max_velocity=(.8,)*4,
                      max_acceleration=(1.5,)*4, limits=arm.limits)
    print(arm.forward(path[-1].q))
```

| Feature | Output |
|---|---|
| Forward kinematics | Base, shoulder, elbow, wrist and tool point coordinates |
| Inverse kinematics | Candidate poses for a desired position and radial-plane tool pitch, sorted by distance from seed |
| Jacobian | Analytic 3×4 Cartesian position derivative |
| Trajectory | Time, position, velocity, acceleration arrays with synchronized arrival |
| Workspace | Deterministic joint grid with Cartesian coordinates, exportable as CSV |

[Mathematical model and validation](docs/model.md) · [Physical-project notes](docs/prototype.md)

## Status and limits

The current version is for **offline simulation and educational study**. The new algorithms have been executed in local tests, not on the physical arm. No collision, torque, load rating, self-collision, cable winding, backlash, workspace obstacles or servo calibration is modeled. Never send the sample paths directly to servos. Printed hardware and its fasteners have no certified payload. Use physical measurements, conservative travel limits and powered tests only after appropriate commissioning.

Roadmap: measured geometry and offsets; servo calibration mapping; collision geometry; integration testing against an instrumented prototype.

Code and new documentation: MIT. Recovered CAD and original photos: CC BY 4.0; archived generator code: MIT. See [CONTRIBUTING.md](CONTRIBUTING.md).
