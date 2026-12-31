import bpy, sys, math, os, random
import numpy as np
from mathutils import Vector, Matrix, Euler

# Reuse the set, plane and helpers of part 1, so the plane keeps one design
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "airplane.py")).read().split("\nCAPS = [")[0]
src = src.replace("setup(46.84, samples=20)", "setup(57.81, samples=20)")
exec(src, globals())

# small helpers (same as part 1)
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

DUR = 57.81
S.render.use_motion_blur = True
S.render.motion_blur_shutter = 0.5
cam_d.dof.use_dof = True

# ---------- one look for the whole video ----------
wing.data.vertices.foreach_set("co", [x for v in wing_co(.085, .09, .16, 1.0) for x in v])
wing.data.update()
for o in [wing, body, stab, fin]:
    o.data.materials[0] = ALU
for o in ANIMSURF:
    o.data.materials[0] = RED
for o, x in zip(ails, (-1.45, 1.45)):
    o.location = (x, -0.2, 0.27)
flaps = [box(0.85, 0.24, 0.05, RED, P, (x, -0.2, 0.14), (0, -0.12, 0)) for x in (-0.52, 0.52)]
HLF = [outline(f) for f in flaps]
brakes = [lathe([(-.13, .11), (.13, .11)], ORANGE, gear, (x, .55, -.75), axis="x") for x in (-.62, .62)]

# throttle lever in the cockpit
box(.18, .16, .1, DARK, CK, (-.72, -.35, -.8))
lever = empty(CK, (-.72, -.35, -.75))
box(.06, .06, .5, HUB, lever, off=(0, 0, .25))
lathe([(-.08, .09), (.08, .09)], DARK, lever, (0, 0, .52), axis="x")

# runway end barrier
barrier = empty(G)
for i in range(9):
    box(.5, .18, .34, RED if i % 2 else PAINT, barrier, (-2.2 + i * .55, 0, .5))
    box(.08, .1, .35, DARK, barrier, (-2.2 + i * .55, 0, .17))

air = [box(.02, .2, .02, CYAN) for i in range(24)]
bad = [box(.05, .11, .05, ORANGE) for i in range(16)]

# ---------- overlay scene: captions stay sharp ----------
O = bpy.data.scenes.new("ui")
O.render.engine = "CYCLES"
O.cycles.samples = 8
O.cycles.use_denoising = False
O.render.resolution_x, O.render.resolution_y = 1080, 1920
O.render.film_transparent = True
O.view_settings.view_transform = "Standard"
O.render.image_settings.color_mode = "RGBA"
ocam_d = bpy.data.cameras.new("ocam")
ocam_d.lens = 36
ocam_d.clip_start = 0.05
ocam = bpy.data.objects.new("ocam", ocam_d)
O.collection.objects.link(ocam)
O.camera = ocam
UI.parent = None
UI.location = (0, 0, -0.5)
UI.scale = (.25, .25, .25)

REDE = emit((1, 0.03, 0.02))
GRN = emit((0.05, 0.9, 0.15))

