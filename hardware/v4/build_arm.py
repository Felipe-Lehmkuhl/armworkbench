"""Felipe arm V4: mm, CadQuery 2.7. Prototype, not a certified load rating.
Uses physically successful V3 servo mount and horn-clamp geometry.
Run python build_arm.py. Generated outputs are local to this source directory.
"""
from pathlib import Path
import math, json, collections, struct, zipfile, sys
import cadquery as cq
import numpy as np

OUT=Path(__file__).resolve().parent
for d in ('STL','STEP','FASTENERS'): (OUT/d).mkdir(exist_ok=True)
parts={}; assembly=[]
UPPER=70.; LOWER=55.; DECK=53.; SHOULDER=81.; GAP_FU=21.8; GAP_SG=18.
MOD=1.25; TEETH=24; CENTRE=30.3

def box(x,y,h,cx=0,cy=0,z=0):
    return cq.Workplane('XY').box(x,y,h,centered=(True,True,False)).translate((cx,cy,z))
def disk(r,h,x=0,y=0,z=0):
    return cq.Workplane('XY').circle(r).extrude(h).translate((x,y,z))
def bore(p,x,y,d,z=-50,h=200):return p.cut(disk(d/2,h,x,y,z))
def slot(p,x,y,length,width,angle=0,z=-50,h=200):
    return p.cut(cq.Workplane('XY').center(x,y).slot2D(length,width,angle).extrude(h).translate((0,0,z)))
def hexcut(p,x,y,z,h,af=6.8):
    return p.cut(cq.Workplane('XY').center(x,y).polygon(6,af/math.cos(math.pi/6)).extrude(h).translate((0,0,z)))
def mount(small=False):
    # Original openings, ear centres, transverse slots and cable relief UNCHANGED.
    if small:
        p=box(36,22,2.4).cut(box(23.5,12.8,10,z=-1))
        p=p.cut(box(10,4,10,-15,5.5,-1))
        for x in (-13.375,13.375):p=slot(p,x,0,4.5,2.5,90)
    else:
        p=box(68,36,2.4).cut(box(40.9,20.3,10,z=-1))
        p=p.cut(box(12,6,10,-25,0,-1))
        for x in (-23.5,23.5):
            for y in (-6,6):p=slot(p,x,y,5.4,3.4,90)
    return p
def radial(p,r0,r1,w):
    for a in (0,90,180,270):
        rr=(r0+r1)/2;aa=math.radians(a)
        p=slot(p,rr*math.cos(aa),rr*math.sin(aa),r1-r0+w,w,a)
    return p
def adapter(small=False,h=3):
    r,span,hole=(16,19,5) if small else (21,23,8)
    p=radial(bore(disk(r,h),0,0,hole),4 if small else 6,13 if small else 16,2.2 if small else 2.4)
    for x in (-span,span):
        p=p.union(box(10 if small else 8,8,h,x))
        p=bore(p,x,0,3.4)
    return p
def clamp(small=False):
    span,r,clear=(19,5.5,7.5) if small else (23,7,9)
    p=bore(box(2*span+8,8,2).union(disk(r,2)),0,0,clear)
    for x in (-span,span):p=bore(p,x,0,3.4)
    return p
def pinplate(small=False):
    span,od,access=(19,10,5.5) if small else (23,12,8.4)
    p=box(2*span+8,8,2).union(disk(od/2+2,2)).union(disk(od/2,8 if small else 12,z=2))
    p=bore(p,0,0,access)
    for x in (-span,span):p=bore(p,x,0,3.4)
    return p
def add(name,p,qty=1,note='',folder='STL',side=False):
    p=p.clean();assert p.val().isValid() and len(p.solids().vals())==1,name
    printable=p.rotate((0,0,0),(0,1,0),90) if side=='end' else (p.rotate((0,0,0),(1,0,0),90) if side else p)
    bb=printable.val().BoundingBox();printable=printable.translate((0,0,-bb.zmin))
    cq.exporters.export(printable,str(OUT/folder/(name+'.stl')),tolerance=.025,angularTolerance=.1)
    cq.exporters.export(p,str(OUT/'STEP'/(name+'.step')))
    parts[name]={'shape':p,'print_shape':printable,'quantity':qty,'folder':folder,'note':note,
      'size_mm':[round(bb.xlen,2),round(bb.ylen,2),round(bb.zlen,2)],'volume_mm3':p.val().Volume()}
    print('Built',name,flush=True);return p

# Base: separate floor, posts and support ring. No elevated ring bridge to support.
outline=[(-88,-48),(-70,-73),(70,-73),(88,-48),(88,48),(70,73),(-70,73),(-88,48)]
p=cq.Workplane('XY').polyline(outline).close().extrude(4)
for x in (-28,28):
    for y in (-28,28):p=bore(p,x,y,3.4)
for x in (-18.3,38.7):
    for y in (-13,13):p=bore(p,x,y,3.4)
# Universal strap slots: NOT a fitted battery enclosure, dimensions not supplied.
for x in (-67,67):
    for y in (-27,27):p=slot(p,x,y,22,4,90)
