import bpy, sys, math, os, random
from mathutils import Vector, Matrix, Euler
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from common import setup, material, render

random.seed(7)
S = setup(46.84, samples=20)
S.render.use_persistent_data = True
S.cycles.max_bounces = 4
S.cycles.transparent_max_bounces = 8
PI = math.pi

def link(o):
    S.collection.objects.link(o)
    return o

def mesh(verts, faces, mat, parent=None, loc=(0, 0, 0), smooth=False):
    me = bpy.data.meshes.new("m")
    me.from_pydata([tuple(v) for v in verts], [], faces)
    me.update()
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    me.materials.append(mat)
    o = link(bpy.data.objects.new("o", me))
    o.parent, o.location = parent, loc
    return o

def empty(parent=None, loc=(0, 0, 0)):
    o = link(bpy.data.objects.new("e", None))
    o.parent, o.location = parent, loc
    return o

BOXF = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]

def box(sx, sy, sz, mat, parent=None, loc=(0, 0, 0), off=(0, 0, 0)):
    v = [(off[0] + x * sx / 2, off[1] + y * sy / 2, off[2] + z * sz / 2) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
    return mesh(v, BOXF, mat, parent, loc)

def lathe(prof, mat, parent=None, loc=(0, 0, 0), seg=28, axis="y"):
    v, f = [], []
    for a, r in prof:
        for i in range(seg):
            c, s = r * math.cos(2 * PI * i / seg), r * math.sin(2 * PI * i / seg)
            v.append((c, a, s) if axis == "y" else (a, c, s))
    for j in range(len(prof) - 1):
        for i in range(seg):
            p, q = j * seg + i, j * seg + (i + 1) % seg
            f.append((p, q, q + seg, p + seg))
    f.append(tuple(range(seg)))
    f.append(tuple(range((len(prof) - 1) * seg, len(prof) * seg))[::-1])
    return mesh(v, f, mat, parent, loc, smooth=True)

def emit(color, strength=1.0):
    m = bpy.data.materials.new("e")
    m.use_nodes = True
    nt = m.node_tree
    e = nt.nodes.new("ShaderNodeEmission")
    e.inputs["Color"].default_value = (*color, 1)
    e.inputs["Strength"].default_value = strength
    nt.links.new(e.outputs[0], nt.nodes["Material Output"].inputs[0])
    return m

def noisy(c1, c2, scale, rough=0.5, stretch=(1, 1, 1), bump=0.3, metal=0.0):
    m = material("n", c1, rough)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Metallic"].default_value = metal
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = stretch
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = scale
    n.inputs["Detail"].default_value = 5
    r = nt.nodes.new("ShaderNodeValToRGB")
    r.color_ramp.elements[0].position, r.color_ramp.elements[1].position = 0.38, 0.62
    r.color_ramp.elements[0].color, r.color_ramp.elements[1].color = (*c1, 1), (*c2, 1)
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = bump
    bp.inputs["Distance"].default_value = 0.05
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs[0], n.inputs["Vector"])
    nt.links.new(n.outputs["Fac"], r.inputs["Fac"])
    nt.links.new(r.outputs[0], b.inputs["Base Color"])
    nt.links.new(n.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs[0], b.inputs["Normal"])
    return m

WOOD = noisy((0.55, 0.27, 0.08), (0.26, 0.10, 0.03), 4, 0.45, (1, 9, 9))
ALU = noisy((0.72, 0.74, 0.78), (0.5, 0.53, 0.58), 9, 0.3, (1, 4, 1), 0.15, 0.85)
RED = noisy((0.62, 0.02, 0.01), (0.45, 0.01, 0.01), 6, 0.3)
DARK = material("dark", (0.02, 0.02, 0.022), 0.6)
HUB = material("hub", (0.6, 0.6, 0.62), 0.3)
GRASS = noisy((0.10, 0.30, 0.02), (0.20, 0.42, 0.04), 3, 0.7)
FIELD = noisy((0.07, 0.20, 0.02), (0.33, 0.30, 0.09), 0.06, 0.9)
LEAF = noisy((0.02, 0.10, 0.015), (0.06, 0.20, 0.03), 8, 0.8, (1, 1, 1), 1.0)
ROAD = noisy((0.055, 0.058, 0.065), (0.085, 0.087, 0.095), 14, 0.8)
PAINT = material("paint", (0.75, 0.75, 0.7), 0.6)
DUST = material("dust", (0.45, 0.33, 0.18), 1.0)
WHITE = emit((1, 1, 1))
YEL = emit((1, 0.72, 0.0))
BOXM = emit((0.006, 0.008, 0.012))
GREY = emit((0.55, 0.57, 0.6))
CYAN = emit((0.05, 0.65, 1.0), 1.3)
ORANGE = emit((1, 0.3, 0.0), 1.3)