CAPS = [(0, .9, "SUN BE KUTTE!", "KUTTE!"), (1.13, 1.9, "pure din", None), (1.9, 2.6, "SHORTS dekhta hai!", "SHORTS"),
 (2.97, 3.4, "RUK!", "RUK!"), (3.54, 4.9, "LAND karna sikhata hu", "LAND"), (5.29, 6.6, "chupchap baith, SIKH", "SIKH"),
 (6.97, 8.75, "hawa me LIFT se", "LIFT"), (9.11, 10.7, "lift aati SPEED se", "SPEED"), (11.12, 12.6, "speed DHEERE kam kar", "DHEERE"),
 (13.13, 13.85, "ABE GADHE!", "GADHE!"), (14.13, 15.2, "dheere bola tha", "dheere"), (15.43, 16.3, "ENGINE band kar diya?", "ENGINE"),
 (16.58, 17.8, "runway tak KAUN kheechega?", "KAUN"), (18.11, 18.8, "CHALU KAR!", "CHALU"),
 (18.85, 20.0, "zyada DHEEMA hua", "DHEEMA"), (20.0, 21.3, "pankh jawab denge", "jawab"), (21.64, 23.0, "ise kehte STALL", "STALL"),
 (23.29, 24.35, "isliye FLAPS khol", "FLAPS"), (24.54, 25.9, "kam speed pe LIFT", "LIFT"), (26.33, 26.8, "ARE!", "ARE!"),
 (26.86, 27.85, "PURI speed pe?", "PURI"), (28.12, 28.8, "TOOT jayenge!", "TOOT"), (29.15, 30.95, "pehle dheema, phir FLAPS", "FLAPS"),
 (31.23, 32.3, "zameen ke paas", "zameen"), (32.3, 33.4, "stick halki PEECHE", "PEECHE"), (33.6, 34.5, "naak uthe", "uthe"),
 (34.5, 35.5, "DHAKKA kam lage", "DHAKKA"), (35.9, 36.7, "HALKI bola tha!", "HALKI"), (36.94, 37.6, "puri kheech di", "puri"),
 (37.83, 39.3, "plane UPAR bhaag gaya", "UPAR"), (39.66, 40.5, "AARAM se", "AARAM"), (40.79, 41.95, "pehle AAGE ke pahiye", "AAGE"),
 (42.14, 42.85, "phir POONCH wala", "POONCH"), (43.21, 43.95, "TOUCH DOWN!", "TOUCH"), (44.07, 45.8, "ab dheere BRAKE", "BRAKE"),
 (46.11, 46.95, "PURA daba diya?", "PURA"), (47.22, 48.2, "naak ke BAL", "BAL"), (48.2, 49.2, "khada hai, HERO", "HERO"),
 (49.44, 51.55, "ab bandi bole...", "bandi"), (51.71, 52.25, "to bolna", None), (52.49, 53.9, "ye bolna", None),
 (54.26, 56.1, "SUBSCRIBE kar", "SUBSCRIBE"), (56.4, 57.81, "warna BAHUT marunga!", "BAHUT")]
caps = []
for a, b, body_, key in CAPS:
    g = empty(UI, (0, -0.55, 0))
    sz = 0.085 if len(body_) < 17 else 0.064
    pill(min(1.08, len(body_) * sz * 0.56 + 0.09), sz * 1.8, g)
    text(body_, sz, WHITE, g, key=key)
    caps.append((a, b, g, [g] + list(g.children)))

def card(lines, x, y, w, h, spans, back=None):
    g = empty(UI, (x, y, 0))
    p = pill(w, h, g)
    if back:
        p.data.materials[0] = back
    for body_, sz, mat, dy in lines:
        text(body_, sz, mat, g, (0, dy, 0))
    return (spans, g, [g] + list(g.children))

CARDS = [
 card([("GALTI!", .15, REDE, 0)], 0, .55, .62, .24, [(14.2, 15.4), (26.9, 28.1), (36.0, 36.9), (46.2, 47.2)]),
 card([("AB SAHI", .11, GRN, 0)], 0, .55, .6, .2, [(18.2, 18.85), (30.2, 31.2)]),
 card([("Tujhe aata hi", .075, WHITE, .05), ("kya hai?", .075, WHITE, -.05)], -.07, .5, .74, .27, [(49.6, 54.2)]),
 card([("Plane land", .075, YEL, .05), ("karwa sakta hu", .075, YEL, -.05)], .07, .18, .78, .27, [(52.55, 54.2)]),
 card([("SUBSCRIBE", .12, WHITE, 0)], 0, .48, .9, .25, [(54.4, DUR + 1)], back=REDE)]

hud = empty(UI, (0, .8, 0))
pill(.84, .1, hud)
text("SPEED", .045, WHITE, hud, (-.27, 0, 0))
bar = box(1, .045, .0005, YEL, hud)
HUD_o = [hud] + list(hud.children)