for x in (-77,77):
    for y in (-56,56):p=slot(p,x,y,12,5,0)
for x in (-65,65):p=p.union(box(28,62,3,x,0,4).cut(box(23,57,8,x,0,4)))
add('01_base_floor',p,note='Flat bed. Side trays for secured ballast/power/electronics; universal strap slots, no assumed battery or ESP32 dimensions.')
def post(height):
    p=bore(disk(6,height),0,0,3.4)
    for zz in (2,height-5.35):
        p=hexcut(p,0,0,zz,3.35)
        p=p.cut(box(8,6.9,3.35,4,0,zz))
    return p
add('02_ring_post_43mm',post(43),4,'Two D3 nuts slide in SIDE windows, with2 mm end retaining walls; D3 L10 screws from floor/ring.')
add('03_servo_shelf_post_24p2mm',post(24.2),4,'Nominal shelf underside 28.2 mm. Raise shelf with optional shims to align stock horn to ring.')
p=disk(45,3).cut(disk(33,5,z=-1))
for x in (-28,28):
    for y in (-28,28):p=bore(p,x,y,3.4)
for a in (90,180,270):
    aa=math.radians(a);x=58*math.cos(aa);y=58*math.sin(aa)
    p=p.union(box(17,10,3,51.5).rotate((0,0,0),(0,0,1),a))
    p=p.union(disk(5,6,x,y));p=bore(p,x,y,3.4)
add('04_support_ring',p,note='Top at 50 mm. Dry sliding bearing; sand only burrs, do not glue to turntable.')
p=mount(False)
for x in (-28.5,28.5):
    for y in (-13,13):p=slot(p,x,y,7,3.4)
add('05_base_servo_shelf',p,note='Preserved 47 mm mounting pitch. Shelf connection slots adjust longitudinal shaft registration by +/-1.8 mm.')
p=disk(44,3);p=radial(bore(p,0,0,8),6,16,2.4)
for x in (-23,23):p=bore(p,x,0,3.4)
for x,y in [(-20,14),(20,14),(-14,-34),(14,-34)]:
    p=p.union(disk(5.6,6,x,y));p=bore(p,x,y,3.4)
    p=hexcut(p,x,y,0,3.35)
add('06_turntable',p,note='Four raised feet clear yaw clips; underside nut pockets keep shoulder-foot fasteners above bearing ring. D3 L8 screws ONLY at these four feet. Ring/horn meet underside without preload.')
p=box(19,9,2,cx=-5.5)
p=bore(p,0,0,3.4)
add('07_turntable_retainer',p,3,'Outside bolt end overhangs turntable rim. Add one 0.7 mm washer UNDER clip at bolt to leave clearance; never squeeze deck.')
add('08_Futaba_horn_clamp',clamp(),2,'Identical successful 9 mm hub clearance and +/-23 mm fastening centres.')

# Shoulder mount in a vertical face; print on its rear side with local supports.
flat=mount(False).translate((10.2,25,0))
face=flat.rotate((0,0,0),(1,0,0),90)
p=box(66,31,3,10.2,16).union(face)
for x in (-18.3,38.7):p=p.union(box(5,12,12,x,4,0))
for x in (-20,20):p=bore(p,x,14,3.4)
add('09_shoulder_cradle',p,note='Preserved Futaba opening and slots, axis25 mm above raised feet. Base flat on bed; supports beneath aperture roof.')
# Shoulder opposite bearing with fore/aft sliding feet, centre 25 mm above deck.
p=box(40,12,3,cy=-34).union(box(20,3,30,cy=-32,z=3))
tool=disk(6.25,8).rotate((0,0,0),(1,0,0),90).translate((0,-28,25))
p=p.cut(tool)
for x in (-14,14):p=slot(p,x,-34,10,3.4,90,z=-1,h=5)
add('10_shoulder_outer_bearing',p,note='Slide along deck to align pin. 12.5 mm bearing for12 mm pin. Foot on bed; local supports for bore roof.')
add('11_Futaba_hollow_support_pin',pinplate(False),note='Shares shoulder horn-clamp bolts. Hollow centre preserves screwdriver access.')

def link(length,small_root):
    p=adapter(small_root,3).union(box(length-10,20,3,(length-10)/2))
    p=p.union(mount(True).translate((length+5.5,0,0)))
    # Two bridge-foot mounting holes, behind the next axis; avoids rotating link.
    for y in (-6,6):p=bore(p,length-25,y,3.4)
    # Lightweight windows with structural outer rails.
    start=27 if small_root else 29
    end=length-37
    if end-start>6:p=slot(p,(start+end)/2,0,end-start,7)
    # Open-topped cable clip adjacent to each SG90 mount.
    p=p.union(box(7,3,5,length+14,11,2.4)).union(box(2,7,5,length+17,12,2.4))
    # Union of the link stem otherwise refills the horn's access/bolt slots.
    span=19 if small_root else 23
    p=bore(p,0,0,5 if small_root else 8)
    p=radial(p,4 if small_root else 6,13 if small_root else 16,2.2 if small_root else 2.4)
    for xx in (-span,span):p=bore(p,xx,0,3.4)
    return p
