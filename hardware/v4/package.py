"""Build report and ZIP from the explicitly verified manifest, not stale files."""
from pathlib import Path
import json,zipfile,struct,collections
import cadquery as cq
OUT=Path(__file__).resolve().parent
manifest=json.loads((OUT/'parts_manifest.json').read_text())
v=json.loads((OUT/'verification.json').read_text())
assert not v['reference_collisions']
assert all(not a['collisions'] for a in v['yaw_samples']+v['path_samples'])
assert v['tabletop_pose'] and all(x['mesh']['watertight'] for x in manifest.values())
for name,d in manifest.items():
    raw=(OUT/d['folder']/(name+'.stl')).read_bytes();n=struct.unpack('<I',raw[80:84])[0]
    edges=collections.Counter()
    for i in range(n):
        f=struct.unpack('<12fH',raw[84+50*i:134+50*i]);q=[tuple(round(float(t),5) for t in f[3+3*j:6+3*j]) for j in range(3)]
        for j in range(3):
            a,b=q[j],q[(j+1)%3];edges[tuple(sorted((a,b)))]+=1 if a<b else -1
    assert all(k==0 for k in edges.values()),name
    d['mesh']['consistent_winding']=True
(OUT/'parts_manifest.json').write_text(json.dumps(manifest,indent=2))
crop=cq.Workplane('XY').circle(16.3).extrude(3)
ga=cq.importers.importStep(str(OUT/'STEP/19_driven_geared_jaw.step')).intersect(crop).translate((-15.15,0,0))
gb=cq.importers.importStep(str(OUT/'STEP/20_passive_geared_jaw.step')).intersect(crop)
engagement=[]
for error in (-3,0,3):
    vol=ga.intersect(gb.rotate((0,0,0),(0,0,1),error).translate((15.15,0,0))).val().Volume()
    assert vol<.05 if error==0 else vol>.1
    engagement.append({'passive_phase_error_degrees':error,'tooth_interference_mm3':round(vol,4)})
v['gear_engagement_check']=engagement
(OUT/'verification.json').write_text(json.dumps(v,indent=2))
z=v['tabletop_pose']['minimum_z_mm']
gap=min(z['19_driven_geared_jaw'],z['20_passive_geared_jaw'])+3
assert -.05<=gap<=.4
required=[n for n in manifest if not n.startswith('OPTION_')]
solid=sum(manifest[n]['estimated_solid_PLA_g']*manifest[n]['quantity'] for n in required)
elbow=v['static_estimates']['elbow']['gravity_torque_kg_cm']
shoulder=v['static_estimates']['shoulder']['gravity_torque_kg_cm']
lines=[
'# Design checks — V4 prototype','',
'## What passed digitally','',
f'- {len(manifest)} individual STL types: valid single-solid BREP and closed, paired-edge binary meshes.',
'- Same calibrated servo openings and mounting pitches: Futaba40.9 x20.3 /47 mm; SG90 23.5 x12.8 /26.75 mm.',
'- Original horn clamp centres and centre clearances retained; no new printed splines.',
'- 26 sampled gear angles across0–25 degrees: no tooth, jaw or clamp-tab solid overlap.',
'- Cropped tooth regions interfere for +/-3 degree phase error but clear at correct phase: gear engagement, not two non-touching discs.',
'- Raised assembled pose: no detected collisions, including selected critical screw/head/nut envelopes.',
'- 10 base-yaw samples: -60,-30,0,+30,+60 degrees in raised and table-reaching poses.',
'- Six samples along the transition from raised to table-reaching geometry.',
f'- A table-reaching pose puts the lowest jaw tip about {gap:.2f} mm above the table, without other parts entering the table.',
'- Shoulder deck-foot screw tips stay1 mm above the underside bearing surface. Do NOT use longer screws there.',
'',
'## Size and mass','',
'- Base floor176 x146 mm, with removable3 mm feet and two low universal trays.',
'- Turntable88 mm diameter; main bearing height53 mm above table including feet.',
'- Shoulder axis84 mm above table; link pitches70 and55 mm.',
'- Straight theoretical tip reach is roughly220 mm from the shoulder; not all positions in that radius are reachable.',
f'- Full mandatory print quantities, including spare fasteners: about {solid:.0f} g of SOLID CAD PLA. Slicer use will differ; supports/brims add material and infill removes it.',
f'- Estimated empty horizontal gravity torque: shoulder{shoulder:.3f} kg-cm, elbow{elbow:.3f} kg-cm. Includes approximate distal-fastener allowance.',
'- Published servo torque figures are STALL values, not continuous lifting ratings. These calculations establish no payload rating.',
'',
'## What the numbers do NOT prove','',
'No FEA, fatigue, printed screw strength, servo heat/current test, cable forces, dynamic stability or physical full-arm test was performed. Only user-tested calibration interfaces have physical validation.',
'Servo envelopes omit or simplify horns, flanges, wires and some hardware. Output-to-mount distances are nominal adjustable datums, not invented precise measurements. Joint supports must align physically before power.',
'Sampled collision checks are not an exhaustive continuous sweep. Do not run arbitrary0–180 degree motion. Establish safe motor limits and horn-neutral offsets on your actual assembly.',
'Empty-arm balance is a static estimate on a level non-slip surface, with no payload, battery, acceleration or cable drag. Secure electronics/battery low and test tipping resistance.',
'',
'## Provenance','',
'User physical measurements, successful V3 mount/clamp tests, original printed-thread tests and powered servo-coupling test are the primary fit evidence.',
'Manufacturer body dimensions were cross-checked using Futaba T3PL manual S3003 ratings and TowerPro SG90 specifications; mounting ears and slot centres use the successful actual parts, not body-size guesses.',
'https://futabausa.com/wp-content/uploads/2023/08/3pl-2_4ghz-fhss-manual.pdf',
'https://torqpro.com/product/sg90-analog/',
'',
'The five original servo horn-centre screws remain. All additional assembly fasteners are printable. No additional metal-screw purchase is assumed.',
]
(OUT/'DESIGN_CHECKS.md').write_text('\n'.join(lines)+'\n')
names=['START_HERE.md','ASSEMBLY.md','FASTENER_MAP.md','PRINT_LIST.md','DESIGN_CHECKS.md',
 'parts_manifest.json','verification.json','build_arm.py','fastener_geometry.py','package.py','render_cached.py',
 'assembly_preview.png','tabletop_preview.png','parts_preview.png','assembly_reference.step']
paths=[OUT/n for n in names]
for n,d in manifest.items():paths.extend([OUT/d['folder']/(n+'.stl'),OUT/'STEP'/(n+'.step')])
assert all(p.is_file() for p in paths)
target=OUT.parent/'Felipe_Robotic_Arm_V4.zip'
with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED) as zf:
    for p in paths:zf.write(p,Path('Felipe_Robotic_Arm_V4')/p.relative_to(OUT))
with zipfile.ZipFile(target) as zf:assert zf.testzip() is None
print(json.dumps({'zip':str(target),'files':len(paths),'stl_types':len(manifest),'solid_PLA_g':round(solid,1),'jaw_above_table_mm':round(gap,3),'zip_bytes':target.stat().st_size},indent=2))