LABS = []
for title, sub, a, b, anc, pos in [
    ("LIFT", "plane ko uthati hai", 7.0, 9.0, (2.1, .25, .45), (-.2, .55)),
    ("PROPELLER", "ruk gaya!", 15.45, 16.55, (0, 1.82, .3), (-.2, .55)),
    ("STALL", "hawa pankh se alag", 21.65, 23.2, (2.1, 0, .6), (-.18, .55)),
    ("FLAPS", "zyada lift + brake", 24.55, 26.25, (.55, -.33, .14), (-.2, .55)),
    ("ELEVATOR", "naak upar uthata hai", 33.65, 35.8, (.5, -1.83, -.08), (-.18, .55)),
    ("MAIN PAHIYE", "sabse pehle", 40.85, 42.05, (.62, .55, -.75), (-.2, .5)),
    ("TAIL WHEEL", "baad me", 42.2, 43.15, (0, -1.6, -.34), (.2, .5)),
    ("BRAKE", "dheere dheere", 44.1, 46.05, (.62, .55, -.75), (-.2, .5))]:
    g = empty(UI, (pos[0], pos[1], 0))
    pill(max(len(title) * .036, len(sub) * .024) + .07, .15, g)
    text(title, .058, WHITE, g, (0, .027, 0))
    text(sub, .038, GREY, g, (0, -.038, 0))
    ln = box(1, 0.005, 0.0005, WHITE, UI)
    dt = mesh([(.018 * math.cos(2 * PI * i / 16), .018 * math.sin(2 * PI * i / 16), 0) for i in range(16)], [tuple(range(16))], WHITE, UI)
    LABS.append((a, b, anc, pos, g, [g] + list(g.children), ln, dt))

for o in [UI] + list(UI.children_recursive):
    for c in list(o.users_collection):
        c.objects.unlink(o)
    O.collection.objects.link(o)

# ---------- curves over time ----------
def track(t, keys):
    if t <= keys[0][0]:
        return keys[0][1]
    for (a, va), (b, vb) in zip(keys, keys[1:]):
        if t <= b:
            return va + (vb - va) * ease(t, a, b)
    return keys[-1][1]

SPEED = [(0, 1), (11.2, 1), (13, .7), (15.4, .5), (18.2, .42), (18.9, .55), (21, .2), (23.3, .25), (26, .35), (26.4, 1), (29, 1), (30.9, .4), (33, .38), (37, .35), (37.5, .65), (39.6, .5), (44, .42), (46, .25), (47, .15), (47.3, 0), (60, 0)]
HEIGHT = [(0, 9), (3, 5), (15.4, 4.5), (18.5, 3.5), (21, 4), (26, 3.5), (31, 2.5), (33.6, 1.2), (35.9, .7), (37.2, .8), (38.6, 3), (39.6, 1.8), (40.79, .3), (41.15, 0), (54.3, 0), (55.3, 3), (60, 4)]
PITCH = [(0, -.42), (2.6, -.3), (3.3, 0), (13, -.03), (18.2, -.1), (18.9, 0), (21, .15), (22.8, .4), (23.3, -.15), (24.2, 0), (33.6, 0), (35.5, .13), (36.1, .15), (36.8, .45), (37.8, .4), (39.6, .1), (42.1, .07), (43.1, .237), (46.3, .237), (47.25, -.42), (49.4, -.42), (50.4, .237), (54.3, .237), (55.2, 0), (60, .15)]
DIST = [0.0]
for i in range(1, int(DUR * 24) + 8):
    DIST.append(DIST[-1] + track(i / 24, SPEED) * 14 / 24)

def scroll_at(t):
    x = cl(t / (DUR + .25)) * (DUR + .25) * 24
    i = min(int(x), len(DIST) - 2)
    s = DIST[i] + (DIST[i + 1] - DIST[i]) * (x - i)
    return s + (t - 54.26) * 9 if t > 54.26 else s