add('12_upper_link_70mm',link(UPPER,False),note='Shoulder plate + validated SG90 elbow mount; 70 mm nominal axis pitch. Body-centred mount dimensions retained.')
add('13_forearm_55mm',link(LOWER,True),note='Elbow plate + validated SG90 wrist mount. Short distal link limits SG90 elbow torque.')
add('14_SG90_horn_clamp',clamp(True),3,'Two arm joints plus gripper. Same 7.5 mm centre and +/-19 mm bolt centres as tested.')
add('15_SG90_hollow_support_pin',pinplate(True),2,'Elbow and wrist; OD10 mm, bore5.5, 8 mm pin projection.')

# Cantilever bearings anchored behind each SG90. Foot slots compensate shaft-offset error.
p=box(12,22,3,-25)
p=p.union(box(6,22,24,-28,0)).union(box(28,22,3,-14,0,24))
p=p.union(disk(11,3,z=24));p=bore(p,0,0,10.5,z=23,h=8)
for y in (-6,6):p=slot(p,-25,y,7,3.4,z=-1,h=4)
add('16_SG90_outer_bearing_bridge',p,2,'Bridge slides +/-1.8 mm in link direction. Raise foot with shims if pin is too high. Leave 0.3-0.8 mm axial gap, never clamp rotating plate.',side=True)

# Wrist corner adapter. Opposite pin bolts use identical SG90 horn spacing.
p=adapter(True,3).union(box(30,16,3,15))
p=radial(bore(p,0,0,5),4,13,2.2)
for xx in (-19,19):p=bore(p,xx,0,3.4)
p=p.union(box(3,20,24,30,0,-12))
for y in (-7,7):
    tool=disk(1.7,8).rotate((0,0,0),(0,1,0),90).translate((26,y,0))
    p=p.cut(tool)
add('17_wrist_corner',p,note='End flange already on bed; two D3 L10 connect palm. Local supports for horizontal holes/curved rim if needed.',side='end')

def gear(phase=0):
    rp=TEETH*MOD/2;rb=rp*math.cos(math.radians(20));ra=rp+MOD;rf=rp-1.25*MOD
    def inv(r):
        t=math.sqrt(max(0,(r/rb)**2-1));return t-math.atan(t)
    half=math.pi/(2*TEETH)-.16/(2*rp);ip=inv(rp);pts=[]
    def pt(r,a):return(r*math.cos(a),r*math.sin(a))
    for i in range(TEETH):
        c=2*math.pi*i/TEETH;foot=half+ip
        pts.extend([pt(rf,c-foot),pt(rb,c-foot)])
        for r in np.linspace(rb,ra,8)[1:]:pts.append(pt(r,c-half-ip+inv(r)))
        tip=half+ip-inv(ra)
        for a in np.linspace(c-tip,c+tip,5)[1:]:pts.append(pt(ra,a))
        for r in np.linspace(ra,rb,8)[1:]:pts.append(pt(r,c+half+ip-inv(r)))
        pts.append(pt(rf,c+foot));nxt=2*math.pi*(i+1)/TEETH-foot
        for a in np.linspace(c+foot,nxt,5)[1:-1]:pts.append(pt(rf,a))
    return cq.Workplane('XY').polyline(pts).close().extrude(3).rotate((0,0,0),(0,0,1),phase)

# Palm original micro mount remains exactly body-centred. Passive axle height adjustable.
p=box(58,40,2.4,cy=-1).cut(box(23.5,12.8,10,-CENTRE/2+5.5,0,-1))
p=p.cut(box(10,4,10,-CENTRE/2+5.5-15,5.5,-1))
for x in (-13.375,13.375):p=slot(p,-CENTRE/2+5.5+x,0,4.5,2.5,90)
p=p.union(disk(5,12.9,CENTRE/2,z=2.4));p=bore(p,CENTRE/2,0,3.4)
p=p.union(box(24,3,22,cy=-19.5,z=-12))
for z in (-7,7):p=p.cut(disk(1.7,8).rotate((0,0,0),(1,0,0),90).translate((0,-16,z)))
add('18_gripper_palm',p,note='Rear wall side on bed. Support aperture roof and horizontal axle tower. Tower top15.3;2 mm shim+0.7 washer set gear plane18 mm; adjust to actual horn.',side=True)
for name,sign,driven in [('19_driven_geared_jaw',1,True),('20_passive_geared_jaw',-1,False)]:
    p=gear(0 if driven else 7.5)
    p=p.union(box(6,30,3,sign*7,27)).union(box(11,6,3,sign*9,40))
    # Shallow ribs on inward finger edge for grip; not an assumed rubber pad.
    for yy in (37.8,39.6,41.4):p=p.union(box(1,1,3,sign*14.5,yy))
    if driven:
        p=radial(bore(p,0,0,5),4,8,2.2)
        # Clamp along Y instead of X: tabs do not invade mating teeth.
        for yy in (-19,19):p=p.union(disk(4.3,3,0,yy));p=bore(p,0,yy,3.4)
    else:p=bore(p,0,0,6.4)
    add(name,p,note='Flat. Matched24T,module1.25,20deg pressure angle. Neutral teeth already phased; do NOT add extra half-tooth rotation.')