# ---------- sky and sun ----------
W = S.world.node_tree
bg = W.nodes["Background"]
tc = W.nodes.new("ShaderNodeTexCoord")
mp = W.nodes.new("ShaderNodeMapping")
mp.inputs["Scale"].default_value = (1, 1, 2.6)
nz = W.nodes.new("ShaderNodeTexNoise")
nz.inputs["Scale"].default_value = 2.6
nz.inputs["Detail"].default_value = 9
nz.inputs["Roughness"].default_value = 0.65
cr = W.nodes.new("ShaderNodeValToRGB")
cr.color_ramp.elements[0].position, cr.color_ramp.elements[1].position = 0.5, 0.68
sep = W.nodes.new("ShaderNodeSeparateXYZ")
gr = W.nodes.new("ShaderNodeValToRGB")
gr.color_ramp.elements[0].position, gr.color_ramp.elements[1].position = 0.0, 0.45
gr.color_ramp.elements[0].color = (0.55, 0.68, 0.78, 1)
gr.color_ramp.elements[1].color = (0.03, 0.15, 0.52, 1)
mix = W.nodes.new("ShaderNodeMixRGB")
mix.inputs["Color2"].default_value = (0.95, 0.96, 1.0, 1)
W.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
W.links.new(mp.outputs[0], nz.inputs["Vector"])
W.links.new(nz.outputs["Fac"], cr.inputs["Fac"])
W.links.new(tc.outputs["Generated"], sep.inputs[0])
W.links.new(sep.outputs["Z"], gr.inputs["Fac"])
W.links.new(cr.outputs[0], mix.inputs["Fac"])
W.links.new(gr.outputs[0], mix.inputs["Color1"])
W.links.new(mix.outputs[0], bg.inputs["Color"])

sun_d = bpy.data.lights.new("sun", "SUN")
sun_d.energy, sun_d.color, sun_d.angle = 3.6, (1.0, 0.93, 0.82), 0.03
sun = link(bpy.data.objects.new("sun", sun_d))
sun.rotation_euler = (math.radians(42), math.radians(30), 0)

# ---------- ground ----------
G = empty()
SC = empty(G)
mesh([(-300, -300, -0.02), (300, -300, -0.02), (300, 300, -0.02), (-300, 300, -0.02)], [(0, 1, 2, 3)], FIELD, G)

def clump():
    v, f = [], []
    for i in range(9):
        x, y, h, a = random.uniform(-.2, .2), random.uniform(-.2, .2), random.uniform(.12, .3), random.uniform(0, PI)
        dx, dy = .016 * math.cos(a), .016 * math.sin(a)
        n = len(v)
        v += [(x - dx, y - dy, 0), (x + dx, y + dy, 0), (x + random.uniform(-.08, .08), y + random.uniform(-.08, .08), h)]
        f.append((n, n + 1, n + 2))
    me = bpy.data.meshes.new("clump")
    me.from_pydata(v, [], f)
    me.materials.append(GRASS)
    return me

CL = [clump() for _ in range(4)]
MID, RUN = [], []
tile = [(random.uniform(-11, 11), random.uniform(0, 8), random.uniform(.8, 1.4), random.randrange(4)) for _ in range(650)]
for k in range(-2, 4):
    for x, y, s, c in tile:
        o = link(bpy.data.objects.new("g", CL[c]))
        o.parent, o.location, o.scale = SC, (x, y + 8 * k, 0), (s, s, s)
        if abs(x) < 2.7:
            MID.append(o)

def ico(r, mat, parent=None, loc=(0, 0, 0)):
    p = [(-r * math.cos(a), r * math.sin(a)) for a in [PI * i / 6 for i in range(7)]]
    p[0], p[-1] = (-r, 0.001), (r, 0.001)
    return lathe(p, mat, parent, loc, seg=12)

trees = [(random.choice((-1, 1)) * random.uniform(13, 40), random.uniform(0, 16), random.uniform(.8, 1.8)) for _ in range(14)]
for k in range(-2, 5):
    for x, y, r in trees:
        ico(r, LEAF, SC, (x, y + 16 * k - 16, r * .8))
for i in range(90):
    a, d = random.uniform(0, 2 * PI), random.uniform(65, 160)
    ico(random.uniform(1.5, 4), LEAF, G, (d * math.cos(a), d * math.sin(a), 1))

RUN.append(box(5.4, 200, 0.02, ROAD, G, (0, 0, 0.0)))
for i in range(-20, 30):
    RUN.append(box(0.16, 2.0, 0.02, PAINT, SC, (0, i * 4, 0.02)))
for x in (-2.4, 2.4):
    RUN.append(box(0.1, 200, 0.02, PAINT, G, (x, 0, 0.02)))

# ---------- the plane we build (nose = +Y) ----------
P = empty()
NU, NV = 28, 10

def wing_co(c, tilt, dih, taper):
    co = []
    for top in (1, 0):
        for j in range(NV + 1):
            v = j / NV
            for i in range(NU + 1):
                x = -2.1 + 4.2 * i / NU
                chord = 0.9 * (1 - taper * (abs(x) / 2.1) ** 2 * 0.3)
                y = -chord / 2 + chord * v
                th = 0.07 * (1 - taper) + taper * 0.11 * math.sqrt(max(0, math.sin(PI * min(.98, max(.02, v)))))
                z = c * math.sin(PI * v) + tilt * y + dih * abs(x) + (th if top else 0)
                co.append((x, y, z))
    return co

def wing_faces():
    f, n = [], (NV + 1) * (NU + 1)
    idx = lambda t, j, i: t * n + j * (NU + 1) + i
    for t in (0, 1):
        for j in range(NV):
            for i in range(NU):
                q = (idx(t, j, i), idx(t, j, i + 1), idx(t, j + 1, i + 1), idx(t, j + 1, i))
                f.append(q if t == 0 else q[::-1])
    for i in range(NU):
        f.append((idx(1, 0, i), idx(1, 0, i + 1), idx(0, 0, i + 1), idx(0, 0, i)))
        f.append((idx(0, NV, i), idx(0, NV, i + 1), idx(1, NV, i + 1), idx(1, NV, i)))
    for j in range(NV):
        f.append((idx(0, j, 0), idx(0, j + 1, 0), idx(1, j + 1, 0), idx(1, j, 0)))
        f.append((idx(1, j, NU), idx(1, j + 1, NU), idx(0, j + 1, NU), idx(0, j, NU)))
    return f

