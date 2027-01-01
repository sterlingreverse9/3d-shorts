"""Grenade short: 44.8 s, timed to audio/grenade.mp3. Photoreal explainer, illustrative cut-away only."""
import bpy, bmesh, sys, os, math, json, random, urllib.request
from mathutils import Vector, Matrix, noise
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from lib import common

SEC, FPS, BOOM = 44.8, 24, 21.72
random.seed(7)
S = common.setup(SEC, samples=64)
S.view_settings.view_transform = "AgX"
S.render.use_motion_blur = True
S.render.motion_blur_shutter = 0.4
S.render.use_persistent_data = True
S.cycles.volume_step_rate = 1.5
V = Vector
Z = V((0, 0, 1))

def link(o):
    S.collection.objects.link(o)
    return o

def empty(name, loc=(0, 0, 0)):
    o = link(bpy.data.objects.new(name, None))
    o.location = loc
    return o

# ---------- Poly Haven (CC0), downloaded at run time ----------
def fetch(url, path):
    req = urllib.request.Request(url, headers={"User-Agent": "3d-shorts"})
    with urllib.request.urlopen(req, timeout=120) as r, open(path, "wb") as f:
        f.write(r.read())
    return path

def polyhaven(asset):
    return json.load(open(fetch(f"https://api.polyhaven.com/files/{asset}", f"/tmp/{asset}.json")))

def ground():
    files = polyhaven("rocks_ground_02")
    bpy.ops.mesh.primitive_plane_add(size=120)
    o = bpy.context.object
    for d in o.data.uv_layers[0].data:
        d.uv *= 100  # 1.2 m tile
    m = common.material("ground", (1, 1, 1))
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    for key, socket in (("Diffuse", "Base Color"), ("Rough", "Roughness"), ("nor_gl", None)):
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(fetch(files[key]["2k"]["jpg"]["url"], f"/tmp/g_{key}.jpg"))
        if key != "Diffuse":
            t.image.colorspace_settings.name = "Non-Color"
        if socket:
            nt.links.new(t.outputs["Color"], b.inputs[socket])
        else:
            n = nt.nodes.new("ShaderNodeNormalMap")
            nt.links.new(t.outputs["Color"], n.inputs["Color"])
            nt.links.new(n.outputs[0], b.inputs["Normal"])
    o.data.materials.append(m)

def sky():
    url = polyhaven("overcast_soil")["hdri"]["2k"]["hdr"]["url"]
    nt = S.world.node_tree
    env = nt.nodes.new("ShaderNodeTexEnvironment")
    env.image = bpy.data.images.load(fetch(url, "/tmp/sky.hdr"))
    nt.links.new(env.outputs["Color"], nt.nodes["Background"].inputs["Color"])
    nt.nodes["Background"].inputs["Strength"].default_value = 1.0
    sun = bpy.data.lights.new("sun", "SUN")
    sun.energy, sun.angle = 2.0, math.radians(3)
    link(bpy.data.objects.new("sun", sun)).rotation_euler = (math.radians(45), 0, math.radians(35))

ground()
sky()

# ---------- model helpers ----------
def load(path):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(path))
    new = [o for o in bpy.data.objects if o not in before]
    bpy.context.view_layer.update()
    meshes = [o for o in new if o.type == "MESH"]
    for o in meshes:  # bake world transform so every part is in one simple space
        w = o.matrix_world.copy()
        o.data = o.data.copy()
        o.parent = None
        o.matrix_world = Matrix.Identity(4)
        o.data.transform(w)
    for o in new:
        if o.type != "MESH":
            bpy.data.objects.remove(o)
    return meshes

def bounds(objs):
    pts = [v.co for o in objs for v in o.data.vertices]
    return (V([min(p[i] for p in pts) for i in range(3)]), V([max(p[i] for p in pts) for i in range(3)]))

