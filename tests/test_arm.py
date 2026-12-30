import math
import random
import unittest
from armworkbench import Arm,JointLimits,trajectory,workspace

class ArmTests(unittest.TestCase):
    def setUp(self): self.arm=Arm()
    def assert_point(self,a,b):
        for x,y in zip(a,b): self.assertAlmostEqual(x,y,places=7)
    def test_extension(self): self.assert_point(self.arm.forward((0,0,0,0)),(160,0,84))
    def test_yaw(self): self.assert_point(self.arm.forward((math.pi/2,0,0,0)),(0,160,84))
    def test_shoulder_vertical(self): self.assert_point(self.arm.forward((0,math.pi/2,0,0)),(0,0,244))
    def test_roundtrip(self):
        rng=random.Random(42)
        for _ in range(100):
            q=tuple(rng.uniform(-1.3,1.3) for _ in range(4))
            p=self.arm.forward(q); sols=self.arm.inverse(p,sum(q[1:]),seed=q)
            self.assertTrue(sols,(q,p))
            for sol in sols: self.assert_point(self.arm.forward(sol),p)
    def test_two_elbows(self):
        q=(0,.3,.9,-.1)
        sols=self.arm.inverse(self.arm.forward(q),sum(q[1:]))
        self.assertTrue(any(s[2]>0 for s in sols))
        self.assertTrue(any(s[2]<0 for s in sols))
    def test_half_turn_limit(self):
        arm=Arm(limits=JointLimits((0,-math.pi,-math.pi,-math.pi),(math.pi,math.pi,math.pi,math.pi)))
        sols=arm.inverse((-160,0,84),0)
        self.assertTrue(any(abs(q[0]-math.pi)<1e-9 for q in sols))
    def test_unreachable(self): self.assertFalse(self.arm.inverse((1000,0,0),0))
    def test_limits(self):
        arm=Arm(limits=JointLimits((-.1,)*4,(.1,)*4))
        self.assertFalse(arm.inverse((0,160,84),0))
    def test_jacobian(self):
        q=(.3,.4,-.7,.8); j=self.arm.jacobian(q); h=1e-6
        for k in range(4):
            u=list(q);v=list(q);u[k]+=h;v[k]-=h
            diff=[(a-b)/(2*h) for a,b in zip(self.arm.forward(u),self.arm.forward(v))]
            for i in range(3): self.assertAlmostEqual(j[i][k],diff[i],places=5)
    def test_validation(self):
        with self.assertRaises(ValueError): Arm(upper_mm=0)
        with self.assertRaises(ValueError): self.arm.forward([float("nan")]*4)
        with self.assertRaises(ValueError): JointLimits((0,)*4,(-1,)*4)
    def test_trajectory_bounds(self):
        a=(0,.5,.1,-.2);b=(1.,1.2,-.6,.8);vm=(.7,)*4;am=(1.1,)*4
        s=trajectory(a,b,max_velocity=vm,max_acceleration=am)
        self.assert_point(s[0].q,a);self.assert_point(s[-1].q,b)
        self.assertTrue(all(max(map(abs,x.qd))<=.7+1e-10 and max(map(abs,x.qdd))<=1.1+1e-10 for x in s))
        self.assertTrue(all(x.t<y.t for x,y in zip(s,s[1:])))
        self.assertEqual(s[0].qd,(0.,)*4);self.assertEqual(s[-1].qdd,(0.,)*4)
    def test_equal_trajectory(self):
        s=trajectory((0,)*4,(0,)*4,max_velocity=(1,)*4,max_acceleration=(1,)*4)
        self.assertEqual(len(s),1)
    def test_bad_trajectory(self):
        with self.assertRaises(ValueError): trajectory((0,)*4,(4,)*4,max_velocity=(1,)*4,max_acceleration=(1,)*4)
        with self.assertRaises(ValueError): trajectory((0,)*4,(1,)*4,max_velocity=(0,)*4,max_acceleration=(1,)*4)
    def test_workspace(self):
        self.assertEqual(len(list(workspace(self.arm,3))),81)
        with self.assertRaises(ValueError): list(workspace(self.arm,1))
if __name__=="__main__": unittest.main()