add('21_passive_gear_sleeve',bore(disk(3,4.6),0,0,3.4),note='Smooth OD6 bearing surface through passive gear; D3 bolt clamps sleeve, NOT gear. Two washers and 0.2 mm axial running gap.')
add('22_passive_gear_washer',bore(disk(5,.7),0,0,6.4),2,'OD10 ID6.4; above and below passive gear on smooth sleeve.')
p=box(18,12,3).union(cq.Workplane('XY').slot2D(10,4.6).extrude(3.8).translate((0,0,3)))
add('23_floor_foot',p,4,'Peg into corner12x5 slots; 3 mm pad clears underside Phillips heads. A dab of hot glue may retain it; anti-slip mat optional.')
for thickness in (.5,1.,2.):
    tag=str(thickness).replace('.','p')
    add('OPTION_axle_shim_'+tag,bore(disk(5,thickness),0,0,3.4),4,'Optional under passive sleeve; plane adjustment, not all used.')
    p=box(12,22,thickness,-25)
    for yy in (-6,6):p=slot(p,-25,yy,7,3.4)
    add('OPTION_bridge_shim_'+tag,p,2,'Optional under SG90 bearing bridge foot.')
    add('OPTION_shelf_shim_'+tag,bore(disk(6,thickness),0,0,3.4),4,'Optional under four shelf corners; same stack at each corner.')

# Reuse success-tested Phillips screw/thread generation, without running its export script.
src=(OUT/'fastener_geometry.py').read_text()
# Functions exec with a shared global mapping for their globals.
ns={'__file__':str(OUT/'fastener_geometry.py')};exec(src,ns)
original_thread=ns['thread']
def safe_thread(d,length,clearance=0):
    # OCC can lose the core when trimming a 10 mm D3 helix at a seam.
    # Trim a verified 12 mm solid instead; pitch/profile/phase unchanged.
    if clearance==0 and d==3 and length in (8,10,14):
        return original_thread(d,12 if length<12 else 16).intersect(disk(d/2+.1,length)).clean()
    return original_thread(d,length,clearance)
ns['thread']=safe_thread
for d,ln,qty in [(3,8,4),(3,10,25),(3,12,15),(3,14,8),(3,28,1),(2,10,6)]:
    name=f'Phillips_D{d}_L{ln}';cache=OUT/'STEP'/(name+'.step')
    shape=cq.importers.importStep(str(cache)) if cache.exists() else ns['screw'](d,ln)
    add(name,shape,qty,'Custom 0.8 mm pitch, not ISO metric. Length below head. Same tested thread and cross recess.',folder='FASTENERS')
for d,qty in ((3,53),(2,6)):
    name=f'Nut_D{d}';cache=OUT/'STEP'/(name+'.step')
    shape=cq.importers.importStep(str(cache)) if cache.exists() else ns['nut'](d)
    add(name,shape,qty,'Custom matching printed nut; 16 D3 captive in base posts.',folder='FASTENERS')
add('Washer_D3',ns['washer'](3),17,'8 Futaba ears +3 under retaining clips +6 under shoulder/elbow/wrist clamp bolt heads.',folder='FASTENERS')
add('Washer_D2',ns['washer'](2),6,'One per micro mounting ear.',folder='FASTENERS')

def pose_link(p,angle,origin):
    return p.rotate((0,0,0),(0,0,1),angle).rotate((0,0,0),(1,0,0),90).translate(origin)
def transform_relative(p,angle):return p.rotate((0,0,0),(0,1,0),-angle)
def screw_envelope(length):
    # Smooth major-diameter envelope conservatively includes thread ridges and
    # fills the Phillips recess for efficient clearance tests. Print STLs retain
    # the exact tested helical threads/recesses; only assembly hardware simplified.
    return disk(3.2,2.5).union(disk(1.5,length,z=2.5))
