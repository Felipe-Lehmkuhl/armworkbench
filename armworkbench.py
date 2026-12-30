"""Position kinematics and conservative, simulation-only trajectories for small servo arms.

Units: millimetres, radians, seconds. No hardware I/O.
"""
from dataclasses import dataclass, field
from math import acos, atan2, ceil, cos, hypot, isfinite, pi, sin, sqrt
from itertools import product
from typing import Sequence
import argparse
import csv
import json
import sys

Angles = tuple[float, float, float, float]
Point = tuple[float, float, float]


def _finite(values: Sequence[float], n: int, label: str) -> tuple[float, ...]:
    result = tuple(float(x) for x in values)
    if len(result) != n or not all(isfinite(x) for x in result):
        raise ValueError(f"{label} requires {n} finite numbers")
    return result


def _wrap(a: float) -> float:
    return (a + pi) % (2*pi) - pi


@dataclass(frozen=True)
class JointLimits:
    """Geometrical bounds, not calibrated servo pulse limits."""
    lower: Angles = (-pi, -pi, -pi, -pi)
    upper: Angles = (pi, pi, pi, pi)

    def __post_init__(self):
        lo = _finite(self.lower, 4, "lower bounds")
        hi = _finite(self.upper, 4, "upper bounds")
        if any(l >= h or l < -pi or h > pi for l,h in zip(lo, hi)):
            raise ValueError("Require -pi <= lower < upper <= pi for each single-turn joint")
        object.__setattr__(self, "lower", lo)
        object.__setattr__(self, "upper", hi)

    def contains(self, q: Sequence[float], tol: float = 1e-10) -> bool:
        q = _finite(q, 4, "angles")
        return all(l-tol <= x <= h+tol for x,l,h in zip(q,self.lower,self.upper))


@dataclass(frozen=True)
class Arm:
    """Reduced yaw-shoulder-elbow-wrist model; lateral offsets ignored.

    Default shoulder height and two link pitches are from V4 design notes.
    Tool length is a caller-configurable *illustrative* offset.
    """
    upper_mm: float = 70
    forearm_mm: float = 55
    tool_mm: float = 35
    shoulder_height_mm: float = 84
    limits: JointLimits = field(default_factory=JointLimits)

    def __post_init__(self):
        vals = _finite((self.upper_mm, self.forearm_mm, self.tool_mm,
                        self.shoulder_height_mm),4,"dimensions")
        if min(vals[:2]) <= 0 or min(vals[2:]) < 0:
            raise ValueError("Links must be positive; tool offset and height nonnegative")

    def joints(self, q: Sequence[float]) -> tuple[Point,...]:
        yaw, shoulder, elbow, wrist = _finite(q,4,"angles")
        radial = 0.0
        z = self.shoulder_height_mm
        points = [(0.,0.,0.),(0.,0.,z)]
        for length, angle in ((self.upper_mm, shoulder),
                              (self.forearm_mm, shoulder+elbow),
                              (self.tool_mm, shoulder+elbow+wrist)):
            radial += length*cos(angle)
            z += length*sin(angle)
            points.append((radial*cos(yaw), radial*sin(yaw), z))
        return tuple(points)

    def forward(self, q: Sequence[float]) -> Point:
        return self.joints(q)[-1]

    def jacobian(self, q: Sequence[float]) -> tuple[Angles, Angles, Angles]:
        """Analytic 3×4 Cartesian position Jacobian, mm/radian."""
        y,s,e,w = _finite(q,4,"angles")
        a=(s,s+e,s+e+w)
        L=(self.upper_mm,self.forearm_mm,self.tool_mm)
        r=sum(l*cos(t) for l,t in zip(L,a))
        dr=[-sum(L[k]*sin(a[k]) for k in range(i,3)) for i in range(3)]
        dz=[sum(L[k]*cos(a[k]) for k in range(i,3)) for i in range(3)]
        return ((-r*sin(y), *(cos(y)*v for v in dr)),
                (r*cos(y), *(sin(y)*v for v in dr)), (0.,*dz))

    def inverse(self, xyz: Sequence[float], pitch: float,
                seed: Sequence[float] | None = None) -> tuple[Angles,...]:
        """All in-limit elbow branches with fixed tool pitch (relative to radial plane).

        At the yaw axis, yaw is indeterminate; use seed yaw or zero.
        The analytical solve tests forward-facing and reversed radial branches.
        Returns no solutions for unreachable or out-of-limit targets.
        """
        x,y,z = _finite(xyz,3,"target")
        pitch = _finite((pitch,),1,"pitch")[0]
        ref = (0.,0.,0.,0.) if seed is None else _finite(seed,4,"seed")
        r=hypot(x,y)
        base=atan2(y,x) if r>1e-10 else ref[0]
        branches=((base,r),(_wrap(base+pi),-r)) if r>1e-10 else ((base,0.),)
        out=[]
        a,b=self.upper_mm,self.forearm_mm
        for yaw,signed_r in branches:
            u=signed_r-self.tool_mm*cos(pitch)
            v=z-self.shoulder_height_mm-self.tool_mm*sin(pitch)
            d=(u*u+v*v-a*a-b*b)/(2*a*b)
            if d < -1-1e-10 or d > 1+1e-10:
                continue
            d=max(-1.,min(1.,d))
            for e in (acos(d),-acos(d)):
                s=atan2(v,u)-atan2(b*sin(e),a+b*cos(e))
                canonical=tuple(map(_wrap,(yaw,s,e,pitch-s-e)))
                # At a half-turn, +pi and -pi are equivalent mathematically
                # but both may matter to a direct (non-wrapping) joint path.
                alternatives=[(-pi,pi) if abs(v+pi)<1e-10 else (v,) for v in canonical]
                for q in product(*alternatives):
                    if not self.limits.contains(q):
                        continue
                    if sqrt(sum((a-b)**2 for a,b in zip(self.forward(q),(x,y,z)))) > 1e-6:
                        continue
                    if not any(all(abs(a-b)<1e-8 for a,b in zip(q,p)) for p in out):
                        out.append(q)
        return tuple(sorted(out,key=lambda q: sum((a-b)**2 for a,b in zip(q,ref))))


