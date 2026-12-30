import bpy, sys, math, os
from mathutils import Vector

FPS = 24

def setup(seconds, sky=(0.25, 0.6, 0.85), samples=32):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    s.cycles.samples = samples
    s.cycles.use_denoising = True
    s.render.use_persistent_data = False
    s.render.resolution_x, s.render.resolution_y = 1080, 1920
    s.render.fps = FPS
    s.frame_start, s.frame_end = 1, int(seconds * FPS)
    # Standard keeps colours bright and captions pure white (default AgX looks washed out)
    s.view_settings.view_transform = "Standard"
    w = bpy.data.worlds.new("sky")
    s.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (*sky, 1)
    bg.inputs["Strength"].default_value = 0.8
    return s

def material(name, color, rough=0.45):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    return m

def look_at(obj, target):
    d = Vector(target) - obj.location
    obj.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()

def lights():
    for loc, power, size in [((4, -4, 6), 450, 3), ((-5, -2, 2), 130, 5), ((0, 5, 4), 320, 2)]:
        data = bpy.data.lights.new("area", "AREA")
        data.energy, data.size = power, size
        o = bpy.data.objects.new("area", data)
        bpy.context.scene.collection.objects.link(o)
        o.location = loc
        look_at(o, (0, 0, 0))

def camera(start=(0, -9, 3), end=(0, -7, 2.2), target=(0, 0, 0), fstop=None):
    s = bpy.context.scene
    data = bpy.data.cameras.new("cam")
    data.lens = 70
    data.dof.use_dof = fstop is not None
    data.dof.aperture_fstop = fstop or 2.8
    cam = bpy.data.objects.new("cam", data)
    s.collection.objects.link(cam)
    s.camera = cam
    for frame, loc in [(s.frame_start, start), (s.frame_end, end)]:
        cam.location = loc
        look_at(cam, target)
        data.dof.focus_distance = (Vector(target) - cam.location).length
        cam.keyframe_insert("location", frame=frame)
        cam.keyframe_insert("rotation_euler", frame=frame)
        data.dof.keyframe_insert("focus_distance", frame=frame)
    return cam

def import_model(path, size=2.0, location=(0, 0, 0)):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(path))
    new = [o for o in bpy.data.objects if o not in before]
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in new if o.type == "MESH" for c in o.bound_box]
    lo = Vector([min(p[i] for p in pts) for i in range(3)])
    hi = Vector([max(p[i] for p in pts) for i in range(3)])
    root = bpy.data.objects.new("model", None)
    bpy.context.scene.collection.objects.link(root)
    for o in new:
        if o.parent is None:
            o.parent = root
    k = size / max(hi - lo)
    root.scale = (k, k, k)
    root.location = Vector(location) - (lo + hi) / 2 * k
    return root

def flat_material(name, color):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    e = nt.nodes.new("ShaderNodeEmission")
    e.inputs["Color"].default_value = (*color, 1)
    nt.links.new(e.outputs[0], nt.nodes["Material Output"].inputs[0])
    return m

def captions(cam, items):
    """items = [(start_sec, end_sec, text)] - white text with a dark shadow"""
    white = flat_material("caption", (1, 1, 1))
    black = flat_material("caption_shadow", (0, 0, 0))
    for a, b, text in items:
        for mat, loc in [(white, (0, -0.035, -0.3)), (black, (0.0004, -0.0354, -0.3003))]:
            c = bpy.data.curves.new("t", "FONT")
            c.body, c.align_x, c.size = text, "CENTER", 0.009
            c.offset = 0.00012
            c.materials.append(mat)
            o = bpy.data.objects.new("t", c)
            bpy.context.scene.collection.objects.link(o)
            o.parent = cam
            o.location = loc
            for f, hidden in [(1, True), (int(a * FPS) + 1, False), (int(b * FPS) + 1, True)]:
                o.hide_render = hidden
                o.keyframe_insert("hide_render", frame=f)

def render():
    """args after --: stills | chunk INDEX TOTAL. Must be the last call: it ends the process."""
    s = bpy.context.scene
    args = sys.argv[sys.argv.index("--") + 1:]
    frames = range(s.frame_start, s.frame_end + 1)
    if args[0] == "stills":
        frames = [s.frame_start, s.frame_end // 2, s.frame_end]
    else:
        frames = frames[int(args[1])::int(args[2])]
    for f in frames:
        s.frame_set(f)
        s.render.filepath = os.path.abspath(f"out/{f:04d}.png")
        bpy.ops.render.render(write_still=True)
    # bpy can segfault (exit 139) while Python shuts down, after all frames are saved:
    # leave at once and skip that cleanup. Errors during rendering still fail the job.
    sys.stdout.flush()
    os._exit(0)