def normalise(objs, k, origin):
    for o in objs:
        o.data.transform(Matrix.Scale(k, 4) @ Matrix.Translation(-origin))
        o.data.update()

# ---------- grenade: split into body, lever, pin ring ----------
parts = load("assets/grenade_m67.glb")
assert len(parts) == 1, "grenade: expected one mesh"
bm = bmesh.new()
bm.from_mesh(parts[0].data)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0002)
bm.to_mesh(parts[0].data)
bm.free()
bpy.ops.object.select_all(action="DESELECT")
parts[0].select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.mesh.separate(type="LOOSE")
bpy.ops.object.mode_set(mode="OBJECT")
parts = [o for o in S.collection.objects if o.type == "MESH" and o.name != "Plane"]
print("grenade parts:", len(parts))
assert len(parts) >= 3, "grenade did not split"
lo, hi = bounds(parts)
H = hi.z - lo.z
K = 0.09 / H  # real height 9 cm

def info(o):
    a, b = bounds([o])
    return a, b, (a + b) / 2

body = max(parts, key=lambda o: math.prod(info(o)[1] - info(o)[0]))
lever = min((o for o in parts if o != body), key=lambda o: info(o)[0].z)
rest = [o for o in parts if o not in (body, lever)]
off = lambda o: math.hypot(info(o)[2].x, info(o)[2].y)
ring = max(rest, key=off)
R_BODY = (info(body)[1].x - info(body)[0].x) / 2
pin = [o for o in rest if o == ring or (0.80 < (info(o)[2].z - lo.z) / H < 0.91 and off(o) > 0.3 * R_BODY)]
top = max((o for o in rest if o not in pin), key=lambda o: info(o)[2].z)
low = min((v.co for v in lever.data.vertices), key=lambda c: c.z)
hinge0 = info(top)[2]
out_dir = V((low.x - hinge0.x, low.y - hinge0.y, 0)).normalized()
ring_dir = V((info(ring)[2].x, info(ring)[2].y, 0)).normalized()
centre = V((0, 0, lo.z + R_BODY))  # body centre = grenade pivot
normalise(parts, K, centre)
hinge = (hinge0 - centre) * K
RB = R_BODY * K

gren = empty("grenade")
hinge_e = empty("hinge", hinge)
pin_e = empty("pin")
hinge_e.parent = pin_e.parent = gren
for o in parts:
    if o == lever:
        o.parent = hinge_e
        o.location = -hinge
    else:
        o.parent = pin_e if o in pin else gren

# ---------- mannequin, cover, fragments ----------
man = load("assets/mannequin.glb")
a, b = bounds(man)
normalise(man, 1.75 / (b.z - a.z), V(((a.x + b.x) / 2, (a.y + b.y) / 2, a.z)))
man_e = empty("man", (0.3, 4.0, 0))
for o in man:
    o.parent = man_e

cover = load("assets/pile_of_brick_3d_scan.glb")
a, b = bounds(cover)
normalise(cover, 2.4 / max(b.x - a.x, b.y - a.y), V(((a.x + b.x) / 2, (a.y + b.y) / 2, a.z)))
PILE_H = bounds(cover)[1].z
PILE = V((-6, -2, 0))
cover_e = empty("cover", PILE)
for o in cover:
    o.parent = cover_e

def scatter(path, size, spots):
    objs = load(path)
    a, b = bounds(objs)
    normalise(objs, size / max(b - a), V(((a.x + b.x) / 2, (a.y + b.y) / 2, a.z)))
    for i, p in enumerate(spots):
        e = empty("s", p)
        e.rotation_euler.z = random.uniform(0, 6.28)
        k = random.uniform(0.6, 1.4)
        e.scale = (k, k, k)
        for o in objs:
            c = o if i == 0 else link(o.copy())
            c.parent = e

# far enough from every camera line
scatter("assets/set_of_4_concrete_rubble_chunks.glb", 1.2, [(4, 6, 0), (-5, 7, 0), (6, -2, 0), (-2, 11, 0)])

