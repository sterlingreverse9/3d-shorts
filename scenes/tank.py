# How to drive a tank. Loads the scene committed in 3d023aa and applies two fixes before running it:
# right-hand bones are named "*_L.R_NN" in the hand model, and ShaderNodeMix RGBA sockets need indices.
import urllib.request

SRC = "https://raw.githubusercontent.com/sterlingreverse9/3d-shorts/3d023aa7de0f48b793923689e5ddd49562190f17/scenes/tank.py"
code = urllib.request.urlopen(SRC, timeout=120).read().decode()

FIXES = [
    ('b.name.startswith(prefix + "_" + side + ".") or b.name.startswith(prefix + "." ) and ("_" + side + ".") in b.name',
     'b.name.startswith(prefix + "_L." + side + "_")'),
    ('("_" + side) not in nm', '("." + side + "_") not in nm'),
    ('x.inputs["Factor"])', 'x.inputs[0])'),
    ('x.inputs["A"].default_value', 'x.inputs[6].default_value'),
    ('x.inputs["B"])', 'x.inputs[7])'),
    ('x.outputs["Result"]', 'x.outputs[2]'),
]
for old, new in FIXES:
    assert code.count(old) == 1, old
    code = code.replace(old, new)

exec(compile(code, "tank_scene", "exec"), {"__name__": "__main__"})
