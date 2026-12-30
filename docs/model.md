# Model and verification

The simplified chain starts at shoulder z = h. Let q = (y, s, e, w), where y is
yaw and the remaining angles are successive pitches. Define θ = (s, s+e, s+e+w)
and lengths L = (upper, forearm, tool).

```
r = Σ L[i] cos(θ[i])
z = h + Σ L[i] sin(θ[i])
x = r cos(y)
y_world = r sin(y)
```

The positional Jacobian is found by differentiating each expression. The yaw
column is (-r sin(y), r cos(y), 0); each pitch derivative sums downstream links.
Tests use central finite differences independently of this analytic implementation.

For inverse kinematics at requested pitch p, subtract the tool offset:
u = r - L3 cos(p), v = z - h - L3 sin(p). The law of cosines gives

```
c = (u² + v² - L1² - L2²) / (2 L1 L2)
e = ±acos(c)
s = atan2(v,u) - atan2(L2 sin(e), L1 + L2 cos(e))
w = p - s - e
```

Both elbow branches and both signed radial branches are considered, and
candidates are checked by forward reconstruction and joint limits. Returned
angles are normalized to [-π,π], with both endpoints considered; the
current model uses single-turn revolute rather than
multi-turn axes. On the yaw axis, yaw is arbitrary and the supplied seed is
used to choose one representative. A fully folded equal-length chain can have
a continuum of positions; the solver returns representative candidates, not
the continuum. Pitch is interpreted relative to the chosen radial plane.

For smooth joint-space moves, normalized time u=t/T follows

```
b(u) = 10u³ - 15u⁴ + 6u⁵
q(t) = q0 + (q1-q0) b(u)
max |b'(u)| = 1.875
max |b''(u)| = 10/sqrt(3)
```

Choose the duration as the maximum across joints of 1.875·|Δq|/vmax and
sqrt((10/sqrt(3))·|Δq|/amax). This is enough to bound ideal velocity and
acceleration along direct joint-space interpolation, not an obstacle-aware or
time-optimal plan. The generated samples include both exact endpoints.
The workspace grid is a sampling visualization, not a proof of reachability
for points between samples.

## Local testing

Tests cover hand-calculated axes, 100 seeded randomized inverse/forward
round trips, both elbow branches, unreachable targets, limits, finite-difference
Jacobian, trajectory constraints, stationary moves and invalid inputs.