shards = load("assets/scrap_metal.glb")
for o in shards:
    a, b = bounds([o])
    normalise([o], 1 / max(b - a), (a + b) / 2)
frags = []
for i in range(140):
    o = link(shards[i % len(shards)].copy())
    size = random.uniform(0.03, 0.08)  # enlarged so they read on a phone
    o.scale = (size,) * 3
    ang, up = random.uniform(0, 6.283), random.uniform(0.05, 0.9)
    vel = V((math.cos(ang), math.sin(ang), up)).normalized() * random.uniform(5, 14)
    spin = V((random.uniform(-20, 20), random.uniform(-20, 20), random.uniform(-20, 20)))
    frags.append((o, vel, spin))
for o in shards:
    bpy.data.objects.remove(o)

# ---------- glows, cut-away, rings, flash, smoke ----------
def glow(name, color, strength):
    m = common.flat_material(name, color)
    m.node_tree.nodes["Emission"].inputs["Strength"].default_value = strength
    return m

# illustration only: a see-through body with a glowing line moving down
glass = common.material("xray", (0.25, 0.3, 0.18), 0.2)
glass.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.22
solid = list(body.data.materials)
bpy.ops.mesh.primitive_cylinder_add(radius=RB * 0.09, depth=1)
fuse = bpy.context.object
fuse.data.materials.append(glow("fuse", (1, 0.35, 0.02), 12))
fuse.parent = gren
bpy.ops.mesh.primitive_uv_sphere_add(radius=RB * 0.62, segments=32, ring_count=16)
fill = bpy.context.object
fill.data.materials.append(common.material("fill", (0.55, 0.42, 0.12), 0.8))
fill.parent = gren

def torus(r, thick, color):
    bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=thick, major_segments=160)
    o = bpy.context.object
    o.data.materials.append(glow("ring", color, 4))
    o.location.z = 0.04
    return o

ring5 = torus(5, 0.18, (1, 0.03, 0.01))
ring15 = torus(15, 0.45, (1, 0.45, 0.02))

def volume(name, radius, color, emit):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1)
    o = bpy.context.object
    o.scale = (radius,) * 3
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    N = nt.nodes.new
    tc, nz, ln = N("ShaderNodeTexCoord"), N("ShaderNodeTexNoise"), N("ShaderNodeVectorMath")
    nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = 2.6, 6
    ln.operation = "LENGTH"
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    nt.links.new(tc.outputs["Object"], ln.inputs[0])

    def math_node(op, x, y):
        n = N("ShaderNodeMath")
        n.operation = op
        for i, v in enumerate((x, y)):
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                nt.links.new(v, n.inputs[i])
        return n.outputs[0]

    fall = math_node("SUBTRACT", 1.0, ln.outputs["Value"])  # 1 centre, 0 edge
    d = math_node("ADD", fall, math_node("MULTIPLY", math_node("SUBTRACT", nz.outputs["Fac"], 0.55), 3.0))
    d = math_node("MINIMUM", math_node("MAXIMUM", d, 0.0), 1.0)
    d = math_node("MULTIPLY", d, math_node("GREATER_THAN", fall, 0.02))
    amount = N("ShaderNodeValue")
    dens = math_node("MULTIPLY", d, amount.outputs[0])
    vol = N("ShaderNodeVolumePrincipled")
    vol.inputs["Color"].default_value = (*color, 1)
    nt.links.new(dens, vol.inputs["Density"])
    if emit:
        vol.inputs["Emission Color"].default_value = (1, 0.28, 0.03, 1)
        nt.links.new(math_node("MULTIPLY", dens, emit), vol.inputs["Emission Strength"])
    nt.links.new(vol.outputs[0], nt.nodes["Material Output"].inputs["Volume"])
    o.data.materials.append(m)
    return o, amount.outputs[0]

