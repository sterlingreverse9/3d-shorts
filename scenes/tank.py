# How to drive a tank (45.35 s), timed to the pauses in audio/tank.mp3
import bpy, bmesh, os, sys, math, json, subprocess, urllib.request
import numpy as np
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "pillow"], check=True)
from PIL import Image, ImageDraw, ImageFont

FPS, DUR = 24, 45.35
NF = int(DUR * FPS)
bpy.ops.wm.read_factory_settings(use_empty=True)
SC = bpy.context.scene

def link(o):
    SC.collection.objects.link(o)
    return o

def empty(name):
    return link(bpy.data.objects.new(name, None))

def cl(x, a=0.0, b=1.0):
    return max(a, min(b, x))

def ease(t, a, b):
    x = cl((t - a) / (b - a))
    return x * x * (3 - 2 * x)

def pulse(t, a, b, r=0.25):
    return ease(t, a, a + r) * (1 - ease(t, b - r, b))

# ---------- Poly Haven (CC0) ----------
def get(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "3d-shorts"}), timeout=120).read()

def api(p):
    return json.loads(get("https://api.polyhaven.com/" + p))

def pick(kind, names, word):
    have = api("assets?t=" + kind)
    for n in names:
        if n in have:
            return n
    return sorted(k for k in have if word in k)[0]

def dl(url, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if not os.path.exists(path):
        open(path, "wb").write(get(url))
    return os.path.abspath(path)

def tex(names, word):
    n = pick("textures", names, word)
    f = api("files/" + n)
    out = {}
    for key, short in (("Diffuse", "d"), ("nor_gl", "n"), ("Rough", "r")):
        if key in f:
            out[short] = dl(f[key]["2k"]["jpg"]["url"], f"ph/{n}_{short}.jpg")
    return out

def ph_model(names, word, res="1k"):
    n = pick("models", names, word)
    g = api("files/" + n)["gltf"][res]["gltf"]
    main = dl(g["url"], f"ph/{n}/{n}.gltf")
    for rel, v in g.get("include", {}).items():
        dl(v["url"], f"ph/{n}/{rel}")
    return main

# ---------- import ----------
def bring(path):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(path))
    new = [o for o in bpy.data.objects if o not in before]
    bpy.context.view_layer.update()
    return new

def flatten(new):
    """bake world transforms into the meshes; returns [(mesh object, parent name)]"""
    out = []
    mats = {o: o.matrix_world.copy() for o in new}
    names = {o: (o.parent.name if o.parent else o.name) for o in new}
    for o in new:
        if o.type == "MESH" and not o.name.startswith("Icosphere"):
            o.data = o.data.copy()
            o.modifiers.clear()
            o.data.transform(mats[o])
            out.append((o, names[o]))
    for o, _ in out:
        o.parent = None
        o.matrix_world = Matrix()
    for o in new:
        if o not in [m for m, _ in out]:
            bpy.data.objects.remove(o)
    return out

def bounds(objs):
    pts = []
    for o in objs:
        a = np.empty(len(o.data.vertices) * 3, np.float32)
        o.data.vertices.foreach_get("co", a)
        pts.append(a.reshape(-1, 3))
    a = np.concatenate(pts)
    return Vector(a.min(0).tolist()), Vector(a.max(0).tolist())

def prop(path, size, name, axis="xy"):
    objs = [o for o, _ in flatten(bring(path))]
    lo, hi = bounds(objs)
    ext = hi - lo
    k = size / (ext.z if axis == "z" else max(ext.x, ext.y))
    M = Matrix.Scale(k, 4) @ Matrix.Translation((-(lo.x + hi.x) / 2, -(lo.y + hi.y) / 2, -lo.z))
    root = empty(name)
    for o in objs:
        o.data.transform(M)
        o.parent = root
    return root, objs

def instance(objs, loc, rz, s):
    h = empty("i")
    h.location, h.rotation_euler.z, h.scale = loc, rz, (s, s, s)
    for o in objs:
        c = link(o.copy())
        c.parent = h
    return h

# ---------- materials ----------
def image(path, data=False):
    i = bpy.data.images.load(path, check_existing=True)
    if data:
        i.colorspace_settings.name = "Non-Color"
    return i

