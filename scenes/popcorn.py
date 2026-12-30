import os, sys, math, random
sys.path.insert(0, os.getcwd())
import bpy
from mathutils import Vector, noise
from lib.common import *

# Times (sec) come from the pauses in the voice-over (55.5 s)
END = 55.5
S = setup(seconds=END, sky=(0.05, 0.025, 0.02), samples=24)
lights()
random.seed(7)

def mesh_obj(name, mat, fn, sub=5):
    """icosphere reshaped by fn(unit_vector) -> position"""
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=1)
    o = bpy.context.object
    o.name = name
    for v in o.data.vertices:
        v.co = fn(v.co.normalized())
    bpy.ops.object.shade_smooth()
    o.data.materials.append(mat)
    return o

def empty(name):
    o = bpy.data.objects.new(name, None)
    S.collection.objects.link(o)
    return o

hull = material("hull", (0.75, 0.33, 0.02), 0.18)
starch = material("starch", (0.92, 0.83, 0.55), 0.6)
white = material("puff", (0.93, 0.86, 0.66), 0.85)
butter = material("butter", (0.9, 0.62, 0.12), 0.6)
skin = material("skin", (0.55, 0.2, 0.01), 0.35)
water = material("water", (0.05, 0.35, 0.9), 0.05)
steam = material("steam", (0.8, 0.82, 0.85), 1.0)
pan = material("pan", (0.015, 0.015, 0.018), 0.3)
red = material("bucket", (0.55, 0.01, 0.01), 0.4)

def kernel_shape(p):
    # teardrop: pointed tip at the bottom, slightly flat front to back
    t = max(0.0, -p.z)
    w = 1 - 0.55 * t ** 2
    return Vector((p.x * 0.66 * w, p.y * 0.45 * w, p.z * 0.82 - 0.12 * t ** 4))

def kernel(name):
    return mesh_obj(name, hull, kernel_shape)

def lumpy(seed, amp):
    off = Vector((seed * 3.1, seed * 1.7, seed * 5.3))
    return lambda p: p * (1 + amp * noise.noise(p * 2.2 + off) + 0.4 * amp * noise.noise(p * 6 + off))

def popcorn(name, seed):
    """irregular cloud of lobes with a bit of brown hull underneath"""
    root = empty(name)
    rnd = random.Random(seed)
    lobes = [(0, 0, 0, 0.5)]
    for i in range(9):
        d = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-0.6, 1))).normalized() * 0.48
        lobes.append((d.x, d.y, d.z, rnd.uniform(0.26, 0.42)))
    for i, (x, y, z, r) in enumerate(lobes):
        f = lumpy(seed + i, 0.28)
        o = mesh_obj(name + "l", butter if i == 3 else white, lambda p: f(p) * r, sub=4)
        o.location, o.parent = (x, y, z), root
    h = mesh_obj(name + "h", skin, lambda p: Vector((p.x * 0.3, p.y * 0.3, p.z * 0.12)), sub=3)
    h.location, h.parent = (0.1, -0.2, -0.55), root
    return root

# hook and connector
k_hero = kernel("hero")
pop_jump = popcorn("jump", 11)

# inside view: hull shell cut open, starch and water drops
def shell(p):
    v = kernel_shape(p)
    if p.y < -0.05:
        v.y = -0.02 * 0.45
    return v
cut = empty("cut")
a = mesh_obj("cut_hull", hull, shell, sub=6)
a.parent = cut
b = mesh_obj("cut_starch", starch, lambda p: Vector((p.x * 0.55, p.y * 0.1, p.z * 0.69)))
b.parent, b.location = cut, (0, -0.05, 0.02)
drops = []
for x, z in [(-0.25, 0.25), (0.2, 0.35), (0.05, -0.05), (-0.15, -0.3), (0.27, -0.12), (-0.02, 0.5)]:
    d = mesh_obj("drop", water, lambda p: p * 0.075, sub=3)
    d.parent, d.location = cut, (x, -0.17, z)
    drops.append(d)

# heating on a pan
k_pan = kernel("pan_kernel")
bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=1.5, depth=0.2, location=(0, 0, -1.05))
plate = bpy.context.object
plate.data.materials.append(pan)
puffs = []
for i in range(14):
    q = mesh_obj("steam", steam, lambda p: p * 0.07, sub=3)
    puffs.append((q, random.uniform(-1, 1), random.uniform(-0.3, 0.3), random.random()))