wing = mesh(wing_co(0, 0, 0, 0), wing_faces(), WOOD, P, (0, 0.25, 0.08))
body = lathe([(-1.85, .04), (-1.4, .12), (-.7, .21), (0, .29), (.7, .3), (1.1, .27), (1.3, .22)], WOOD, P, (0, 0, -0.16))
stab = box(1.5, 0.36, 0.05, WOOD, P, (0, -1.52, -0.08))
elev = box(1.5, 0.24, 0.045, WOOD, P, (0, -1.71, -0.08), (0, -0.12, 0))

def prism(pts, th, mat, parent, loc):
    n = len(pts)
    v = [(-th / 2, y, z) for y, z in pts] + [(th / 2, y, z) for y, z in pts]
    f = [tuple(range(n))[::-1], tuple(range(n, 2 * n))]
    f += [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]
    return mesh(v, f, mat, parent, loc)

fin = prism([(0, 0), (.45, 0), (.12, .62), (0, .66)], 0.05, WOOD, P, (0, -1.68, -0.06))
rudder = prism([(0, 0), (0, .66), (-.2, .56), (-.28, .2), (-.2, 0)], 0.05, WOOD, P, (0, -1.69, -0.06))
ails = [box(0.95, 0.22, 0.05, WOOD, P, (x, -0.2, 0.11), (0, -0.11, 0)) for x in (-1.45, 1.45)]
ANIMSURF = [elev, rudder] + ails
tanks = []
for x in (-.95, .95):
    tanks.append(box(0.8, 0.45, 0.04, DARK, P, (x, 0.25, 0.22)))
    tanks.append(box(0.72, 0.38, 0.05, ORANGE, P, (x, 0.25, 0.23)))

def wheel(x, y, z, r, parent):
    g = empty(parent, (x, y, z))
    lathe([(-.09, r * .7), (-.06, r), (.06, r), (.09, r * .7)], DARK, g, axis="x")
    lathe([(-.1, r * .45), (.1, r * .45)], HUB, g, axis="x")
    return g

gear = empty(P)
for x in (-.62, .62):
    wheel(x, 0.55, -0.75, 0.2, gear)
    st = box(0.06, 0.06, 0.62, DARK, gear, (x * .68, 0.55, -0.52))
    st.rotation_euler = (0, -0.62 if x > 0 else 0.62, 0)
wheel(0, -1.6, -0.34, 0.09, gear)

prop = empty(P, (0, 1.78, -0.16))
lathe([(-.1, .1), (.05, .09), (.18, .01)], HUB, prop)
for a in (0, PI):
    h = empty(prop)
    h.rotation_euler = (0, a, 0)
    bl = box(0.16, 0.03, 0.75, WOOD, h, (0, 0, 0.42))
    bl.rotation_euler = (0, 0, 0.35)

# ---------- downloaded models ----------
def load(fn, kind, size):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.abspath("assets/" + fn))
    new = [o for o in bpy.data.objects if o not in before]
    for o in new:
        o.animation_data_clear()
    bpy.context.view_layer.update()
    pts = []
    for o in new:
        if o.type == "MESH":
            step = max(1, len(o.data.vertices) // 4000)
            pts += [o.matrix_world @ o.data.vertices[i].co for i in range(0, len(o.data.vertices), step)]
    lo = [min(p[i] for p in pts) for i in range(3)]
    hi = [max(p[i] for p in pts) for i in range(3)]
    ext = [hi[i] - lo[i] for i in range(3)]
    ctr = Vector([(lo[i] + hi[i]) / 2 for i in range(3)])
    ang = 0.0
    if kind == "plane":
        sp = 0 if ext[0] >= ext[1] else 1
        ln = 1 - sp
        tips = [p[ln] for p in pts if abs(p[sp] - ctr[sp]) > 0.35 * ext[sp]]
        nose = 1 if sum(tips) / max(1, len(tips)) >= ctr[ln] else -1
        ang = (0 if nose > 0 else PI) if ln == 1 else (PI / 2 if nose > 0 else -PI / 2)
    elif kind == "engine":
        ang = PI / 2 if ext[0] < ext[1] else 0.0
    else:
        ax = 0 if ext[0] < ext[1] else 1
        feet = [p[ax] for p in pts if p[2] < lo[2] + 0.07 * ext[2]]
        mid = [p[ax] for p in pts if lo[2] + .4 * ext[2] < p[2] < lo[2] + .7 * ext[2]]
        front = 1 if sum(feet) / max(1, len(feet)) >= sum(mid) / max(1, len(mid)) else -1
        ang = (PI if front > 0 else 0) if ax == 1 else (-PI / 2 if front > 0 else PI / 2)
    k = size / max(ext)
    M = Matrix.Scale(k, 4) @ Matrix.Rotation(ang, 4, "Z") @ Matrix.Translation(-ctr)
    h = empty()
    for o in [o for o in new if o.parent not in new]:
        o.matrix_world = M @ o.matrix_world
        o.parent = h
    return h, new

eng, eng_o = load("engine.glb", "engine", 0.82)
eng.parent = P
hero, hero_o = load("plane.glb", "plane", 4.4)
pilot, pilot_o = load("pilot.glb", "pilot", 1.9)

# ---------- yellow outline ----------
OUT = bpy.data.materials.new("outline")
OUT.use_nodes = True
nt = OUT.node_tree
geo = nt.nodes.new("ShaderNodeNewGeometry")
tr = nt.nodes.new("ShaderNodeBsdfTransparent")
em = nt.nodes.new("ShaderNodeEmission")
em.inputs["Color"].default_value = (1, 0.8, 0, 1)
em.inputs["Strength"].default_value = 2.0
mx = nt.nodes.new("ShaderNodeMixShader")
nt.links.new(geo.outputs["Backfacing"], mx.inputs["Fac"])
nt.links.new(tr.outputs[0], mx.inputs[1])
nt.links.new(em.outputs[0], mx.inputs[2])
nt.links.new(mx.outputs[0], nt.nodes["Material Output"].inputs[0])

def outline(o):
    me = o.data.copy()
    normals = [tuple(v.normal) for v in o.data.vertices]
    for v, n in zip(me.vertices, normals):
        v.co += Vector(n) * 0.035
    me.materials.clear()
    me.materials.append(OUT)
    c = link(bpy.data.objects.new("hl", me))
    c.parent = o
    c.visible_shadow = False
    return c

HL = {"fin": outline(fin), "elev": outline(elev), "rudder": outline(rudder), "ailL": outline(ails[0]), "ailR": outline(ails[1])}

# ---------- arrows, dust, streaks ----------
def arrow(mat, curved=False):
    g = empty()
    if curved:
        n, v, f = 24, [], []
        for i in range(n + 1):
            a = -0.3 + 4.6 * i / n
            v += [(1.1 * math.cos(a), 0, 1.1 * math.sin(a)), (1.22 * math.cos(a), 0, 1.22 * math.sin(a))]
        f = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)]
        mesh(v, f, mat, g)
        a = 4.3
        c, s = math.cos(a), math.sin(a)
        mesh([(.95 * c, 0, .95 * s), (1.37 * c, 0, 1.37 * s), (1.16 * c - .34 * s, 0, 1.16 * s + .34 * c)], [(0, 1, 2)], mat, g)
    else:
        mesh([(-.06, 0, 0), (.06, 0, 0), (.06, 0, .55), (.2, 0, .55), (0, 0, .85), (-.2, 0, .55), (-.06, 0, .55)], [(0, 1, 2, 3, 4, 5, 6)], mat, g)
    return g