# shot: start, dir from, dir to, target offset, width to fit, lens, kind
SHOTS = [
 (0.0, (.45, 1, .3), (.3, 1, .18), (0, 0, 0), 4.3, 40, "p"),
 (2.97, (1, .5, .25), (1, -.3, .2), (0, 0, 0), 4.2, 40, "p"),
 (5.29, (.12, -1, .2), (-.05, -1, .16), (0, 0, -.3), 2.0, 45, "c"),
 (6.97, (1, .06, .08), (1, -.06, .1), (0, 0, .25), 4.0, 42, "p"),
 (9.11, (1, .7, .5), (1, .35, .35), (0, 0, 0), 4.4, 40, "p"),
 (11.12, (-.3, -1, .25), (-.15, -1, .2), (-.25, 0, -.4), 1.7, 45, "c"),
 (13.13, (1, .8, .15), (.7, 1, .1), (0, 1.3, -.1), 1.9, 45, "p"),
 (15.43, (.25, 1, .05), (-.15, 1, .1), (0, .5, 0), 3.0, 45, "p"),
 (16.58, (1, -.1, .12), (1, .25, .08), (0, 0, 0), 4.0, 40, "p"),
 (18.11, (-.8, 1, .2), (-.6, 1, .15), (0, 1.3, -.1), 2.2, 45, "p"),
 (18.85, (1, .1, .1), (1, -.1, .12), (0, 0, .2), 4.2, 42, "p"),
 (21.64, (1, -.25, .35), (1, -.1, .25), (0, 0, .2), 3.6, 45, "p"),
 (23.29, (.7, -1, .7), (.35, -1, .6), (0, -.2, 0), 3.4, 45, "p"),
 (26.33, (-.5, -1, .35), (.5, -1, .3), (0, -.2, 0), 3.0, 40, "p"),
 (29.15, (.15, -1, .9), (-.15, -1, .7), (0, -.1, 0), 3.8, 45, "p"),
 (31.23, (-1, -.7, .25), (-1, -.3, .2), (0, 0, -.2), 4.4, 40, "p"),
 (32.3, (-.25, -1, .25), (-.15, -1, .2), (0, 0, -.4), 1.8, 45, "c"),
 (33.6, (1, -.35, .15), (1, -.1, .12), (0, -.3, 0), 3.9, 40, "p"),
 (35.9, (.25, -1, .25), (.15, -1, .2), (0, 0, -.35), 1.7, 45, "c"),
 (37.2, (1, .2, -.02), (1, -.1, .02), (0, 0, 0), 4.6, 36, "p"),
 (39.66, (.5, 1, .2), (.35, 1, .15), (0, 0, 0), 4.4, 40, "p"),
 (40.79, (1, .45, .05), (1, .15, .05), (0, .4, -.65), 2.2, 45, "p"),
 (42.14, (1, -.45, .1), (1, -.2, .08), (0, -1.4, -.4), 2.0, 45, "p"),
 (43.21, (1, .8, .25), (1, .5, .2), (0, 0, -.2), 4.6, 40, "p"),
 (44.07, (1, .3, .1), (1, .6, .15), (.2, .55, -.65), 2.0, 45, "p"),
 (46.11, (1, .1, .15), (1, -.05, .18), (0, 0, .1), 4.4, 40, "p"),
 (49.44, (.8, 1, .25), (.5, 1, .22), (0, 0, 0), 4.3, 40, "p"),
 (52.49, (1, .25, .15), (1, .6, .2), (0, 0, 0), 4.2, 40, "p"),
 (54.26, (.5, 1, .1), (.25, 1, .02), (0, 0, 0), 4.3, 40, "p")]

def shot_of(t):
    return max(j for j, s in enumerate(SHOTS) if s[0] <= t + 1e-6)

