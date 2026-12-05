"""Exportar o master v34 para a landing page apps/duplex-scroll (GLB por piso + metadados).

Executar em background, com a cena de render ativa:

    blender -b model/blender/Casa_Palma_Master_v34.blend -S CP_V08_P0 -noaudio \
        --python scripts/blender_export_duplex_scroll.py -- apps/duplex-scroll/assets/model [tex_dir]

Não grava o master. Cria objetos temporários só nesta sessão.

O que faz:
- avalia a cena CP_V08_P0 (que contém V08_P0, V08_P1 e a cobertura), com modificadores;
- separa por piso pelo nome quando o master o diz (`_P0_`/`_P1_`, p.ex. os degraus de topo
  da escada do piso 0), senão pelo centro Z de cada objeto (P0 < 2,50 m);
- classifica `arch` (paredes V08_CAD_*_W*, lajes, cobertura), `veg` (folhagem) e `furn`;
- junta por (piso, tipo, material principal) para poucos draw calls;
- conserva as pregas e os debruns do mobiliário e refina os arredondamentos de peças estofadas;
- folhagem (~10,9 M triângulos): mantém 50 % dos ramos, escolhidos por hash do nome
  (determinístico), e simplifica-os até ~1,3 M triângulos;
- subdivide arestas longas (paredes, lajes, painéis) e calcula no Cycles (GPU) a oclusão
  ambiente por vértice, guardada no atributo de cor "AO" e exportada como COLOR_0;
- copia a laje do piso 1 para o grupo do piso 0 como teto, porque na direção A o piso 1
  começa ao lado na folha;
- NÃO embebe imagens: as texturas Poliigon não são CC0. Guarda a cor média de cada uma.
  A cor de base que a página usa é o albedo calculado no Cycles, acrescentado depois por
  scripts/blender_albedo_duplex_scroll.py (correr a seguir a este export).

Saídas: p0.glb, p1.glb, materials.json, lights.json, export-report.json.
"""
import bmesh
import bpy
import json
import math
import os
import sys
import time
from collections import defaultdict
from pathlib import Path

from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = Path(argv[0] if argv else "apps/duplex-scroll/assets/model")
# Pastas onde procurar texturas em falta (só para medir a cor média). No PC do projeto os
# caminhos do master já resolvem e não é preciso passar nenhuma.
TEX_DIRS = argv[1:]
OUT.mkdir(parents=True, exist_ok=True)

P0_TOP = 2.50
MIN_RATIO = 0.03
VEGETATION = ("olive_leaf", "flower", "stem", "branch", "leaf_", "foliage", "_leaf", "bark")
# Vegetação: ~10,9 M triângulos no master. Mantém-se uma fração determinística dos ramos
# (por nome) e simplifica-se o resto até ao orçamento próprio.
VEG_KEEP = 0.50
VEG_BUDGET = 1_300_000
# Oclusão ambiente calculada no Cycles e guardada por vértice (atributo de cor "AO").
# As superfícies grandes são subdivididas antes, para a sombra de contacto ter resolução.
AO_SAMPLES = 96
AO_DISTANCE = 0.9
DENSIFY = {"arch": 0.22, "furn": 0.35, "ceiling": 0.22}


def keep_vegetation(name, index):
    h = 2166136261
    for ch in f"{name}#{index}":
        h = ((h ^ ord(ch)) * 16777619) & 0xFFFFFFFF
    return (h % 1000) / 1000.0 < VEG_KEEP

t0 = time.time()
scene = bpy.context.scene
print(f"[export] cena ativa: {scene.name}")
assert scene.name == "CP_V08_P0", "Correr com -S CP_V08_P0"

# Recuperar caminhos das texturas para poder medir a cor média (não são exportadas).
for d in TEX_DIRS:
    try:
        bpy.ops.file.find_missing_files(directory=d, find_all=False)
    except Exception as exc:  # pragma: no cover - diagnóstico
        print("[export] find_missing_files falhou", d, exc)

