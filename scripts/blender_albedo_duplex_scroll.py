"""Albedo de cada material exportado para a landing page, calculado no Cycles a partir do master.

As texturas Poliigon do master não são CC0 e não seguem para a web. A cor que o Cycles vê
resulta de imagens, misturas e correções de tom nos nós de cada material. Este script calcula
essa cor difusa média e guarda-a em materials.json, para a página usar a paleta do master.

    blender -b model/blender/Casa_Palma_Master_v34.blend -noaudio \
        --python scripts/blender_albedo_duplex_scroll.py -- apps/duplex-scroll/assets/model

Fase 1, no master, sem o gravar: escreve os materiais de materials.json numa biblioteca temporária.
Fase 2, num Blender de fábrica lançado pela fase 1: cada material vai para um plano de 1 m com UV
e o Cycles calcula a cor difusa (bake DIFFUSE, só COLOR) numa imagem de 32 × 32, com o metálico
e a transmissão a zero: o resultado é a cor de base resolvida pelos nós, também nos metais.
Resultado: chave "albedo" (RGB linear) em cada material. As variantes `_piping` e `_rug_weave`,
criadas pelo export, herdam o albedo do material de origem.
"""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

import bpy

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []

if argv and argv[0] == "--stage2":
    lib, out = argv[1], argv[2]
    prefs = bpy.context.preferences.addons["cycles"].preferences
    try:
        prefs.compute_device_type = "OPTIX"
        prefs.get_devices()
        for d in prefs.devices:
            d.use = d.type == "OPTIX"
        gpu = True
    except Exception:  # sem GPU: CPU
        gpu = False
    with bpy.data.libraries.load(lib, link=False) as (src, dst):
        dst.materials = src.materials
    sc = bpy.context.scene
    for o in list(sc.objects):
        bpy.data.objects.remove(o)
    sc.render.engine = "CYCLES"
    sc.cycles.device = "GPU" if gpu else "CPU"
    sc.cycles.samples = 16
    bk = sc.render.bake
    bk.use_pass_direct = bk.use_pass_indirect = False
    bk.use_pass_color = True
    bpy.ops.mesh.primitive_plane_add(size=1.0)
    plane = bpy.context.active_object
    img = bpy.data.images.new("cp_albedo", 32, 32, float_buffer=True)
    img.colorspace_settings.name = "Non-Color"
    res = {}
    for m in dst.materials:
        if m is None or m.node_tree is None:
            continue
        mm = m.copy()
        # cor de base: sem metálico nem transmissão. Nos tecidos do master o mapa REFL da
        # Poliigon está ligado ao Metallic; o bake difuso daria só a parte não metálica.
        for bsdf in (n for n in mm.node_tree.nodes if n.type == "BSDF_PRINCIPLED"):
            for name in ("Metallic", "Transmission Weight"):
                sock = bsdf.inputs.get(name)
                if sock is None:
                    continue
                for link in list(sock.links):
                    mm.node_tree.links.remove(link)
                sock.default_value = 0.0
        plane.data.materials.clear()
        plane.data.materials.append(mm)
        node = mm.node_tree.nodes.new("ShaderNodeTexImage")
        node.image = img
        mm.node_tree.nodes.active = node
        bpy.ops.object.bake(type="DIFFUSE", pass_filter={"COLOR"}, margin=0)
        px = img.pixels[:]
        n = len(px) // 4
        res[m.name] = [round(sum(px[k::4]) / n, 4) for k in range(3)]
    Path(out).write_text(json.dumps(res), encoding="utf-8")
    print(f"[albedo] {len(res)} materiais")
    sys.exit(0)

model_dir = Path(argv[0] if argv else "apps/duplex-scroll/assets/model")
mj = model_dir / "materials.json"
materials = json.loads(mj.read_text(encoding="utf-8"))
mats = {bpy.data.materials[n] for n in materials if n in bpy.data.materials}
with tempfile.TemporaryDirectory() as tmp:
    lib, out = os.path.join(tmp, "mats.blend"), os.path.join(tmp, "albedo.json")
    bpy.data.libraries.write(lib, mats, path_remap="ABSOLUTE", fake_user=True)
    subprocess.run([bpy.app.binary_path, "-b", "--factory-startup", "-noaudio", "--python", __file__,
                    "--", "--stage2", lib, out], check=True)
    albedo = json.loads(Path(out).read_text(encoding="utf-8"))
for name, info in materials.items():
    base = name.removesuffix("_piping").removesuffix("_rug_weave")
    if base in albedo:
        info["albedo"] = albedo[base]
mj.write_text(json.dumps(materials, indent=1, ensure_ascii=False), encoding="utf-8")
print(f"[albedo] {sum('albedo' in i for i in materials.values())}/{len(materials)} materiais com albedo em {mj}")
