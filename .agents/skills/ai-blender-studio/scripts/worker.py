# SPDX-License-Identifier: GPL-3.0-or-later
"""Private worker protocol. Run through studio.py using Blender 4.5 LTS."""
from array import array
import hashlib
import json
from pathlib import Path
import sys
import time

import bpy
from mathutils import Vector

args = json.loads(Path(sys.argv[-1]).read_text(encoding="utf-8"))
src = Path(args["source"])
data = bpy.data


def fixture():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene

    def mat(name, color, metallic=0):
        m = data.materials.new(name)
        m.use_nodes = True
        node = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        node.inputs["Base Color"].default_value = (*color, 1)
        node.inputs["Metallic"].default_value = metallic
        node.inputs["Roughness"].default_value = 0.29
        return m

    bpy.ops.mesh.primitive_plane_add(size=200)
    bpy.context.object.data.materials.append(mat("Slate", (0.09, 0.13, 0.19)))
    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=96, ring_count=48, location=(-1.65, 0, 0.76), radius=0.76
    )
    ball = bpy.context.object
    bpy.ops.object.shade_smooth()
    ball.data.materials.append(mat("Copper", (0.86, 0.27, 0.07), 0.52))
    for x in (0, 1.65):
        obj = ball.copy()
        if args["fixture"] == "copies":
            obj.data = ball.data.copy()
        s.collection.objects.link(obj)
        obj.location.x = x
    for xyz, power, size, color in [
        ((-3, -4, 6), 850, 4, (1, 0.85, 0.72)),
        ((2, 3, 4), 950, 3, (0.5, 0.75, 1)),
    ]:
        bpy.ops.object.light_add(type="AREA", location=xyz)
        light = bpy.context.object
        light.data.energy, light.data.size, light.data.color = power, size, color
        light.rotation_euler = (-light.location).to_track_quat("-Z", "Y").to_euler()
    bpy.ops.object.camera_add(location=(3, -10, 4.8))
    s.camera = bpy.context.object
    s.camera.rotation_euler = (
        (Vector((0, 0, 0.7)) - s.camera.location).to_track_quat("-Z", "Y").to_euler()
    )
    s.camera.data.lens = 54
    s.render.resolution_x, s.render.resolution_y = 640, 360
    s.render.engine = "CYCLES"
    s.cycles.device = "CPU"
    s.frame_start, s.frame_end = 1, 49
    s.render.fps = 24
    for f, x in ((1, 3.0), (25, 1.5), (49, 0.0)):
        s.camera.location.x = x
        s.camera.rotation_euler = (
            (Vector((0, 0, 0.7)) - s.camera.location).to_track_quat("-Z", "Y").to_euler()
        )
        s.camera.keyframe_insert(data_path="location", frame=f)
        s.camera.keyframe_insert(data_path="rotation_euler", frame=f)
    s.frame_set(1)
    s.cycles.samples = 12
    s.cycles.use_denoising = True
    s.cycles.seed = 42
    bpy.context.preferences.filepaths.save_version = 0
    if src.exists():
        raise FileExistsError(src)
    if "FINISHED" not in bpy.ops.wm.save_as_mainfile(filepath=str(src), compress=False):
        raise RuntimeError("failed to save demo")


def fingerprint(mesh):
    h = hashlib.blake2b(digest_size=16)
    for items, key, n, fmt in [
        (mesh.vertices, "co", 3, "f"),
        (mesh.loops, "vertex_index", 1, "i"),
        (mesh.polygons, "loop_start", 1, "i"),
    ]:
        buf = array(fmt, [0]) * (len(items) * n)
        items.foreach_get(key, buf)
        h.update(buf)
    return h.hexdigest()