soft_edges = 0
for obj in bpy.data.objects:
    if any(name in obj.name.lower() for name in ("sofa_", "chair_", "task_", "lounge_", "chaise_", "desk_top", "dining_top")):
        for mod in obj.modifiers:
            if mod.type == "BEVEL" and mod.width >= 0.004 and mod.segments < 8:
                mod.segments = 8
                soft_edges += 1
dg = bpy.context.evaluated_depsgraph_get()


def is_vegetation(mats):
    names = [m.name.lower() for m in mats if m]
    return bool(names) and all(any(k in n for k in VEGETATION) for n in names)


def kind_of(ob):
    n = ob.name
    cols = " ".join(c.name for c in ob.users_collection)
    if n.startswith(("V08_CAD_P0_W", "V08_CAD_P1_W")) or "SLAB" in n.upper() or "ROOF" in cols.upper():
        return "arch"
    return "furn"


buckets = defaultdict(list)
skipped_veg = 0
skipped_tris = 0
count = 0
lights = []
collected = []  # (mesh, floor, kind, primary, tris, ceiling?)
hidden = []
mirrored = 0
piping = {}

# Fase 1: só ler o depsgraph. Nada é ligado à cena enquanto se itera, para não o invalidar.
for inst in dg.object_instances:
    ob = inst.object
    if ob is None:
        continue
    if ob.type == "LIGHT":
        L = ob.data
        mw = inst.matrix_world
        t = mw.translation
        d = (mw.to_3x3() @ Vector((0, 0, -1))).normalized()
        rec = {"name": ob.name, "type": L.type, "energy": L.energy, "color": list(L.color),
               "pos": [round(t.x, 4), round(t.y, 4), round(t.z, 4)],
               "dir": [round(d.x, 4), round(d.y, 4), round(d.z, 4)]}
        if L.type == "AREA":
            rec.update({"shape": L.shape, "size": L.size, "size_y": getattr(L, "size_y", L.size)})
            rec["right"] = [round(v, 4) for v in (mw.to_3x3() @ Vector((1, 0, 0))).normalized()]
        if L.type == "SPOT":
            rec.update({"spot_size": L.spot_size, "spot_blend": L.spot_blend})
        lights.append(rec)
        continue
    if ob.type != "MESH":
        continue
    orig = ob.original
    if orig.hide_render:
        hidden.append(orig.name)
        continue
    # A trama do tapete é representada na sua base com mapas filtrados na página.
    if orig.name == "V19_rug_yarn":
        continue
    mats = [s.material for s in orig.material_slots]
    if "_welt" in orig.name or orig.name in {"V19_rug_back", "V20_office_rug"}:
        if mats and mats[0]:
            name = mats[0].name + ("_piping" if "_welt" in orig.name else "_rug_weave")
            if name not in piping:
                detail = mats[0].copy()
                detail.name = name
                piping[name] = detail
            mats[0] = piping[name]
    me_eval = ob.data
    tris = sum(len(p.vertices) - 2 for p in me_eval.polygons)
    if tris == 0:
        continue
    veg = is_vegetation(mats)
    if veg and not keep_vegetation(orig.name, count + skipped_veg):
        skipped_veg += 1
        skipped_tris += tris
        continue
    mw = inst.matrix_world.copy()
    zs = [(mw @ Vector(c)).z for c in ob.bound_box]
    zc = (min(zs) + max(zs)) / 2
    # o piso vem do nome quando o master o diz (degraus de topo da escada do piso 0 ficam
    # acima de 2,50 m); senão, da altura
    if "_P0_" in orig.name or orig.name.startswith("P0_"):
        floor = "P0"
    elif "_P1_" in orig.name or orig.name.startswith("P1_"):
        floor = "P1"
    else:
        floor = "P0" if zc < P0_TOP else "P1"
    kind = "veg" if veg else kind_of(orig)
    mesh = bpy.data.meshes.new_from_object(ob, preserve_all_data_layers=False, depsgraph=dg)
    mesh.transform(mw)
    if mw.to_3x3().determinant() < 0:
        mesh.flip_normals()
        mirrored += 1
    # materiais ligados ao objeto não vêm com a malha: repor os efetivos, slot a slot
    mesh.materials.clear()
    for m in mats:
        mesh.materials.append(m)
    primary = next((m.name for m in mats if m), "none")
    is_ceiling = floor == "P1" and kind == "arch" and "SLAB" in orig.name.upper() and zc < 3.0
    collected.append((mesh, floor, kind, primary, tris, is_ceiling))
    count += 1
    if count % 1000 == 0:
        print(f"[export] {count} malhas avaliadas ({time.time()-t0:.0f}s)", flush=True)