def make_assembly(theta=45,rel=-65,wr=20,open_angle=20):
    aa=[]
    def show(name,p,c='#117c8c',kind='printed'):aa.append({'name':name,'shape':p,'color':c,'kind':kind})
    def part(n,xyz=(0,0,0),c='#117c8c'):show(n,parts[n]['shape'].translate(xyz),c)
    part('01_base_floor',c='#303b49')
    for x in (-77,77):
        for y in (-56,56):show('foot_'+str((x,y)),parts['23_floor_foot']['shape'].translate((x,y,-3)),'#303b49')
    for x in (-28,28):
        for y in (-28,28):show('ring_post_'+str((x,y)),parts['02_ring_post_43mm']['shape'].translate((x,y,4)))
    for x in (-18.3,38.7):
        for y in (-13,13):show('shelf_post_'+str((x,y)),parts['03_servo_shelf_post_24p2mm']['shape'].translate((x,y,4)))
    part('04_support_ring',(0,0,47))
    part('05_base_servo_shelf',(10.2,0,28.2))
    part('06_turntable',(0,0,50),c='#d7e2e7')
    part('08_Futaba_horn_clamp',(0,0,45))
    part('09_shoulder_cradle',(0,0,56))
    part('10_shoulder_outer_bearing',(0,0,56))
    nut_envelope=bore(cq.Workplane('XY').polygon(6,6.5/math.cos(math.pi/6)).extrude(3.2),0,0,3.4)
    for x,y in [(-20,14),(20,14),(-14,-34),(14,-34)]:
        show('deck_foot_screw_'+str((x,y)),screw_envelope(8).rotate((0,0,0),(1,0,0),180).translate((x,y,61.5)),'#758898')
        show('deck_foot_nut_'+str((x,y)),nut_envelope.translate((x,y,50.15)),'#758898')
    for a in (90,180,270):
        aa0=math.radians(a)
        px,py=58*math.cos(aa0),58*math.sin(aa0)
        p=parts['07_turntable_retainer']['shape'].rotate((0,0,0),(0,0,1),a).translate((px,py,53.7))
        show('clip_'+str(a),p)
        show('retainer_screw_'+str(a),screw_envelope(12).rotate((0,0,0),(1,0,0),180).translate((px,py,58.2)),'#758898')
        show('retainer_nut_'+str(a),nut_envelope.translate((px,py,43.8)),'#758898')
        show('retainer_washer_'+str(a),parts['Washer_D3']['shape'].translate((px,py,53.)),'#758898')
    # Datum: mounting frame bottom plane, then stock horn top separated by GAP_FU/SG.
    origin=(0,-GAP_FU,SHOULDER)
    phi=theta+rel;w=phi+wr
    elbow=(UPPER*math.cos(math.radians(theta)),origin[1]-GAP_SG,SHOULDER+UPPER*math.sin(math.radians(theta)))
    wrist=(elbow[0]+LOWER*math.cos(math.radians(phi)),elbow[1]-GAP_SG,elbow[2]+LOWER*math.sin(math.radians(phi)))
    def at(n,a,o,c='#d7e2e7'):show(n,pose_link(parts[n]['shape'],a,o),c)
    at('12_upper_link_70mm',theta,origin)
    at('13_forearm_55mm',phi,elbow)
    at('17_wrist_corner',w,wrist)
    at('11_Futaba_hollow_support_pin',theta,(origin[0],origin[1]-3,origin[2]))
    at('15_SG90_hollow_support_pin_elbow',phi,(elbow[0],elbow[1]-3,elbow[2])) if False else None
    for label,a,o in [('elbow',phi,elbow),('wrist',w,wrist)]:
        show(label+'_pin',pose_link(parts['15_SG90_hollow_support_pin']['shape'],a,(o[0],o[1]-3,o[2])))
        show(label+'_clamp',pose_link(parts['14_SG90_horn_clamp']['shape'],a,(o[0],o[1]+5,o[2])))
    show('shoulder_clamp',pose_link(parts['08_Futaba_horn_clamp']['shape'],theta,(0,origin[1]+5,SHOULDER)))
    for label,span,a,o in [('shoulder',23,theta,origin),('elbow',19,phi,elbow),('wrist',19,w,wrist)]:
        for xx in (-span,span):
            show(label+'_clamp_screw_'+str(xx),pose_link(screw_envelope(14).translate((xx,0,-8.2)),a,o),'#758898')
            show(label+'_clamp_nut_'+str(xx),pose_link(nut_envelope.translate((xx,0,5)),a,o),'#758898')
            show(label+'_clamp_washer_'+str(xx),pose_link(parts['Washer_D3']['shape'].translate((xx,0,-5.7)),a,o),'#758898')
    show('elbow_bridge',pose_link(parts['16_SG90_outer_bearing_bridge']['shape'].translate((UPPER,0,3)),theta,origin))
    show('wrist_bridge',pose_link(parts['16_SG90_outer_bearing_bridge']['shape'].translate((LOWER,0,3)),phi,elbow))
    def palm(p):
        return transform_relative(p.rotate((0,0,0),(0,0,1),-90).translate((52.5,0,0)),w).translate(wrist)
    show('18_gripper_palm',palm(parts['18_gripper_palm']['shape']))
    for n,x,a in [('19_driven_geared_jaw',-CENTRE/2,open_angle),('20_passive_geared_jaw',CENTRE/2,-open_angle)]:
        show(n,palm(parts[n]['shape'].rotate((0,0,0),(0,0,1),a).translate((x,0,18))),'#d7e2e7')
    show('gripper_clamp',palm(parts['14_SG90_horn_clamp']['shape'].rotate((0,0,0),(0,0,1),90+open_angle).translate((-CENTRE/2,0,13))))
    for yy in (-19,19):
        angle=math.radians(open_angle);xx=-CENTRE/2-yy*math.sin(angle);gy=yy*math.cos(angle)
        show('gripper_clamp_screw_'+str(yy),palm(screw_envelope(12).translate((xx,gy,10.5))),'#758898')
        show('gripper_clamp_nut_'+str(yy),palm(nut_envelope.translate((xx,gy,21))),'#758898')
    show('gear_sleeve',palm(parts['21_passive_gear_sleeve']['shape'].translate((CENTRE/2,0,17.3))))
    for zz in (17.3,21.):show('gear_washer_'+str(zz),palm(parts['22_passive_gear_washer']['shape'].translate((CENTRE/2,0,zz))))
    show('gear_shim',palm(parts['OPTION_axle_shim_2p0']['shape'].translate((CENTRE/2,0,15.3))))
    show('passive_axle_screw',palm(screw_envelope(28).translate((CENTRE/2,0,-2.5))),'#758898')
    show('passive_axle_nut',palm(nut_envelope.translate((CENTRE/2,0,21.9))),'#758898')
    # Bodies ONLY (not ears/horns), nominal envelopes; shaft offset remains adjustable.
    show('base_S3003',box(40.4,19.8,36,10.2,0,4),'#202735','servo')
    show('shoulder_S3003',box(40.4,36,19.8,10.2,6.2,SHOULDER-9.9),'#202735','servo')
    for label,ll,a,o in [('elbow_SG90',UPPER,theta,origin),('wrist_SG90',LOWER,phi,elbow)]:
        show(label,pose_link(box(23,12.2,22.7,ll+5.5,0,-13.6),a,o),'#267fc4','servo')
    show('gripper_SG90',palm(box(23,12.2,22.7,-CENTRE/2+5.5,0,-13.6)),'#267fc4','servo')
    return aa,{'shoulder':origin,'elbow':elbow,'wrist':wrist,'angles':[theta,rel,wr]}

