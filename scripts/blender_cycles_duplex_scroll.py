"""Render Cycles do percurso da landing page (revisão 6): a mesma câmara, o master v34 inteiro.

A visita em three.js não tem iluminação global. Este script renderiza o mesmo percurso no Cycles,
com a câmara exportada da página (`window.__cp.cameraAt(p)`), a aparência calibrada contra as
renders do Vizmaker (materiais, luz de fim de tarde, LED) e as portas abertas como na visita.
Não grava o master: as alterações vivem só nesta sessão do Blender.

    blender -b model/blender/Casa_Palma_Master_v34.blend -S CP_V08_P0 -noaudio \
        --python scripts/blender_cycles_duplex_scroll.py -- cams.json out_dir [--size 1920x1080]
        [--samples 64] [--from 0] [--to N] [--step 1] [--png]
        [--stable] [--shutter 0.28] [--viz-materials PATH]

cams.json: {"frames": [{"name", "pos", "dir", "up", "fov"}, ...]} em coordenadas do Blender
(fov vertical, em graus). Retomável: salta os frames que já existem em out_dir.
"""
import math
import sys
import time
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector

argv = sys.argv[sys.argv.index("--") + 1:]
CAMS, OUT = Path(argv[0]), Path(argv[1])
opt = lambda name, default: argv[argv.index(name) + 1] if name in argv else default
W, H = map(int, opt("--size", "1920x1080").split("x"))
SAMPLES = int(opt("--samples", "64"))
FIRST, LAST, STEP = int(opt("--from", "0")), opt("--to", None), int(opt("--step", "1"))
ROOT = Path(__file__).resolve().parents[1]
TEX = ROOT / "apps/duplex-scroll/assets/tex"
OUT.mkdir(parents=True, exist_ok=True)

scene = bpy.context.scene
assert scene.name == "CP_V08_P0", "Correr com -S CP_V08_P0"
import json
frames = json.loads(CAMS.read_text(encoding="utf-8"))["frames"]
LAST = int(LAST) if LAST is not None else len(frames)

# ---------------------------------------------------------------- render
prefs = bpy.context.preferences.addons["cycles"].preferences
prefs.compute_device_type = "OPTIX"
prefs.get_devices()
for d in prefs.devices:
    d.use = d.type == "OPTIX"
scene.render.engine = "CYCLES"
scene.cycles.device = "GPU"
scene.cycles.samples = SAMPLES
scene.cycles.use_adaptive_sampling = True
scene.cycles.adaptive_threshold = 0.02
scene.cycles.use_denoising = True
scene.cycles.denoiser = "OPTIX"
if "--stable" in argv:
    scene.cycles.denoiser = "OPENIMAGEDENOISE"
    scene.cycles.denoising_use_gpu = True
    scene.cycles.denoising_input_passes = "RGB_ALBEDO_NORMAL"
    scene.cycles.denoising_prefilter = "ACCURATE"
    scene.cycles.adaptive_min_samples = min(SAMPLES, 40)
    scene.cycles.adaptive_threshold = 0.008
    scene.cycles.use_animated_seed = False
    scene.cycles.sample_clamp_indirect = 3.5
scene.render.use_persistent_data = True
scene.render.resolution_x, scene.render.resolution_y = W, H
scene.render.resolution_percentage = 100
png = "--png" in argv
viz_materials = opt("--viz-materials", None)
scene.render.image_settings.file_format = "PNG" if png else "JPEG"
scene.render.image_settings.color_mode = "RGB"
scene.render.image_settings.quality = 94
shutter = float(opt("--shutter", "0"))
scene.render.use_motion_blur = shutter > 0
scene.render.motion_blur_shutter = shutter if shutter > 0 else 0.5
scene.view_settings.view_transform = 'AgX'
scene.view_settings.exposure = float(opt('--exposure', '0.6'))

# ---------------------------------------------------------------- portas como na visita
# Caixas em coordenadas do Blender (as mesmas de setDoorMoves em main.js).
DOORS = [
    {"box": (8.69, -2.19, -0.01, 8.87, -1.28, 2.01), "pivot": (8.76, -2.188), "rot": math.pi / 2},
    {"box": (7.99, 1.73, -0.01, 8.17, 2.76, 2.01), "shift": (0.0, -0.30)},
]


def inside(obj, box, tol=0.02):
    pts = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    return all(box[i] - tol <= min(p[i] for p in pts) and max(p[i] for p in pts) <= box[i + 3] + tol for i in range(3))


