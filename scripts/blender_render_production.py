"""Reproduce the two inspection images from the production file through bpy."""
import bpy
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
for name,filename in [('CP_PLANTAS_2D','floor-plans.png'),('CP_VOLUME_ESTUDO','closed-wall-study.png')]:
    scene=bpy.data.scenes[name]
    scene.render.filepath=str(ROOT/'model/production'/filename)
    bpy.ops.render.render(write_still=True,scene=name)
print('Two inspection images rendered; this is not a Cycles photorealistic delivery.')