fire, fire_d = volume("fire", 1, (0.08, 0.06, 0.05), 4.0)
smoke, smoke_d = volume("smoke", 1, (0.23, 0.18, 0.13), 0)
flash = bpy.data.lights.new("flash", "POINT")
flash.color = (1, 0.6, 0.25)
link(bpy.data.objects.new("flash", flash)).location = (0, 0, 0.4)

# ---------- camera (one lens so the overlay never changes) ----------
cam_data = bpy.data.cameras.new("cam")
cam_data.lens, cam_data.clip_start = 50, 0.01
cam_data.dof.use_dof = True
cam = link(bpy.data.objects.new("cam", cam_data))
S.camera = cam

def smooth(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)

def mix(a, b, x):
    return V(a).lerp(V(b), smooth(x))

def view(width, direction, target, fill=0.7):
    """camera position so that an object `width` metres wide fills `fill` of the frame"""
    dist = width / fill / 0.405
    return V(target) + V(direction).normalized() * dist

rest_pos = V((0, 0, RB))
BW = 2 * RB

def gren_pose(t):
    """t<0 falling in, 0 = first frame (first bounce), rests from 1.2 s. The end of the video feeds frame 1."""
    if t < 0:
        x = -t
        return rest_pos + V((-0.12 * x, 0, 0.02 + 0.12 * x * x)), V((0, -3 * x, 0.4))
    if t < 1.2:
        bounce = abs(math.sin(t * math.pi / 0.4)) * 0.05 * (1 - t / 1.2) + 0.02 * max(0, 1 - t / 0.2)
        roll = smooth(t / 1.2)
        return rest_pos + V((0.08 * roll, 0, bounce)), V((0, 2.2 * math.sin(roll * math.pi), 0.4 + 0.5 * roll))
    return rest_pos + V((0.08, 0, 0)), V((0, 0, 0.9))

def shot(t):
    """returns camera position, look target, handheld shake"""
    g, _ = gren_pose(t if t < 42 else t - SEC)
    front = V((0.45, -1, 0.4))
    if t < 2.4:
        return view(BW, front, g + V((0, 0, 0.01)), 0.62), g + V((0, 0, 0.012)), 0.001
    if t < 6.0:
        d = mix((-1, -0.5, 0.25), (-0.2, -1, 0.7), (t - 2.4) / 3.6)
        return view(BW, d, g, 0.5 + 0.2 * (t - 2.4) / 3.6), g + V((0, 0, 0.012)), 0.001
    if t < 8.2:  # lever flies off
        side = out_dir.cross(Z) + V((0, 0, 0.35))
        return view(BW * 1.9, side, g, 0.7), g + V((0, 0, 0.025)), 0.002
    if t < 12.1:  # cut-away
        return view(BW, mix((0.7, -1, 0.2), (-0.4, -1, 0.15), (t - 8.2) / 3.9), g, 0.7), g + V((0, 0, 0.008)), 0.0
    if t < 14.3:  # running away, looking back
        x = (t - 12.1) / 2.2
        p = mix((0.2, -0.7, 1.3), (1.0, -4.2, 1.65), x) + V((0, 0, abs(math.sin(t * 9)) * 0.08))
        return p, V((0, 0, 0.1)), 0.035
    if t < 15.8:
        return mix((1.2, -0.8, 0.3), (0.35, -0.35, 0.12), (t - 14.3) / 1.5), mix((0.5, -0.2, 0.08), (0.1, 0, 0.05), (t - 14.3) / 1.5), 0.008
    if t < 20.45:  # standing target behind the grenade
        x = (t - 15.8) / 4.65
        return mix((-0.02, -0.65, 0.12), (0.04, -0.45, 0.09), x), mix((0.2, 1.5, 0.18), (0.15, 1.0, 0.13), x), 0.002
    if t < BOOM:
        return view(BW, front, g, 0.55 + 0.35 * (t - 20.45) / 1.27), g, 0.002
    if t < 24.0:
        k = max(0, 1 - (t - BOOM) / 1.6)
        return mix((2.2, -7.5, 1.2), (3.0, -8.5, 1.5), (t - BOOM) / 2.3), V((0, 0, 0.9)), 0.004 + 0.18 * k * k
    if t < 27.3:  # slow motion, among the fragments
        x = (t - 24.0) / 3.3
        return mix((-3.4, -2.6, 0.8), (1.0, -4.4, 1.1), x), V((0, 0, 0.6)), 0.01
    if t < 30.4:
        x = (t - 27.3) / 3.1
        return mix((0, -15, 28), (0, -42, 76), x), V((0, 0, 0)), 0.003
    if t < 33.4:  # follow one fragment far out
        p = far_frag(t)
        return p + V((-1.6, -0.9, 0.35)), p, 0.012
    if t < 37.4:  # behind cover
        x = (t - 33.4) / 4.0
        p = PILE + mix((-2.9, -1.2, PILE_H + 0.7), (-2.0, -0.6, PILE_H + 0.15), x)
        return p, PILE + V((0, 0, PILE_H * 0.7)), 0.006
    if t < 42.0:  # drop flat to the ground
        x = (t - 37.4) / 1.0
        return mix((-0.5, -4.5, 1.6), (-0.4, -4.0, 0.09), x), mix((0, 0, 0.5), (0, 0, 0.32), x), 0.012
    first = view(BW, front, gren_pose(0)[0] + V((0, 0, 0.01)), 0.62)
    aim = g + V((0, 0, 0.012))  # follow the falling grenade into frame 1
    offset = first - (gren_pose(0)[0] + V((0, 0, 0.012)))
    return aim + offset, aim, 0.001

