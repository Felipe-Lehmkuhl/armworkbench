"""Original success-tested custom coarse screw, nut and Phillips-style head.
Not ISO metric. Imported by build_arm.py; no files are written here.
"""
import math
import cadquery as cq
PITCH=.8
def cylinder(r,h,z=0):
    return cq.Workplane('XY').circle(r).extrude(h).translate((0,0,z))
def thread(major,length,clearance=0):
    outer=major/2+clearance;depth=.30 if major>=3 else .20;root=outer-depth
    path=cq.Wire.makeHelix(PITCH,length+.8,root)
    section=cq.Workplane('XZ').polyline([(root-.07,-.29),(outer,-.12),(outer,.12),(root-.07,.29)]).close()
    ridge=section.sweep(cq.Workplane(obj=path),isFrenet=True)
    shape=cylinder(root,length+.8).union(ridge)
    result=shape.intersect(cylinder(outer+.1,length)).union(cylinder(root,length)).clean()
    if clearance==0:assert result.val().Volume()>=math.pi*root*root*length-.01,'Thread core missing'
    return result
def screw(d,length):
    head_d=6.4 if d>=3 else (4.8 if d>=2 else 4.)
    head_h=2.5 if d>=2 else 2
    head=cylinder(head_d/2,head_h)
    span=4.4 if d>=3 else (3.2 if d>=2 else 2.6)
    width=1.1 if d>=2 else .9;depth=1.5 if d>=2 else 1.1
    for a in (0,90):
        tool=cq.Workplane('XY').rect(span,width).workplane(offset=depth).rect(span*.52,width*.52).loft().rotate((0,0,0),(0,0,1),a)
        head=head.cut(tool)
    return head.union(thread(d,length).translate((0,0,head_h))).clean()
def nut(d,clearance=.14):
    across=6.5 if d>=3 else (5.2 if d>=2 else 4.6);height=3.2 if d>=2 else 2.4
    p=cq.Workplane('XY').polygon(6,across/math.cos(math.pi/6)).extrude(height)
    cut=thread(d,height+2,clearance).translate((0,0,-1))
    p=p.cut(cylinder(d/2-(.30 if d>=3 else .20)+clearance,height+2,-1)).cut(cut)
    for z in (0,height-.3):p=p.cut(cylinder(d/2+clearance+.05,.3,z))
    return p.clean()
def washer(d):
    return cylinder(3.5 if d>=3 else 2.6,.7).cut(cylinder((d+.4)/2,2,-.5))
