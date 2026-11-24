"""Exportar as arestas das paredes CAD do master para JSON, em coordenadas do modelo.

Executar dentro do Blender com o master aberto:

    blender -b model/blender/Casa_Palma_Master_v34.blend -noaudio \
        --python scripts/blender_export_walls.py -- data/cad/model-walls-v34.json

Não altera a cena. Serve de entrada a scripts/cad/verify_model_against_cad.py.
"""
import json
import sys
from pathlib import Path

import bpy

COLLECTIONS = ("P0_architecture_wall", "P1_architecture_wall")

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
out = Path(argv[0]) if argv else Path("data/cad/model-walls.json")

data = {"source_blend": bpy.data.filepath, "collections": {}}
for name in COLLECTIONS:
    col = bpy.data.collections.get(name)
    if col is None:
        print(f"AVISO: coleção ausente: {name}")
        continue
    segs = []
    for obj in col.all_objects:
        if obj.type != "MESH":
            continue
        mw = obj.matrix_world
        mesh = obj.data
        for edge in mesh.edges:
            a = mw @ mesh.vertices[edge.vertices[0]].co
            b = mw @ mesh.vertices[edge.vertices[1]].co
            segs.append([[round(a.x, 4), round(a.y, 4)], [round(b.x, 4), round(b.y, 4)]])
    data["collections"][name] = segs
    print(f"{name}: {len(segs)} segmentos")

out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
print(f"Escrito: {out}")