def far_frag(t):
    x = (t - 30.4) / 3.0
    return V((2 + 38 * x, 1 + 14 * x, 1.2 + 2.2 * math.sin(math.pi * min(x, 1))))

hero = link(frags[0][0].copy())
hero.scale = (0.14,) * 3

def blast_time(t):
    """real seconds since the blast, slowed right after it"""
    u = max(0.0, t - BOOM)
    return u * 0.16 if u < 5.6 else 0.9 + (u - 5.6)

def key(o, f, *paths):
    for p in paths:
        o.keyframe_insert(p, frame=f)

def show(objs, f, on):
    for o in objs:
        o.hide_render = not on
        o.keyframe_insert("hide_render", frame=f)

for f in range(1, S.frame_end + 1):
    t = (f - 1) / FPS
    blasted = BOOM <= t < 42.0
    pos, rot = gren_pose(t if t < 42 else t - SEC)
    gren.location, gren.rotation_euler = pos, rot
    key(gren, f, "location", "rotation_euler")
    show(parts, f, not blasted)
    # pin pulls out just before the lever flies
    pulled = 5.6 <= t < 42
    u = smooth((t - 5.6) / 0.45) if pulled else 0
    pin_e.location = ring_dir * 0.09 * u + V((0, 0, -0.06 * smooth((t - 6.05) / 0.5) if pulled else 0))
    key(pin_e, f, "location")
    u = max(0.0, t - 6.05) if t < 42 else 0.0
    axis = out_dir.cross(Z).normalized()
    swing = Matrix.Rotation(min(u * 3.0, 1.9) + max(0, u - 0.6) * 5, 3, axis)
    fly = out_dir * 0.28 * u + V((0, 0, 0.5 * u - 0.9 * u * u)) if u < 0.75 else out_dir * 0.21 + V((0, 0, -0.5))
    hinge_e.location = hinge + fly
    hinge_e.rotation_euler = swing.to_euler()
    key(hinge_e, f, "location", "rotation_euler")
    # cut-away
    xray = 8.2 <= t < 12.1
    show([fuse, fill], f, xray)
    q = smooth((t - 8.4) / 3.5)
    ztop, zbot = (hinge.z - 0.006), RB * 0.62
    length = max(0.002, (ztop - zbot) * q)
    fuse.location = (0, 0, ztop - length / 2)
    fuse.scale = (1, 1, length)
    key(fuse, f, "location", "scale")
    # fragments
    u = blast_time(t)
    for o, vel, spin in frags:
        p = V((0, 0, 0.05)) + vel * u + V((0, 0, -4.9 * u * u))
        if p.z < 0.01:
            p.z = 0.01
        o.location, o.rotation_euler = p, spin * min(u, 1.2)
        key(o, f, "location", "rotation_euler")
        show([o], f, blasted and t < 30.4 or 37.4 <= t < 42)
    if 37.4 <= t < 42:  # second pass: shards streak overhead
        for i, (o, vel, spin) in enumerate(frags):
            w = ((t - 37.4) * 0.9 + i * 0.137) % 1.6
            o.location = V((-0.45 + vel.x * 0.05, 2 - w * 6, 0.25 + (i % 9) * 0.09))
            o.rotation_euler = spin * w * 0.3
            key(o, f, "location", "rotation_euler")
    hero.location = far_frag(t) if 30.4 <= t < 33.4 else V((0, 0, -5))
    hero.rotation_euler = (t * 14, t * 9, 0)
    key(hero, f, "location", "rotation_euler")
    show([hero], f, 30.4 <= t < 33.4)
    # fireball, smoke, flash
    e = t - BOOM
    on = 0 <= e < 2.6
    r = 0.15 + 1.5 * (1 - math.exp(-e * 5)) if on else 0.1
    fire.location, fire.scale = (0, 0, r * 0.55), (r, r, r * 0.85)
    fire_d.default_value = 7 * math.exp(-e * 1.7) if on else 0
    on2 = 0.08 <= e < 5.6
    r = 0.3 + 2.6 * (1 - math.exp(-e * 1.3)) if on2 else 0.1
    smoke.location, smoke.scale = (0.2, 0.3, r * 0.55), (r, r, r * 0.75)
    smoke_d.default_value = 1.6 * math.exp(-e * 0.6) if on2 else 0
    key(fire, f, "location", "scale")
    key(smoke, f, "location", "scale")
    fire_d.keyframe_insert("default_value", frame=f)
    smoke_d.keyframe_insert("default_value", frame=f)
    show([fire], f, on)
    show([smoke], f, on2)
    flash.energy = 2500 * math.exp(-e * 7) if 0 <= e < 1 else 0
    flash.keyframe_insert("energy", frame=f)
    show([ring5], f, 27.5 <= t < 30.4)
    show([ring15], f, 28.9 <= t < 30.4)
    show(man, f, not (BOOM <= t < 42.0))
    # camera
    p, target, shake = shot(t)
    n = V((noise.noise((t * 7, 0, 0)), noise.noise((0, t * 7, 0)), noise.noise((0, 0, t * 7))))
    p = p + n * shake
    p.z = max(p.z, 0.03)
    cam.location = p
    common.look_at(cam, target)
    key(cam, f, "location", "rotation_euler")
    cam_data.dof.focus_distance = (target - p).length
    cam_data.dof.aperture_fstop = 5.6 if (target - p).length < 0.6 else 2.8
    if 15.8 <= t < 20.45:  # keep grenade and target both readable
        cam_data.dof.focus_distance, cam_data.dof.aperture_fstop = (pos - p).length, 11
    cam_data.dof.keyframe_insert("focus_distance", frame=f)
    cam_data.dof.keyframe_insert("aperture_fstop", frame=f)