def inspect_scene(s):
    errors, warnings = [], []
    meshes, groups, mods, sims = {}, {}, [], []
    objects = list(s.objects)
    faces = tris = links = 0
    for obj in objects:
        if obj.type == "MESH":
            mesh = obj.data
            faces += len(mesh.polygons)
            tris += len(mesh.loops) - 2 * len(mesh.polygons)
            if mesh.name_full in meshes:
                links += 1
            else:
                meshes[mesh.name_full] = len(mesh.polygons)
                groups.setdefault(fingerprint(mesh), []).append(mesh.name_full)
        for m in obj.modifiers:
            if not m.show_render:
                continue
            if (
                m.type
                in {
                    "NODES",
                    "BOOLEAN",
                    "REMESH",
                    "SKIN",
                    "VOLUME_TO_MESH",
                    "FLUID",
                    "CLOTH",
                    "PARTICLE_SYSTEM",
                    "SOFT_BODY",
                    "DYNAMIC_PAINT",
                    "OCEAN",
                }
                or getattr(m, "render_levels", 0) >= 2
                or getattr(m, "count", 0) > 50
            ):
                mods.append([obj.name, m.name, m.type, getattr(m, "render_levels", None)])
            if m.type in {"CLOTH", "SOFT_BODY", "DYNAMIC_PAINT", "FLUID", "OCEAN"}:
                cache = getattr(m, "point_cache", None)
                if not getattr(cache, "is_baked", False):
                    sims.append([obj.name, m.type, "unbaked" if cache else "verify"])
            if m.type == "NODES" and m.node_group:
                if any(n.type == "SIMULATION_OUTPUT" for n in m.node_group.nodes):
                    sims.append([obj.name, "nodes", "verify"])
        for ps in obj.particle_systems:
            if not ps.point_cache.is_baked:
                sims.append([obj.name, "particles", ps.settings.count])
    if s.rigidbody_world and not s.rigidbody_world.point_cache.is_baked:
        sims.append(["scene", "rigid", "unbaked"])
    if not s.camera:
        (warnings if args["asset"] else errors).append("missing active camera")
    else:
        # Keying Euler channels on a quaternion camera silently leaves the view fixed.
        anim = s.camera.animation_data
        active = {"QUATERNION": "rotation_quaternion", "AXIS_ANGLE": "rotation_axis_angle"}.get(
            s.camera.rotation_mode, "rotation_euler"
        )
        if anim and anim.action:
            other = {
                f.data_path for f in anim.action.fcurves
                if f.data_path in {"rotation_quaternion", "rotation_axis_angle", "rotation_euler"}
                and f.data_path != active and not f.mute and len(f.keyframe_points) > 1
            }
            for prop in sorted(other):
                warnings.append(f"camera {s.camera.name}: {prop} keys inactive, using {active}")
    if any(
        n.type == "OUTPUT_FILE" and not n.mute
        for t in [*(a.node_tree for a in data.scenes), *data.node_groups]
        if t
        for n in t.nodes
    ):
        errors.append("isolate compositor file outputs before preview")
    paths = set()
    for raw in bpy.utils.blend_paths(absolute=True, packed=False, local=False):
        if not raw:
            continue
        path = Path(bpy.path.abspath(raw)).resolve()
        if path.is_file():
            paths.add(str(path))
        elif path.is_dir() or any(k in raw for k in ("#", "<UDIM>", "<UVTILE>")):
            warnings.append("declare cache/sequence: " + raw)
        else:
            errors.append("missing resource: " + raw)
    for block in [*data.objects, *data.images, *data.materials, *data.meshes, *data.collections]:
        if block.is_missing:
            errors.append("missing ID: " + block.name_full)
    if any(im.source in {"SEQUENCE", "TILED"} for im in data.images) or any(
        strip.type == "IMAGE" and len(strip.elements) > 1
        for scene in data.scenes
        if scene.sequence_editor
        for strip in scene.sequence_editor.strips_all
    ):
        warnings.append("declare cache/sequence: list all tiles or source frames in .deps.json")
    textures = {
        i.name_full: list(i.size)
        for i in data.images
        if i.type not in {"RENDER_RESULT", "COMPOSITING"}
    }
    if any(max(v) > 4096 for v in textures.values()):
        warnings.append("texture >4K")
    if any(not min(v) for v in textures.values()):
        warnings.append("unresolved texture dimensions")
    duplicates = [g for g in groups.values() if len(g) > 1]
    if duplicates:
        warnings.append("identical base geometry, inspect UV/material/rig before sharing")
    if mods:
        warnings.append("review modifiers")
    if sims:
        warnings.append("review simulation cache")
    if tris > 2000000 or len(objects) > 10000:
        warnings.append("profile evaluated geometry and zones")
    if s.sequence_editor and len(s.sequence_editor.strips_all):
        warnings.append("preview renders the 3D camera, not sequencer strips")
    return dict(
        start=s.frame_start,
        end=s.frame_end,
        current=s.frame_current,
        active_view=s.camera.name if s.camera else None,
        views=sorted(o.name for o in objects if o.type == "CAMERA"),
        fps=s.render.fps / s.render.fps_base,
        rate=[s.render.fps, s.render.fps_base],
        materials=len(data.materials),
        packed_images=sum(bool(i.packed_file) for i in data.images),
        actions=len(data.actions),
        objects=len(objects),
        faces=faces,
        base_triangles=tris,
        unique_faces=sum(meshes.values()),
        meshes=len(meshes),
        linked_instances=links,
        collection_instances=sum(o.instance_type == "COLLECTION" for o in objects),
        duplicates=duplicates,
        textures=textures,
        modifiers=mods,
        simulation_review=sims,
        dependencies=sorted(paths),
        errors=errors,
        warnings=warnings,
    )