AR = [arrow(CYAN), arrow(CYAN), arrow(ORANGE, True), arrow(ORANGE)]
dust = []
for i in range(70):
    o = ico(random.uniform(.03, .11), DUST if i % 3 else WOOD)
    d = Vector((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(.1, 1)))
    dust.append((o, d))
motes = []
for i in range(40):
    o = ico(random.uniform(.008, .018), PAINT)
    motes.append((o, Vector((random.uniform(-4, 4), random.uniform(-4, 4), random.uniform(.2, 4)))))
streaks = [(box(.015, random.uniform(.8, 1.8), .015, WHITE), random.uniform(-3.5, 3.5), random.uniform(-.5, 3.5), random.random()) for _ in range(26)]

# ---------- cockpit set (far away) ----------
C = Vector((60, 0, 1.0))
CK = empty(None, C)
dash = noisy((0.015, 0.015, 0.018), (0.035, 0.03, 0.03), 20, 0.5)
box(3.0, 0.2, 1.25, dash, CK, (0, 0.2, -0.15))
box(3.1, 0.35, 0.16, noisy((0.2, 0.07, 0.02), (0.12, 0.04, 0.01), 30, 0.6), CK, (0, 0.1, 0.55))
needles = []
face = emit((0.02, 0.025, 0.03))
for x, z, r in [(-.55, .08, .24), (0, .15, .27), (.55, .08, .24), (-.3, -.4, .13), (.3, -.4, .13)]:
    g = empty(CK, (x, 0.08, z))
    lathe([(-.02, r + .04), (.02, r + .04)], HUB, g)
    lathe([(-.035, r), (.0, r)], face, g)
    for i in range(12):
        a = 2 * PI * i / 12
        box(.012, .005, .045, WHITE, g, (r * .8 * math.cos(a), -.04, r * .8 * math.sin(a))).rotation_euler = (0, PI / 2 - a, 0)
    nd = empty(g, (0, -.05, 0))
    box(.025, .005, r * .8, YEL, nd, off=(0, 0, r * .35))
    needles.append(nd)
stick = empty(CK, (0, -0.35, -0.95))
box(.07, .07, .75, HUB, stick, off=(0, 0, .37))
lathe([(-.09, .07), (.09, .07)], RED, stick, (0, 0, .76), axis="x")

# ---------- camera and screen graphics ----------
cam_d = bpy.data.cameras.new("cam")
cam_d.clip_start, cam_d.clip_end = 0.05, 1000
cam = link(bpy.data.objects.new("cam", cam_d))
S.camera = cam
UI = empty(cam, (0, 0, -0.5))

def text(body, size, mat, parent, loc=(0, 0, 0), key=None):
    c = bpy.data.curves.new("t", "FONT")
    c.body, c.size, c.align_x, c.align_y = body, size, "CENTER", "CENTER"
    c.offset = size * 0.022
    c.materials.append(mat)
    if key:
        c.materials.append(YEL)
        i = body.find(key)
        for j in range(i, i + len(key)) if i >= 0 else []:
            c.body_format[j].material_index = 1
    o = link(bpy.data.objects.new("t", c))
    o.parent, o.location = parent, loc
    o.visible_shadow = False
    return o

def pill(w, h, parent, z=-0.004):
    r, v = h * 0.25, []
    for cx, cy, a0 in [(w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, PI / 2), (-w / 2 + r, -h / 2 + r, PI), (w / 2 - r, -h / 2 + r, 3 * PI / 2)]:
        v += [(cx + r * math.cos(a0 + PI / 2 * i / 5), cy + r * math.sin(a0 + PI / 2 * i / 5), z) for i in range(6)]
    o = mesh(v, [tuple(range(len(v)))], BOXM, parent)
    o.visible_shadow = False
    return o