def apply(t, base, ref=None):
    i = shot_of(t)
    t0, d0, d1, off, width, lens, kind = SHOTS[i]
    t1 = SHOTS[i + 1][0] if i + 1 < len(SHOTS) else DUR
    k = ease(t, t0, t1)
    cock = kind == "c"

    th = track(t, PITCH)
    if 16.58 <= t < 18.1:
        th += .03 * math.sin(t * 5)
    c, s = math.cos(th), math.sin(th)
    low = min(y * s + z * c for y, z in [(.55, -.95), (-1.6, -.43), (1.82, -.96)])
    loc = Vector((0, 0, .012 - low + track(t, HEIGHT)))
    roll = 0.0
    if t < 3 or 26.33 <= t < 29.15:
        roll = .06 * math.sin(t * 13)
    if 21.64 <= t < 23.3:
        roll = .3 * math.sin(t * 8)
    if 54.3 <= t:
        roll = .2 * math.sin((t - 54.3) * 2.5)
    rot = Vector((th, roll, 0))
    P.location, P.rotation_euler = loc, rot
    M = Euler(rot).to_matrix()

    G.location = (0, 0, -6 if cock else 0)
    sc = scroll_at(t)
    SC.location = (0, -(sc - base), 0)
    runway = t >= 31.23
    show(RUN, runway and not cock)
    show(MID, not runway and not cock)
    by = 4.5 + max(0, DIST[int(47.3 * 24)] - DIST[min(int(t * 24), len(DIST) - 1)])
    barrier.location = (0, by, 0)
    show(list(barrier.children), 44.07 <= t < 54.26 and not cock)

    # parts
    show(hero_o, False)
    show(pilot_o, False)
    show(tanks, False)
    for o in [wing, body, stab, elev, fin, rudder] + ails + [prop, gear]:
        show(tree(o), not cock)
    show(eng_o, not cock)
    for v in HL.values():
        v.hide_render = True
    body.location = (0, 0, -.16)
    eng.location = (0, 1.42, -.16)
    gear.location = (0, 0, 0)
    prop.location = (0, 1.82, -.16)
    engine_on = not (15.43 <= t < 18.3) and t < 47.2
    prop.rotation_euler = (0, t * 31 if engine_on else 0, 0)

    elev_a = -.45 * ease(t, 33.7, 35.0) if 33.6 <= t < 35.9 else (-.8 if 36.0 <= t < 39.0 else (-.2 if 39.0 <= t < 43 else 0))
    elev.rotation_euler = (elev_a, 0, 0)
    HL["elev"].hide_render = cock or not (33.65 <= t < 35.8)
    ail = .25 * math.sin(t * 9) if 21.64 <= t < 23.3 else 0
    ails[0].rotation_euler, ails[1].rotation_euler = (ail, 0, 0), (-ail, 0, 0)
    rudder.rotation_euler = (0, 0, .2 * math.sin(t * 7) if 43.2 <= t < 44.07 else 0)

    fa = .7 * ease(t, 24.5, 25.8)
    if 26.33 <= t < 29.15:
        fa = .7 + .09 * math.sin(t * 40)
    elif t >= 29.15:
        fa = .7 * ease(t, 30.2, 30.9)
    for n, f in enumerate(flaps):
        show([f], not cock and t >= 23.29)
        x = -.52 if n == 0 else .52
        p = Vector((x, -.2, .14)) + drop(t, 23.29, (0, -1.6, .8))
        if n == 1 and 28.12 <= t < 29.15:
            a = t - 28.12
            p += Vector((1.6 * a, -2.6 * a, 1.4 * a - 1.2 * a * a))
            f.rotation_euler = (a * 9, a * 6, 0)
        else:
            if n == 1 and 29.15 <= t < 30.1:
                p += Vector((1.5, -2.2, .6)) * (1 - ease(t, 29.15, 30.05))
            f.rotation_euler = (fa, 0, 0)
        f.location = p
        HLF[n].hide_render = cock or not (24.55 <= t < 26.25)
    for b in brakes:
        show([b], not cock and 44.07 <= t < 47.3)
        g_ = .9 + .15 * math.sin(t * 30) if t < 46.11 else 1.25
        b.scale = (1, g_, g_)

    # cockpit
    show(tree(CK), cock)
    lever.rotation_euler = (-.6 + 1.1 * ease(t, 11.4, 12.4), 0, 0)
    pull = .28 * ease(t, 32.4, 33.2) if t < 35.9 else .28 + .5 * ease(t, 36.3, 37.0)
    stick.rotation_euler = (pull if t >= 31 else 0, .06 * math.sin(t * 3), 0)
    for n, nd in enumerate(needles):
        nd.rotation_euler = (0, -1.8 + (2.4 + n * .5) * track(t, SPEED) + .06 * math.sin(t * 25 + n), 0)

    # air flow and stall
    lift = (6.97 <= t < 11.12) or (18.85 <= t < 23.29)
    stall = 21.0 <= t < 23.29
    for n, o in enumerate(air):
        above = n % 4 > 1
        o_off = (-.38, -.2, .17, .34)[n % 4]
        u = (t * (1.2 if t < 18.85 else .7) + (n // 4) / 6 + (n % 4) * .07) % 1
        y = 1.9 - 3.5 * u
        z = .43 + o_off + (.2 if above else .05) * math.exp(-((y - .25) / .5) ** 2)
        show([o], lift and not (stall and above and y < .2))
        o.location = loc + M @ Vector((2.3, y, z))
        o.rotation_euler = (th, 0, 0)
    for n, o in enumerate(bad):
        u = (t * .9 + n / 16) % 1
        show([o], stall)
        o.location = loc + M @ Vector((2.3, .2 - 1.6 * u, .62 + .3 * u * math.sin(t * 11 + n * 2.3)))
        o.rotation_euler = (t * 7 + n, n, 0)

    for a in AR:
        show(tree(a), False)
    def put(n, p, r=(0, 0, 0), sz=1.0):
        show(tree(AR[n]), True)
        AR[n].location, AR[n].rotation_euler, AR[n].scale = p, r, (sz, sz, sz)
    bob = .1 * math.sin(t * 8)
    if 7.2 <= t < 9.11:
        put(0, loc + Vector((2.3, .25, .85 + bob)), (0, 0, PI / 2), .9)
    if 24.9 <= t < 26.3:
        put(0, loc + Vector((-1.2, -.1, .5 + bob)), (0, 0, .6))
        put(1, loc + Vector((1.2, -.1, .5 + bob)), (0, 0, -.6))
    if 34.2 <= t < 35.8:
        put(3, loc + M @ Vector((0, 1.7, .4 + bob)), (0, 0, PI / 2), .9)

    # dust, motes, speed lines
    burst = None
    for bt, bp in [(18.2, (0, 1.9, .1)), (29.15, (.5, -.3, .2)), (41.1, (.6, .5, -.9)), (42.95, (0, -1.6, -.45)), (47.2, (0, 1.9, -.6)), (50.35, (0, -1.6, -.45))]:
        if 0 <= t - bt < 0.9:
            burst = (t - bt, loc + M @ Vector(bp))
    if 46.11 <= t < 47.2:
        burst = ((t * 2) % .5, loc + Vector((0, .3, -.9)))
    for o, d in dust:
        show([o], burst is not None and not cock)
        if burst:
            a, p = burst
            o.location = p + d * (a * 2.6) + Vector((0, 0, -3.0 * a * a))
            q_ = max(.05, 1 - a / .9) * .8
            o.scale = (q_, q_, q_)
    for n, (o, p) in enumerate(motes):
        show([o], not cock)
        o.location = p + Vector((math.sin(t + n) * .25, math.cos(t * .7 + n) * .25, loc.z - 2 + math.sin(t * 1.3 + n) * .2))
    fast = track(t, SPEED) > .6 and t < 39.66 or t >= 54.3
    for o, x, z, ph in streaks:
        show([o], fast and not cock)
        o.location = (x * 1.3, 8 - ((t * 18 + ph * 16) % 16), loc.z + z - 1.5)

    dim = .5 if 24.55 <= t < 26.25 else 1.0
    sun_d.energy = 3.6 * dim
    bg.inputs["Strength"].default_value = .85 * dim

    # camera distance comes from the width that has to fit
    tgt = (C if cock else loc) + Vector(off)
    d = lerp(d0, d1, k).normalized()
    dist = (width / .78 / 2) / (18 / lens * .5625)
    punch = 1 + .14 * (1 - ease(t, t0, t0 + .25))
    pos = tgt + d * dist * punch
    if not cock:
        pos.z = max(pos.z, .25)
    shake = .07 if (t < 3 or 26.33 <= t < 29.15 or t >= 56.4) else 0
    for st in (41.1, 47.25):
        if 0 <= t - st < .6:
            shake = .2 * math.exp(-(t - st) * 6)
    if shake:
        pos = pos + Vector((math.sin(t * 71), math.sin(t * 53), math.sin(t * 89))) * shake
    if t >= 54.3:
        pos = tgt + (pos - tgt) * (1 - .25 * ease(t, 56.0, DUR))
    q = (tgt - pos).to_track_quat("-Z", "Y")
    cam.location = pos
    cam.rotation_euler = q.to_euler("XYZ", ref) if ref else q.to_euler()
    cam_d.lens = lens
    cam_d.dof.focus_distance = (tgt - pos).length
    cam_d.dof.aperture_fstop = .7 if dist < 6 else .4

    # overlay
    for a, b, g, objs in caps:
        show(objs, a <= t < b)
        z = .75 + .25 * ease(t, a, a + .12) + .08 * math.sin(cl((t - a) / .25) * PI)
        g.scale = (z, z, z)
    for spans, g, objs in CARDS:
        on = [a for a, b in spans if a <= t < b]
        show(objs, bool(on))
        if on:
            z = .6 + .4 * ease(t, on[0], on[0] + .15) + .15 * math.sin(cl((t - on[0]) / .3) * PI)
            g.scale = (z, z, z)
    show(HUD_o, 6.97 <= t < 47.3)
    v_ = max(.02, track(t, SPEED))
    bar.scale = (.5 * v_, 1, 1)
    bar.location = (-.12 + .25 * v_, 0, .001)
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
            dv = Vector((x, y, 0)) - start
            ln.location = start + dv / 2 + Vector((0, 0, -.002))
            ln.rotation_euler = (0, 0, math.atan2(dv.y, dv.x))
            ln.scale = (max(.001, dv.length), 1, 1)
            dt.location = (x, y, 0)

# ---------- render: 3D pass with blur, then sharp overlay on top ----------
def read_png(p):
    im = bpy.data.images.load(os.path.abspath(p), check_existing=False)
    a = np.empty(1080 * 1920 * 4, np.float32)
    im.pixels.foreach_get(a)
    bpy.data.images.remove(im)
    return a.reshape(-1, 4)

def frame(f):
    t = (f - 1) / 24
    keyed = [P, cam, SC, prop]
    for o in keyed:
        o.animation_data_clear()
    base = math.floor(scroll_at(t) / 16) * 16
    apply(t, base)
    ref = cam.rotation_euler.copy()
    for g in (f - 1, f + 1, f):
        tg = max(0, (g - 1) / 24)
        if shot_of(tg) != shot_of(t):
            tg = t
        apply(tg, base, ref)
        for o in keyed:
            o.keyframe_insert("location", frame=g)
            o.keyframe_insert("rotation_euler", frame=g)
    S.frame_set(f)
    S.render.filepath = os.path.abspath("tmp/main.png")
    bpy.ops.render.render(write_still=True)
    O.render.filepath = os.path.abspath("tmp/ui.png")
    bpy.ops.render.render(write_still=True, scene=O.name)
    m, u = read_png("tmp/main.png"), read_png("tmp/ui.png")
    a = u[:, 3:4]
    m[:, :3] = m[:, :3] * (1 - a) + u[:, :3] * a
    m[:, 3] = 1
    im = bpy.data.images.new("c", 1080, 1920, alpha=True)
    im.pixels.foreach_set(m.ravel())
    im.filepath_raw = os.path.abspath(f"out/{f:04d}.png")
    im.file_format = "PNG"
    im.save()
    bpy.data.images.remove(im)

os.makedirs("tmp", exist_ok=True)
os.makedirs("out", exist_ok=True)
args = sys.argv[sys.argv.index("--") + 1:]
frames = range(1, int(DUR * 24) + 1)
if args[0] == "stills":
    frames = [1, 360, 1150]
else:
    frames = frames[int(args[1])::int(args[2])]
for f in frames:
    frame(f)
sys.stdout.flush()
os._exit(0)