# burst, leg, bucket
pop_burst = popcorn("burst", 23)
pop_leg = popcorn("leg", 37)
leg = mesh_obj("legm", white, lambda p: Vector((p.x * 0.17, p.y * 0.17, p.z * 0.6)))
leg.parent, leg.location, leg.rotation_euler = pop_leg, (-0.25, 0, -0.75), (0, -0.4, 0)

bucket = empty("bucket")
bpy.ops.mesh.primitive_cone_add(vertices=64, radius1=0.55, radius2=0.82, depth=1.1, location=(0, 0, -0.75))
c = bpy.context.object
c.data.materials.append(red)
c.parent = bucket
base = popcorn("base", 51)
for i in range(34):
    a_, r = random.uniform(0, 6.28), 0.68 * math.sqrt(random.random())
    o = empty("p")
    o.parent = bucket
    o.location = (r * math.cos(a_), r * math.sin(a_), -0.1 + (0.68 - r) * 0.75 + random.uniform(-0.05, 0.08))
    o.scale = (0.3, 0.3, 0.3)
    o.rotation_euler = [random.uniform(0, 6.28) for _ in range(3)]
    for ch in base.children:
        n = ch.copy()  # shares mesh data
        S.collection.objects.link(n)
        n.parent = o
for ch in base.children:
    bpy.data.objects.remove(ch)

# soft background: blurred warm popcorn far behind
glow = flat_material("glow", (0.55, 0.22, 0.04))
for i in range(30):
    o = mesh_obj("bg", glow, lambda p: p * random.uniform(0.04, 0.05), sub=2)
    o.location = (random.uniform(-3, 3), random.uniform(5, 9), random.uniform(-3.5, 4))

def tree(o):
    yield o
    for ch in o.children:
        yield from tree(ch)

# visible groups per shot: (start, end, [objects], cam_dist_start, cam_dist_end)
shots = [
    (0, 5.86, [k_hero], 8.5, 6.5),
    (5.86, 10.54, [pop_jump], 9.0, 8.0),
    (10.54, 13.69, [k_hero], 7.5, 4.0),
    (13.69, 19.04, [cut], 7.5, 6.3),
    (19.04, 36.4, [k_pan, plate] + [q[0] for q in puffs], 9.0, 6.5),
    (36.4, 42.74, [pop_burst], 7.0, 9.0),
    (42.74, 49.51, [pop_leg], 9.0, 8.0),
    (49.51, END, [bucket], 10.5, 8.5),
]

cam = camera(fstop=0.3)
cam.animation_data_clear()
cam.data.animation_data_clear()

caps = [
    (0, 2.6, "Jo popcorn tum\nkha rahe ho..."),
    (2.6, 5.86, "uska har daana\nek chhota BOMB\ntha!"),
    (5.86, 8.02, "Aur ye uchhalta\nkyun hai?"),
    (8.02, 10.54, "Jawab sunkar\nchaunk jaoge"),
    (10.54, 11.97, "Bas 10 second do"),
    (11.97, 13.69, "Pehle bomb ke\nandar chalte hain"),
    (13.69, 16.39, "Bahar ek\nsakht chhilka"),
    (16.39, 19.04, "Andar starch\naur thoda paani"),
    (19.04, 21.82, "Garm karte hi\npaani BHAAP"),
    (21.82, 24.65, "Par bhaap ko\nraasta nahi"),
    (24.65, 26.59, "Pressure\nbadhta jata hai"),
    (26.59, 29.10, "Car ke tyre se\nbhi kai guna!"),
    (29.10, 32.11, "Starch ban jata\nhai GEL"),
    (32.11, 36.4, "Lagbhag\n180 degree par..."),
    (36.4, 38.41, "chhilka\nPHAT jata hai!"),
    (38.41, 41.42, "Gel phoolta hai,\nthanda hota hai"),
    (41.42, 42.74, "Ab asli baat"),
    (42.74, 46.68, "Pehle starch ki\nek TAANG nikalti"),
    (46.68, 49.51, "usi se dhakka\nmaarkar KOODTA hai"),
    (49.51, END, "Us dost ko bhejo\njo movie se pehle\nsab kha jata hai"),
]
captions(cam, caps)
texts = [o for o in S.collection.objects if o.type == "FONT"]
base_loc = {o: o.location.copy() for o in texts}
for o in texts:
    o.visible_shadow = False