print(f"[export] recolhidos {count}; folhagem excluída {skipped_veg} obj / {skipped_tris/1e6:.2f} M tris; "
      f"{len(lights)} luzes", flush=True)

# Fase 2: criar objetos temporários, já fora da iteração.
tmp_col = bpy.data.collections.new("CP_EXPORT_TMP")
scene.collection.children.link(tmp_col)
ceiling_keys = set()
for i, (mesh, floor, kind, primary, tris, is_ceiling) in enumerate(collected):
    new = bpy.data.objects.new(f"cp_{floor}_{kind}_{i}", mesh)
    tmp_col.objects.link(new)
    buckets[(floor, kind, primary)].append((new, tris))
    if is_ceiling:
        # o teto do piso 0 é copiado do grupo da laje do piso 1 só depois do cálculo da
        # oclusão: duas superfícies coincidentes durante o cálculo ficariam negras
        ceiling_keys.add((floor, kind, primary))

# Juntar por grupo.
joined = []
for key, items in buckets.items():
    objs = [o for o, _ in items]
    tris = sum(t for _, t in items)
    target = objs[0]
    if len(objs) > 1:
        with bpy.context.temp_override(active_object=target, object=target,
                                       selected_objects=objs, selected_editable_objects=objs):
            bpy.ops.object.join()
    target.name = f"{key[0]}__{key[1]}__{key[2]}"
    target["cp_floor"] = key[0]
    target["cp_kind"] = key[1]
    target["cp_material"] = key[2]
    joined.append((key, target, tris))
print(f"[export] {len(joined)} grupos após junção ({time.time()-t0:.0f}s)")

# Simplificação da folhagem, após separar o mobiliário.
ratio_all = 1.0
veg_tris = sum(t for k, o, t in joined if k[1] == "veg")
ratio_veg = min(1.0, max(MIN_RATIO, VEG_BUDGET / max(1, veg_tris)))
print(f"[export] vegetação mantida: {veg_tris/1e6:.2f} M tris -> rácio {ratio_veg:.3f}", flush=True)
report_groups = []
for key, ob, tris in joined:
    r = 1.0
    if key[1] == "veg" and ratio_veg < 1.0:
        r = ratio_veg
    if r < 1.0:
        mod = ob.modifiers.new("cp_decimate", "DECIMATE")
        mod.ratio = r
        mod.use_collapse_triangulate = True
        with bpy.context.temp_override(active_object=ob, object=ob):
            bpy.ops.object.modifier_apply(modifier=mod.name)
    out_tris = sum(len(p.vertices) - 2 for p in ob.data.polygons)
    report_groups.append({"floor": key[0], "kind": key[1], "material": key[2],
                          "tris_in": tris, "tris_out": out_tris, "ratio": round(r, 4)})
print(f"[export] simplificação feita ({time.time()-t0:.0f}s)", flush=True)


