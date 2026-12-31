# Plane landing short: landing.py plus the downloaded models (girl, hangar, parked Spitfire)
import os

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = open(os.path.join(HERE, "landing.py")).read()
HEAD, TAIL = SRC.split("# ---------- render: 3D pass")
exec(HEAD, globals())

# soft, see-through dust instead of solid balls
SOFT = material("softdust", (0.55, 0.45, 0.3), 1.0)
SOFT.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.3
for o, _ in dust:
    o.data.materials[0] = SOFT

def bring(fn):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.abspath("assets/" + fn))
    new = [o for o in bpy.data.objects if o not in before]
    for o in new:
        o.animation_data_clear()
    bpy.context.view_layer.update()
    keep = []
    for o in new:
        if o.name.startswith("Icosphere"):
            bpy.data.objects.remove(o)
        else:
            keep.append(o)
    return keep

def points(objs):
    dg = bpy.context.evaluated_depsgraph_get()
    pts = []
    for o in objs:
        if o.type == "MESH":
            ev = o.evaluated_get(dg)
            me = ev.to_mesh()
            step = max(1, len(me.vertices) // 3000)
            pts += [ev.matrix_world @ me.vertices[i].co for i in range(0, len(me.vertices), step)]
            ev.to_mesh_clear()
    lo = Vector([min(p[i] for p in pts) for i in range(3)])
    hi = Vector([max(p[i] for p in pts) for i in range(3)])
    return lo, hi

def holder(new, size, axis, ang=0.0):
    lo, hi = points(new)
    ext = hi - lo
    k = size / (ext.z if axis == "z" else max(ext.x, ext.y))
    base = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z))
    M = Matrix.Rotation(ang, 4, "Z") @ Matrix.Scale(k, 4) @ Matrix.Translation(-base)
    h = empty()
    roots = [o for o in new if o.parent not in new]
    for o in roots:
        o.matrix_world = M @ o.matrix_world
        o.parent = h
    return h

# ---------- hangar (its own runway removed, door turned to our runway) ----------
raw = bring("hangar.glb")
han = []
for o in raw:
    if "concrete" in o.name or "asphalt" in o.name:
        bpy.data.objects.remove(o)
    else:
        han.append(o)
bpy.context.view_layer.update()
door = [o for o in han if o.type == "MESH" and "door" in o.name]
shell = [o for o in han if o.type == "MESH" and "hangar1.main" in o.name]
ang = 0.0
if door and shell:
    a, b = points(door)
    c, d = points(shell)
    v = (a + b) / 2 - (c + d) / 2
    ang = -math.atan2(v.y, v.x)
HANGAR = holder(han, 13.0, "xy", ang)

spit = bring("cockpit.glb")
SPIT = holder(spit, 4.5, "xy")
SPIT.parent = HANGAR
SPIT.location = (8.0, -7.5, 0)

# trees must not stand inside the hangar
for o in SC.children:
    if o.type == "MESH" and o.data.materials and o.data.materials[0] == LEAF and o.location.x < 0:
        o.location.x -= 16

# ---------- girl ----------
girl_o = bring("girl.glb")
arm = next(o for o in girl_o if o.type == "ARMATURE")

def bone(key):
    return next((b for b in arm.pose.bones if key in b.name and "Twist" not in b.name and "scaleComp" not in b.name), None)

def aim(key, child, target):
    pb, ch = bone(key), bone(child)
    if not pb or not ch:
        return
    bpy.context.view_layer.update()
    head = pb.head.copy()
    tgt = arm.matrix_world.to_3x3().normalized().inverted() @ Vector(target).normalized()
    q = (ch.head - head).normalized().rotation_difference(tgt.normalized())
    pb.matrix = Matrix.Translation(head) @ q.to_matrix().to_4x4() @ Matrix.Translation(-head) @ pb.matrix
    bpy.context.view_layer.update()

def grab():
    return {k: bone(k).rotation_quaternion.copy() for k in ("R_Upperarm", "R_Forearm") if bone(k)}

aim("L_Upperarm", "L_Forearm", (.6, .1, -.75))
aim("L_Forearm", "L_Hand", (-.6, 0, -.5))
aim("R_Upperarm", "R_Forearm", (-.25, 0, -1))
aim("R_Forearm", "R_Hand", (-.15, -.1, -1))
DOWN = grab()
aim("R_Upperarm", "R_Forearm", (-.6, -.55, -.35))
aim("R_Forearm", "R_Hand", (-.1, -.6, .55))
POINT = grab()
GIRL = holder(girl_o, 2.0, "z")

# girl shots: camera looks at her, plane behind
for i, s in enumerate(SHOTS):
    if s[0] == 49.44:
        SHOTS[i] = (49.44, (.45, 1, .12), (.3, 1, .1), (2.4, 2.6, 0), 2.9, 45, "p")
    if s[0] == 52.49:
        SHOTS[i] = (52.49, (.15, 1, .1), (.35, 1, .14), (2.4, 2.6, 0), 2.7, 45, "p")
CARDS[2][1].location.y = .68
CARDS[3][1].location.y = .43

base_apply = apply

def apply(t, base, ref=None):
    base_apply(t, base, ref)
    kind = SHOTS[shot_of(t)][6]
    outside = kind != "c"

    # hangars come toward us as the plane rolls and stop beside it
    vis = outside and t >= 31.23
    rem = max(0.0, scroll_at(47.3) - scroll_at(t))
    HANGAR.location = (-14, ((rem + 4 + 30) % 60) - 30, 0)
    show(tree(HANGAR), vis)

    on = outside and 49.44 <= t < 54.26
    show(tree(GIRL), on)
    if on:
        pop = ease(t, 49.44, 49.8)
        sz = max(.05, pop + .12 * math.sin(pop * PI))
        hop = abs(math.sin(t * 5)) * .06
        # plane sits near z = loc.z; keep her feet on the ground and the camera on her middle
        GIRL.location = (2.4, 2.6, .012 + hop)
        GIRL.scale = (sz, sz, sz)
        yaw = math.atan2(.3, -1) + .18 * math.sin(t * 3)
        GIRL.rotation_euler = (.05 * math.sin(t * 6), 0, yaw)
        w = ease(t, 49.9, 50.4) * (1 - ease(t, 53.4, 53.9))
        for k in DOWN:
            q = DOWN[k].slerp(POINT[k], cl(w * (.85 + .15 * math.sin(t * 11))))
            bone(k).rotation_quaternion = q
        # aim camera and focus at the girl
        s = SHOTS[shot_of(t)]
        tgt = Vector((2.4, 2.6, 1.05))
        t0 = s[0]
        t1 = SHOTS[shot_of(t) + 1][0]
        d = lerp(s[1], s[2], ease(t, t0, t1)).normalized()
        dist = (s[4] / .78 / 2) / (18 / s[5] * .5625)
        pos = tgt + d * dist * (1 + .14 * (1 - ease(t, t0, t0 + .25)))
        q_ = (tgt - pos).to_track_quat("-Z", "Y")
        cam.location = pos
        cam.rotation_euler = q_.to_euler("XYZ", ref) if ref else q_.to_euler()
        cam_d.dof.focus_distance = (tgt - pos).length
        cam_d.dof.aperture_fstop = .7

exec("#" + TAIL, globals())