groups = []
for sh in shots:
    for root in sh[2]:
        groups.extend(tree(root))
groups = list(dict.fromkeys(groups))

def ease(x):
    x = min(1, max(0, x))
    return x * x * (3 - 2 * x)

for f in range(1, S.frame_end + 1):
    t = (f - 1) / FPS
    a_, b_, roots, d0, d1 = next((s for s in shots if s[0] <= t < s[1]), shots[-1])
    u = (t - a_) / (b_ - a_)
    vis = {o for r in roots for o in tree(r)}
    for o in groups:
        o.hide_render = o not in vis
        o.keyframe_insert("hide_render", frame=f)

    dist = d0 + (d1 - d0) * ease(u)
    cam.location = (0, -dist, dist * 0.16)
    look_at(cam, (0, 0, -0.6))
    cam.data.dof.focus_distance = (Vector((0, 0, -0.6)) - cam.location).length - 0.4
    cam.keyframe_insert("location", frame=f)
    cam.keyframe_insert("rotation_euler", frame=f)
    cam.data.dof.keyframe_insert("focus_distance", frame=f)
    # keep captions on the focus plane so they stay sharp
    k = cam.data.dof.focus_distance / 0.3
    for o in texts:
        o.location, o.scale = base_loc[o] * k, (k, k, k)
        o.keyframe_insert("location", frame=f)
        o.keyframe_insert("scale", frame=f)

    k_hero.location = (0.02 * math.sin(t * 47) * (t < 5.86), 0, 0.1)
    k_hero.rotation_euler = (0, 0.12 * math.sin(t * 2), 0.35 * math.sin(t * 0.9))
    k_hero.keyframe_insert("location", frame=f)
    k_hero.keyframe_insert("rotation_euler", frame=f)

    hop = abs(math.sin((t - 5.86) * 3.2))
    pop_jump.location = (0, 0, -0.5 + 0.6 * hop)
    pop_jump.rotation_euler = (t * 1.3, t * 0.8, t)
    pop_jump.keyframe_insert("location", frame=f)
    pop_jump.keyframe_insert("rotation_euler", frame=f)

    cut.rotation_euler = (0, 0, 0.3 * math.sin(t * 0.8))
    cut.scale = (1.15, 1.15, 1.15)
    cut.keyframe_insert("rotation_euler", frame=f)
    cut.keyframe_insert("scale", frame=f)

    heat = min(1, max(0, (t - 19.04) / 17))
    k_pan.location = (0.05 * heat * math.sin(t * 55), 0, -0.15 + 0.03 * heat * abs(math.sin(t * 39)))
    sw = 1 + 0.18 * heat
    k_pan.scale = (sw, sw * (1 + 0.15 * heat), 1 + 0.04 * heat)
    k_pan.keyframe_insert("location", frame=f)
    k_pan.keyframe_insert("scale", frame=f)
    for q, x, y, ph in puffs:
        life = (t * 0.7 + ph) % 1
        q.location = (x * (0.6 + 0.5 * life), y, -0.8 + 2.3 * life)
        s = heat * math.sin(math.pi * life)
        q.scale = (s, s, s)
        q.keyframe_insert("location", frame=f)
        q.keyframe_insert("scale", frame=f)

    g = 0.35 + 0.75 * ease((t - 36.4) / 0.35)
    pop_burst.scale = (g, g, g)
    pop_burst.rotation_euler = (0.2, 0.1 * math.sin(t), t * 0.5)
    pop_burst.location = (0, 0, 0.1)
    pop_burst.keyframe_insert("scale", frame=f)
    pop_burst.keyframe_insert("rotation_euler", frame=f)
    pop_burst.keyframe_insert("location", frame=f)

    j = ease((t - 46.68) / 1.0)
    pop_leg.location = (0.35 * j, 0, 0.15 + 0.7 * math.sin(math.pi * min(1, j * 0.8)))
    pop_leg.rotation_euler = (0, 0.9 * j, 0)
    pop_leg.keyframe_insert("location", frame=f)
    pop_leg.keyframe_insert("rotation_euler", frame=f)

    bucket.rotation_euler = (0, 0, 0.25 * (t - 49.51))
    bucket.keyframe_insert("rotation_euler", frame=f)

render()