def meshcheck(path):
    raw=path.read_bytes();n=struct.unpack('<I',raw[80:84])[0];assert len(raw)==84+50*n
    edges=collections.Counter();winding=collections.Counter();vol=0
    for i in range(n):
        f=struct.unpack('<12fH',raw[84+50*i:134+50*i]);v=np.array(f[3:12]).reshape(3,3)
        q=[tuple(round(float(t),5) for t in a) for a in v]
        assert np.linalg.norm(np.cross(v[1]-v[0],v[2]-v[0]))>1e-9
        for j in range(3):
            a,b=q[j],q[(j+1)%3];key=tuple(sorted((a,b)))
            edges[key]+=1;winding[key]+=1 if a<b else -1
        vol+=np.dot(v[0],np.cross(v[1],v[2]))/6
    assert all(k==2 for k in edges.values()) and vol>0,path.name
    assert all(k==0 for k in winding.values()),path.name+' inconsistent winding'
    return {'watertight':True,'consistent_winding':True,'triangles':n,'signed_volume_mm3':round(vol,2)}

manifest={}
for n,d in parts.items():
    manifest[n]={k:v for k,v in d.items() if k not in ('shape','print_shape')}
    manifest[n]['estimated_solid_PLA_g']=round(d['volume_mm3']*.00124,2)
    manifest[n]['mesh']=meshcheck(OUT/d['folder']/(n+'.stl'))
(OUT/'parts_manifest.json').write_text(json.dumps(manifest,indent=2))

def overlaps(aa):
    bad=[]
    for i,a in enumerate(aa):
        for b in aa[i+1:]:
            bb=a['shape'].val().BoundingBox();bc=b['shape'].val().BoundingBox()
            if bb.xmax<bc.xmin or bc.xmax<bb.xmin or bb.ymax<bc.ymin or bc.ymax<bb.ymin or bb.zmax<bc.zmin or bc.zmax<bb.zmin:continue
            vol=a['shape'].intersect(b['shape']).val().Volume()
            if vol>.1:bad.append([a['name'],b['name'],round(vol,3)])
    return bad

checks={'gear_mesh':[],'reference_collisions':[],'disclaimer':'Sampled checks, not exhaustive dynamics/strength certification. Servo horns/ears simplified or omitted; physical alignment required.'}
ga=parts['19_driven_geared_jaw']['shape'];gb=parts['20_passive_geared_jaw']['shape']
for a in np.linspace(0,25,26):
    vol=ga.rotate((0,0,0),(0,0,1),float(a)).translate((-CENTRE/2,0,0)).intersect(gb.rotate((0,0,0),(0,0,1),float(-a)).translate((CENTRE/2,0,0))).val().Volume()
    checks['gear_mesh'].append([float(a),round(vol,5)]);assert vol<.05,('gear_collision',a,vol)
aa,datums=make_assembly()
checks['reference_collisions']=overlaps(aa)
print('REFERENCE COLLISIONS',checks['reference_collisions'],flush=True)
(OUT/'verification.json').write_text(json.dumps(checks,indent=2))
assert not checks['reference_collisions'],'Fix reference collisions before packaging'

# Find a physical table-reaching pose; floor-foot bottom defines table at z=-3.
table_pose=None
checks['tabletop_candidates']=[]
for abs_w in np.arange(-54.,-62.01,-.25):
    candidate,dd=make_assembly(20,-60,float(abs_w+40),15)
    mins={d['name']:d['shape'].val().BoundingBox().zmin for d in candidate}
    jaw_z=min(mins['19_driven_geared_jaw'],mins['20_passive_geared_jaw'])
    if -.05<=jaw_z+3<=.4 and min(mins.values())>=-3.05:
        bad=overlaps(candidate)
        checks['tabletop_candidates'].append({'absolute_wrist_angle':float(abs_w),'jaw_height_above_table_mm':jaw_z+3,'collisions':bad})
        if not bad:table_pose=(candidate,dd);break