# the x-ray material swap happens in a frame handler
def swap(scene, *_):
    t = (scene.frame_current - 1) / FPS
    for i, slot in enumerate(body.material_slots):
        slot.material = glass if 8.2 <= t < 12.1 else solid[i]

bpy.app.handlers.frame_change_pre.append(swap)

# linear keys for motion blur; hold the last key before each cut so cuts stay sharp
CUTS = [2.4, 6.0, 8.2, 12.1, 14.3, 15.8, 20.45, BOOM, 24.0, 27.3, 30.4, 33.4, 37.4, 42.0]
LAST = {math.ceil(c * FPS - 1e-6) for c in CUTS}  # frame number just before each cut
for action in bpy.data.actions:
    for fc in action.fcurves:
        for k in fc.keyframe_points:
            k.interpolation = "CONSTANT" if int(round(k.co.x)) in LAST else "LINEAR"

# ---------- captions: separate sharp pass, composited over the 3D ----------
over = bpy.data.scenes.new("overlay")
over.render.engine = "CYCLES"
over.cycles.samples = 8
over.cycles.use_denoising = False
over.render.film_transparent = True
over.render.resolution_x, over.render.resolution_y = 1080, 1920
over.render.fps = FPS
over.frame_start, over.frame_end = 1, S.frame_end
ocam_d = bpy.data.cameras.new("ocam")
ocam_d.type, ocam_d.ortho_scale = "ORTHO", 1920
ocam = bpy.data.objects.new("ocam", ocam_d)
over.collection.objects.link(ocam)
over.camera = ocam
ocam.location = (0, 0, 1000)