@dataclass(frozen=True)
class Sample:
    t: float
    q: Angles
    qd: Angles
    qdd: Angles


def trajectory(start: Sequence[float], finish: Sequence[float], *,
               max_velocity: Sequence[float], max_acceleration: Sequence[float],
               dt: float = .02, limits: JointLimits | None = None) -> tuple[Sample,...]:
    """Synchronized quintic rest-to-rest path; velocity/acceleration peaks bounded analytically.

    Interpolation uses direct joint deltas, not wrapped shortest paths, to avoid
    crossing mechanical stops. It does not check collisions or servo calibration.
    """
    q0,q1=(_finite(q,4,"joint position") for q in (start,finish))
    vm,am=(_finite(q,4,"positive rate bounds") for q in (max_velocity,max_acceleration))
    if not isfinite(dt) or dt<=0 or min(vm+am)<=0:
        raise ValueError("Positive finite dt and rate bounds required")
    limits=limits or JointLimits()
    if not limits.contains(q0) or not limits.contains(q1):
        raise ValueError("Path endpoint outside joint limits")
    dq=tuple(b-a for a,b in zip(q0,q1))
    if not any(dq):
        return (Sample(0.,q0,(0.,)*4,(0.,)*4),)
    duration=max(max(1.875*abs(d)/v, sqrt((10/sqrt(3))*abs(d)/a))
                 for d,v,a in zip(dq,vm,am))
    ratio=duration/dt
    if not isfinite(ratio) or ratio>100_000:
        raise ValueError("Too many samples; increase dt or rate limits")
    count=max(1,ceil(ratio))
    if count>100_000:
        raise ValueError("Too many samples; increase dt or rate limits")
    samples=[]
    for i in range(count+1):
        u=i/count
        p=10*u**3-15*u**4+6*u**5
        dp=(30*u**2-60*u**3+30*u**4)/duration
        ddp=(60*u-180*u**2+120*u**3)/duration**2
        samples.append(Sample(u*duration,tuple(a+d*p for a,d in zip(q0,dq)),
                              tuple(d*dp for d in dq),tuple(d*ddp for d in dq)))
    return tuple(samples)


def workspace(arm: Arm, steps: int = 7):
    """Coarse deterministic grid of in-limit end-effector positions."""
    if not isinstance(steps,int) or not 2<=steps<=20:
        raise ValueError("steps must be an integer from 2 to 20")
    grids=[tuple(l+(h-l)*i/(steps-1) for i in range(steps))
           for l,h in zip(arm.limits.lower,arm.limits.upper)]
    for q in product(*grids):
        yield q,arm.forward(q)


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--upper-mm",type=float,default=70)
    parser.add_argument("--forearm-mm",type=float,default=55)
    parser.add_argument("--tool-mm",type=float,default=35)
    parser.add_argument("--height-mm",type=float,default=84)
    sub=parser.add_subparsers(dest="command",required=True)
    f=sub.add_parser("forward"); f.add_argument("angles",nargs=4,type=float,help="radians")
    i=sub.add_parser("inverse"); i.add_argument("target",nargs=3,type=float); i.add_argument("--pitch",required=True,type=float)
    p=sub.add_parser("path"); p.add_argument("--start",nargs=4,type=float,required=True); p.add_argument("--finish",nargs=4,type=float,required=True); p.add_argument("--velocity",type=float,default=1); p.add_argument("--acceleration",type=float,default=2); p.add_argument("--dt",type=float,default=.02)
    w=sub.add_parser("workspace"); w.add_argument("--steps",type=int,default=5)
    a=parser.parse_args(argv)
    try:
        arm=Arm(a.upper_mm,a.forearm_mm,a.tool_mm,a.height_mm)
        if a.command=="forward":
            print(json.dumps({"xyz_mm":arm.forward(a.angles),"joint_positions_mm":arm.joints(a.angles)}))
        elif a.command=="inverse":
            sol=arm.inverse(a.target,a.pitch)
            print(json.dumps({"solutions_rad":sol}))
            return 0 if sol else 2
        elif a.command=="path":
            rows=trajectory(a.start,a.finish,max_velocity=(a.velocity,)*4,max_acceleration=(a.acceleration,)*4,dt=a.dt)
            writer=csv.writer(sys.stdout); writer.writerow(["t_s",*[f"q{i}_rad" for i in range(4)],*[f"qd{i}_rad_s" for i in range(4)],*[f"qdd{i}_rad_s2" for i in range(4)],"x_mm","y_mm","z_mm"])
            for s in rows: writer.writerow([s.t,*s.q,*s.qd,*s.qdd,*arm.forward(s.q)])
        else:
            writer=csv.writer(sys.stdout);writer.writerow(["yaw_rad","shoulder_rad","elbow_rad","wrist_rad","x_mm","y_mm","z_mm"])
            writer.writerows((*q,*xyz) for q,xyz in workspace(arm,a.steps))
    except BrokenPipeError:
        return 0
    except ValueError as exc:
        parser.error(str(exc))
    return 0

if __name__=="__main__":
    sys.exit(main())