assert table_pose,'No collision-free table-reaching pose found'
ground,gd=table_pose
checks['tabletop_pose']={'geometric_angles_degrees':gd['angles'],'table_z_mm':-3,
 'minimum_z_mm':{d['name']:round(d['shape'].val().BoundingBox().zmin,3) for d in ground},
 'not_servo_commands':True,'collisions':[]}
checks['yaw_samples']=[]
fixed_prefixes=('01_','foot_','ring_post_','shelf_post_','04_','05_','clip_','retainer_','base_S3003')
for items,label in ((aa,'raised'),(ground,'tabletop')):
    fixed=[d for d in items if d['name'].startswith(fixed_prefixes)]
    moving=[d for d in items if not d['name'].startswith(fixed_prefixes)]
    for yaw in (-60,-30,0,30,60):
        bad=[]
        for a in moving:
            pp=a['shape'].rotate((0,0,0),(0,0,1),yaw)
            for b in fixed:
                bb=pp.val().BoundingBox();bc=b['shape'].val().BoundingBox()
                if bb.xmax<bc.xmin or bc.xmax<bb.xmin or bb.ymax<bc.ymin or bc.ymax<bb.ymin or bb.zmax<bc.zmin or bc.zmax<bb.zmin:continue
                vol=pp.intersect(b['shape']).val().Volume()
                if vol>.1:bad.append([a['name'],b['name'],round(vol,3)])
        checks['yaw_samples'].append({'pose':label,'yaw':yaw,'collisions':bad})
        assert not bad,('yaw collision',label,yaw,bad)
checks['path_samples']=[]
for t in np.linspace(0,1,6):
    ang=[45+(gd['angles'][0]-45)*t,-65+(gd['angles'][1]+65)*t,20+(gd['angles'][2]-20)*t]
    items,_=make_assembly(*ang,15)
    bad=overlaps(items);checks['path_samples'].append({'angles':ang,'collisions':bad})
    assert not bad,('path collision',ang,bad)

# Conservative solid-PLA static torque estimate at horizontal reach, not a load rating.
horizontal,hd=make_assembly(0,0,0,0)
distal_names=('13_forearm_55mm','17_wrist_corner','wrist_pin','wrist_clamp','wrist_bridge',
 '18_gripper_palm','19_driven_geared_jaw','20_passive_geared_jaw','gripper_clamp',
 'gear_sleeve','gear_washer_17.3','gear_washer_21.0','gear_shim','wrist_SG90','gripper_SG90')
shoulder_names=distal_names+('12_upper_link_70mm','11_Futaba_hollow_support_pin','elbow_pin','elbow_clamp','elbow_bridge','elbow_SG90','shoulder_clamp')
def static_estimate(names,axis_x,fastener_g=0,fastener_x=0):
    rows=[];torque=0;mass=fastener_g
    for d in horizontal:
        if d['name'] not in names:continue
        g=9. if d['kind']=='servo' else d['shape'].val().Volume()*.00124
        x=d['shape'].val().Center().x
        torque+=g*abs(x-axis_x)/10000;mass+=g
        rows.append({'name':d['name'],'g':round(g,2),'x_mm':round(x,2)})
    torque+=fastener_g*abs(fastener_x-axis_x)/10000
    return {'mass_g':round(mass,2),'gravity_torque_kg_cm':round(torque,3),'components':rows,'unmodelled_fastener_allowance_g':fastener_g}
checks['static_estimates']={'elbow':static_estimate(distal_names,UPPER,8,UPPER+LOWER),
 'shoulder':static_estimate(shoulder_names,0,12,UPPER)}
checks['static_estimates']['notes']='Solid CAD PLA at1.24g/cm3 + nominal9g per micro + allowances. Excludes cable drag, acceleration, friction, horn weight variation and payload. Stall torque is NOT usable continuous capacity.'
checks['stock_horn_centre_screws_retained']=5
checks['turntable_foot_bolt_tip_min_z']=51
checks['static_balance'] = []
for yaw in (-60,0,60):
    masses=[]
    for d in horizontal:
        g=(37.2 if 'S3003' in d['name'] else 9.) if d['kind']=='servo' else d['shape'].val().Volume()*.00124
        if d['name']=='01_base_floor':g*=.55
        cc=d['shape'].val().Center();x,y=cc.x,cc.y
        if not d['name'].startswith(fixed_prefixes):
            rr=math.radians(yaw);x,y=x*math.cos(rr)-y*math.sin(rr),x*math.sin(rr)+y*math.cos(rr)
        masses.append([g,x,y])
    mass=sum(a[0] for a in masses);cx=sum(g*x for g,x,y in masses)/mass;cy=sum(g*y for g,x,y in masses)/mass
    margin=min(77-abs(cx),56-abs(cy))
    assert margin>0,('static tipping',yaw,cx,cy)
    checks['static_balance'].append({'yaw':yaw,'mass_with_partial_fasteners_no_electronics_g':round(mass,1),'COM_xy_mm':[round(cx,2),round(cy,2)],'margin_to_foot_centre_rectangle_mm':round(margin,2)})
