import os, sys
sys.path.insert(0, os.getcwd())
import bpy
from lib.common import *

setup(seconds=3)
lights()
cam = camera()
bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32)
ball = bpy.context.object
bpy.ops.object.shade_smooth()
ball.data.materials.append(material("gold", (0.8, 0.4, 0.05), 0.35))
captions(cam, [(0, 1.5, "Test short"), (1.5, 3, "Setup chal raha hai")])
render()
