"""Correct measured 15mm bench overhang without modifying terrace or CAD."""
import bpy
from pathlib import Path
R=Path(__file__).resolve().parents[1]
for o in bpy.data.collections['V05_P1'].all_objects:
 if o.get('assembly')=='P1_terrace_bench' or o.name.startswith(('V05_DETAIL_terrace_cushion','V05_DETAIL_cushion_seam')):
  if not o.get('v05_fit_adjustment'):
   o.location.x-=.02;o.location.y+=.03;o['v05_fit_adjustment']='x -0.02m, y +0.03m: provisional bench inside CAD envelope'
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