moved = 0
for o in scene.objects:
    if o.type != "MESH" or o.hide_render:
        continue
    for d in DOORS:
        if inside(o, d["box"]):
            if "rot" in d:
                px, py = d["pivot"]
                o.matrix_world = Matrix.Translation((px, py, 0)) @ Matrix.Rotation(d["rot"], 4, "Z") @ Matrix.Translation((-px, -py, 0)) @ o.matrix_world
            else:
                o.matrix_world = Matrix.Translation((*d["shift"], 0)) @ o.matrix_world
            moved += 1
            break
print(f"[cycles] portas: {moved} objetos movidos")

# ---------------------------------------------------------------- materiais (revisão 5 → Cycles)
# Fator sobre a cor de base e, nas pedras e nos degraus, textura CC0 como veio (normalizada à média).
REV = {
    "V08_V05_A_Estuque_pintado": {"mul": (1.0, 0.975, 0.93)},
    "V08_V05_A_Gesso_cartonado": {"mul": (0.9, 0.86, 0.79)},
    "V20_ceiling_white": {"mul": (0.9, 0.86, 0.79)},
    "V08_V05_A_MDF_hidrofugo_lacado": {"mul": (0.82, 0.78, 0.71)},
    "V08_V04_ivory": {"mul": (0.9, 0.86, 0.8)},
    "Poliigon_WoodVeneerOak_7760_4K": {"mul": (0.8, 0.74, 0.68)},
    "V08_WEB_wood_fdb0a40b": {"color": (0.105, 0.05, 0.024), "tex": ("natural_walnut_veneer", 1.4, 0.9)},
    "V08_V05_A_Pedra_sinterizada_tipo_Neolith": {"mul": (0.95, 0.85, 0.66), "tex": ("travertine_009", 1.6, 0.75)},
    "V27_sintered_stone_visual_sand": {"mul": (1.08, 1.03, 0.94), "tex": ("travertine_009", 1.9, 0.8)},
    "V08_V05_B_Porcelanico_limestone_areia": {"mul": (1.0, 0.98, 1.0), "tex": ("travertine_009", 2.2, 0.6)},
    "V22_greige_limestone": {"mul": (1.0, 0.99, 1.08), "tex": ("travertine_009", 2.0, 0.6)},
    "V19_decorative_limestone": {"mul": (0.85, 0.82, 0.78), "tex": ("travertine_009", 1.5, 0.7)},
    "V20_kitchen_stone_floor": {"mul": (0.86, 0.8, 0.7), "tex": ("travertine_009", 2.2, 0.55)},
    "V08_V05_C_Linho_areia": {"mul": (1.12, 1.1, 1.05)},
    "V26_sand_chenille": {"mul": (1.5, 1.45, 1.4)},
    "V08_sheer_linen": {"color": (0.8, 0.76, 0.69), "alpha": 0.8},
    # guarda de vidro da escada: quase invisível, como na visita (no master é vidro espesso esverdeado)
    "V08_WEB_glass_16d054e7": {"clear_glass": True},
    # água turquesa clara, como nas renders (a transmissão do Cycles é tingida pela cor de base)
    "V08_pool_water_clear": {"color": (0.5, 0.86, 0.9)},
    "V08_pool_water_interfaces": {"color": (0.5, 0.86, 0.9)},
}
_tex_cache = {}


def detail(nt, slug, scale):
    """Veio/trama de uma textura CC0 em projeção de caixa, em luminância normalizada à média."""
    img = bpy.data.images.load(str(TEX / slug / "diff.jpg"), check_existing=True)
    if slug not in _tex_cache:
        px = np.empty(len(img.pixels), np.float32)
        img.pixels.foreach_get(px)
        px = px.reshape(-1, 4)[::7, :3]
        _tex_cache[slug] = float((px @ np.array([0.2126, 0.7152, 0.0722], np.float32)).mean())
    coord = nt.nodes.new("ShaderNodeTexCoord")
    mapping = nt.nodes.new("ShaderNodeMapping")
    mapping.inputs["Scale"].default_value = (1 / scale,) * 3
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image, tex.projection, tex.projection_blend = img, "BOX", 0.25
    bw = nt.nodes.new("ShaderNodeRGBToBW")
    norm = nt.nodes.new("ShaderNodeMath")
    norm.operation, norm.inputs[1].default_value = "MULTIPLY", 1 / max(_tex_cache[slug], 0.02)
    nt.links.new(coord.outputs["Object"], mapping.inputs["Vector"])
    nt.links.new(mapping.outputs["Vector"], tex.inputs["Vector"])
    nt.links.new(tex.outputs["Color"], bw.inputs["Color"])
    nt.links.new(bw.outputs["Val"], norm.inputs[0])
    return norm.outputs["Value"]


