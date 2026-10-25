import bpy,json
from pathlib import Path
R=Path(__file__).resolve().parents[1]
def bb(o):
 ps=[o.matrix_world@v.co for v in o.data.vertices];return [[min(p[i] for p in ps) for i in range(3)],[max(p[i] for p in ps) for i in range(3)]]
c=bpy.data.collections['V10_POOL_CLIENT_LAYOUT'];seat=bb(bpy.data.objects['V10_POOL_sitting_step']);deck=bb(bpy.data.objects['V10_POOL_level_lateral_deck']);wall=bb(bpy.data.objects['V10_POOL_rear_wall_250'])
checks={'one_step_only':not any('lateral_middle' in o.name for o in c.all_objects),'seat_45cm':abs(seat[1][2]-3.16-.45)<1e-5,'level_deck':abs(deck[1][2]-4.03)<1e-5,'wall_250cm':abs(wall[1][2]-wall[0][2]-2.5)<1e-5,'no_loose_old_cushions':not any(any(k in o.name for k in ('seat_pad','upper_pad','rear_pad')) for o in c.all_objects)}
plants={o.name:bb(o)[1][2] for o in c.all_objects if 'planting_foliage' in o.name}
chairs=[o for o in c.all_objects if o.get('assembly')=='POOL_chaise_right'];bs=[bb(o) for o in chairs];chairbox=[[min(b[0][i] for b in bs) for i in range(3)],[max(b[1][i] for b in bs) for i in range(3)]]
checks['chaise_over_platform']=chairbox[0][0]>=deck[0][0] and chairbox[1][0]<=deck[1][0] and chairbox[0][1]>=deck[0][1] and chairbox[1][1]<=deck[1][1]
result={'checks':checks,'all_passed':all(checks.values()),'foliage_top_z':plants,'chair_bounds':chairbox,'rear_chaise':'not built; client fit decision pending'}
(R/'model/visual-v10/verification.json').write_text(json.dumps(result,indent=2));print(json.dumps(result));assert result['all_passed']
