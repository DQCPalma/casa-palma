"""Apply Vizmaker-derived surface maps to the temporary Cycles scene."""
import json

import bpy


# Material recipes affect colour, relief and reflection. The projections use scene metres.
STONE = ("travertine", (0.85, 0.72, 0.69), (1.17, 1.46, 1.85), 0.43, 0.0045)
FLOOR = ("terrace_floor", (1.05, 0.82, 0.82), (0.94, 0.95, 0.96), 0.55, 0.0035)
SOFA = ("living_sofa", (0.32, 0.32, 0.32), (1.08, 1.18, 1.32), 0.78, 0.0019)
CHAIR = ("living_sofa", (0.29, 0.29, 0.29), (0.68, 0.82, 0.96), 0.78, 0.0015)
OUTDOOR = ("outdoor_fabric", (0.36, 0.36, 0.36), (1.12, 1.31, 1.50), 0.76, 0.0013)
OAK = ("dining_oak", (0.82, 0.47, 0.76), (0.88, 0.94, 1.13), 0.40, 0.0022)


def set_input(tree, socket, value):
    for link in list(socket.links):
        tree.links.remove(link)
    socket.default_value = value


def principled(material):
    return next(n for n in material.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')


def colour_and_relief(material, mesh_recipe, maps):
    name, metres, tint, roughness, depth = mesh_recipe
    tree = material.node_tree
    nodes, link = tree.nodes, tree.links.new
    bsdf = principled(material)
    geometry = nodes.new('ShaderNodeNewGeometry')
    transform = nodes.new('ShaderNodeVectorMath')
    transform.operation = 'MULTIPLY'
    transform.inputs[1].default_value = tuple(1 / s for s in metres)
    link(geometry.outputs['Position'], transform.inputs[0])

    def image(kind):
        tex = nodes.new('ShaderNodeTexImage')
        tex.label = f'Vizmaker {name} · {kind}'
        tex.image = bpy.data.images.load(str(maps / f'{name}-{kind}.png'), check_existing=True)
        if kind == 'relief':
            tex.image.colorspace_settings.name = 'Non-Color'
        tex.projection, tex.projection_blend = 'BOX', 0.22
        link(transform.outputs['Vector'], tex.inputs['Vector'])
        return tex.outputs['Color']

    colour = nodes.new('ShaderNodeMixRGB')
    colour.blend_type = 'MULTIPLY'
    colour.inputs[0].default_value = 1.0
    colour.inputs[2].default_value = (*tint, 1)
    link(image('colour'), colour.inputs[1])
    link(colour.outputs[0], bsdf.inputs['Base Color'])
    set_input(tree, bsdf.inputs['Roughness'], roughness)

    bump = nodes.new('ShaderNodeBump')
    bump.inputs['Distance'].default_value = depth
    bump.inputs['Strength'].default_value = 0.58
    link(image('relief'), bump.inputs['Height'])
    if mesh_recipe in (SOFA, CHAIR, OUTDOOR):
        normal = bsdf.inputs['Normal']
        if normal.is_linked:
            link(normal.links[0].from_socket, bump.inputs['Normal'])
        set_input(tree, bsdf.inputs['Sheen Weight'], 0.36)
        set_input(tree, bsdf.inputs['Sheen Roughness'], 0.62)
        set_input(tree, bsdf.inputs['Specular IOR Level'], 0.33)
    # The original materials often used a high-contrast procedural bump. A calibrated map
    # replaces it on stone and wood, where mixed relief otherwise gives conflicting highlights.
    link(bump.outputs['Normal'], bsdf.inputs['Normal'])
    return colour.outputs[0]


def water_surface(material):
    tree = material.node_tree
    nodes, link = tree.nodes, tree.links.new
    bsdf = principled(material)
    top = material.name == 'V08_pool_water_clear'
    set_input(tree, bsdf.inputs['Base Color'], (0.87, 0.99, 0.97, 1.0))
    set_input(tree, bsdf.inputs['Roughness'], 0.022 if top else 0.014)
    volume = next(n for n in nodes if n.type == 'VOLUME_ABSORPTION')
    volume.inputs['Color'].default_value = (0.28, 0.77, 0.84, 1)
    volume.inputs['Density'].default_value = 0.35
    if not top:
        return

    geometry = nodes.new('ShaderNodeNewGeometry')
    direction = nodes.new('ShaderNodeVectorMath')
    direction.operation = 'MULTIPLY'
    direction.inputs[1].default_value = (0.72, 1.35, 0.8)
    link(geometry.outputs['Position'], direction.inputs[0])
    ripple = nodes.new('ShaderNodeMixRGB')
    ripple.inputs[0].default_value = 0.30
    for socket, scale, detail, vector in zip(
        ripple.inputs[1:], (4.8, 13.5), (1.4, 1.8), (direction.outputs['Vector'], geometry.outputs['Position'])
    ):
        waves = nodes.new('ShaderNodeTexNoise')
        waves.inputs['Scale'].default_value = scale
        waves.inputs['Detail'].default_value = detail
        waves.inputs['Roughness'].default_value = 0.4
        waves.inputs['Distortion'].default_value = 0.18
        link(vector, waves.inputs['Vector'])
        link(waves.outputs['Fac'], socket)
    bump = nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.72
    bump.inputs['Distance'].default_value = 0.047
    link(ripple.outputs[0], bump.inputs['Height'])
    link(bump.outputs['Normal'], bsdf.inputs['Normal'])


def pool_refraction(material, base_colour):
    """Approximate the soft, spatially fixed light pattern on the wetted stone."""
    tree = material.node_tree
    nodes, link = tree.nodes, tree.links.new
    pos = nodes.new('ShaderNodeNewGeometry').outputs['Position']
    perturb = nodes.new('ShaderNodeTexNoise')
    perturb.inputs['Scale'].default_value = 4.4
    distort = nodes.new('ShaderNodeVectorMath')
    distort.operation = 'SCALE'
    distort.inputs['Scale'].default_value = 0.25
    mapped = nodes.new('ShaderNodeVectorMath')
    mapped.operation = 'ADD'
    link(pos, perturb.inputs['Vector'])
    link(perturb.outputs['Color'], distort.inputs[0])
    link(pos, mapped.inputs[0])
    link(distort.outputs['Vector'], mapped.inputs[1])
    cells = nodes.new('ShaderNodeTexVoronoi')
    cells.feature = 'DISTANCE_TO_EDGE'
    cells.inputs['Scale'].default_value = 5.1
    link(mapped.outputs['Vector'], cells.inputs['Vector'])
    bands = nodes.new('ShaderNodeMapRange')
    bands.interpolation_type = 'SMOOTHSTEP'
    bands.inputs['From Max'].default_value = 0.086
    bands.inputs['To Min'].default_value = 0.20
    bands.inputs['To Max'].default_value = 0.0
    link(cells.outputs['Distance'], bands.inputs['Value'])
    lift = nodes.new('ShaderNodeMixRGB')
    lift.blend_type = 'SCREEN'
    lift.inputs[2].default_value = (0.45, 0.73, 0.75, 1)
    link(bands.outputs['Result'], lift.inputs[0])
    link(base_colour, lift.inputs[1])
    link(lift.outputs[0], principled(material).inputs['Base Color'])


def foliage(material, palette):
    tree = material.node_tree
    nodes, link = tree.nodes, tree.links.new
    bsdf = principled(material)
    base = tuple(bsdf.inputs['Base Color'].default_value)
    geometry = nodes.new('ShaderNodeNewGeometry')
    noise = nodes.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value = 26
    noise.inputs['Detail'].default_value = 2.6
    link(geometry.outputs['Position'], noise.inputs['Vector'])
    ramp = nodes.new('ShaderNodeValToRGB')
    dark, light = ramp.color_ramp.elements
    dark.position, light.position = 0.21, 0.83
    variation = (base[1] / 0.13) ** 0.62
    dark.color, light.color = (
        (*[max(0.003, 0.88 * ((v / 255 + 0.055) / 1.055) ** 2.4 + 0.38 * c) * variation
           for v, c in zip(sample, base)], 1) for sample in palette
    )
    link(noise.outputs['Fac'], ramp.inputs[0])
    link(ramp.outputs[0], bsdf.inputs['Base Color'])
    set_input(tree, bsdf.inputs['Roughness'], 0.48)
    set_input(tree, bsdf.inputs['Coat Weight'], 0.14)
    set_input(tree, bsdf.inputs['Coat Roughness'], 0.33)
    backlit = nodes.new('ShaderNodeBsdfTranslucent')
    link(ramp.outputs[0], backlit.inputs['Color'])
    mix = nodes.new('ShaderNodeMixShader')
    mix.inputs[0].default_value = 0.24
    link(bsdf.outputs['BSDF'], mix.inputs[1])
    link(backlit.outputs['BSDF'], mix.inputs[2])
    output = next(n for n in nodes if n.type == 'OUTPUT_MATERIAL')
    link(mix.outputs[0], output.inputs['Surface'])


def apply_materials(scene, maps):
    palette = json.loads((maps / 'sources.json').read_text(encoding='utf-8'))['foliage']['palette']
    replacements = {}
    object_count = 0
    for obj in scene.objects:
        if obj.type != 'MESH' or obj.hide_render:
            continue
        for slot in obj.material_slots:
            material = slot.material
            if not material or not material.use_nodes:
                continue
            name = obj.name
            recipe = None
            wetted = name.startswith(('V09_POOL_base', 'V09_POOL_left_wall', 'V09_POOL_back_wall', 'V09_POOL_right_riser'))
            if material.name == 'V22_greige_limestone' and name.startswith(('V24_stone_tile', 'V08_TERRACE_STEP')):
                recipe = FLOOR
            elif material.name == 'V08_V05_B_Porcelanico_limestone_areia' and 'POOL_' in name:
                recipe = STONE
            elif material.name in ('V19_decorative_limestone', 'V08_V05_A_Pedra_sinterizada_tipo_Neolith'):
                recipe = STONE
            elif name.startswith(('V19_sofa', 'V20_task_seat', 'V20_task_back')) and any(
                word in material.name.lower() for word in ('chenille', 'boucle', 'linen', 'fabric')
            ):
                recipe = SOFA if name.startswith('V19_sofa') else CHAIR
            elif material.name in ('V21_outdoor_cream_chenille', 'V26_sand_chenille') and name.startswith(('V21_', 'V26_')):
                recipe = OUTDOOR
            elif name.startswith(('V19_dining', 'V20_desk', 'V21_slat')) and material.name.startswith('Poliigon_WoodVeneerOak'):
                recipe = OAK
            if recipe is None:
                continue
            key = material.name, recipe, wetted
            if key not in replacements:
                copy = material.copy()
                copy.name = f'Vizmaker_{recipe[0]}_{len(replacements)}'
                colour = colour_and_relief(copy, recipe, maps)
                if wetted:
                    pool_refraction(copy, colour)
                replacements[key] = copy
            slot.link = 'OBJECT'
            slot.material = replacements[key]
            object_count += 1

    for material in bpy.data.materials:
        if not material.use_nodes:
            continue
        if material.name in ('V08_pool_water_clear', 'V08_pool_water_interfaces'):
            water_surface(material)
        elif material.name.startswith(('V10_leaf_', 'V19_olive_leaf', 'V27_olive_leaf')):
            foliage(material, palette)
    print(f'[vizmaker] {len(replacements)} material variants, {object_count} material slots, water and foliage')


def sunset_background(world):
    """Add the observed sunset gradient and haze to the visible environment."""
    tree = world.node_tree
    nodes, link = tree.nodes, tree.links.new
    output = next(n for n in nodes if n.type == 'OUTPUT_WORLD' and n.is_active_output)
    surface = output.inputs['Surface']
    lighting = surface.links[0].from_socket
    coordinate = nodes.new('ShaderNodeTexCoord').outputs['Generated']
    split = nodes.new('ShaderNodeSeparateXYZ')
    link(coordinate, split.inputs[0])
    cloud_scale = nodes.new('ShaderNodeVectorMath')
    cloud_scale.operation = 'MULTIPLY'
    cloud_scale.inputs[1].default_value = (4, 4, 38)
    cloud = nodes.new('ShaderNodeTexNoise')
    cloud.inputs['Scale'].default_value = 2.1
    cloud.inputs['Detail'].default_value = 2.0
    link(coordinate, cloud_scale.inputs[0])
    link(cloud_scale.outputs['Vector'], cloud.inputs['Vector'])
    height = nodes.new('ShaderNodeMath')
    height.operation = 'MULTIPLY_ADD'
    height.inputs[1].default_value = 0.020
    link(cloud.outputs['Fac'], height.inputs[0])
    link(split.outputs['Z'], height.inputs[2])
    altitude = nodes.new('ShaderNodeMapRange')
    altitude.inputs['From Min'].default_value = -0.21
    altitude.inputs['From Max'].default_value = 0.32
    link(height.outputs[0], altitude.inputs['Value'])

    colours = [
        (-0.21, (0.31, 0.33, 0.32)), (-0.075, (0.42, 0.43, 0.41)),
        (-0.024, (0.76, 0.55, 0.31)), (0.016, (1.65, 0.74, 0.20)),
        (0.065, (1.17, 0.53, 0.23)), (0.14, (0.68, 0.47, 0.36)),
        (0.23, (0.35, 0.41, 0.47)), (0.32, (0.26, 0.35, 0.45)),
    ]
    ramp_node = nodes.new('ShaderNodeValToRGB')
    ramp = ramp_node.color_ramp
    ramp.interpolation = 'EASE'
    for i, (z, rgb) in enumerate(colours):
        p = (z + 0.21) / 0.53
        element = (ramp.elements[0] if i == 0 else ramp.elements[-1] if i == len(colours) - 1
                   else ramp.elements.new(p))
        element.position, element.color = p, (*rgb, 1)
    link(altitude.outputs['Result'], ramp_node.inputs[0])
    background = nodes.new('ShaderNodeBackground')
    link(ramp_node.outputs['Color'], background.inputs['Color'])
    path = nodes.new('ShaderNodeLightPath')
    visible = nodes.new('ShaderNodeMath')
    visible.operation = 'MAXIMUM'
    link(path.outputs['Is Camera Ray'], visible.inputs[0])
    link(path.outputs['Is Transmission Ray'], visible.inputs[1])
    mix = nodes.new('ShaderNodeMixShader')
    link(visible.outputs[0], mix.inputs[0])
    link(lighting, mix.inputs[1])
    link(background.outputs[0], mix.inputs[2])
    link(mix.outputs[0], surface)
    return background.inputs['Strength']