def camera_track(scene, first, last):
    if not scene.camera or not scene.frame_start <= first <= last <= scene.frame_end:
        raise ValueError("track requires an active camera and frames within the scene")
    rows = []
    for frame in range(first, last + 1):
        scene.frame_set(frame)
        graph = bpy.context.evaluated_depsgraph_get()
        cam = scene.camera.evaluated_get(graph)
        matrix = cam.matrix_world
        rows.append(
            dict(
                frame=frame,
                position=list(matrix.to_translation()),
                rotation=list(matrix.to_quaternion().normalized()),
                lens=cam.data.lens,
            )
        )
    return dict(
        fps=scene.render.fps / scene.render.fps_base,
        units_m=scene.unit_settings.scale_length,
        quaternion="wxyz",
        frames=rows,
    )


def configure_device(name):
    if name == "CPU":
        return []
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "OPTIX"
    prefs.refresh_devices()
    selected = []
    for d in prefs.devices:
        d.use = d.type == "OPTIX" and len(selected) == 0
        if d.use:
            selected.append(d.name)
    if not selected:
        raise RuntimeError("No OptiX device. Check the driver, or select --device cpu.")
    return selected


def author():
    """Run only an intentionally supplied, trusted, local Python scene builder."""
    import runpy

    if src.exists():
        raise FileExistsError(src)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    entry = runpy.run_path(args["builder"]).get("build")
    if not callable(entry):
        raise ValueError("Define build() in the scene script")
    entry()
    if src.exists() or bpy.data.filepath:
        raise ValueError("The builder must leave saving to AI Blender Studio")
    bpy.context.preferences.filepaths.save_version = 0
    if "FINISHED" not in bpy.ops.wm.save_as_mainfile(filepath=str(src), compress=True):
        raise RuntimeError("Cannot save scene")


