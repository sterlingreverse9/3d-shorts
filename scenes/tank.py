# How to drive a tank. Loads the scene committed in 3d023aa and applies fixes before running it:
# 1) right-hand bones are named "*_L.R_NN", ShaderNodeMix RGBA sockets need indices;
# 2) interior is a cut-away (ammo, shells and outer hull removed), cameras re-checked, fill light and visor added.
import urllib.request

SRC = "https://raw.githubusercontent.com/sterlingreverse9/3d-shorts/3d023aa7de0f48b793923689e5ddd49562190f17/scenes/tank.py"
code = urllib.request.urlopen(SRC, timeout=120).read().decode()

# interior shots in model coordinates (x, up, forward): camera start, camera end, target, lens
CAMS = '''
def _b(p):
    return (p[0], -p[2], p[1])

INSIDE = {
    3.23: ((.45, 1.50, .55), (.45, 1.48, .72), (.47, .95, 1.85), 24),
    8.98: ((.80, 1.56, .40), (.62, 1.52, .60), (.40, .98, 1.85), 22),
    10.75: ((.44, 1.48, .95), (.40, 1.45, 1.28), (.37, 1.43, 1.74), 40),
    13.47: ((.45, 1.50, 1.22), (.46, 1.40, 1.34), (.47, .68, 2.08), 34),
    15.96: ((.52, 1.58, .55), (.52, 1.52, .72), (.51, .98, 1.78), 30),
    19.03: ((.93, 1.25, 1.42), (.92, 1.15, 1.52), (.70, .66, 2.06), 38),
    19.91: ((.64, 1.48, 1.08), (.60, 1.45, 1.18), (.14, .96, 1.78), 36),
    20.97: ((.90, 1.10, 1.55), (.89, 1.07, 1.58), (.72, .66, 2.06), 42),
    23.31: ((.22, 1.30, 1.35), (.34, 1.22, 1.42), (.68, .64, 2.07), 36),
    26.65: ((.14, 1.55, .70), (.20, 1.50, .85), (.38, .98, 1.78), 32),
    31.79: ((.78, 1.48, 1.10), (.74, 1.46, 1.18), (.33, .98, 1.72), 34),
    35.40: ((.51, 1.62, .50), (.51, 1.58, .62), (.51, 1.00, 1.78), 28),
}
SHOTS = [(s[0], "I", _b(INSIDE[s[0]][0]), _b(INSIDE[s[0]][1]), _b(INSIDE[s[0]][2]), INSIDE[s[0]][3])
         if s[1] == "I" else s for s in SHOTS]

'''

EXTRA = '''# fill light that travels with the interior camera, so no shot can go black
fill_d = bpy.data.lights.new("camfill", "AREA")
fill_d.size, fill_d.color = 0.5, (1.0, 0.93, 0.82)
fill = link(bpy.data.objects.new("camfill", fill_d))
HIDE_HANDS = (13.47, 19.03, 20.97, 23.31)  # pedal close-ups
for f in range(1, NF + 1):
    t = (f - 1) / FPS
    s = shot(t)[1]
    pos, target, lens, fstop = camera(t)
    q = (target - pos).to_track_quat("-Z", "Y")
    key(fill, f, pos + Vector((0, 0, 0.12)), q.to_euler())
    fill_d.energy = 5.0 if s[1] == "I" else 0.0
    fill_d.keyframe_insert("energy", frame=f)
    for hand in (HL, HR):
        for o in hand.children:
            o.hide_render = s[0] in HIDE_HANDS
            o.keyframe_insert("hide_render", frame=f)

# daylight seen through the driver's vision slit
def card(z, height, color):
    bm_ = bmesh.new()
    vs = [bm_.verts.new((a * 0.17, 0, b * height / 2)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    bm_.faces.new(vs)
    me_ = bpy.data.meshes.new("visor")
    bm_.to_mesh(me_)
    bm_.free()
    m = bpy.data.materials.new("visor")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0, 0, 0, 1)
    b.inputs["Emission Color"].default_value = (*color, 1)
    b.inputs["Emission Strength"].default_value = 1.6
    me_.materials.append(m)
    link(bpy.data.objects.new("visor", me_)).location = OFF + Vector((0.37, -1.758, z))

card(1.455, 0.05, (0.45, 0.6, 0.85))
card(1.405, 0.05, (0.22, 0.16, 0.09))

# no motion blur across cuts'''

FIXES = [
    ('b.name.startswith(prefix + "_" + side + ".") or b.name.startswith(prefix + "." ) and ("_" + side + ".") in b.name',
     'b.name.startswith(prefix + "_L." + side + "_")'),
    ('("_" + side) not in nm', '("." + side + "_") not in nm'),
    ('x.inputs["Factor"])', 'x.inputs[0])'),
    ('x.inputs["A"].default_value', 'x.inputs[6].default_value'),
    ('x.inputs["B"])', 'x.inputs[7])'),
    ('x.outputs["Result"]', 'x.outputs[2]'),
    ('if parent.startswith(("minimap", "electricals", "track", "panzer_armature", "GLTF_created")):',
     'if not parent.startswith(("brake", "clutch", "gas", "driver", "gyro", "floor", "shaft", "hull_int", "lever_driver")):'),
    ('def shot(t):', CAMS + 'def shot(t):'),
    ('# no motion blur across cuts', EXTRA),
    ('fstop = 2.0', 'fstop = 4.0'),
]
for old, new in FIXES:
    assert code.count(old) == 1, old
    code = code.replace(old, new)

exec(compile(code, "tank_scene", "exec"), {"__name__": "__main__"})
