"""Evidence-based parameters. No new dimensions are marked measured without evidence."""
import json,math,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'model/architecture-v04';OUT.mkdir(exist_ok=True)
def read(p):return json.loads((ROOT/p).read_text(encoding='utf-8'))
C=read('model/production/revision-02/components.json');A=read('model/production/revision-02/architecture.json');D=read('model/production/floor_geometry.json')
rows={r['handle']:r for r in D['curves']}
front=rows['9FB35ADE']['points'];back=rows['9FB35C1E']['points']
direction=[front[-1][i]-front[0][i] for i in range(2)];length=math.hypot(*direction);direction=[v/length for v in direction]
assert abs(direction[1])<1e-4
roof=dict(x0=C['roof']['x0'],x1=C['roof']['x1'],y0=C['roof']['y0'],y1=C['roof']['y1'],eaves=2.,ridge=3.,eaves_datum='living_room_finished_floor_confirmed_by_client_2026-10-21',technical_band_width=1.4,technical_band_bottom=2.76,thickness=.12,direction=direction,status='orientation_client_corrected_heights_working_assumptions',evidence=['9FB35ADE','9FB35AE3','9FB35C1E','sala e cozinha c vista terraço.jpeg','app.js:102-105'])
windows=[]
for e in A['openings']:
    x0,x1=sorted([e['points'][0][0],e['points'][1][0]]);y=sum(p[1] for p in e['points'])/2;oid=e['id'];f=e['floor']
    # Distinct source-supported typologies; heights are not measurements.
    sill,head,kind=(.65,2.2,'window_with_sill') if f=='P0' else (.35,1.95,'low_sill_window')
    if oid in ['P1_V12','P1_V13']:sill,head,kind=1.05,1.65,'horizontal_window'
    if oid in ['P1_V09','P1_V10']:sill,head,kind=.35,1.95,'fixed_glazing_provisional'
    original=y
    if oid=='P1_V08':
        y=sum(p[1] for p in back)/len(back);sill=.36;head=2.;kind='sliding_terrace_door';evidence=e['source_handles']+['9FB35C1E','9FB35674','9FB355CD','9FB355EB','9FB355EC','9FB355ED']
    else:evidence=e['source_handles']
    windows.append(dict(id=oid,floor=f,x0=x0,x1=x1,y=y,source_symbol_y=original,width=x1-x0,sill=sill,head=head,kind=kind,source_handles=evidence,status='CAD_plan_width_with_provisional_typology_and_heights',glass_thickness=.006,frame_width=.045,frame_depth=.07,plane_status='client_requested_outer_facade_interpretation_conflicts_with_inset_CAD_symbol' if oid=='P1_V08' else 'retained_CAD_symbol_plane'))
data=dict(roof=roof,windows=windows,registration=C['registration'],terrace=dict(level=.36,step_rise=.12,tread=.26,step_lines=['9FB355ED','9FB355EC','9FB355EB'],status='plan_treads_CAD_rises_hypothesis'),conflicts=['At +0.36m terrace, 2.00m eaves leave only 1.64m opening height. Requires level/head/eaves clarification; no safe-clearance claim.','Terrace CAD glazing symbol is at stair foot, 0.855m inside the exterior line; client requests exterior plane, corroborated qualitatively by photos.','P0/P1 stair registration and landing remain provisional; no floor plan deformation allowed.'],photos=['sala1.jpeg','sala3 com vista terraço.jpeg','sala e cozinha c vista terraço.jpeg','terraço3.jpeg','quarto1-3.jpeg'],preserved_v03_sha256=hashlib.sha256((ROOT/'model/blender/Casa_Palma_Master_v03.blend').read_bytes()).hexdigest())
(OUT/'parameters.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
print('13 differentiated openings; ridge direction',direction,'terrace plane shift',next(w['y']-w['source_symbol_y'] for w in windows if w['id']=='P1_V08'))