checks['balance_limitations']='Base floor weight reduced to55% of solid volume, other printed CAD100%, simplified motor masses and partial hardware. Empty arm, level non-slip surface only. Excludes accelerations, payload, battery, cables, remaining fasteners or shocks. Secure power hardware low; physical tipping test required.'
(OUT/'verification.json').write_text(json.dumps(checks,indent=2))
print('GROUND',gd,'TORQUE',checks['static_estimates'],flush=True)

# Actual CAD renders, not generated concept imagery.
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
def draw(ax,p,c):
    vv,tt=p.val().tessellate(.25,.16);v=np.array([a.toTuple() for a in vv])
    from matplotlib.colors import to_rgba
    triangles=v[np.array(tt)]
    normals=np.cross(triangles[:,1]-triangles[:,0],triangles[:,2]-triangles[:,0])
    normals/=np.maximum(np.linalg.norm(normals,axis=1)[:,None],1e-12)
    light=np.array([-.4,-.6,.7]);light/=np.linalg.norm(light)
    intensity=.45+.55*np.abs(normals@light)
    colors=np.tile(to_rgba(c),(len(triangles),1));colors[:,:3]*=intensity[:,None]
    collection=Poly3DCollection(triangles,facecolors=colors,linewidth=0)
    collection.set_edgecolor('none');ax.add_collection3d(collection);return v
def render_assembly(items,path,title):
    fig=plt.figure(figsize=(12,8),facecolor='#f4f7fa');ax=fig.add_subplot(projection='3d')
    v=np.concatenate([draw(ax,d['shape'],d['color']) for d in items]);mi=v.min(0);ma=v.max(0);mid=(mi+ma)/2;span=max(ma-mi)*.56
    ax.set(xlim=(mid[0]-span,mid[0]+span),ylim=(mid[1]-span,mid[1]+span),zlim=(mid[2]-span,mid[2]+span));ax.set_box_aspect((1,1,1),zoom=1.55);ax.view_init(23,-60);ax.set_axis_off()
    ax.set_position([0,.08,1,.82]);ax.set_proj_type('ortho')
    if 'tabletop' in path.name:
        plane=[[(-95,-90,-3),(240,-90,-3),(240,90,-3),(-95,90,-3)]]
        ax.add_collection3d(Poly3DCollection(plane,facecolors='#dce4ec',edgecolors='#94a3b8',alpha=.35,linewidth=.6))
    fig.suptitle(title,fontsize=17,fontweight='bold');fig.text(.5,.04,'Actual CAD geometry | 2 S3003 + 3 positional SG90 | stock horns retained\nPrototype: adjustable supports, printed Phillips fasteners, geared jaws',ha='center',fontsize=11)
    fig.savefig(path,dpi=150,bbox_inches='tight');plt.close(fig)
render_assembly(aa,OUT/'assembly_preview.png','FELIPE ARM V4 — COMPACT PRINTED PROTOTYPE')
render_assembly(ground,OUT/'tabletop_preview.png','V4 TABLE-REACHING POSE — CAD CLEARANCE CHECK')
# Numbered catalogue of the actual print orientation.
main=[(n,d) for n,d in parts.items() if n[:2].isdigit()]
fig=plt.figure(figsize=(14,16),facecolor='white')
for i,(n,d) in enumerate(main):
    ax=fig.add_subplot(6,4,i+1,projection='3d');v=draw(ax,d['print_shape'],'#117c8c')
    mi=v.min(0);ma=v.max(0);mid=(mi+ma)/2;sp=max(ma-mi)*.54
    ax.set(xlim=(mid[0]-sp,mid[0]+sp),ylim=(mid[1]-sp,mid[1]+sp),zlim=(mid[2]-sp,mid[2]+sp));ax.set_box_aspect((1,1,1),zoom=1.1);ax.view_init(38,-60);ax.set_axis_off()
    ax.set_title(n.replace('_',' ')+'\nPrint '+str(d['quantity']),fontsize=9)
fig.suptitle('V4 PARTS — SUPPLIED PRINT ORIENTATIONS',fontsize=17);fig.tight_layout(rect=[0,0,1,.97]);fig.savefig(OUT/'parts_preview.png',dpi=140);plt.close(fig)
ass=cq.Assembly()
for d in aa:ass.add(d['shape'],name=d['name'].replace(' ','_').replace('(','').replace(')','').replace(',','_'),color=cq.Color(d['color']))
ass.export(str(OUT/'assembly_reference.step'))

# Print-list generated from authoritative quantities.
lines=['# Print list — V4','', '| File | Quantity | Solid PLA g/part | Notes |','|---|---:|---:|---|']
for n,d in manifest.items():lines.append(f"| {d['folder']}/{n}.stl | {d['quantity']} | {d['estimated_solid_PLA_g']} | {d['note']} |")
(OUT/'PRINT_LIST.md').write_text('\n'.join(lines)+'\n')
print('All meshes and reference checks passed.',flush=True)
