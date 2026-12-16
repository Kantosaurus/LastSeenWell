"""Small things that hang and sway (chapter_kit motion "sway"): a bus or ambulance hand strap, a wind chime, a strand of
a bead curtain. Each hangs from its origin at the top of its box (z in [-H, 0]), back at y = 0, front -Y.
Run: blender -b --factory-startup --python tools/blender/hanging.py -- <OUT_DIR> [name,name]"""
import math
import os
import sys

import bpy
from mathutils import Matrix

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import reset, mat, cube, active, export, made  # noqa: E402

lin = lambda *c: tuple(v ** 2.2 for v in c)


def cyl(r, z0, z1, m, at=(0.0, 0.0), verts=16, bevel=0.0):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=z1 - z0, location=(at[0], at[1], (z0 + z1) / 2))
    return active(m, bevel)


def ball(r, at, m, segs=12):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segs, ring_count=max(6, segs // 2), radius=r, location=at)
    return active(m)


def ring(R, r, at, m, rot=(math.pi / 2, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=32, minor_segments=10, location=at, rotation=rot)
    return active(m)


def hand_strap():
    """A grab strap: a looped vinyl strap round the rail clamp, a rounded-triangle grip at the bottom. 0.04 x 0.01 x 0.35."""
    strap, grip, clamp = mat("Strap", lin(0.08, 0.08, 0.09), 0.6), mat("Grip", lin(0.85, 0.82, 0.2), 0.45), mat("Clamp", lin(0.7, 0.7, 0.72), 0.35, 0.3)
    y = -0.005
    cube((-0.012, y - 0.004, 0.31), (0.012, y + 0.004, 0.35), clamp, 0.002)              # the clamp on the rail
    cube((-0.011, y - 0.0015, 0.09), (0.011, y + 0.0015, 0.315), strap, 0.001)           # the strap
    cube((-0.013, y - 0.003, 0.075), (0.013, y + 0.003, 0.095), strap, 0.002)            # its stitched fold
    ring(0.017, 0.0035, (0, y, 0.055), grip)                                             # the grip loop
    cube((-0.019, y - 0.004, 0.0), (0.019, y + 0.004, 0.012), grip, 0.003)               # the flat bar of the grip


def wind_chime():
    """A wind chime: a timber top disc on a hook, five aluminium tubes of falling lengths on strings, a clapper disc and
    a sail. 0.10 x 0.10 x 0.40."""
    wood, tube = mat("Wood", lin(0.45, 0.3, 0.18), 0.6), mat("Tube", lin(0.78, 0.79, 0.8), 0.3, 0.3)
    string = mat("String", lin(0.2, 0.2, 0.2), 0.8)
    c = (0, -0.05)
    ring(0.008, 0.0015, (0, -0.05, 0.39), tube)                                          # the hook loop
    cyl(0.0006, 0.355, 0.385, string, c, 6)
    cyl(0.045, 0.345, 0.355, wood, c, 32, 0.002)                                          # top disc
    for k in range(5):
        a = 2 * math.pi * k / 5
        x, y = 0.032 * math.cos(a), -0.05 + 0.032 * math.sin(a)
        top = 0.345 - 0.012
        L = 0.24 - 0.028 * k
        cyl(0.0006, top, 0.345, string, (x, y), 6)
        cyl(0.0065, top - L, top, tube, (x, y), 16, 0.001)
    cyl(0.0006, 0.09, 0.345, string, c, 6)                                                # the clapper line
    cyl(0.02, 0.12, 0.127, wood, c, 24, 0.001)                                            # clapper
    cube((-0.025, -0.0515, 0.0), (0.025, -0.0485, 0.09), wood, 0.001)                     # the sail


def bead_strand():
    """One strand of a bead curtain: wooden and red beads on a cord, a brass crimp at the top. 0.06 x 0.02 x 1.90 (the
    strand is a narrow chain; the box's width is its swing)."""
    cord, brass = mat("Cord", lin(0.15, 0.12, 0.1), 0.8), mat("Brass", lin(0.75, 0.6, 0.3), 0.35, 0.3)
    b1, b2 = mat("Bead", lin(0.5, 0.33, 0.18), 0.4), mat("Bead2", lin(0.7, 0.08, 0.08), 0.35)
    y = -0.01
    cyl(0.004, 1.875, 1.9, brass, (0, y), 12)
    cyl(0.0008, 0.01, 1.875, cord, (0, y), 6)
    z, k = 1.86, 0
    while z > 0.012:
        r = 0.009 if k % 3 else 0.0055
        ball(r, (0, y, z), b2 if k % 3 == 0 else b1)
        z -= 2 * r + 0.004
        k += 1
    cube((-0.03, y - 0.0005, 0.0), (-0.0299, y + 0.0005, 0.001), cord)                    # pins the box's width
    cube((0.0299, y - 0.0005, 0.0), (0.03, y + 0.0005, 0.001), cord)


MODELS = {"hand_strap": hand_strap, "wind_chime": wind_chime, "bead_strand": bead_strand}

if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:]
    out, names = args[0], (args[1].split(",") if len(args) > 1 else list(MODELS))
    for n in names:
        reset()
        MODELS[n.removeprefix("lsw_")]()
        top = max((o.matrix_world @ v.co).z for o in made for v in o.data.vertices)
        for o in made:   # the origin is the hanging point, at the top: the game's sway turns it from there
            o.data.transform(Matrix.Translation((0, 0, -top)) @ o.matrix_basis)
            o.matrix_basis = Matrix()
        d = os.path.join(out, f"lsw_{n.removeprefix('lsw_')}")
        os.makedirs(d, exist_ok=True)
        export(f"lsw_{n.removeprefix('lsw_')}", os.path.join(d, f"lsw_{n.removeprefix('lsw_')}.gltf"))