CAPS = [
 (0.0, 1.2, "Ye mamooli", "mamooli"), (1.2, 2.2, "lakdi ka takhta", "takhta"), (2.2, 3.4, "abhi UDEGA!", "UDEGA!"),
 (3.5, 3.9, "Lo,", None), (3.9, 5.3, "seedha zameen par!", "zameen"),
 (5.5, 6.8, "Par 10 second ruko", "10 second"), (7.16, 8.1, "yahi takhta", "takhta"), (8.1, 9.3, "hawai jahaz banega", "jahaz"),
 (9.52, 11.0, "Thoda ghumavdar banao", "ghumavdar"), (11.0, 12.6, "aage se upar jhukao", "upar"), (12.83, 14.0, "Ban gaya PANKH", "PANKH"),
 (14.3, 15.2, "Ab ye uthta hai", "uthta"), (15.36, 16.8, "par PALTI maarta hai", "PALTI"),
 (17.04, 18.0, "Beech me BODY", "BODY"), (18.0, 19.1, "peeche POONCH", "POONCH"),
 (19.36, 21.2, "FIN: naak seedhi", "FIN:"), (21.36, 22.6, "Uthe hue pankh", "pankh"), (22.6, 24.0, "khud sambhalenge", "khud"),
 (24.27, 26.0, "Par ye sirf FISAL raha", "FISAL"), (26.33, 27.0, "Aage ENGINE", "ENGINE"), (27.0, 27.9, "aur PROPELLER", "PROPELLER"),
 (28.11, 29.0, "Pankhon me PETROL", "PETROL"), (29.18, 30.6, "neeche 3 PAHIYE", "PAHIYE"),
 (30.89, 32.0, "Ab ASLI KHEL", "ASLI KHEL"), (32.31, 33.2, "Poonch ka ELEVATOR", "ELEVATOR"), (33.2, 34.3, "upar - neeche", "upar"),
 (34.44, 36.0, "AILERON se jhukna", "AILERON"), (36.16, 37.0, "pairon wale RUDDER se", "RUDDER"), (37.0, 38.1, "mudna", "mudna"),
 (38.22, 39.05, "SPEED pakdo", "SPEED"), (39.13, 40.3, "stick PEECHE kheencho", "PEECHE"), (40.44, 41.7, "aur UD GAYA!", "UD GAYA!"),
 (41.95, 43.7, "Par UTAROGE kaise?", "UTAROGE")]
caps = []
for a, b, body_, key in CAPS:
    g = empty(UI, (0, -0.55, 0))
    sz = 0.082 if len(body_) < 17 else 0.066
    pill(len(body_) * sz * 0.55 + 0.09, sz * 1.75, g)
    text(body_, sz, WHITE, g, key=key)
    caps.append((a, b, g, [g] + list(g.children)))

def card(lines, y):
    g = empty(UI, (0, y, 0))
    pill(1.0, 0.36, g)
    for body_, sz, mat, dy in lines:
        text(body_, sz, mat, g, (0, dy, 0))
    return g, [g] + list(g.children)

END, END_o = card([("Part 2 chahiye?", 0.075, WHITE, 0.08), ("Comment: LANDING", 0.092, YEL, -0.07)], -0.45)

# name, sub line, start, end, anchor in plane space, screen position
LABS = []
for title, sub, a, b, anc, pos in [
    ("TAKHTA", "bilkul flat", 5.6, 8.9, (0.9, 0.25, 0.2), (-.2, .55)),
    ("PANKH", "ghumavdar = lift", 12.6, 14.2, (1.0, 0.25, 0.25), (-.2, .58)),
    ("BODY", "sab isse juda", 17.5, 19.0, (0, 0.8, 0.1), (.24, .5)),
    ("FIN", "naak seedhi rakhe", 19.7, 21.2, (0, -1.5, 0.45), (-.22, .55)),
    ("UTHE PANKH", "khud seedha ho", 21.8, 24.0, (1.8, 0.25, 0.45), (-.2, .6)),
    ("ENGINE", "taakat deta hai", 26.5, 27.9, (0, 1.35, -0.1), (-.22, .55)),
    ("PETROL TANK", "dono pankhon me", 28.1, 29.1, (0.95, 0.25, 0.3), (-.18, .6)),
    ("PAHIYE", "takeoff ke liye", 29.3, 30.8, (0.62, 0.55, -0.75), (-.22, .45)),
    ("ELEVATOR", "upar aur neeche", 32.4, 34.3, (0.5, -1.85, -0.08), (-.2, .55)),
    ("AILERON", "ek upar, ek neeche", 34.5, 36.0, (1.45, -0.35, 0.15), (-.2, .58)),
    ("RUDDER", "daayen - baayen", 36.3, 38.0, (0, -1.85, 0.3), (.22, .55))]:
    g = empty(UI, (pos[0], pos[1], 0))
    pill(max(len(title) * .036, len(sub) * .024) + .07, .15, g)
    text(title, .058, WHITE, g, (0, .027, 0))
    text(sub, .038, GREY, g, (0, -.038, 0))
    ln = box(1, 0.005, 0.0005, WHITE, UI)
    dt = mesh([(.018 * math.cos(2 * PI * i / 16), .018 * math.sin(2 * PI * i / 16), 0) for i in range(16)], [tuple(range(16))], WHITE, UI)
    ln.visible_shadow = dt.visible_shadow = False
    LABS.append((a, b, anc, pos, g, [g] + list(g.children), ln, dt))

# ---------- animation ----------
def show(objs, v):
    for o in objs:
        o.hide_render = not v

def tree(o):
    return [o] + list(o.children_recursive)

