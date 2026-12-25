# SPDX-License-Identifier: GPL-3.0-or-later
"""An original, asset-free teaching set. All dimensions are in metres."""
import random
from math import cos, sin, pi, sqrt, atan2

import bmesh
import bpy
from mathutils import Vector


def build(path, look):
    if path.exists():
        raise FileExistsError(path)
    night = look == "dusk"
    rng = random.Random(187)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.name = "Lantern Lane | " + look
    s.render.engine = "CYCLES"
    s.render.resolution_x, s.render.resolution_y = 640, 360
    s.render.resolution_percentage = 100
    s.render.fps, s.frame_end = 24, 73
    s.cycles.samples = 24
    s.cycles.seed = 17
    s.cycles.max_bounces = 5
    s.cycles.use_denoising = True
    s.render.filepath = "//renders/lantern-"
    s.unit_settings.system = "METRIC"
    s.view_settings.look = "AgX - Medium High Contrast"
    world = bpy.data.worlds.new("Blue hour" if night else "Rain clearing")
    s.world = world
    world.use_nodes = True
    sky = world.node_tree.nodes.get("Background")
    sky.inputs["Color"].default_value = (0.13, 0.24, 0.48, 1) if night else (0.55, 0.68, 0.87, 1)
    nodes = world.node_tree.nodes
    gradient = nodes.new("ShaderNodeTexNoise")
    gradient.inputs["Scale"].default_value = 3.1
    gradient.inputs["Detail"].default_value = 4
    gradient.location = (-650, 0)
    clouds = nodes.new("ShaderNodeValToRGB")
    clouds.location = (-400, 0)
    low, high = clouds.color_ramp.elements
    low.position, high.position = 0.29, 0.82
    low.color = (0.07, 0.145, 0.34, 1) if night else (0.27, 0.42, 0.61, 1)
    high.color = (0.27, 0.43, 0.73, 1) if night else (0.84, 0.87, 0.91, 1)
    coord = nodes.new("ShaderNodeTexCoord")
    coord.location = (-870, 0)
    world.node_tree.links.new(coord.outputs["Normal"], gradient.inputs[0])
    world.node_tree.links.new(gradient.outputs[0], clouds.inputs[0])
    world.node_tree.links.new(clouds.outputs[0], sky.inputs["Color"])
    sky.inputs["Strength"].default_value = 0.55 if night else 1.8
    collections = {}
    meshes = {}

    def obj(name, block, where, layer):
        if layer not in collections:
            collections[layer] = bpy.data.collections.new(layer)
            s.collection.children.link(collections[layer])
        target = bpy.data.objects.new(name, block)
        collections[layer].objects.link(target)
        target.location = where
        return target

    def surface(name, color, rough=0.5, glow=0, texture=0, metal=0):
        m = bpy.data.materials.new(name)
        m.diffuse_color = (*color, 1)
        m.use_nodes = True
        nodes = m.node_tree.nodes
        link = m.node_tree.links.new
        bsdf = nodes.get("Principled BSDF")
        bsdf.inputs["Base Color"].default_value = (*color, 1)
        bsdf.inputs["Roughness"].default_value = rough
        bsdf.inputs["Metallic"].default_value = metal
        if glow:
            bsdf.inputs["Emission Color"].default_value = (*color, 1)
            bsdf.inputs["Emission Strength"].default_value = glow
        if texture:
            noise = nodes.new("ShaderNodeTexNoise")
            noise.location = (-670, 40)
            noise.inputs["Scale"].default_value = texture
            noise.inputs["Detail"].default_value = 5
            coords = nodes.new("ShaderNodeTexCoord")
            coords.location = (-900, 40)
            link(coords.outputs["Object"], noise.inputs["Vector"])
            ramp = nodes.new("ShaderNodeValToRGB")
            ramp.location = (-420, 150)
            lo, hi = ramp.color_ramp.elements
            lo.position, hi.position = 0.26, 0.76
            lo.color = (*(v * 0.38 for v in color), 1)
            hi.color = (*(min(1, v * 1.4) for v in color), 1)
            link(noise.outputs[0], ramp.inputs[0])
            link(ramp.outputs[0], bsdf.inputs["Base Color"])
            bump = nodes.new("ShaderNodeBump")
            bump.location = (-330, -130)
            bump.inputs["Strength"].default_value = 0.33
            bump.inputs["Distance"].default_value = 0.045 if rough < 0.3 else 0.018
            link(noise.outputs[0], bump.inputs["Height"])
            link(bump.outputs[0], bsdf.inputs["Normal"])
        return m

    oak = surface("Oiled timber", (0.158, 0.053, 0.024), 0.48, texture=5)
    beam = surface("Soot darkened wood", (0.049, 0.02, 0.012), 0.44, texture=8)
    warm = surface("Chestnut", (0.25, 0.112, 0.05), 0.46, texture=6)
    plaster = surface("Lime wash", (0.67, 0.59, 0.46), 0.85, texture=1.65)
    stone = surface("Ashlar", (0.22, 0.216, 0.202), 0.52, texture=3.1)
    slate = surface("Fired roof tile", (0.048, 0.058, 0.068), 0.46, texture=9)
    pavers = surface("Wet flagstones", (0.128, 0.145, 0.15), 0.21, texture=3.8)
    red = surface("Lacquer", (0.41, 0.023, 0.013), 0.34)
    silk = surface("Vermilion silk", (1, 0.052, 0.008), 0.47, 2.25 if night else 0.46)
    paper = surface(
        "Paper screen",
        (1, 0.476, 0.16) if night else (0.74, 0.64, 0.46),
        0.65,
        0.85 if night else 0.15,
    )
    brass = surface("Brass", (0.64, 0.32, 0.095), 0.32, metal=0.78)
    green = surface("Bamboo", (0.12, 0.206, 0.048), 0.57)
    blue = surface("Indigo cloth", (0.025, 0.072, 0.115), 0.88, texture=10)
    pot = surface("Terracotta", (0.23, 0.084, 0.044), 0.61, texture=4)

    # Share primitive meshes across every shop, including objects with different finishes.
    def shape(name, kind, loc, size, mat, layer="Carpentry", rot=(0, 0, 0)):
        if kind not in meshes:
            mesh = bpy.data.meshes.new(kind)
            b = bmesh.new()
            if kind == "Block":
                bmesh.ops.create_cube(b, size=1)
                bmesh.ops.bevel(b, geom=list(b.edges), offset=0.015, segments=2, affect="EDGES")
            elif kind == "Orb":
                bmesh.ops.create_uvsphere(b, u_segments=32, v_segments=24, radius=1)
                for face in b.faces:
                    face.smooth = True
            elif kind == "Ring":
                bmesh.ops.create_circle(b, cap_ends=False, radius=1, segments=48)
                ext = bmesh.ops.extrude_edge_only(b, edges=list(b.edges))
                verts = [v for v in ext["geom"] if isinstance(v, bmesh.types.BMVert)]
                bmesh.ops.translate(b, vec=(0, 0, 1), verts=verts)
                bmesh.ops.translate(b, vec=(0, 0, -0.5), verts=list(b.verts))
            else:
                bmesh.ops.create_cone(
                    b,
                    cap_ends=True,
                    segments=20,
                    radius1=1,
                    radius2=0.69 if kind == "Taper" else 1,
                    depth=1,
                )
                for face in b.faces:
                    face.smooth = abs(face.normal.z) < 0.9
            b.to_mesh(mesh)
            b.free()
            mesh.materials.append(mat)
            meshes[kind] = mesh
        a = obj(name, meshes[kind], loc, layer)
        a.scale = size
        a.rotation_euler = rot
        a.material_slots[0].link = "OBJECT"
        a.material_slots[0].material = mat
        a.color = mat.diffuse_color
        return a

    def block(name, loc, size, mat, layer="Carpentry", rot=(0, 0, 0)):
        return shape(name, "Block", loc, size, mat, layer, rot)

    def rod(name, start, end, radius, mat, layer="Carpentry"):
        d = Vector(end) - Vector(start)
        a = shape(
            name, "Bar", (Vector(end) + Vector(start)) / 2, (radius, radius, d.length), mat, layer
        )
        a.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
        return a

    def lamp(name, loc, energy, color, radius=0.24, area=None):
        source = bpy.data.lights.new(name, "AREA" if area else "POINT")
        source.energy, source.color = energy, color
        light = obj(name, source, loc, "Lighting")
        if area:
            source.shape = "DISK"
            source.size = radius
            light.rotation_euler = (Vector(area) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        else:
            source.shadow_soft_size = radius

    def lantern(x, y, z, scale):
        # Bamboo ribs and horizontal rings wrap a silk ellipsoid.
        a, b = 0.38 * scale, 0.436 * scale
        layer = "Paper lanterns"
        shape("Silk body", "Orb", (x, y, z), (a, a, b), silk, layer)
        for j in range(12):
            theta = j * pi / 12
            if "Reed" not in meshes:
                verts, faces = [], []
                for k in range(29):
                    t = -1.22 + k * 2.44 / 28
                    for width in (-0.004, 0.004):
                        verts.append((0.38 * cos(t) + 0.002, width, 0.436 * sin(t)))
                    if k:
                        faces.append((2 * k - 2, 2 * k - 1, 2 * k + 1, 2 * k))
                m = bpy.data.meshes.new("Split bamboo reed")
                m.from_pydata(verts, [], faces)
                m.materials.append(red)
                meshes["Reed"] = m
            for side in (0, pi):
                reed = obj("Reed", meshes["Reed"], (x, y, z), layer)
                reed.rotation_euler.z = theta + side
                reed.scale = (scale,) * 3
        for i in range(-7, 8):
            h = i * 0.109
            r = a * sqrt(1 - h * h) + 0.002
            shape("Silk seam", "Ring", (x, y, z + h * b), (r, r, 0.0045 * scale), red, layer)
        for k in (-1, 1):
            shape(
                "Cap",
                "Bar",
                (x, y, z + 0.41 * k * scale),
                (0.152 * scale, 0.152 * scale, 0.08 * scale),
                beam,
                layer,
            )
            shape(
                "Trim",
                "Bar",
                (x, y, z + 0.38 * k * scale),
                (0.163 * scale, 0.163 * scale, 0.027 * scale),
                brass,
                layer,
            )
        rod("Wire", (x, y, z + b), (x, y, 3.03), 0.009, beam, layer)
        rod("Cord", (x, y, z - b), (x, y, z - 0.56 * scale), 0.012, red, layer)
        shape(
            "Tassel",
            "Taper",
            (x, y, z - 0.655 * scale),
            (0.045 * scale, 0.045 * scale, 0.235 * scale),
            red,
            layer,
        )
        shape("Knot", "Orb", (x, y, z - 0.55 * scale), (0.039 * scale,) * 3, brass, layer)
        if night:
            lamp("Paper glow", (x, y, z - b - 0.15), 42 * scale, (1, 0.27, 0.058), 0.28)

    block("Rain bed", (0, 4, -0.18), (10, 25, 0.24), beam, "Street")
    for row in range(41):
        y = row * 0.52 - 5.26
        for k in range(6):
            x = -2.73 + k * 1.055 + (row % 2) * 0.519
            block(
                "Paving",
                (x, y, -0.093 + rng.uniform(-0.009, 0.009)),
                (1.037, 0.507, 0.18),
                pavers,
                "Street",
                (0, 0, rng.uniform(-0.009, 0.009)),
            )
    for side in (-1, 1):
        x = 2.46 * side
        for j in range(6):
            y = -2.1 + 3 * j
            block("Shop body", (x + 0.64 * side, y, 2.52), (1.28, 3.01, 5), plaster, "Architecture")
            block("Step", (x - 0.17 * side, y, 0.098), (0.54, 2.99, 0.21), stone, "Street")
            block("Lintel", (x - 0.1 * side, y, 2.68), (0.206, 3.08, 0.243), oak)
            for k in range(2):
                yy = y + k * 1.47 - 0.735
                plinth = 0.63 if (j + k) % 3 else 0.27
                block("Shutter", (x - 0.02 * side, yy, 1.38), (0.092, 1.42, 2.31), oak)
                block(
                    "Screen",
                    (x - 0.075 * side, yy, (2.44 + plinth) / 2),
                    (0.02, 1.27, 2.44 - plinth),
                    paper,
                )
                for p in range(7):
                    block(
                        "Window bar",
                        (x - 0.102 * side, yy - 0.633 + p * 0.211, (2.44 + plinth) / 2),
                        (0.047, 0.032, 2.46 - plinth),
                        beam,
                    )
                for z in (plinth, plinth + 0.18, 1.76, 2.26, 2.44):
                    block("Transom", (x - 0.11 * side, yy, z), (0.048, 1.31, 0.043), beam)
                block("Panel", (x - 0.067 * side, yy, 4.05), (0.105, 1.35, 1.31), oak)
                for p in range(6):
                    block(
                        "Slat",
                        (x - 0.14 * side, yy - 0.58 + p * 0.23, 4.05),
                        (0.073, 0.042, 1.18),
                        warm,
                    )
            for k in (-1.43, 0):
                rod(
                    "Post",
                    (x - 0.145 * side, y + k, 0.21),
                    (x - 0.145 * side, y + k, 3.11),
                    0.091,
                    beam if k else oak,
                )
                shape(
                    "Column base",
                    "Bar",
                    (x - 0.145 * side, y + k, 0.269),
                    (0.145, 0.145, 0.2),
                    stone,
                )
            for z in (3.18, 5.23):
                rot = (0, -side * 0.28, 0)
                block("Roof", (x - 0.39 * side, y, z), (1.45, 3.01, 0.116), slate, "Eaves", rot)
                block("Eave", (x - 1.01 * side, y, z - 0.27), (0.14, 3, 0.15), beam, "Eaves")
                for t in range(15):
                    yy = y - 1.4 + 0.2 * t
                    rod(
                        "Pantile",
                        (x - 1.09 * side, yy, z - 0.133),
                        (x + 0.31 * side, yy, z + 0.272),
                        0.071,
                        slate,
                        "Eaves",
                    )
                for t in range(4):
                    block(
                        "Rafter",
                        (x - 0.36 * side, y - 1.13 + t * 0.75, z - 0.143),
                        (1.32, 0.118, 0.163),
                        oak,
                        "Eaves",
                        rot,
                    )
            if (j % 2 == 0 and side < 0) or (j % 2 and side > 0):
                ly = y + 1.025
                if j == 1:
                    ly = 1.8
                lantern(side * 1.405, ly, 2.16, 0.91 if j == 0 else 0.75)
            elif j > 0:
                rod(
                    "Banner pole",
                    (x - 0.1 * side, y + 0.68, 2.53),
                    (side * 1.43, y + 0.68, 2.53),
                    0.029,
                    warm,
                )
                for t in range(2):
                    block(
                        "Split curtain",
                        (side * (1.64 + 0.34 * t), y + 0.68, 2.06),
                        (0.32, 0.031, 0.89),
                        blue,
                        "Street",
                        (0, 0.018 * t, 0),
                    )
                    block(
                        "Hem",
                        (side * (1.64 + 0.34 * t), y + 0.66, 1.72),
                        (0.315, 0.009, 0.025),
                        paper,
                        "Street",
                    )
            if j in (1, 3, 4):
                block("Bench", (side * 1.915, y, 0.51), (0.45, 1.76, 0.116), warm, "Street")
                for d in (-0.67, 0.67):
                    block("Leg", (side * 1.915, y + d, 0.24), (0.31, 0.13, 0.48), oak, "Street")
    # Separate neighbouring courtyard and mountain silhouettes beyond the walkable street.
    # Bridge the circular opening and the outer rectangular wall at both faces.
    cx, cz, radius = 0.03, 1.51, 1.51
    vertices, faces = [], []
    corners = [atan2(z - cz, x - cx) % (2 * pi) for x in (-4, 4) for z in (0, 3.54)]
    angles = sorted([i * 2 * pi / 64 for i in range(64)] + corners)
    for angle in angles:
        dx, dz = cos(angle), sin(angle)
        edge = min(
            (4 - cx) / dx if dx > 1e-7 else (-4 - cx) / dx if dx < -1e-7 else 100,
            (3.54 - cz) / dz if dz > 1e-7 else -cz / dz if dz < -1e-7 else 100,
        )
        for y in (13.5, 13.8):
            for rad in (radius, edge):
                vertices.append((cx + dx * rad, y, cz + dz * rad))
    for j in range(len(angles)):
        a = j * 4
        b = (a + 4) % len(vertices)
        faces.extend(
            [
                (a, a + 1, b + 1, b),
                (a + 2, b + 2, b + 3, a + 3),
                (a, b, b + 2, a + 2),
                (a + 1, a + 3, b + 3, b + 1),
            ]
        )
    mesh = bpy.data.meshes.new("Garden opening")
    mesh.from_pydata(vertices, [], faces)
    mesh.materials.append(plaster)
    obj("Moon gate", mesh, (0, 0, 0), "Garden")
    for i in range(36):
        a = (i + 0.5) * 2 * pi / 36
        block(
            "Arch block",
            (cx + 1.535 * cos(a), 13.64, cz + 1.535 * sin(a)),
            (0.16, 0.476, 0.262),
            slate,
            "Garden",
            (0, -a, 0),
        )
    block("Garden step", (0, 14.25, -0.09), (8, 8, 0.14), stone, "Garden")
    block("Garden rear", (0, 19.2, 1.8), (10, 0.31, 3.62), plaster, "Garden")
    block("Beyond the gate", (0, 19.1, 3.6), (10, 1.22, 0.23), slate, "Garden")
    lantern(-0.75, 16.3, 1.94, 0.69)
    lamp("Courtyard light", (0.18, 15.83, 3.21), 340, (0.42, 0.66, 1), 2.75, (0, 16.6, 0))
    block("Wall cap", (0, 13.65, 3.52), (8, 0.69, 0.19), slate, "Garden")
    for i in range(3):
        x = rng.uniform(-3.6, 3.6)
        for k in range(4):
            r = 1.65 + k * 0.45
            shape(
                "Hill",
                "Orb",
                (x + k * 4 - 4, 25 + 3 * k, 1.7 + rng.random() * 1.5),
                (r * 1.7, r, r * 0.86),
                stone,
                "Horizon",
            )

    def bamboo(x, y, size):
        shape(
            "Planter",
            "Taper",
            (x, y, 0.259 * size),
            (0.18 * size, 0.19 * size, 0.5 * size),
            pot,
            "Garden",
            (pi, 0, 0),
        )
        shape(
            "Rim",
            "Ring",
            (x, y, 0.497 * size),
            (0.19 * size, 0.19 * size, 0.06 * size),
            beam,
            "Garden",
        )
        for k in range(5):
            a = rng.random() * 2 * pi
            top = Vector(
                (x + 0.37 * size * sin(a), y + 0.34 * size * cos(a), size * rng.uniform(1.36, 2.32))
            )
            foot = Vector((x, y, 0.46 * size))
            rod("Cane", foot, top, 0.012 * size, green, "Garden")
            for r in range(8):
                start = top.lerp(foot, rng.uniform(0.03, 0.61))
                direction = Vector((sin(a + r), cos(a + r), rng.uniform(-0.6, 0.44)))
                leaf = shape(
                    "Leaf",
                    "Orb",
                    start + direction * 0.135 * size,
                    (0.032 * size, 0.012 * size, 0.17 * size),
                    green,
                    "Garden",
                )
                leaf.rotation_euler = direction.to_track_quat("Z", "Y").to_euler()

    for spot in (
        (1.72, -0.42, 1.22),
        (-1.83, 2.36, 0.77),
        (-1.6, 6.1, 1),
        (1.83, 7.5, 1.2),
        (1.96, 12.57, 2.2),
        (-1.85, 12.6, 1.5),
        (0.99, 16.7, 1.73),
        (-1.15, 17.2, 1.5),
    ):
        bamboo(*spot)
    lamp(
        "Skylight",
        (-1, 2, 8),
        520 if night else 1740,
        (0.46, 0.67, 1) if night else (1, 0.88, 0.68),
        5.2,
        (0, 4, 0),
    )
    lamp(
        "Sunset edge",
        (1.8, 10, 6),
        1100 if night else 2200,
        (0.35, 0.61, 1) if night else (1, 0.76, 0.51),
        3.5,
        (0, 1, 1),
    )
    for side in (-1, 1):
        lamp(
            "Shops",
            (side * 2, 1.5, 1.54),
            104 if night else 44,
            (1, 0.46, 0.19),
            1.87,
            (0, 2, 0.08),
        )
    camera = obj("Dolly", bpy.data.cameras.new("Walk | 34mm"), (0.52, -5.28, 1.47), "Camera")
    s.camera = camera
    camera.data.lens = 34
    camera.data.dof.use_dof = True
    camera.data.dof.focus_distance = 5.4
    camera.data.dof.aperture_fstop = 2.1
    for frame, x, y in ((1, 0.52, -5.28), (73, 0.1, -4.02)):
        camera.location.x = x
        camera.location.y = y
        camera.rotation_euler = (
            (Vector((-0.20, 4.2, 1.91)) - camera.location).to_track_quat("-Z", "Y").to_euler()
        )
        camera.keyframe_insert(data_path="location", frame=frame)
        camera.keyframe_insert(data_path="rotation_euler", frame=frame)
    s.frame_set(1)
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                area.spaces.active.region_3d.view_perspective = "CAMERA"
                area.spaces.active.overlay.show_overlays = False
                area.spaces.active.shading.color_type = "OBJECT"
    bpy.context.preferences.filepaths.save_version = 0
    if "FINISHED" not in bpy.ops.wm.save_as_mainfile(filepath=str(path), compress=True):
        raise RuntimeError("Unable to save the sample scene")