def pbr(name, t, scale, tint=None, rough=None, metal=0.0, mix=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    b = N["Principled BSDF"]
    tc = N.new("ShaderNodeTexCoord")
    mp = N.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (scale, scale, scale)
    L.new(tc.outputs["Object"], mp.inputs[0])
    def node(path, data):
        n = N.new("ShaderNodeTexImage")
        n.image, n.projection, n.projection_blend = image(path, data), "BOX", 0.3
        L.new(mp.outputs[0], n.inputs[0])
        return n
    col = node(t["d"], False).outputs[0]
    if tint:
        x = N.new("ShaderNodeMix")
        x.data_type = "RGBA"
        noise = N.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 3.5
        noise.inputs["Detail"].default_value = 8
        L.new(tc.outputs["Object"], noise.inputs["Vector"])
        rng = N.new("ShaderNodeMapRange")
        rng.inputs["From Min"].default_value, rng.inputs["From Max"].default_value = 0.48, 0.68
        rng.inputs["To Max"].default_value = mix
        L.new(noise.outputs["Fac"], rng.inputs["Value"])
        L.new(rng.outputs[0], x.inputs["Factor"])
        x.inputs["A"].default_value = (*tint, 1)
        L.new(col, x.inputs["B"])
        col = x.outputs["Result"]
    L.new(col, b.inputs["Base Color"])
    if rough is None and "r" in t:
        L.new(node(t["r"], True).outputs[0], b.inputs["Roughness"])
    else:
        b.inputs["Roughness"].default_value = rough or 0.6
    if "n" in t:
        nm = N.new("ShaderNodeNormalMap")
        nm.inputs["Strength"].default_value = 0.6
        L.new(node(t["n"], True).outputs[0], nm.inputs["Color"])
        L.new(nm.outputs[0], b.inputs["Normal"])
    b.inputs["Metallic"].default_value = metal
    return m

def paint(objs, m):
    for o in objs:
        o.data.materials.clear()
        o.data.materials.append(m)

# ---------- sky and sun ----------
hn = pick("hdris", ["kloofendal_48d_partly_cloudy_puresky", "kloofendal_43d_clear_puresky"], "puresky")
hdr = image(dl(api("files/" + hn)["hdri"]["2k"]["hdr"]["url"], "ph/sky.hdr"))
world = bpy.data.worlds.new("sky")
SC.world = world
world.use_nodes = True
env = world.node_tree.nodes.new("ShaderNodeTexEnvironment")
env.image = hdr
bg = world.node_tree.nodes["Background"]
world.node_tree.links.new(env.outputs[0], bg.inputs["Color"])
bg.inputs["Strength"].default_value = 0.8
w, h = hdr.size
px = np.empty(w * h * 4, np.float32)
hdr.pixels.foreach_get(px)
i = int(px.reshape(-1, 4)[:, :3].sum(1).argmax())
phi = -((i % w + 0.5) / w - 0.5) * 2 * math.pi
el = max(((i // w + 0.5) / h - 0.5) * math.pi, 0.35)
sd = Vector((math.cos(el) * math.cos(phi), math.cos(el) * math.sin(phi), math.sin(el)))
sun = bpy.data.lights.new("sun", "SUN")
sun.energy, sun.angle, sun.color = 2.5, 0.02, (1.0, 0.93, 0.82)
link(bpy.data.objects.new("sun", sun)).rotation_euler = sd.to_track_quat("Z", "Y").to_euler()

# ---------- tank path (front of the tank is -Y, its right side is -X) ----------
def speed(t):
    v = 2.6 * (1 - ease(t, 7.3, 7.9))
    v += 1.0 * pulse(t, 20.97, 22.35, 0.15)
    v += 3.2 * ease(t, 24.6, 26.0) * (1 - ease(t, 36.3, 37.3))
    v += 1.2 * ease(t, 42.3, 43.2)
    return v

def turn(t):  # radians per second; negative = right
    return (-0.30 * pulse(t, 4.9, 7.9) - 0.22 * pulse(t, 27.2, 31.4)
            - 0.55 * pulse(t, 32.4, 35.3))

PATH = []
x = y = yaw = dist_l = dist_r = 0.0
for f in range(NF + 30):
    t = f / FPS
    PATH.append((x, y, yaw, dist_l, dist_r))
    v, om = speed(t), turn(t)
    yaw += om / FPS
    x += math.sin(yaw) * v / FPS
    y += -math.cos(yaw) * v / FPS
    dist_l += (v - om * 1.2) / FPS
    dist_r += max(0.0, v + om * 1.2) / FPS

def pose(t):
    f = cl(t * FPS, 0, len(PATH) - 2)
    i = int(f)
    a, b = PATH[i], PATH[i + 1]
    return [a[k] + (b[k] - a[k]) * (f - i) for k in range(5)]

def to_world(t, p):
    x, y, yaw = pose(t)[:3]
    return Vector((x, y, 0)) + Matrix.Rotation(yaw, 3, "Z") @ Vector(p)

# ---------- ground and scenery ----------
bm = bmesh.new()
bmesh.ops.create_grid(bm, x_segments=2, y_segments=2, size=200)
me = bpy.data.meshes.new("ground")
bm.to_mesh(me)
bm.free()
ground = link(bpy.data.objects.new("ground", me))
ground.location.y = -30
ground.data.materials.append(pbr("mud", tex(["brown_mud_leaves_01", "brown_mud_02", "forrest_ground_01"], "mud"), 0.33))

rng = np.random.default_rng(7)
track_pts = np.array([p[:2] for p in PATH[::12]])

def clear(p, d):
    return np.min(np.hypot(*(track_pts - p).T)) > d

def scatter(objs, n, dmin, rmax, s0, s1):
    done = tries = 0
    while done < n and tries < n * 20:
        tries += 1
        c = track_pts[rng.integers(len(track_pts))] + rng.uniform(-rmax, rmax, 2)
        if clear(c, dmin):
            instance(objs, (float(c[0]), float(c[1]), 0), float(rng.uniform(0, 6.28)), float(rng.uniform(s0, s1)))
            done += 1

for names, word, n, dmin, rmax, s0, s1 in [
        (["grass_medium_01", "grass_medium_02"], "grass", 260, 2.6, 14, 0.8, 1.7),
        (["rock_moss_set_01", "rock_07"], "rock", 25, 3.0, 16, 0.3, 0.8),
        (["tree_small_02", "island_tree_01"], "tree", 45, 16, 55, 0.9, 1.8)]:
    objs = [o for o, _ in flatten(bring(ph_model(names, word)))]
    scatter(objs, n, dmin, rmax, s0, s1)
    for o in objs:
        bpy.data.objects.remove(o)

house, hobjs = prop("assets/forest_house_ruin (1).glb", 9.0, "house", "z")
for o in hobjs:
    for m in o.data.materials:
        img = next((n.image for n in m.node_tree.nodes if n.type == "TEX_IMAGE"), None)
        if img:
            nt = m.node_tree
            nt.nodes.clear()
            out = nt.nodes.new("ShaderNodeOutputMaterial")
            b = nt.nodes.new("ShaderNodeBsdfPrincipled")
            tx = nt.nodes.new("ShaderNodeTexImage")
            tx.image = img
            b.inputs["Roughness"].default_value = 0.9
            nt.links.new(tx.outputs[0], b.inputs["Base Color"])
            nt.links.new(b.outputs[0], out.inputs[0])
p = to_world(40.0, (14, -10, 0))
house.location = (p.x, p.y, -0.1)
house.rotation_euler.z = pose(40.0)[2] - 1.2

for fn, size, spots in [
        ("set_of_4_concrete_rubble_chunks.glb", 2.6, [(1, -7, -9), (9, 8, -3), (30, -6, -6)]),
        ("pile_of_brick_3d_scan.glb", 2.2, [(3, 7, -8), (38, 8, -6), (43, -6, -5)]),
        ("a_pile_of_sand.glb", 3.0, [(0, 6, 3), (26, -8, -4), (41, 9, 3)])]:
    root, objs = prop("assets/" + fn, size, fn)
    for t, dx, dy in spots:
        p = to_world(t, (dx, dy, 0))
        if clear((p.x, p.y), 2.8):
            instance(objs, (p.x, p.y, -0.05), float(rng.uniform(0, 6.28)), 1.0)
    for o in objs:
        bpy.data.objects.remove(o)

# ---------- exterior tank ----------
TANK = empty("tank")
ext = flatten(bring("assets/panzer_iv (1).glb"))
WHEELS = []
for o, parent in ext:
    o.parent = TANK
    key = o.name + parent
    if any(k in key for k in ("wheel_001", "roller_0", "driveSprocket", "rearIdler_low")):
        n = len(o.data.vertices)
        a = np.empty(n * 3, np.float32)
        o.data.vertices.foreach_get("co", a)
        a = a.reshape(-1, 3).astype(np.float64)
        order = np.argsort(a[:, 1])
        cuts = np.where(np.diff(a[order, 1]) > 0.02)[0] + 1
        groups = []
        for g in np.split(order, cuts):
            lo, hi = a[g].min(0), a[g].max(0)
            if hi[1] - lo[1] < 1.0:
                for side in (g[a[g, 0] > 0], g[a[g, 0] <= 0]):
                    if len(side):
                        groups.append((side, (lo[1] + hi[1]) / 2, (lo[2] + hi[2]) / 2, max((hi[2] - lo[2]) / 2, 0.1), a[side, 0].mean() > 0))
        WHEELS.append((o, a, groups))

def spin_wheels(t):
    d = pose(t)
    for o, base, groups in WHEELS:
        a = base.copy()
        for idx, cy, cz, r, left in groups:
            ang = (d[3] if left else d[4]) / r
            c, s = math.cos(ang), math.sin(ang)
            yy, zz = base[idx, 1] - cy, base[idx, 2] - cz
            a[idx, 1] = cy + c * yy - s * zz
            a[idx, 2] = cz + s * yy + c * zz
        o.data.vertices.foreach_set("co", a.astype(np.float32).ravel())
        o.data.update()

# ---------- interior (parked far away) ----------
OFF = Vector((600, 0, 0))
IN = empty("interior")
IN.location = OFF
parts = flatten(bring("assets/panzer_iv_tank_with_interior_rigged.glb"))
G = {}
for o, parent in parts:
    if parent.startswith(("minimap", "electricals", "track", "panzer_armature", "GLTF_created")):
        bpy.data.objects.remove(o)
        continue
    o.parent = IN
    G.setdefault(parent.rsplit("_", 1)[0], []).append(o)

metal_t = tex(["rusty_metal_02", "rusty_metal", "metal_plate"], "metal")
WALL = pbr("ivory", metal_t, 1.6, tint=(0.52, 0.46, 0.32), rough=0.55, mix=0.8)
DARK = pbr("steel", metal_t, 4.0, tint=(0.035, 0.035, 0.03), rough=0.38, metal=0.8, mix=0.45)
GREEN = pbr("olive", metal_t, 3.0, tint=(0.09, 0.11, 0.055), rough=0.5, metal=0.2, mix=0.7)
FLOOR = pbr("floor", metal_t, 2.0, tint=(0.08, 0.075, 0.06), rough=0.6, metal=0.4)
for name, objs in G.items():
    if name in ("brake", "clutch", "gas", "clutch_lever", "driver_block", "gyro", "lever_driver"):
        paint(objs, DARK)
    elif name.startswith(("driver_panel", "ammo_bin", "shell", "mg")):
        paint(objs, GREEN)
    elif name.startswith("floor"):
        paint(objs, FLOOR)
    else:
        paint(objs, WALL)

def pivot(objs, at, name):
    e = empty(name)
    e.parent, e.location = IN, at
    for o in objs:
        o.data.transform(Matrix.Translation(-Vector(at)))
        o.parent = e
    return e

def copies(objs, dx):
    out = []
    for o in objs:
        c = link(o.copy())
        c.data = o.data.copy()
        c.data.transform(Matrix.Translation((dx, 0, 0)))
        c.parent = IN
        out.append(c)
    return out

# gear lever stays on the driver's right; two steering levers are copies of the same mesh
src = G["clutch_lever"]
lo, hi = bounds(src)
cx, cy = (lo.x + hi.x) / 2, (lo.y + hi.y) / 2
H = hi.z - lo.z
LR = pivot(copies(src, 0.33 - cx), (0.33, cy, lo.z), "lever_r")
LL = pivot(copies(src, 0.70 - cx), (0.70, cy, lo.z), "lever_l")
GEAR = pivot(copies(src, 0.10 - cx), (0.10, cy, lo.z), "gear")
for o in src:
    bpy.data.objects.remove(o)

def ped(name):
    lo, hi = bounds(G[name])
    return pivot(G[name], ((lo.x + hi.x) / 2, lo.y, lo.z), name)

CLUTCH, BRAKE, GAS = ped("clutch"), ped("brake"), ped("gas")

for loc, power, size, col in [((0.9, -0.9, 1.55), 14, 0.35, (1.0, 0.85, 0.65)),
                              ((0.1, -1.6, 1.55), 7, 0.25, (0.85, 0.9, 1.0)),
                              ((0.45, -1.62, 1.45), 4, 0.1, (0.9, 0.95, 1.0)),
                              ((-0.5, -0.2, 1.6), 12, 0.6, (1.0, 0.9, 0.75))]:
    l = bpy.data.lights.new("in", "AREA")
    l.energy, l.size, l.color = power, size, col
    o = link(bpy.data.objects.new("in", l))
    o.location = OFF + Vector(loc)
    o.rotation_euler = (OFF + Vector((0.45, -1.9, 0.7)) - o.location).to_track_quat("-Z", "Y").to_euler()

# ---------- hands: close the fingers, bake, split into two arms ----------
new = bring("assets/hand_with_gloves.glb")
arm = next(o for o in new if o.type == "ARMATURE")
skinned = [o for o in new if o.type == "MESH" and any(m.type == "ARMATURE" for m in o.modifiers)]
inv = arm.matrix_world.to_3x3().normalized().inverted()

def bone(prefix, side):
    for b in arm.pose.bones:
        if b.name.startswith(prefix + "_" + side + ".") or b.name.startswith(prefix + "." ) and ("_" + side + ".") in b.name:
            return b
    return None

SIGN = {s: (1 if (arm.matrix_world @ bone("hand", s).head).x > 0 else -1) for s in "LR"}
for side in "LR":
    out_dir = Vector((SIGN[side], 0, 0))
    axis = (inv @ out_dir.cross(Vector((0, 0, -1)))).normalized()
    for b in arm.pose.bones:
        nm = b.name
        finger = nm.split("_")[0]
        if ("_" + side) not in nm or finger not in ("thumb", "index", "middle", "ring", "pink"):
            continue
        bpy.context.view_layer.update()
        head = b.head.copy()
        ang = math.radians(22 if finger == "thumb" else 58)
        b.matrix = Matrix.Translation(head) @ Matrix.Rotation(ang, 4, axis) @ Matrix.Translation(-head) @ b.matrix
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
baked = []
for o in skinned:
    ev = o.evaluated_get(dg)
    me = bpy.data.meshes.new_from_object(ev, depsgraph=dg)
    me.transform(ev.matrix_world)
    baked.append(me)

def make_arm(side):
    sg = SIGN[side]
    objs = []
    for me in baked:
        m = me.copy()
        b = bmesh.new()
        b.from_mesh(m)
        bmesh.ops.delete(b, geom=[v for v in b.verts if v.co.x * sg < 0], context="VERTS")
        b.to_mesh(m)
        b.free()
        if len(m.vertices):
            objs.append(link(bpy.data.objects.new("arm" + side, m)))
    lo, hi = bounds(objs)
    length = hi.x - lo.x
    tip = hi.x if sg > 0 else lo.x
    grip = Vector((tip - sg * length * 0.09, (lo.y + hi.y) / 2, (lo.z + hi.z) / 2))
    M = Matrix.Scale(0.68 / length, 4)
    if sg < 0:
        M = M @ Matrix.Rotation(math.pi, 4, "Z")
    root = empty("hand" + side)
    for o in objs:
        o.data.transform(M @ Matrix.Translation(-grip))
        o.parent = root
    return root

HL, HR = make_arm("L"), make_arm("R")
for o in new:
    bpy.data.objects.remove(o)

# ---------- soft dust and exhaust sprites ----------
n = 256
yy, xx = np.mgrid[-1:1:n * 1j, -1:1:n * 1j]
noise = np.zeros((n, n))
for k in (4, 8, 16, 32):
    g = np.random.default_rng(k).random((k, k))
    noise += np.kron(g, np.ones((n // k, n // k))) / math.log2(k)
noise = (noise - noise.min()) / (noise.max() - noise.min())
for ax in (0, 1):
    noise = sum(np.roll(noise, s, ax) for s in range(-6, 7)) / 13
alpha = np.clip(1 - np.hypot(xx, yy), 0, 1) ** 1.4 * np.clip(noise * 1.6 - 0.15, 0, 1)
puff = bpy.data.images.new("puff", n, n, alpha=True)
puff.pixels.foreach_set(np.dstack([np.ones((n, n, 3)), alpha]).astype(np.float32).ravel())
puff.pack()

def sprite(color):
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new()
    vs = [bm.verts.new((a, b, 0)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    face = bm.faces.new(vs)
    for loop, c in zip(face.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
        loop[uv].uv = c
    me = bpy.data.meshes.new("p")
    bm.to_mesh(me)
    bm.free()
    m = bpy.data.materials.new("p")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = 1.0
    tx = nt.nodes.new("ShaderNodeTexImage")
    tx.image = puff
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    nt.links.new(tx.outputs["Alpha"], mul.inputs[0])
    nt.links.new(mul.outputs[0], b.inputs["Alpha"])
    me.materials.append(m)
    o = link(bpy.data.objects.new("p", me))
    o.visible_shadow = False
    return o, mul.inputs[1]

DUST = [sprite((0.33, 0.25, 0.16)) for _ in range(28)]
SMOKE = [sprite((0.05, 0.05, 0.055)) for _ in range(8)]

# ---------- shots ----------
# exterior: (start, "E", azimuth from front, elevation, lens, target, subject width, orbit/s)
# interior: (start, "I", camera, camera at end, target, lens)
SHOTS = [
    (0.00, "E", 28, 4, 55, (0, -0.6, 1.5), 4.6, 4),
    (2.49, "E", -92, 3, 70, (0, 0.2, 0.8), 4.2, 0),
    (3.23, "I", (0.75, -0.55, 1.62), (0.66, -0.75, 1.55), (0.42, -1.95, 0.85), 22),
    (4.96, "E", -35, 34, 50, (0, 0, 1.2), 6.4, -5),
    (7.93, "E", 14, 16, 85, (0.4, -1.4, 1.5), 2.3, 0),
    (8.98, "I", (0.95, -0.35, 1.65), (0.7, -0.6, 1.55), (0.4, -1.9, 0.95), 20),
    (10.75, "I", (0.46, -1.05, 1.47), (0.41, -1.3, 1.45), (0.37, -1.74, 1.43), 45),
    (13.47, "I", (0.52, -1.0, 1.4), (0.5, -1.15, 1.28), (0.43, -2.05, 0.62), 40),
    (15.96, "I", (0.52, -0.5, 1.55), (0.52, -0.7, 1.5), (0.5, -1.75, 0.98), 32),
    (17.94, "E", 158, 10, 60, (0, 2.6, 1.1), 3.2, 3),
    (19.03, "I", (1.05, -1.35, 1.2), (1.0, -1.45, 1.12), (0.65, -2.05, 0.62), 40),
    (19.91, "I", (0.55, -0.9, 1.5), (0.48, -1.0, 1.45), (0.15, -1.76, 0.95), 45),
    (20.97, "I", (0.95, -1.45, 1.05), (0.93, -1.47, 1.02), (0.68, -2.06, 0.62), 50),
    (22.32, "E", 48, 3, 55, (0, -0.8, 1.3), 4.6, 0),
    (23.31, "I", (0.3, -1.3, 1.2), (0.4, -1.4, 1.12), (0.68, -2.06, 0.62), 42),
    (25.00, "E", -18, 1, 35, (0, -1.0, 1.0), 4.0, -4),
    (26.65, "I", (0.75, -0.6, 1.6), (0.65, -0.75, 1.5), (0.36, -1.72, 0.98), 34),
    (28.20, "E", -8, 58, 50, (0, 0, 0.8), 5.5, 0),
    (30.12, "E", -84, 6, 60, (0, -0.2, 0.7), 5.0, 3),
    (31.79, "I", (-0.05, -0.85, 1.35), (0.0, -0.95, 1.3), (0.33, -1.68, 1.0), 40),
    (33.20, "E", 40, 27, 45, (0, 0, 1.1), 6.2, 9),
    (35.40, "I", (0.52, -0.55, 1.6), (0.52, -0.65, 1.55), (0.51, -1.7, 1.0), 34),
    (36.50, "E", -62, 4, 55, (0, -0.8, 1.0), 5.4, 0),
    (37.95, "E", -30, 8, 40, (0, 0, 1.4), 6.0, 10),
    (40.55, "E", 6, 7, 85, (0, -1.6, 1.8), 2.7, 0),
    (42.33, "E", 24, 2, 45, (0, -0.8, 1.4), 4.8, -3),
]

def shot(t):
    i = max(k for k, s in enumerate(SHOTS) if s[0] <= t + 1e-4)
    return i, SHOTS[i], (SHOTS[i + 1][0] if i + 1 < len(SHOTS) else DUR)

cam_d = bpy.data.cameras.new("cam")
cam_d.sensor_fit, cam_d.sensor_height = "VERTICAL", 36
cam_d.dof.use_dof = True
cam = link(bpy.data.objects.new("cam", cam_d))
SC.camera = cam

def camera(t):
    i, s, end = shot(t)
    u = cl((t - s[0]) / (end - s[0]))
    if s[1] == "E":
        _, _, az, el, lens, tgt, width, orbit = s
        heading = pose(s[0])[2]
        a, e = math.radians(az + orbit * (t - s[0])), math.radians(el)
        d = Matrix.Rotation(heading, 3, "Z") @ Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
        dist = max((width / 0.8 / 2) / (18 / lens * 0.5625), 3.8) * (1.06 - 0.08 * u)
        target = to_world(t, tgt)
        pos = target + d * dist
        pos.z = max(pos.z, 0.3)
        fstop = 2.8
    else:
        _, _, p0, p1, tgt, lens = s
        pos = OFF + Vector(p0).lerp(Vector(p1), u)
        target = OFF + Vector(tgt)
        fstop = 2.0
    k = 0.004 if s[1] == "I" else 0.012
    k *= 1 + 6 * pulse(t, 20.97, 21.6, 0.08) + 3 * pulse(t, 22.32, 22.9, 0.08)
    jitter = Vector((math.sin(t * 11.3) + math.sin(t * 27.7) * 0.4, math.sin(t * 9.1 + 1), math.sin(t * 13.9 + 2) + math.sin(t * 31) * 0.3)) * k
    return pos + jitter * 0.5, target + jitter, lens, fstop

def handle(e, ang):
    return OFF + e.location + Matrix.Rotation(ang, 3, "X") @ Vector((0, 0, H * 0.96))

def controls(t):
    pull_r = 0.22 * pulse(t, 26.9, 31.79, 0.5) + 0.45 * pulse(t, 31.95, 35.4, 0.45) + 0.45 * pulse(t, 35.6, 40.4, 0.4)
    pull_l = 0.45 * pulse(t, 35.6, 40.4, 0.4)
    gear = -0.3 * ease(t, 20.1, 20.45)
    clutch = ease(t, 19.05, 19.35) * (1 - ease(t, 20.97, 21.05)) + ease(t, 22.9, 23.2) * (1 - ease(t, 23.6, 25.6))
    brake = pulse(t, 35.8, 40.3, 0.4)
    gas = ease(t, 24.2, 25.4) * (1 - ease(t, 35.5, 35.9))
    # positive rotation about X moves the top of a lever back towards the driver
    return pull_r, pull_l, gear, clutch, brake, gas

def key(o, f, loc=None, rot=None):
    if loc is not None:
        o.location = loc
        o.keyframe_insert("location", frame=f)
    if rot is not None:
        o.rotation_euler = rot
        o.keyframe_insert("rotation_euler", frame=f)

prev = None
for f in range(1, NF + 1):
    t = (f - 1) / FPS
    pos, target, lens, fstop = camera(t)
    q = (target - pos).to_track_quat("-Z", "Y")
    prev = q.to_euler("XYZ", prev) if prev else q.to_euler()
    key(cam, f, pos, prev)
    cam_d.lens, cam_d.dof.aperture_fstop, cam_d.dof.focus_distance = lens, fstop, (target - pos).length
    cam_d.keyframe_insert("lens", frame=f)
    cam_d.dof.keyframe_insert("aperture_fstop", frame=f)
    cam_d.dof.keyframe_insert("focus_distance", frame=f)

    x, y, yaw, dl_, dr_ = pose(t)
    moving = cl(speed(t) / 3)
    bob = 0.012 * math.sin(t * 17) * moving + 0.004 * math.sin(t * 55) * (0 if 22.4 < t < 23.4 else 1)
    pitch = (-0.035 * pulse(t, 36.4, 37.6, 0.35) + 0.028 * pulse(t, 20.97, 21.7, 0.12)
             - 0.03 * pulse(t, 22.32, 22.8, 0.1) + 0.015 * pulse(t, 24.6, 25.8, 0.4)) + 0.004 * math.sin(t * 7.3) * moving
    key(TANK, f, (x, y, bob), (pitch, 0, yaw))

    pr, pl, gear, clutch, brake, gas = controls(t)
    key(LR, f, rot=(pr, 0, 0))
    key(LL, f, rot=(pl, 0, 0))
    key(GEAR, f, rot=(gear, 0, 0))
    key(CLUTCH, f, rot=(-0.35 * clutch, 0, 0))
    key(BRAKE, f, rot=(-0.3 * brake, 0, 0))
    key(GAS, f, rot=(-0.25 * gas, 0, 0))
    on_gear = pulse(t, 19.7, 21.0, 0.25)
    for hand, lever, ang, shoulder, extra in [(HL, LL, pl, (0.9, -1.0, 1.22), 0.0), (HR, LR, pr, (0.08, -1.0, 1.22), on_gear)]:
        grip = handle(lever, ang).lerp(handle(GEAR, gear), extra)
        d = grip - (OFF + Vector(shoulder))
        key(hand, f, grip, d.to_track_quat("X", "Z").to_euler())

    for k, (o, a) in enumerate(DUST):
        life = 1.7
        age = (t + k * life / len(DUST)) % life
        born = t - age
        side = 1.2 if k % 2 else -1.2
        p = to_world(max(born, 0), (side, 2.7, 0.3))
        p += Vector((math.sin(k * 7) * 0.5 * age, math.cos(k * 5) * 0.5 * age, 0.45 * age))
        s = 0.3 + 0.9 * age
        o.location, o.scale = p, (s, s, s)
        o.rotation_euler = (pos - p).to_track_quat("Z", "Y").to_euler()
        o.keyframe_insert("location", frame=f)
        o.keyframe_insert("rotation_euler", frame=f)
        o.keyframe_insert("scale", frame=f)
        a.default_value = 0.7 * cl(speed(max(born, 0)) / 2.5) * min(age * 4, 1) * (1 - age / life)
        a.keyframe_insert("default_value", frame=f)
    for k, (o, a) in enumerate(SMOKE):
        age = (t + k * 0.15) % 1.2
        born = t - age
        on = 1.0 if (18.0 < born < 22.3 or 23.4 < born < 27) else 0.0
        p = to_world(max(born, 0), (0.4 if k % 2 else -0.4, 3.1, 1.1))
        p += Vector((math.sin(k * 3) * 0.3 * age, 0.4 * age, 0.8 * age))
        s = 0.18 + 0.55 * age
        o.location, o.scale = p, (s, s, s)
        o.rotation_euler = (pos - p).to_track_quat("Z", "Y").to_euler()
        o.keyframe_insert("location", frame=f)
        o.keyframe_insert("rotation_euler", frame=f)
        o.keyframe_insert("scale", frame=f)
        a.default_value = on * (1 - age / 1.2) * min(age * 6, 1)
        a.keyframe_insert("default_value", frame=f)

# no motion blur across cuts
cuts = {int(math.ceil(s[0] * FPS - 1e-4)) for s in SHOTS[1:]}
for block in (cam, cam_d):
    for fc in block.animation_data.action.fcurves:
        for kp in fc.keyframe_points:
            kp.interpolation = "CONSTANT" if int(round(kp.co.x)) in cuts else "LINEAR"

SC.frame_start, SC.frame_end = 1, NF
SC.render.engine = "CYCLES"
SC.cycles.samples = 64
SC.cycles.use_adaptive_sampling = True
SC.cycles.adaptive_threshold = 0.035
SC.cycles.use_denoising = True
SC.cycles.max_bounces = 6
SC.cycles.transparent_max_bounces = 16
SC.render.use_persistent_data = True
SC.render.use_motion_blur = True
SC.render.motion_blur_position = "START"
SC.render.motion_blur_shutter = 0.4
SC.render.resolution_x, SC.render.resolution_y, SC.render.fps = 1080, 1920, FPS
SC.view_settings.view_transform = "AgX"
SC.view_settings.look = "AgX - Medium High Contrast"

# ---------- sharp overlay pass ----------
CAPS = [  # (start, end, text, key word)
    (0.0, 2.45, "Chalo TANK chalayein", "TANK"), (2.49, 4.9, "Steering hi NAHI", "NAHI"),
    (4.96, 7.9, "Phir MUDTA kaise?", "MUDTA"), (7.93, 8.95, "ANDAR aao", "ANDAR"),
    (8.98, 10.7, "Driver aage NEECHE", "NEECHE"), (10.75, 13.4, "Bas patli JHIRI", "JHIRI"),
    (13.47, 15.9, "Teen PEDAL", "PEDAL"), (15.96, 17.9, "Do lambe LEVER", "LEVER"),
    (17.94, 19.0, "Engine CHALU", "CHALU"), (19.03, 19.9, "CLUTCH dabao", "CLUTCH"),
    (19.91, 20.95, "Pehla GEAR", "GEAR"), (20.97, 22.3, "Clutch JHATKE se?", "JHATKE"),
    (22.32, 23.3, "Engine BAND!", "BAND!"), (23.31, 24.95, "DHEERE chhodo", "DHEERE"),
    (25.0, 26.6, "Tank CHAL pada", "CHAL"), (26.65, 28.15, "DAAYAN lever kheencho", "DAAYAN"),
    (28.2, 30.1, "Tank DAAYE ghooma", "DAAYE"), (30.12, 31.75, "Daayi patti DHEEMI", "DHEEMI"),
    (31.79, 33.15, "POORA kheencho", "POORA"), (33.2, 35.35, "Mod ekdum TEZ", "TEZ"),
    (35.4, 36.45, "DONO lever kheencho", "DONO"), (36.5, 37.9, "Tank RUKA", "RUKA"),
    (37.95, 40.5, "Ab tum DRIVER", "DRIVER"), (40.55, 42.3, "LICENSE mat maangna", "LICENSE"),
    (42.33, 44.0, "SUBSCRIBE kar lo", "SUBSCRIBE"), (44.0, 45.4, "Warna RO dunga", "RO"),
]

def centre(e):
    pts = [c.matrix_world @ Vector(b) for c in e.children for b in c.bound_box]
    return sum(pts, Vector()) / len(pts)

LABELS = [(13.9, 15.9, lambda: centre(CLUTCH), "CLUTCH"), (14.3, 15.9, lambda: centre(BRAKE), "BRAKE"),
          (14.7, 15.9, lambda: centre(GAS), "RACE"), (20.2, 20.95, lambda: centre(GEAR), "GEAR"),
          (30.4, 31.75, lambda: TANK.matrix_world @ Vector((-1.35, 0, 0.6)), "DHEEMI PATTI")]

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
big, small = ImageFont.truetype(FONT, 82), ImageFont.truetype(FONT, 42)
vy, vx = np.mgrid[-1:1:1920j, -1:1:1080j]
VIG = (1 - 0.2 * np.clip((vx ** 2 + vy ** 2) - 0.4, 0, 1))[..., None].astype(np.float32)

def overlay(path, f, t):
    a = np.asarray(Image.open(path).convert("RGB"), np.float32) * VIG
    a += np.random.default_rng(f).normal(0, 2.2, (1920, 1080, 1)).astype(np.float32)
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    n_label = 0
    for a0, a1, anchor, text in LABELS:
        if a0 <= t < a1:
            v = world_to_camera_view(SC, cam, anchor())
            if 0.02 < v.x < 0.98 and 0.02 < v.y < 0.98 and v.z > 0:
                px_, py_ = v.x * 1080, (1 - v.y) * 1920
                tx, ty = [160, 540, 900][n_label % 3], 1330 + 70 * (n_label % 2)
                d.line((px_, py_, tx, ty), fill=(255, 255, 255), width=4)
                d.ellipse((px_ - 9, py_ - 9, px_ + 9, py_ + 9), fill=(255, 214, 10))
                wd = d.textlength(text, font=small)
                d.rounded_rectangle((tx - wd / 2 - 16, ty, tx + wd / 2 + 16, ty + 62), 14, fill=(15, 15, 15))
                d.text((tx - wd / 2, ty + 8), text, font=small, fill=(255, 255, 255))
                n_label += 1
    for a0, a1, text, hot in CAPS:
        if a0 <= t < a1:
            words = text.split()
            lines = [words]
            if d.textlength(text, font=big) > 960:
                lines = [words[:len(words) // 2 + len(words) % 2], words[len(words) // 2 + len(words) % 2:]]
            for row, line in enumerate(lines):
                cx_ = 540 - d.textlength(" ".join(line), font=big) / 2
                for word in line:
                    col = (255, 214, 10) if word == hot else (255, 255, 255)
                    d.text((cx_, 1500 + row * 100), word, font=big, fill=col, stroke_width=7, stroke_fill=(0, 0, 0))
                    cx_ += d.textlength(word + " ", font=big)
    im.save(path)

args = sys.argv[sys.argv.index("--") + 1:]
frames = list(range(1, NF + 1))
frames = [1, NF // 2, NF] if args[0] == "stills" else frames[int(args[1])::int(args[2])]
for f in frames:
    SC.frame_set(f)
    t = (f - 1) / FPS
    spin_wheels(t)
    path = os.path.abspath(f"out/{f:04d}.png")
    SC.render.filepath = path
    bpy.ops.render.render(write_still=True)
    bpy.context.view_layer.update()
    overlay(path, f, t)
    print("done frame", f, flush=True)
sys.stdout.flush()
os._exit(0)