# ---------------------------------------------------------------- densificar e calcular a oclusão
def densify(ob, max_len):
    """Subdividir arestas mais longas do que max_len (paredes, lajes, painéis de roupeiro)."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    for _ in range(7):
        longs = [e for e in bm.edges if e.calc_length() > max_len]
        if not longs:
            break
        bmesh.ops.subdivide_edges(bm, edges=longs, cuts=1, use_grid_fill=False)
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bm.to_mesh(ob.data)
    bm.free()


for key, ob, _ in joined:
    if key[1] in DENSIFY:
        densify(ob, DENSIFY[key[1]])
print(f"[export] densificado ({time.time()-t0:.0f}s)", flush=True)

# só os objetos exportados entram no cálculo; o master fica fora (excluído da camada de vista)
for lc in bpy.context.view_layer.layer_collection.children:
    if lc.collection is not tmp_col:
        lc.exclude = True
for key, ob, _ in joined:
    me = ob.data
    for a in list(me.color_attributes):
        me.color_attributes.remove(a)
    ca = me.color_attributes.new(name="AO", type="BYTE_COLOR", domain="POINT")
    me.color_attributes.active_color = ca
    me.color_attributes.render_color_index = me.color_attributes.active_color_index

prefs = bpy.context.preferences.addons["cycles"].preferences
try:
    prefs.compute_device_type = "OPTIX"
    prefs.get_devices()
    for dv in prefs.devices:
        dv.use = dv.type == "OPTIX"
    scene.cycles.device = "GPU"
except Exception as exc:  # sem GPU: CPU, mais lento
    print("[export] sem OptiX:", exc)
scene.render.engine = "CYCLES"
scene.cycles.samples = AO_SAMPLES
if scene.world is None:
    scene.world = bpy.data.worlds.new("CP_BAKE_WORLD")
scene.world.light_settings.distance = AO_DISTANCE
objs = [ob for _, ob, _ in joined]
for o in bpy.context.view_layer.objects:
    o.select_set(o in objs)
bpy.context.view_layer.objects.active = objs[0]
with bpy.context.temp_override(active_object=objs[0], object=objs[0], selected_objects=objs,
                               selected_editable_objects=objs):
    bpy.ops.object.bake(type="AO", target="VERTEX_COLORS", use_clear=True)
print(f"[export] oclusão calculada no Cycles em {len(objs)} grupos ({time.time()-t0:.0f}s)", flush=True)

# teto do piso 0 = cópia, já com oclusão, da laje do piso 1 (face de baixo vê o piso 0)
for key, ob, tris in list(joined):
    if key in ceiling_keys:
        ceil = bpy.data.objects.new(f"P0__ceiling__{key[2]}", ob.data.copy())
        tmp_col.objects.link(ceil)
        ceil["cp_floor"], ceil["cp_kind"], ceil["cp_material"] = "P0", "ceiling", key[2]
        joined.append((("P0", "ceiling", key[2]), ceil, tris))
        report_groups.append({"floor": "P0", "kind": "ceiling", "material": key[2],
                              "tris_in": tris, "tris_out": sum(len(p.vertices) - 2 for p in ceil.data.polygons), "ratio": 1.0})


# Metadados de materiais.
def mean_image_color(img):
    try:
        c = img.copy()
        c.scale(4, 4)
        px = list(c.pixels)
        bpy.data.images.remove(c)
        n = len(px) // 4
        return [round(sum(px[i * 4 + k] for i in range(n)) / n, 4) for k in range(3)]
    except Exception:
        return None


materials = {}
for key, ob, _ in joined:
    for slot in ob.material_slots:
        m = slot.material
        if not m or m.name in materials:
            continue
        info = {"name": m.name, "base_color": list(m.diffuse_color)[:3], "roughness": 0.5,
                "metallic": 0.0, "alpha": 1.0, "transmission": 0.0, "emission": 0.0, "images": []}
        bc = None
        if m.use_nodes and m.node_tree:
            bsdf = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
            if bsdf:
                def val(name, default):
                    s = bsdf.inputs.get(name)
                    return s.default_value if s is not None and not s.is_linked else default
                bc = bsdf.inputs.get("Base Color")
                if bc is not None and not bc.is_linked:
                    info["base_color"] = [round(x, 4) for x in list(bc.default_value)[:3]]
                info["roughness"] = round(float(val("Roughness", 0.5)), 3)
                info["metallic"] = round(float(val("Metallic", 0.0)), 3)
                info["alpha"] = round(float(val("Alpha", 1.0)), 3)
                info["transmission"] = round(float(val("Transmission Weight", 0.0)), 3)
                es = bsdf.inputs.get("Emission Strength")
                info["emission"] = round(float(es.default_value), 3) if es is not None else 0.0
            for n in m.node_tree.nodes:
                if n.type == "TEX_IMAGE" and n.image:
                    info["images"].append(os.path.basename(n.image.filepath))
            # cor média só da imagem que chega de facto à Base Color (pode passar por Mix/Hue)
            if bc is not None and bc.is_linked:
                stack, seen = [bc.links[0].from_node], set()
                while stack:
                    node = stack.pop()
                    if node.name in seen:
                        continue
                    seen.add(node.name)
                    if node.type == "TEX_IMAGE" and node.image:
                        info["image_mean"] = mean_image_color(node.image)
                        info["base_image"] = os.path.basename(node.image.filepath)
                        break
                    for sock in node.inputs:
                        for link in sock.links:
                            stack.append(link.from_node)
        materials[m.name] = info

# As luzes do modelo foram lidas na fase 1 (as AREA não passam em glTF; recriam-se em three.js).

# Exportar um GLB por piso.
for floor in ("P0", "P1"):
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    objs = [o for k, o, _ in joined if k[0] == floor]
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    path = OUT / f"{floor.lower()}.glb"
    bpy.ops.export_scene.gltf(
        filepath=str(path), export_format="GLB", use_selection=True, use_active_scene=True, export_apply=True,
        export_yup=True, export_materials="EXPORT", export_image_format="NONE",
        export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=6,
        export_draco_position_quantization=18, export_draco_normal_quantization=12,
        export_extras=True, export_lights=False, export_cameras=False,
        export_normals=True, export_texcoords=True, export_tangents=False,
        export_vertex_color="ACTIVE",
    )
    print(f"[export] {path} {path.stat().st_size/1e6:.1f} MB ({time.time()-t0:.0f}s)")

(OUT / "materials.json").write_text(json.dumps(materials, indent=1, ensure_ascii=False), encoding="utf-8")
(OUT / "lights.json").write_text(json.dumps(lights, indent=1), encoding="utf-8")
for (key, ob, _), g in zip(joined, report_groups):  # triângulos finais, já densificados
    g["tris_out"] = sum(len(p.vertices) - 2 for p in ob.data.polygons)
report = {
    "source_blend": bpy.data.filepath, "scene": scene.name, "objects_collected": count,
    "hidden_render_meshes_skipped": hidden, "mirrored_meshes_corrected": mirrored,
    "furniture_bevels_refined": soft_edges,
    "vegetation_skipped": {"objects": skipped_veg, "tris": skipped_tris},
    "decimate_ratio_big_groups": round(ratio_all, 4),
    "vegetation_kept_fraction": VEG_KEEP,
    "vegetation_decimate_ratio": round(ratio_veg, 4),
    "tris_total_out": sum(g["tris_out"] for g in report_groups),
    "groups": sorted(report_groups, key=lambda g: -g["tris_out"]),
    "seconds": round(time.time() - t0, 1),
}
(OUT / "export-report.json").write_text(json.dumps(report, indent=1, ensure_ascii=False), encoding="utf-8")
print(f"[export] FIM: {report['tris_total_out']/1e6:.2f} M tris em {report['seconds']} s")
