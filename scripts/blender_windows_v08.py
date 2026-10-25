"""Identical vertical kitchen window specification; CAD widths retained as confirmed by client 2026-10-25."""
import bpy,bmesh,ast,math,json
from mathutils import Vector
from pathlib import Path
R=Path(__file__).resolve().parents[1];O=R/'model/visual-v08';added=[];replaced=[]
sage=bpy.data.materials['V08_C_sage_textile']
tree=ast.parse((R/'scripts/blender_build_v07.py').read_text().replace("'V07_'","'V08_'"));exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef)],type_ignores=[]),'<helpers>','exec'))
col=bpy.data.collections['V08_P1'];archive=bpy.data.collections['V08_ARCHIVE_SUPERSEDED']
ids=['P1_V06','P1_V12','P1_V13','P1_V07','P1_V10'];specs=[]
for id in ids:
 objects=[o for o in col.all_objects if o.get('opening_id')==id];sp=next(o for o in objects if 'spandrel' in o.name);lo,hi=bounds(sp);specs.append(dict(id=id,x0=lo[0],x1=hi[0],source_handles=sp.get('source_handles','')))
 for o in objects:archive.objects.link(o);unlink(o)
wall=bpy.data.objects['V08_CAD_P1_W06'].data.materials[0];frame=bpy.data.materials['V08_V05_A_Aluminio_antracite'];glass=bpy.data.materials['V08_V05_A_Vidro_duplo'];sillmat=bpy.data.materials['V08_V04_sill_stone'];Y=3.89064301882;bottom=3.15;top=4.75
for v in specs:
 x=v['x0'];X=v['x1'];start=len(added);name='WINDOW_'+v['id']
 box(name+'_spandrel',(x,Y-.075,2.8),(X,Y+.075,bottom-.025),wall,.001)
 # roof at inner face=4.8, falls outwards; sloping top closes the junction.
 ob=box(name+'_lintel',(x,Y-.075,top),(X,Y+.075,4.8),wall,0)
 for vv in ob.data.vertices:
  if vv.co.z>4.79:vv.co.z=4.8-(vv.co.y-(Y-.075))/((Y-.075+2.03835578)/2)
 for xx in (x,X-.045):box(name+'_jamb',(xx,Y-.04,bottom),(xx+.045,Y+.04,top),frame,.001)
 for zz in (bottom,top-.045):box(name+'_rail',(x,Y-.04,zz),(X,Y+.04,zz+.045),frame,.001)
 mid=(x+X)/2;box(name+'_mullion',(mid-.0225,Y-.04,bottom+.045),(mid+.0225,Y+.04,top-.045),frame,.001)
 for xx,XX in ((x+.045,mid-.0225),(mid+.0225,X-.045)):
  for yy in (Y-.012,Y+.006):box(name+'_glass',(xx,yy,bottom+.045),(XX,yy+.006,top-.045),glass,.0005)
 box(name+'_sill',(x-.012,Y-.12,bottom-.025),(X+.012,Y+.12,bottom),sillmat,.002)
 box(name+'_blind_cassette',(x+.03,Y-.10,top-.10),(X-.03,Y-.04,top-.045),frame,.002)
 for n in added[start:]:
  o=bpy.data.objects[n];o['opening_id']=v['id'];o['source_handles']=v['source_handles'];o['facade_plane_y']=Y;o['status']='client identical height/sill; CAD width retained; client confirmed 2026-10-25';o['sill_above_floor']=.35;o['head_above_floor']=1.95
 v.update(width=X-x,height=1.6,sill=.35,head=1.95,y=Y,width_status='retained CAD; confirmed client 2026-10-25')
# Return walls terminate at the same external facade plane; no offset shoulder remains.
for n in ('V08_CAD_P1_W06','V08_CAD_P1_W08'):
 o=bpy.data.objects[n]
 for v in o.data.vertices:
  p=o.matrix_world@v.co
  if p.y>Y+.075:p.y=Y+.075;v.co=o.matrix_world.inverted()@p
 o['plan_override']='client continuous opposite facade 2026-10-24'
for o in bpy.data.collections['V08_ROOF_PARAMETRIC'].objects:
 if 'SLOPE' in o.name:
  for v in o.data.vertices:
   if v.co.y>Y+.075:v.co.y=Y+.075;v.co.z=4.8-.15/((Y-.075+2.03835578)/2)
(O/'windows.json').write_text(json.dumps(dict(windows=specs,added=added,archived=replaced,equal_width_unresolved=False),indent=2))
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
print('5 windows rebuilt: height1.60m sill0.35m head1.95m, common facade plane; CAD widths confirmed')
