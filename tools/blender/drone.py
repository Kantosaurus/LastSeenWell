"""An Aegis care drone, metres, nose to -Y (Blender) / "N" in Unreal: a white body, four arms with rotor guards, a dark
camera dome underneath, a green status light. Run: blender -b --factory-startup --python tools/blender/drone.py -- <out.gltf>"""
import bpy, sys, os
from math import radians
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import reset, mat, cube, active, export

out = sys.argv[sys.argv.index("--") + 1]
reset()
SHELL, DARK, GREEN = mat("Shell", (0.9, 0.9, 0.92), 0.3), mat("Dark", (0.03, 0.03, 0.035), 0.4), mat("Status", (0.2, 1.0, 0.4), 0.3, 0, 10)
bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=0.1, location=(0, 0, 0.15))
body = active(SHELL); body.scale = (1.0, 1.4, 0.5)
bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=0.045, location=(0, -0.05, 0.11))
active(DARK)                                                       # camera dome
cube((-0.012, -0.145, 0.16), (0.012, -0.14, 0.17), GREEN)          # status light on the nose
for sx in (-1, 1):
    for sy in (-1, 1):
        x, y = sx * 0.17, sy * 0.17
        bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.012, depth=0.24, location=(x / 2, y / 2, 0.16),
                                            rotation=(0, radians(90), radians(45 * sx * sy)))
        active(DARK)                                               # arm
        bpy.ops.mesh.primitive_torus_add(major_radius=0.08, minor_radius=0.008, major_segments=32, location=(x, y, 0.18))
        active(SHELL)                                              # rotor guard
        bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.07, depth=0.004, location=(x, y, 0.185))
        active(DARK)                                               # rotor disc (a blur)
        bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.015, depth=0.04, location=(x, y, 0.165))
        active(DARK)                                               # motor
cube((-0.06, -0.02, 0.0), (-0.05, 0.02, 0.11), DARK); cube((0.05, -0.02, 0.0), (0.06, 0.02, 0.11), DARK)   # landing legs
export("lsw_drone", out)
