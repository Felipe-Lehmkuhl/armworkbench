"""Simulated target sequence; does not operate physical hardware."""
from armworkbench import Arm, trajectory
arm = Arm()
previous = (0., .5, .2, -.7)
for target in ((110.,20.,110.),(95.,45.,125.),(115.,-30.,100.)):
    solutions=arm.inverse(target,pitch=0.0,seed=previous)
    if not solutions:
        raise RuntimeError(f"Unreachable target {target}")
    goal=solutions[0]
    samples=trajectory(previous,goal,max_velocity=(.8,)*4,max_acceleration=(1.5,)*4)
    print(f"{target}: {len(samples)} samples, {samples[-1].t:.2f}s, achieved {tuple(round(v,3) for v in arm.forward(goal))}")
    previous=goal