def encode():
    """Join already verified, consecutive images with Blender's own sequence editor."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    r = s.render
    frames = [Path(p) for p in args["images"]]
    w, h = data.images.load(str(frames[0])).size[:]
    r.resolution_x, r.resolution_y = w - w % 2, h - h % 2
    r.resolution_percentage = 100
    r.fps, r.fps_base = args["rate"]
    s.frame_start, s.frame_end = 1, len(frames)
    strip = s.sequence_editor_create().strips.new_image("Preview", str(frames[0]), 1, 1)
    for p in frames[1:]:
        strip.elements.append(p.name)
    strip.frame_final_duration = len(frames)
    s.view_settings.view_transform = "Standard"
    s.view_settings.look = "None"
    r.use_sequencer = True
    r.image_settings.file_format = "FFMPEG"
    r.ffmpeg.format = "MPEG4"
    r.ffmpeg.codec = "H264"
    r.ffmpeg.constant_rate_factor = "HIGH"
    r.ffmpeg.audio_codec = "NONE"
    r.filepath = str(src)
    if src.exists() or "FINISHED" not in bpy.ops.render.render(animation=True):
        raise RuntimeError("Unable to encode preview")
    movie = data.movieclips.load(str(src))
    if movie.frame_duration != len(frames) or tuple(movie.size) != (r.resolution_x, r.resolution_y):
        raise ValueError("Preview dimensions or frame count failed verification")
    return dict(frames=len(frames), size=list(movie.size), fps=movie.fps, audio=False)


def main():
    if bpy.app.version[:2] != (4, 5):
        raise RuntimeError("This release targets Blender 4.5 LTS")
    if args["mode"] == "encode":
        return encode()
    if args.get("builder"):
        author()
    elif args.get("fixture") in {"day", "dusk"}:
        import runpy

        runpy.run_path(str(Path(__file__).with_name("lantern.py")))["build"](src, args["fixture"])
    elif args.get("fixture"):
        fixture()
    start = time.perf_counter()
    if "FINISHED" not in bpy.ops.wm.open_mainfile(
        filepath=str(src), load_ui=False, use_scripts=False
    ):
        raise RuntimeError("Could not load project")
    elapsed = time.perf_counter() - start
    scene = bpy.context.scene
    view = args.get("view")
    if view:
        camera = scene.objects.get(view)
        if not camera or camera.type != "CAMERA":
            raise ValueError("Unknown camera: " + view)
        # Camera markers otherwise rebind the camera during frame changes and render.
        for marker in scene.timeline_markers:
            if marker.camera is not None:
                marker.camera = None
        scene.camera = camera
    info = dict(
        blender=bpy.app.version_string, engine=scene.render.engine, load_s=round(elapsed, 4)
    )
    audit = inspect_scene(scene)
    if args["mode"] == "audit":
        info.update(audit)
        if args.get("track") and not info["errors"]:
            info["camera"] = camera_track(scene, *args["track"])
        return info
    if audit["errors"]:
        raise ValueError(audit["errors"])
    info["devices"] = configure_device(args["device"])
    r = scene.render
    r.engine = "CYCLES"
    scene.cycles.device = "GPU" if info["devices"] else "CPU"
    scene.cycles.samples = 12
    scene.cycles.use_denoising = True
    scene.cycles.use_adaptive_sampling = False
    r.resolution_percentage = max(1, min(100, 64000 // max(r.resolution_x, r.resolution_y)))
    r.use_border = False
    r.use_multiview = False
    r.use_sequencer = False
    r.use_file_extension = True
    r.image_settings.file_format = "PNG"
    r.image_settings.color_mode = "RGB"
    r.image_settings.color_depth = "8"
    info.update(engine=r.engine, device=scene.cycles.device, times={})
    for frame, path in args["jobs"]:
        start = time.perf_counter()
        scene.frame_set(frame)
        if view:
            scene.camera = camera
        if max(r.resolution_x, r.resolution_y) * r.resolution_percentage > 64000:
            raise ValueError("resolution exceeds preview cap")
        r.filepath = path
        if "FINISHED" not in bpy.ops.render.render(write_still=True):
            raise RuntimeError("render failed")
        info["times"][str(frame)] = round(time.perf_counter() - start, 3)
    return info


Path(args["result"]).write_text(json.dumps(main(), ensure_ascii=False), encoding="utf-8")
