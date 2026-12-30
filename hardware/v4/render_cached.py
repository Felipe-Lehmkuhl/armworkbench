"""Re-render verified cached STEP geometry without redoing Boolean checks."""
from pathlib import Path
import ast,json,math
import cadquery as cq
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
OUT=Path(__file__).resolve().parent
manifest=json.loads((OUT/'parts_manifest.json').read_text())
checks=json.loads((OUT/'verification.json').read_text())
assert checks.get('tabletop_pose') and len(checks.get('yaw_samples',[]))==10
assert all(not s['collisions'] for s in checks['yaw_samples']+checks['path_samples'])
src=(OUT/'build_arm.py').read_text();tree=ast.parse(src)
functions={'box','disk','bore','pose_link','transform_relative','screw_envelope','make_assembly','draw','render_assembly'}
constants={'UPPER','LOWER','DECK','SHOULDER','GAP_FU','GAP_SG','MOD','TEETH','CENTRE'}
selected=[]
for node in tree.body:
    if isinstance(node,ast.FunctionDef) and node.name in functions:selected.append(node)
    elif isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id in constants for t in node.targets):selected.append(node)
scope=globals()
exec(compile(ast.Module(body=selected,type_ignores=[]),str(OUT/'build_arm.py'),'exec'),scope)
parts={}
for n,d in manifest.items():
    p=cq.importers.importStep(str(OUT/'STEP'/(n+'.step')))
    pp=p
    if n.startswith(('16_','18_')):pp=pp.rotate((0,0,0),(1,0,0),90)
    elif n.startswith('17_'):pp=pp.rotate((0,0,0),(0,1,0),90)
    pp=pp.translate((0,0,-pp.val().BoundingBox().zmin))
    parts[n]={**d,'shape':p,'print_shape':pp}
aa,_=make_assembly()
ground,_=make_assembly(*checks['tabletop_pose']['geometric_angles_degrees'],15)
render_assembly(aa,OUT/'assembly_preview.png','FELIPE ARM V4 — COMPACT PRINTED PROTOTYPE')
render_assembly(ground,OUT/'tabletop_preview.png','V4 TABLE-REACHING POSE — CAD CLEARANCE CHECK')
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
lines=['# Print list — V4','', '| File | Quantity | Solid PLA g/part | Notes |','|---|---:|---:|---|']
for n,d in manifest.items():lines.append(f"| {d['folder']}/{n}.stl | {d['quantity']} | {d['estimated_solid_PLA_g']} | {d['note']} |")
(OUT/'PRINT_LIST.md').write_text('\n'.join(lines)+'\n')
horizontal,hd=make_assembly(0,0,0,0)
fixed_prefixes=('01_','foot_','ring_post_','shelf_post_','04_','05_','clip_','retainer_','base_S3003')
balance_code=src.split("checks['static_balance'] = []",1)[1].split("(OUT/'verification.json').write_text",1)[0]
exec("checks['static_balance'] = []"+balance_code,scope)
(OUT/'verification.json').write_text(json.dumps(checks,indent=2))
print('Verified cached geometry rendered; static balance estimate updated.')