def cl(x):
    return max(0.0, min(1.0, x))

def ease(t, a, b):
    x = cl((t - a) / (b - a))
    return x * x * (3 - 2 * x)

def lerp(a, b, k):
    return Vector(a).lerp(Vector(b), k)

def drop(t, a, start):
    k = cl((t - a) / 0.45)
    bounce = math.sin(cl((t - a - .45) / .35) * PI) * 0.08
    return Vector(start) * (1 - k * k) + Vector((0, 0, bounce))

# shot: start, cam from, cam to, target from, target to, lens
SHOTS = [
 (0.0, (0, 7, .9), (3, 7, 2.6), (0, 0, 1.6), (0, 0, 2.6), 36),
 (3.5, (6, -3, 2.2), (5, -1, 1.6), (0, 0, 1.6), (0, 1, .4), 36),
 (5.5, (4, 5, 4), (-3, 5, 3), (0, 0, .5), (0, 0, 1.2), 40),
 (9.5, (5, 3, 3.2), (6.5, .5, 2.2), (0, .2, 1.8), (0, .2, 1.9), 42),
 (14.3, (0, -9, 2.6), (1, -8, 3), (0, 0, 2.4), (0, 0, 2.6), 36),
 (17.0, (7, 5, 4), (7.5, 2, 3), (0, -.2, 2), (0, -.3, 2), 42),
 (19.36, (-6, -5, 3), (-5, -3.5, 2.6), (0, -1, 2.1), (0, -1.2, 2.2), 50),
 (21.36, (.4, 10, 2.4), (-.4, 8.5, 2.3), (0, 0, 2.1), (0, 0, 2.1), 40),
 (24.27, (7, 3, 1.6), (6, 5, 1.2), (0, 0, .6), (0, 0, .5), 40),
 (26.33, (3.6, 5.5, 2), (2.2, 4.2, 1.5), (0, 1.2, .8), (0, 1.4, .85), 50),
 (28.11, (.1, -2, 9.5), (.1, -1, 8), (0, 0, .9), (0, 0, .9), 46),
 (29.18, (6, 5, .9), (5, 4, .7), (0, 0, .6), (0, 0, .5), 42),
 (30.89, (6, 6, 2.5), (-6, 6, 3), (0, 0, .8), (0, 0, .9), 38),
 (32.31, (-4, -7, 3), (-3, -6, 2.4), (0, -1.4, 2), (0, -1.5, 2), 50),
 (34.44, (.5, -10, 4), (-.5, -9, 3.6), (0, 0, 2), (0, 0, 2), 38),
 (36.16, (.2, -6, 8), (.2, -5, 7), (0, -.8, 2), (0, -1, 2), 40),
 (38.22, (5, -6, 1.6), (4, -5, 1.3), (0, 0, .9), (0, .5, .9), 34),
 (39.13, C + Vector((.5, -3.4, .9)), C + Vector((.2, -2.8, .7)), C + Vector((0, 0, -.2)), C + Vector((0, 0, -.1)), 45),
 (40.44, (7, 6, .7), (6, 5, .5), (0, 0, 1), (0, 1, 3), 34),
 (41.95, (1.2, -7, 2.2), (1, -6, 2), (0, 0, 2), (0, 0, 2), 42),
 (43.85, (6.5, 8, 2.6), (4, 9.5, 3.4), (0, 0, 2.4), (0, 0, 2.6), 36),
]