def multiply(nt, socket, factor_socket=None, color=None, fac=1.0):
    """Insere cor × (fator) à frente de uma entrada de cor, ligada ou não."""
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type, mix.blend_type = "RGBA", "MULTIPLY"
    mix.inputs["Factor"].default_value = fac
    a, b = mix.inputs[6], mix.inputs[7]
    if socket.is_linked:
        nt.links.new(socket.links[0].from_socket, a)
    else:
        a.default_value = socket.default_value
    if factor_socket is not None:
        nt.links.new(factor_socket, b)
    else:
        b.default_value = (*color, 1.0)
    nt.links.new(mix.outputs[2], socket)


changed = []
for m in bpy.data.materials:
    r = REV.get(m.name)
    if not r or not m.use_nodes:
        continue
    nt = m.node_tree
    if r.get("clear_glass"):
        # vidro extra-claro fino: quase transparente, com um reflexo leve (o do master saía cinzento)
        out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
        mix, clear, gloss = nt.nodes.new("ShaderNodeMixShader"), nt.nodes.new("ShaderNodeBsdfTransparent"), nt.nodes.new("ShaderNodeBsdfGlossy")
        mix.inputs["Fac"].default_value = 0.06
        gloss.inputs["Roughness"].default_value = 0.02
        nt.links.new(clear.outputs[0], mix.inputs[1]); nt.links.new(gloss.outputs[0], mix.inputs[2])
        nt.links.new(mix.outputs[0], out.inputs["Surface"])
        changed.append(m.name)
        continue
    for bsdf in [n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"]:
        base = bsdf.inputs["Base Color"]
        if "color" in r:
            for l in list(base.links):
                nt.links.remove(l)
            base.default_value = (*r["color"], 1.0)
        if "mul" in r:
            multiply(nt, base, color=r["mul"])
        if "tex" in r:
            slug, scale, strength = r["tex"]
            multiply(nt, base, factor_socket=detail(nt, slug, scale), fac=strength)
        if "alpha" in r:
            bsdf.inputs["Alpha"].default_value = r["alpha"]
    changed.append(m.name)
print(f"[cycles] materiais ajustados: {len(changed)}")
if viz_materials is not None:
    sys.path.insert(0, str(ROOT / "scripts"))
    from blender_duplex_vizmaker import apply_materials, sunset_background
    apply_materials(scene, Path(viz_materials))

# Face de baixo da laje do piso 1 (vista pelo vazio da escada): estuque, como na visita, em vez do
# soalho da face de cima. Só muda a atribuição de material nesta sessão, não a geometria.
ceil = bpy.data.materials["V08_V05_A_Gesso_cartonado"]
n_faces = 0
for o in scene.objects:
    if o.type != "MESH" or o.hide_render or not any(s.material and s.material.name == "V08_V05_A_Riga_estratificada" for s in o.material_slots):
        continue
    zs = [(o.matrix_world @ Vector(c)).z for c in o.bound_box]
    if not (2.3 < min(zs) and max(zs) < 2.95):
        continue
    # a face de baixo vem de um modificador: trabalha-se sobre a malha avaliada (a mesma geometria)
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    o.modifiers.clear()
    o.data = me
    if ceil.name not in [s.material.name for s in o.material_slots if s.material]:
        me.materials.append(ceil)
    k = [s.material.name if s.material else "" for s in o.material_slots].index(ceil.name)
    nm = o.matrix_world.to_3x3().inverted().transposed()
    for poly in me.polygons:
        if (nm @ poly.normal).z < -0.5:
            poly.material_index = k
            n_faces += 1
print(f"[cycles] laje: {n_faces} faces de baixo em estuque")

# ---------------------------------------------------------------- luz de fim de tarde
# para o sol: o azimute da página (SUN_DIRECTION), mais baixo, para o céu ficar dourado no horizonte
SUN_ELEV = math.radians(float(opt('--sun-elev', '6')))
SUN_STRENGTH = float(opt('--sun', '3.2'))
_az = Vector((-0.48, -0.82, 0)).normalized()
SUN_DIR = Vector((_az.x * math.cos(SUN_ELEV), _az.y * math.cos(SUN_ELEV), math.sin(SUN_ELEV)))
BOOST = {"V29_LED": 4.0, "V21_bench_light": 12.0, "V21_wall_wash": 12.0, "V23_plant_accent": 6.0, "V19_under_cabinet": 4.0}
if viz_materials is not None:
    BOOST.update(V21_bench_light=7.0, V21_wall_wash=7.0, V23_plant_accent=4.0, V19_under_cabinet=2.3)
    # O emissor original do WC social estava acima da cobertura inclinada.
    scene.objects['V27_ceiling_soft.002'].location.z -= 0.38
if "--hide" in argv:  # diagnóstico: esconder objetos por nome (separados por vírgula)
    for name in opt("--hide", "").split(","):
        bpy.data.objects[name].hide_render = True
for o in scene.objects:
    if o.type != "LIGHT":
        continue
    if o.data.type == "SUN":
        o.rotation_euler = SUN_DIR.to_track_quat("Z", "Y").to_euler()
        o.data.color = (1.0, 0.74, 0.5)
        o.data.energy = SUN_STRENGTH
        o.data.angle = math.radians(1.2)
        continue
    for k, f in BOOST.items():
        if o.name.startswith(k):
            o.data.energy *= f


def area(name, pos, aim, w, h, energy, color, up=(0, 0, 1), spread=180):
    data = bpy.data.lights.new(name, "AREA")
    data.shape, data.size, data.size_y = "RECTANGLE", w, h
    data.energy, data.color = energy, color
    data.spread = math.radians(spread)
    obj = bpy.data.objects.new(name, data)
    # a luz de área emite pelo -Z local; o Y local segue `up` (o comprimento da fita)
    z = -Vector(aim).normalized()
    y = (Vector(up) - Vector(up).dot(z) * z).normalized()
    obj.matrix_world = Matrix((y.cross(z), y, z)).transposed().to_4x4()
    obj.location = pos
    # ilumina sem se ver: nem à câmara nem refletida/refratada (na piscina via-se o retângulo)
    obj.visible_camera = obj.visible_glossy = obj.visible_transmission = False
    scene.collection.objects.link(obj)


# a mesma fita LED da escada e a luz da piscina da página (WEB_LIGHTS)
area("CP_R6_stair_LED", (10.86, -0.2, 1.57), (-1, 0, 0), 0.04, 4.5, 26, (1, 0.8, 0.6), up=(0, 0.806, 0.592))
if viz_materials is None:
    area("CP_R6_pool_light", (4.05, -6.33, 3.45), (0, 0, 1), 2.0, 1.6, 60, (0.72, 0.95, 1), up=(0, 1, 0))
else:
    area("CP_R7_pool_bounce", (4.05, -5.65, 3.71), (0, -0.4, -1), 1.85, 0.29, 52, (0.58, 0.88, 1))
    area("CP_R7_pool_fill", (4.05, -7.09, 3.59), (0, 1, -0.25), 1.82, 0.30, 64, (0.56, 0.89, 1))
    area("CP_R7_living_window", (7.45, 3.63, 4.35), (-0.37, -1, -0.38), 2.1, 0.55, 61, (1, 0.81, 0.64), spread=121)
    area("CP_R7_office_window", (9.82, -2.07, 4.40), (-0.70, 1, -0.39), 1.37, 0.33, 33, (1, 0.83, 0.66), spread=104)

world = scene.world
visible_sky = None
if world and world.use_nodes:
    wt = world.node_tree
    for n in list(wt.nodes):
        if n.type == "BACKGROUND":
            # céu de fim de tarde: mais luz e um véu quente (as renders mostram neblina dourada)
            n.inputs["Strength"].default_value = float(opt("--sky", "0.6"))
            multiply(wt, n.inputs["Color"], color=(1.0, 0.8, 0.6))
            # abaixo do horizonte o céu do Cycles é um chão escuro (parecia mar): neblina quente de
            # cidade ao entardecer, como na página
            src = n.inputs["Color"].links[0].from_socket
            coord, sep, rng, haze = (wt.nodes.new(t) for t in ("ShaderNodeTexCoord", "ShaderNodeSeparateXYZ", "ShaderNodeMapRange", "ShaderNodeMix"))
            rng.inputs["From Min"].default_value, rng.inputs["From Max"].default_value = -0.10, 0.005
            rng.inputs["To Min"].default_value, rng.inputs["To Max"].default_value = 1.0, 0.0
            haze.data_type = "RGBA"
            haze.inputs[7].default_value = (0.62, 0.46, 0.36, 1.0)
            wt.links.new(coord.outputs["Generated"], sep.inputs[0])
            wt.links.new(sep.outputs["Z"], rng.inputs["Value"])
            wt.links.new(rng.outputs["Result"], haze.inputs["Factor"])
            wt.links.new(src, haze.inputs[6])
            wt.links.new(haze.outputs[2], n.inputs["Color"])
    for n in wt.nodes:
        if n.type == "TEX_SKY":
            if hasattr(n, "sun_disc"):
                n.sun_disc = False
            if hasattr(n, "sun_elevation"):
                n.sun_elevation = math.asin(SUN_DIR.z)
            if hasattr(n, "sun_rotation"):
                n.sun_rotation = math.atan2(SUN_DIR.x, SUN_DIR.y) % (2 * math.pi)
            print("[cycles] céu:", getattr(n, "sky_type", "?"))
    if viz_materials is not None:
        visible_sky = sunset_background(world)

# ---------------------------------------------------------------- câmara do percurso
cam_data = bpy.data.cameras.new("CP_R6_cam")
cam_data.sensor_fit = "VERTICAL"
cam_data.clip_start = 0.05
cam_data.clip_end = 400
cam = bpy.data.objects.new("CP_R6_cam", cam_data)
scene.collection.objects.link(cam)
scene.camera = cam


# Exposição por zona, como um fotógrafo: o piso 1 recebe menos luz direta do que o piso 0 e o
# terraço muito mais. Transição contínua com a altura dos olhos e com `outdoor` do percurso.
EXP0, EXP1, EXP_OUT = (float(opt(k, d)) for k, d in (("--exp0", "0.6"), ("--exp1", "1.7"), ("--exp-out", "0.35")))


def smooth(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


GLOW_OUT = float(opt("--glow-out", "1.2"))
OUTDOOR_PREFIXES = ('V21_', 'V22_', 'V23_', 'V24_', 'V25_', 'CP_R7_pool_')
LAMPS = [(o, o.data.energy) for o in scene.objects if o.type == "LIGHT" and o.data.type != "SUN"
         and (viz_materials is None or not o.name.startswith(OUTDOOR_PREFIXES))]


def camera_orientation(f):
    d = Vector(f["dir"]).normalized()
    right = d.cross(Vector(f["up"])).normalized()
    up = right.cross(d)
    return Matrix((right, up, -d)).transposed().to_quaternion()


cam.rotation_mode = "QUATERNION"
if shutter:
    previous = None
    for index in range(max(0, FIRST - 1), min(LAST + 1, len(frames))):
        f = frames[index]
        orientation = camera_orientation(f)
        if previous is not None:
            orientation.make_compatible(previous)
        previous = orientation
        cam.location, cam.rotation_quaternion = f["pos"], orientation
        cam.keyframe_insert("location", frame=index + 1)
        cam.keyframe_insert("rotation_quaternion", frame=index + 1)
    animation = cam.animation_data
    curves = animation.action.layers[0].strips[0].channelbag(animation.action_slot).fcurves
    for curve in curves:
        for key in curve.keyframe_points:
            key.interpolation = "LINEAR"


def place(f, index):
    if shutter:
        scene.frame_set(index + 1)
        if (cam.location - Vector(f["pos"])).length > 0.0001:
            raise RuntimeError(f"Câmara deslocada no frame {index}")
    else:
        cam.location, cam.rotation_quaternion = f["pos"], camera_orientation(f)
    cam_data.angle = math.radians(f["fov"])
    on_p1 = smooth(2.3, 3.5, f["pos"][2])
    e = EXP0 + (EXP1 - EXP0) * on_p1
    scene.view_settings.exposure = e + (EXP_OUT - e) * f.get("outdoor", 0)
    if visible_sky is not None:
        visible_sky.default_value = 1.6 * 2 ** (-scene.view_settings.exposure)
    # ao entardecer, vista do terraço, a casa acesa por dentro ganha peso (como na página e nas renders)
    k = 1 + GLOW_OUT * f.get("outdoor", 0)
    for o, base in LAMPS:
        o.data.energy = base * k


t0 = time.time()
done = 0
for i in range(FIRST, min(LAST, len(frames)), STEP):
    f = frames[i]
    path = OUT / f"{f['name']}.{'png' if png else 'jpg'}"
    if path.exists():
        continue
    place(f, i)
    partial = path.with_name(f".{path.stem}.partial{path.suffix}")
    scene.render.filepath = str(partial)
    t = time.time()
    bpy.ops.render.render(write_still=True)
    partial.replace(path)
    done += 1
    print(f"[cycles] {f['name']} {time.time() - t:.1f} s", flush=True)
print(f"[cycles] {done} frames em {time.time() - t0:.0f} s")