WHITE, YELLOW, BLACK = glow("cw", (1, 1, 1), 3), glow("cy", (1, 0.55, 0.0), 2), glow("cb", (0, 0, 0), 1)

def text(body_text, mat, y, z, grow, a, b):
    c = bpy.data.curves.new("c", "FONT")
    c.body, c.size, c.align_x, c.offset = body_text, 80, "CENTER", grow
    c.materials.append(mat)
    o = bpy.data.objects.new("c", c)
    over.collection.objects.link(o)
    o.location = (-70, y, z)
    for f, hidden in ((1, a > 0), (int(a * FPS) + 1, False), (int(b * FPS) + 1, True)):
        o.hide_render = hidden
        o.keyframe_insert("hide_render", frame=f)

for a, b, line1, key_word in [
    (0.0, 2.4, "Pairon ke paas", "GRENADE"), (2.5, 5.9, "Tumhari agli harkat", "KHATARNAAK"),
    (6.05, 8.2, "Lever udd gaya", "4"), (8.3, 12.0, "Andar timer", "CHALU"),
    (12.15, 14.3, "Tum bhaagte ho", "3"), (14.35, 15.7, "Yahi hai", "GALTI"),
    (15.85, 20.3, "Khade ho, aasaan", "NISHANA"), (20.5, 21.6, "", "1"),
    (22.2, 24.0, "", "DHAMAKA"), (24.1, 27.3, "Asli khatra", "TUKDE"),
    (27.6, 30.3, "Andar bachna mushkil", "5 METER"), (30.5, 33.2, "Kuch tukde", "200+ METER"),
    (33.5, 37.3, "Bhaago mat", "GIRO"), (37.5, 42.0, "Deewar ya zameen", "CHIPKO"),
    (42.2, 44.8, "Turant faisla", "KYUNKI...")]:
    for s, mat, y in ((line1, WHITE, -190), (key_word, YELLOW, -285)):
        if s:
            text(s, mat, y, 1, 0, a, b)
            text(s, BLACK, y - 5, 0, 5, a, b)

S.use_nodes = True
nt = S.node_tree
nt.nodes.clear()
main_rl, over_rl = nt.nodes.new("CompositorNodeRLayers"), nt.nodes.new("CompositorNodeRLayers")
main_rl.scene, over_rl.scene = S, over
ao = nt.nodes.new("CompositorNodeAlphaOver")
comp = nt.nodes.new("CompositorNodeComposite")
nt.links.new(main_rl.outputs["Image"], ao.inputs[1])
nt.links.new(over_rl.outputs["Image"], ao.inputs[2])
nt.links.new(ao.outputs[0], comp.inputs[0])

common.render()