def upd(scene, depsgraph=None):
    t = (scene.frame_current - 1) / 24
    i = max(j for j, s in enumerate(SHOTS) if s[0] <= t)
    t0, c0, c1, g0, g1, lens = SHOTS[i]
    t1 = SHOTS[i + 1][0] if i + 1 < len(SHOTS) else 46.84
    k = ease(t, t0, t1)
    punch = 1 + 0.16 * (1 - ease(t, t0, t0 + .25))
    pos, tgt = lerp(c0, c1, k), lerp(g0, g1, k)
    pos = tgt + (pos - tgt) * punch

    # plane pose, ground height, scroll
    loc, rot, alt, scroll = Vector((0, 0, 2.0)), Vector((0, 0, 0)), 0.0, 0.0
    cam_ber, tilt, dih, taper = 0.085, 0.09, 0.1, 1.0
    shake = 0.0
    if t < 3.5:
        cam_ber = tilt = dih = taper = 0
        loc = Vector((0, 0, 0.6 + 2.2 * ease(t, 0, 2.8)))
        rot = Vector((0.5 * math.sin(t * 5), t * 4.2, 0.3 * t))
        shake = .06 * (1 - ease(t, 0, .6))
    elif t < 5.5:
        cam_ber = tilt = dih = taper = 0
        f = cl((t - 3.5) / 1.0)
        loc = Vector((0, -1 + 2 * f, 3.0 - 2.93 * f * f))
        rot = Vector((-t * 7 * (1 - f), 0.15, 0.2))
        if t > 4.5:
            shake = .18 * math.exp(-(t - 4.5) * 5)
    elif t < 9.5:
        cam_ber = tilt = dih = taper = 0
        loc = Vector((0, 0, 0.1 + 1.6 * ease(t, 6.8, 8.4)))
        rot = Vector((0, 0.15 * (1 - ease(t, 6.8, 8)), 0.2 + 2 * PI * ease(t, 7.2, 9.4)))
    elif t < 14.3:
        cam_ber = 0.14 * ease(t, 9.6, 10.9)
        tilt = 0.18 * ease(t, 11.0, 12.3)
        dih = 0
        taper = ease(t, 9.8, 11.2)
        loc.z = 1.8 + .06 * math.sin(t * 4) + .35 * ease(t, 12.8, 13.8)
    elif t < 17.0:
        dih = 0
        loc.z = 1.8 + 1.0 * ease(t, 14.3, 15.3) - .6 * ease(t, 15.8, 16.9)
        rot = Vector((2 * PI * ease(t, 15.3, 16.9), .1 * math.sin(t * 6), 0))
        scroll = t * 3
        alt = 2.5
    elif t < 24.27:
        dih = 0.16 * ease(t, 21.4, 22.1)
        alt, scroll = 4.0, t * 4
        loc.z = 2.0 + .07 * math.sin(t * 5)
        if t > 22.3:
            rot.y = 0.6 * math.sin((t - 22.3) * 6.5) * math.exp(-(t - 22.3) * 2.2)
    elif t < 26.33:
        v = t - 24.27
        loc.z = 0.62 + .03 * math.sin(t * 30) * (1 - cl(v / 2))
        rot = Vector((-.03, .04 * math.sin(t * 17), .12 * math.sin(v * 3)))
        scroll = 7 * v - 1.6 * v * v
        shake = .03
    else:
        loc.z = 0.95
        if 32.31 <= t < 38.22:
            alt, loc.z, scroll = 6.0, 2.0, t * 5
        if 32.31 <= t < 34.44:
            rot.x = .22 * math.sin((t - 32.31) * 3.6)
        if 34.44 <= t < 36.16:
            rot.y = .45 * math.sin((t - 34.44) * 4.2)
        if 36.16 <= t < 38.22:
            rot.z = .38 * math.sin((t - 36.16) * 3.6)
        if 38.22 <= t < 39.13:
            scroll, shake = (t - 38.22) * 24, .035
    if t >= 40.44:
        if t < 41.95:
            rise = ease(t, 40.5, 41.9)
            loc, rot = Vector((0, 0, 0.9 + 2.8 * rise)), Vector((.25 * rise, 0, 0))
            scroll = (t - 40.44) * 18
        elif t < 43.85:
            d = ease(t, 42.0, 43.8)
            loc, rot = Vector((.6, 2.5, 3.6 - 1.0 * d)), Vector((-.3 - .15 * math.sin(t * 9), .25 * math.sin(t * 7), 0))
            alt, scroll, shake = 3.0 - 2.4 * d, t * 12, .03
        else:
            loc = Vector((0, 0, 2.5 + .15 * math.sin(t * 2.5)))
            rot = Vector((.08, .14 * math.sin(t * 1.7), 0))
            alt, scroll = 7.0, t * 6

    P.location, P.rotation_euler = loc, rot
    hero.location, hero.rotation_euler = loc, rot
    G.location = (0, 0, -alt)
    SC.location = (0, -(scroll % 16), 0)
    wing.data.vertices.foreach_set("co", [x for v in wing_co(cam_ber, tilt, dih, taper) for x in v])
    wing.data.update()

    # which parts exist yet
    flying = t >= 40.44
    preview = 8.35 <= t < 9.5
    mine = not flying and not preview and (t < 39.13 or t >= 45)
    mine = mine and t < 40.44
    show([wing], mine)
    for o, start, frm in [(body, 17.05, (0, 4, 0)), (stab, 17.9, (0, -3, 1)), (elev, 17.9, (0, -3, 1)), (fin, 19.4, (0, 0, 2.5)), (rudder, 19.4, (0, 0, 2.5))]:
        show(tree(o), mine and t >= start)
    body.location = Vector((0, 0, -.16)) + drop(t, 17.05, (0, 4, 0))
    stab.location = Vector((0, -1.52, -.08)) + drop(t, 17.9, (0, -3, 1))
    elev.location = Vector((0, -1.71, -.08)) + drop(t, 17.9, (0, -3, 1))
    fin.location = Vector((0, -1.68, -.06)) + drop(t, 19.4, (0, 0, 2.5))
    rudder.location = Vector((0, -1.69, -.06)) + drop(t, 19.4, (0, 0, 2.5))
    for o in ails:
        show(tree(o), mine and t >= 30.9)
    elev.rotation_euler = (.6 * math.sin((t - 32.31) * 7) if 32.31 <= t < 34.44 else 0, 0, 0)
    ail = .6 * math.sin((t - 34.44) * 4.2) if 34.44 <= t < 36.16 else 0
    ails[0].rotation_euler, ails[1].rotation_euler = (ail, 0, 0), (-ail, 0, 0)
    rudder.rotation_euler = (0, 0, .65 * math.sin((t - 36.16) * 3.6) if 36.16 <= t < 38.22 else 0)
    metal = t >= 31.3
    for o in [wing, body, stab, fin]:
        o.data.materials[0] = ALU if metal else WOOD
    for o in ANIMSURF:
        o.data.materials[0] = RED if metal else WOOD

    show(eng_o, mine and t >= 26.35)
    eng.location = Vector((0, 1.42, -.16)) + drop(t, 26.35, (0, 3, .8))
    show(tree(prop), mine and t >= 27.0)
    prop.location = Vector((0, 1.82, -.16)) + drop(t, 27.0, (0, 2.5, 0))
    prop.rotation_euler = (0, t * 31, 0)
    fill = ease(t, 28.15, 28.9)
    for n, o in enumerate(tanks):
        show([o], mine and 28.11 <= t < 29.18)
        if n % 2:
            o.scale = (max(.02, fill), 1, 1)
    show(tree(gear), mine and t >= 29.2)
    gear.location = drop(t, 29.2, (0, 0, -1.2)) if t < 30.2 else (0, 0, 0)

    show(hero_o, flying or preview)
    if preview:
        hero.location, hero.rotation_euler = Vector((0, 0, 1.7)), Vector((0, 0, 3 * (t - 8.35)))
    show(pilot_o, 41.95 <= t < 43.85)
    pilot.location = (-.55, -2.6, 1.15 + .03 * math.sin(t * 6))
    pilot.rotation_euler = (0, 0, .25 * math.sin(t * 2.2))
    show(tree(CK), 39.13 <= t < 40.44)
    stick.rotation_euler = (.55 * ease(t, 39.2, 39.9), 0, 0)
    for n, nd in enumerate(needles):
        nd.rotation_euler = (0, -1.8 + (2.6 + n * .4) * ease(t, 39.1, 40.4) + .05 * math.sin(t * 25 + n), 0)

    runway = 24.27 <= t < 32.31 or 38.22 <= t < 43.85
    show(RUN, runway)
    show(MID, not runway)

    # outlines and spotlight
    show([HL["fin"]], mine and 19.8 <= t < 21.3)
    show([HL["elev"]], mine and 32.31 <= t < 34.44)
    show([HL["ailL"], HL["ailR"]], mine and 34.44 <= t < 36.16)
    show([HL["rudder"]], mine and 36.16 <= t < 38.22)
    dim = 1.0 if not (19.8 <= t < 21.3 or 32.31 <= t < 34.44) else 0.4
    sun_d.energy = 3.6 * dim
    bg.inputs["Strength"].default_value = 0.85 * dim

    # arrows
    for a in AR:
        show(tree(a), False)
    def put(n, p, r=(0, 0, 0), s=1.0):
        show(tree(AR[n]), True)
        AR[n].location, AR[n].rotation_euler, AR[n].scale = p, r, (s, s, s)
    bob = .12 * math.sin(t * 8)
    if 12.83 <= t < 14.3:
        put(0, loc + Vector((-1, .2, .4 + bob)), (0, 0, 1.2))
        put(1, loc + Vector((.6, .2, .4 + bob)), (0, 0, 1.2))
    if 15.3 <= t < 17.0:
        put(2, loc + Vector((0, 0, 0)), (0, 0, PI / 2), 1.3)
    if 24.5 <= t < 26.3:
        put(3, loc + Vector((0, 1.4, .8)), (-PI / 2, 0, 0), 1.3)
    if 32.31 <= t < 34.44:
        up = math.cos((t - 32.31) * 3.6) > 0
        put(0, loc + Vector((.9, -1.8, .2 if up else -.2)), (0 if up else PI, 0, 0), .8)
    if 34.44 <= t < 36.16:
        up = math.sin((t - 34.44) * 4.2) > 0
        put(0, loc + Vector((-1.6, -.3, .3)), (0 if up else PI, 0, 0), .8)
        put(1, loc + Vector((1.6, -.3, .3)), (PI if up else 0, 0, 0), .8)

    # dust burst, floating motes, speed streaks
    burst = None
    for bt, bp in [(4.5, (0, 1, .1)), (17.5, (0, 0, 2)), (26.8, (0, 1.4, .8)), (29.65, (0, .5, .1)), (31.3, (0, 0, 1))]:
        if 0 <= t - bt < 0.9:
            burst = (t - bt, Vector(bp))
    if 24.27 <= t < 26.0:
        burst = ((t * 1.6) % 0.6, Vector((0, -.6, .1)))
    for o, d in dust:
        show([o], burst is not None)
        if burst:
            a, p = burst
            o.location = p + d * (a * 3.2) + Vector((0, 0, -3.0 * a * a))
            s = max(.05, 1 - a / .9)
            o.scale = (s, s, s)
    for n, (o, p) in enumerate(motes):
        show([o], t < 39.13)
        o.location = p + Vector((math.sin(t + n) * .25, math.cos(t * .7 + n) * .25, math.sin(t * 1.3 + n) * .2))
    fast = 38.22 <= t < 39.13 or 40.44 <= t < 41.95
    for o, x, z, ph in streaks:
        show([o], fast)
        o.location = (x, 8 - ((t * 20 + ph * 16) % 16), z)

    # camera
    if shake:
        pos = pos + Vector((math.sin(t * 71), math.sin(t * 53), math.sin(t * 89))) * shake
    q = (tgt - pos).to_track_quat("-Z", "Y")
    cam.location, cam.rotation_euler, cam_d.lens = pos, q.to_euler(), lens
    half = 0.5 * 18 / lens
    UI.scale = (half, half, half)

    # captions, labels, end card
    for a, b, g, objs in caps:
        show(objs, a <= t < b)
        s = 0.75 + 0.25 * ease(t, a, a + .12) + 0.08 * math.sin(cl((t - a) / .25) * PI)
        g.scale = (s, s, s)
    M = Euler(rot).to_matrix()
    for a, b, anc, sp, g, objs, ln, dt in LABS:
        on = a <= t < b
        show(objs + [ln, dt], on)
        if on:
            v = q.inverted() @ (loc + M @ Vector(anc) - pos)
            if v.z > -0.1:
                show([ln, dt], False)
                continue
            x, y = (v.x / -v.z) * lens / 18, (v.y / -v.z) * lens / 18
            start = Vector((sp[0], sp[1] - .08, 0))
            d = Vector((x, y, 0)) - start
            ln.location = start + d / 2 + Vector((0, 0, -.002))
            ln.rotation_euler = (0, 0, math.atan2(d.y, d.x))
            ln.scale = (max(.001, d.length), 1, 1)
            dt.location = (x, y, 0)
    show(END_o, t >= 43.85)
    s = max(.05, ease(t, 43.85, 44.2))
    END.scale = (s, s, s)

bpy.app.handlers.frame_change_pre.append(upd)
render()
