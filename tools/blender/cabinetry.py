"""Cabinetry for the HDB flats: ordinary mid-range laminate kitchen units (base, sink, wall, carcass-only for runs under
one worktop), a tap and a gas hob, sideboards, a chest of drawers, a wardrobe, a top-freezer fridge, a top-loading
washer, bookcases and open steel shelving. Metres; back on the wall at y = 0, front facing -Y, bottom at z = 0,
centred on x. The game stretches each model to its prop box and recolours the named material slots, so the bounds
below are the contract; handles count in them (they are the front-most thing on a unit).
One glTF per model in OUT_DIR/lsw_<name>/.
Run: blender -b --factory-startup --python tools/blender/cabinetry.py -- <OUT_DIR> [name,name,...]"""
import bpy, bmesh, sys, os
from math import radians, sin, cos, pi, atan2, degrees
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import reset, mat, cube, active, keep, export, made

ARGS = sys.argv[sys.argv.index("--") + 1:]
OUT = ARGS[0]
ONLY = set(ARGS[1].split(",")) if len(ARGS) > 1 else None
lin = lambda *c: tuple(v ** 2.2 for v in c)   # picked as sRGB; glTF base colours are linear

# slot -> (linear rgb, roughness, metallic, emission); metals stay <= 0.35 metallic or they read black at night
LOOK = {
    "Body": (lin(0.90, 0.89, 0.86), 0.45), "Top": (lin(0.74, 0.73, 0.70), 0.3), "Plinth": (lin(0.22, 0.22, 0.23), 0.6),
    "Handle": (lin(0.74, 0.74, 0.75), 0.35, 0.3), "Steel": (lin(0.75, 0.75, 0.76), 0.3, 0.3),
    "Drain": (lin(0.30, 0.30, 0.31), 0.45, 0.3), "Chrome": (lin(0.86, 0.86, 0.88), 0.25, 0.35),
    "Glass": (lin(0.03, 0.03, 0.035), 0.06), "Burner": (lin(0.66, 0.54, 0.32), 0.35, 0.3),
    "Iron": (lin(0.07, 0.07, 0.07), 0.6, 0.2), "Knob": (lin(0.72, 0.72, 0.74), 0.35, 0.3),
    "Seal": (lin(0.42, 0.43, 0.44), 0.8), "Grille": (lin(0.14, 0.14, 0.15), 0.6),
    "Panel": (lin(0.25, 0.27, 0.30), 0.3), "Screen": (lin(0.08, 0.16, 0.20), 0.25, 0.0, 0.8),
    "Button": (lin(0.82, 0.83, 0.85), 0.35), "Back": (lin(0.68, 0.56, 0.41), 0.6),
    "Frame": (lin(0.56, 0.57, 0.59), 0.4, 0.3), "Board": (lin(0.70, 0.71, 0.72), 0.4, 0.25),
}
OAK, OAK_TOP = (lin(0.76, 0.63, 0.47), 0.5), (lin(0.66, 0.53, 0.38), 0.45)   # living-room laminate
T, G, HP = 0.018, 0.003, 0.019   # board/door thickness, shadow gap, how far a bar handle stands off a door
MODELS = {}


def model(f):
    MODELS["lsw_" + f.__name__] = f
    return f


def mats(*names, **over):
    """Make the slots after reset() (it wipes materials); over: slot=(rgb, rough, ...) to change a default."""
    return {n: mat(n, *over.get(n, LOOK[n])) for n in names}


def cyl(r, a, b, m, axis="z", at=(0, 0), verts=24, bev=0.0):
    """A cylinder from a to b along axis; at: the other two coordinates (z: x,y; y: x,z; x: y,z)."""
    mid = (a + b) / 2
    loc, rot = {"z": ((at[0], at[1], mid), (0, 0, 0)), "y": ((at[0], mid, at[1]), (radians(90), 0, 0)),
                "x": ((mid, at[0], at[1]), (0, radians(90), 0))}[axis]
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=b - a, location=loc, rotation=rot)
    return active(m, bev)


def rbox(lo, hi, r, segs, m):
    """A box with every edge rounded, not kept: a boolean cutter."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts:
        v.co = [lo[i] + (v.co[i] + 0.5) * (hi[i] - lo[i]) for i in range(3)]
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=r, segments=segs, profile=0.5, affect="EDGES", clamp_overlap=True)
    me = bpy.data.meshes.new("cut")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(m)
    o = bpy.data.objects.new("cut", me)
    bpy.context.collection.objects.link(o)
    o.hide_render = True
    return o


def cut(o, cutter):
    b = o.modifiers.new("cut", "BOOLEAN")
    b.operation, b.object, b.solver, b.material_mode = "DIFFERENCE", cutter, "EXACT", "TRANSFER"
    return o


def bevel(o, w, segs=3):
    b = o.modifiers.new("b", "BEVEL")
    b.width, b.segments, b.limit_method = w, segs, "ANGLE"
    return o


def ease(o, w, segs, test):
    """Round only the edges whose two ends pass test (a worktop's front, not the ends that butt the next unit)."""
    bm = bmesh.new()
    bm.from_mesh(o.data)
    es = [e for e in bm.edges if test(e.verts[0].co, e.verts[1].co)]
    bmesh.ops.bevel(bm, geom=es, offset=w, segments=segs, profile=0.5, affect="EDGES", clamp_overlap=True)
    bm.to_mesh(o.data)
    bm.free()


def front_edge(y):
    return lambda a, b: abs(a.y - y) < 1e-5 and abs(b.y - y) < 1e-5 and abs(a.z - b.z) < 1e-5


def split(a, b, n, g=G):
    """n fronts across a..b: g between them and g/2 at the outer edges, so neighbouring units show one g."""
    w = (b - a - g * n) / n
    return [(a + g / 2 + i * (w + g), a + g / 2 + i * (w + g) + w) for i in range(n)]


def bar(x, z, L, vertical, face, m, hp=HP, r=0.005):
    """A slim bar handle on two posts, its front hp in front of the door face."""
    yb, ends = face - hp + r, L / 2 - 0.014
    if vertical:
        cyl(r, z - L / 2, z + L / 2, m, "z", (x, yb), 16, 0.0015)
        for s in (-1, 1):
            cyl(0.0045, yb, face + 0.002, m, "y", (x, z + s * ends), 12)
    else:
        cyl(r, x - L / 2, x + L / 2, m, "x", (yb, z), 16, 0.0015)
        for s in (-1, 1):
            cyl(0.0045, yb, face + 0.002, m, "y", (x + s * ends, z), 12)


def fronts(x0, x1, z0, z1, face, rows, M, door_at="top", L=0.16, hp=HP, r=0.005):
    """Doors and drawer fronts, T thick from face back. rows, top to bottom: (kind, height incl. gap or None for
    the rest, columns). Drawers get a centred horizontal bar; a single door its bar near the right edge, a pair
    theirs by the meeting edges; door_at: "top", "bottom" or the bar's centre height."""
    fixed = sum(h for _, h, _ in rows if h)
    z = z1
    for kind, h, n in rows:
        h = h or (z1 - z0 - fixed)
        zt, zb = z - G / 2, z - h + G / 2
        z -= h
        for i, (xa, xb) in enumerate(split(x0, x1, n)):
            cube((xa, face, zb), (xb, face + T, zt), M["Body"], 0.002)
            if kind == "drawer":
                bar((xa + xb) / 2, (zb + zt) / 2, min(0.2, max(0.13, 0.33 * (xb - xa))), False, face, M["Handle"], hp, r)
                continue
            xh = xb - 0.04 if (n == 1 or i < n / 2) else xa + 0.04
            zh = zt - 0.05 - L / 2 if door_at == "top" else zb + 0.05 + L / 2 if door_at == "bottom" else door_at
            bar(xh, zh, L, True, face, M["Handle"], hp, r)


def save(name):
    """Bake every part's transform into its mesh (origin = wall, floor, centre), export, print the check line."""
    bpy.ops.object.select_all(action="DESELECT")
    for o in made:
        o.select_set(True)
    bpy.context.view_layer.objects.active = made[0]
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    os.makedirs(os.path.join(OUT, name), exist_ok=True)
    export(name, os.path.join(OUT, name, f"{name}.gltf"))
    o = bpy.context.view_layer.objects.active
    co = [v.co for v in o.data.vertices]
    lo, hi = [min(c[i] for c in co) for i in range(3)], [max(c[i] for c in co) for i in range(3)]
    tris = sum(len(p.vertices) - 2 for p in o.data.polygons)
    print(f"CHECK {name} W {hi[0] - lo[0]:.4f} D {hi[1] - lo[1]:.4f} H {hi[2] - lo[2]:.4f} "
          f"x {lo[0]:.4f}..{hi[0]:.4f} y {lo[1]:.4f}..{hi[1]:.4f} z {lo[2]:.4f}..{hi[2]:.4f} tris {tris} "
          f"slots {[m.name for m in o.data.materials]}")


# ---------------------------------------------------------------- kitchen
def kitchen(name, W, n, sink=False, worktop=True):
    """A base unit: plinth 0.10 recessed 0.05, carcass, a 0.15 drawer over a door (n of each), 0.04 worktop 0.62
    deep over 18 mm doors at y = -0.60. worktop=False: the carcass alone, 0.84 high and 0.58 deep to the handles,
    its top plain, for runs that get one continuous worktop."""
    reset()
    M = mats("Body", "Plinth", "Handle", *(("Top",) if worktop else ()), *(("Steel", "Drain") if sink else ()))
    face = -0.60 if worktop else -0.58 + HP
    back = face + T
    cube((-W / 2, face + 0.05, 0), (W / 2, -0.01, 0.10), M["Plinth"], 0.002)
    fronts(-W / 2, W / 2, 0.10, 0.84, face, [("drawer", 0.153, n), ("door", None, n)], M)
    if not sink:
        cube((-W / 2, back, 0.10), (W / 2, 0, 0.84), M["Body"], 0.002)
        if worktop:
            ease(cube((-W / 2, -0.62, 0.84), (W / 2, 0, 0.88), M["Top"]), 0.004, 3, front_edge(-0.62))
        save(name)
        return
    # the sink: carcass solid only below the bowl, panels round it above
    B = M["Body"]
    cube((-W / 2 + T, back, 0.10), (W / 2 - T, 0, 0.66), B, 0.002)
    cube((-W / 2, back, 0.10), (-W / 2 + T, 0, 0.84), B, 0.002)
    cube((W / 2 - T, back, 0.10), (W / 2, 0, 0.84), B, 0.002)
    cube((-W / 2 + T, -T, 0.66), (W / 2 - T, 0, 0.84), B)
    cube((-W / 2 + T, back, 0.66), (W / 2 - T, back + T, 0.84), B)
    sx, sy0, sy1, zt = W / 2 - 0.02, -0.56, -0.08, 0.879          # the steel's outline, its top 1 mm under the worktop
    ease(cube((-W / 2, -0.62, 0.84), (W / 2, sy0, 0.88), M["Top"]), 0.004, 3, front_edge(-0.62))
    cube((-W / 2, sy1, 0.84), (W / 2, 0, 0.88), M["Top"])
    cube((-W / 2, sy0, 0.84), (-sx, sy1, 0.88), M["Top"])
    cube((sx, sy0, 0.84), (W / 2, sy1, 0.88), M["Top"])
    S = M["Steel"]
    blk = cube((-sx, sy0, 0.68), (sx, sy1, zt), S)
    cut(blk, rbox((0.02, -0.52, zt - 0.18), (0.40, -0.12, zt + 0.05), 0.032, 5, S))       # the bowl, 0.18 deep
    cut(blk, rbox((-0.40, -0.52, zt - 0.009), (-0.03, -0.12, zt + 0.05), 0.006, 2, S))    # the drainer's dish
    bevel(blk, 0.003, 2)
    for k in range(9):                                                                    # its ribs, toward the bowl
        y = -0.50 + k * 0.045
        cube((-0.385, y - 0.004, zt - 0.010), (-0.05, y + 0.004, zt - 0.0045), S, 0.002)
    cyl(0.042, zt - 0.182, zt - 0.177, S, "z", (0.21, -0.32), 32, 0.001)                 # waste: ring and strainer
    cyl(0.031, zt - 0.182, zt - 0.1765, M["Drain"], "z", (0.21, -0.32), 32)
    save(name)


@model
def base_unit():
    kitchen("lsw_base_unit", 0.60, 1)


@model
def base_unit2():
    kitchen("lsw_base_unit2", 0.90, 2)


@model
def sink_unit():
    kitchen("lsw_sink_unit", 0.90, 2, sink=True)


@model
def base_carcass():
    kitchen("lsw_base_carcass", 0.60, 1, worktop=False)


@model
def base_carcass2():
    kitchen("lsw_base_carcass2", 0.90, 2, worktop=False)


def wall(name, W, n):
    """A wall cabinet 0.35 deep to its handles, 0.70 high; bars on the opening edges, near the bottom."""
    reset()
    M = mats("Body", "Handle")
    face = -0.35 + HP
    cube((-W / 2, face + T, 0), (W / 2, 0, 0.70), M["Body"], 0.002)
    fronts(-W / 2, W / 2, 0, 0.70, face, [("door", None, n)], M, door_at="bottom")
    save(name)


@model
def wall_unit():
    wall("lsw_wall_unit", 0.60, 1)


@model
def wall_unit2():
    wall("lsw_wall_unit2", 0.90, 2)


@model
def tap():
    """A chrome gooseneck mixer: round base at y = -0.03, body, side lever, the spout arching over to -Y."""
    reset()
    C = mats("Chrome")["Chrome"]
    y0, rt = -0.03, 0.0105                       # base centre, spout tube radius
    R = (0.22 - 0.03 - 0.0125) / 2               # arc radius: the nozzle's front reaches y = -0.22
    zc = 0.32 - rt - R                           # arc centre: its top reaches z = 0.32
    cyl(0.03, 0, 0.008, C, "z", (0, y0), 32, 0.003)
    cyl(0.021, 0.008, 0.16, C, "z", (0, y0), 32, 0.002)
    cyl(0.015, 0.16, 0.172, C, "z", (0, y0), 32, 0.002)       # swivel collar
    cyl(0.012, 0.021, 0.03, C, "x", (y0, 0.12), 24, 0.0015)   # lever hub on the right
    o = cube((0.0225, -0.005, 0), (0.0295, 0.005, 0.065), C, 0.0025)
    o.rotation_euler, o.location = (radians(-20), 0, 0), (0, y0, 0.12)
    cu = bpy.data.curves.new("spout", "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.use_fill_caps = "3D", rt, 6, True
    sp = cu.splines.new("POLY")
    pts = [(0, y0, 0.165)] + [(0, y0 - R + R * cos(pi * k / 24), zc + R * sin(pi * k / 24)) for k in range(25)]
    pts.append((0, y0 - 2 * R, zc - 0.02))
    sp.points.add(len(pts) - 1)
    for p, c in zip(sp.points, pts):
        p.co = (*c, 1)
    o = bpy.data.objects.new("spout", cu)
    bpy.context.collection.objects.link(o)
    keep(o, C)
    cyl(0.0125, zc - 0.05, zc - 0.012, C, "z", (0, y0 - 2 * R), 32, 0.002)   # the nozzle, aerator down
    save("lsw_tap")


@model
def hob():
    """A two-burner gas hob that sits on the worktop: black glass, brass burners with black caps, cast-iron spiders,
    two knobs at the front."""
    reset()
    M = mats("Glass", "Burner", "Iron", "Knob")
    I = M["Iron"]
    cube((-0.35, -0.42, 0), (0.35, 0, 0.008), M["Glass"], 0.003)
    for cx in (-0.17, 0.17):
        c = (cx, -0.20)
        cyl(0.06, 0.005, 0.012, M["Burner"], "z", c, 40, 0.002)      # spill ring
        cyl(0.047, 0.012, 0.026, M["Burner"], "z", c, 40, 0.0015)    # crown
        cyl(0.039, 0.026, 0.033, I, "z", c, 40, 0.002)               # cap
        cyl(0.0035, 0.008, 0.03, M["Burner"], "z", (cx + 0.055, -0.20), 8)   # igniter, thermocouple
        cyl(0.0025, 0.008, 0.026, M["Burner"], "z", (cx - 0.055, -0.20), 8)
        bpy.ops.mesh.primitive_torus_add(major_radius=0.119, minor_radius=0.005, major_segments=40, minor_segments=8,
                                         location=(*c, 0.022))
        active(I)
        for k in range(5):                                           # the spider's five arms, each on its own leg
            for lo, hi in (((0.06, -0.005, 0.049), (0.125, 0.005, 0.06)), ((0.113, -0.005, 0.008), (0.125, 0.005, 0.05)),
                           ((0.06, -0.004, 0.041), (0.068, 0.004, 0.05))):
                o = cube(lo, hi, I, 0.002)
                o.rotation_euler, o.location = (0, 0, radians(90 + 72 * k)), (*c, 0)
    for kx in (-0.17, 0.17):
        c = (kx, -0.375)
        cyl(0.026, 0.006, 0.011, M["Knob"], "z", c, 32, 0.0015)      # bezel
        cyl(0.021, 0.011, 0.032, M["Knob"], "z", c, 32, 0.003)
        cube((kx - 0.004, -0.394, 0.03), (kx + 0.004, -0.356, 0.042), M["Knob"], 0.002)   # grip
    save("lsw_hob")


# ---------------------------------------------------------------- living-room laminate
def sideboard(name, W, rows, D=0.45, H=0.85):
    """Recessed plinth 0.08, carcass, fronts, a 25 mm top overhanging the fronts and sides by 1 cm."""
    reset()
    M = mats("Body", "Top", "Plinth", "Handle", Body=OAK, Top=OAK_TOP)
    face, top = -D + HP, H - 0.025
    cube((-W / 2 + 0.04, face + 0.04, 0), (W / 2 - 0.04, -0.03, 0.08), M["Plinth"], 0.002)
    cube((-W / 2 + 0.01, face + T, 0.08), (W / 2 - 0.01, 0, top), M["Body"], 0.002)
    fronts(-W / 2 + 0.01, W / 2 - 0.01, 0.08, top, face, rows, M)
    cube((-W / 2, face - 0.01, top), (W / 2, 0, H), M["Top"], 0.003)
    save(name)


@model
def cabinet():
    sideboard("lsw_cabinet", 0.90, [("door", None, 2)])


@model
def cabinet_drawers():
    sideboard("lsw_cabinet_drawers", 0.90, [("drawer", 0.16, 2), ("door", None, 2)])


@model
def chest():
    sideboard("lsw_chest", 0.80, [("drawer", 0.17, 1), ("drawer", 0.18, 1), ("drawer", 0.19, 1), ("drawer", None, 1)])


@model
def wardrobe():
    """Two doors, long bar handles by the meeting edges, plinth recessed 3 cm, a stepped cornice."""
    reset()
    M = mats("Body", "Handle", "Plinth", Body=OAK)
    W, D, H, hp = 1.20, 0.60, 2.00, 0.03
    face, xs = -D + hp, 1.20 / 2 - 0.012
    cube((-xs, face + 0.03, 0), (xs, -0.02, 0.07), M["Plinth"], 0.002)
    cube((-xs, face + T, 0.07), (xs, 0, 1.94), M["Body"], 0.002)
    fronts(-xs, xs, 0.07, 1.94, face, [("door", None, 2)], M, door_at=1.05, L=0.5, hp=hp, r=0.006)
    cube((-W / 2 + 0.006, face - 0.008, 1.94), (W / 2 - 0.006, 0, 1.96), M["Body"], 0.003)
    cube((-W / 2, face - 0.015, 1.96), (W / 2, 0, H), M["Body"], 0.004)
    save("lsw_wardrobe")


def bookcase(name, N, W=0.90, D=0.35, H=1.80):
    """Two sides, a top panel at H-0.02..H, a recessed plinth, N boards (board k's top at 0.10 + k(H-0.12)/N,
    board 0 on the plinth), a hardboard back."""
    reset()
    M = mats("Body", "Back", Body=OAK)
    t, xi = 0.02, W / 2 - 0.02
    for s in (-1, 1):
        cube((min(s * W / 2, s * xi), -D, 0), (max(s * W / 2, s * xi), 0, H), M["Body"], 0.002)
    cube((-xi, -D, H - t), (xi, 0, H), M["Body"], 0.002)
    cube((-xi, -D + 0.02, 0), (xi, -D + 0.02 + T, 0.08), M["Body"], 0.002)
    for k in range(N):
        z = 0.10 + k * (H - 0.12) / N
        cube((-xi, -D + 0.004, z - t), (xi, -0.006, z), M["Body"], 0.002)
        print(f"BOARD {name} {k} top {z:.4f}")
    cube((-xi, -0.006, 0.08), (xi, 0, H - t), M["Back"])
    save(name)


@model
def shelf_unit():
    bookcase("lsw_shelf_unit", 5)


@model
def shelf_unit4():
    bookcase("lsw_shelf_unit4", 4)


@model
def shelf_open():
    """Open steel shelving: four slotted L-angle posts, sheet-steel boards with turned-down edges bolted inside them
    (board k's top at 0.10 + k(H-0.12)/N, the top board at H-0.02..H), no back, no sides."""
    reset()
    M = mats("Frame", "Board")
    F, Bd = M["Frame"], M["Board"]
    W, D, H, N, a, t, lip = 0.90, 0.40, 1.80, 5, 0.035, 0.002, 0.02   # flange width, steel gauge, board edge
    X, YS = W / 2 - 0.0025, (-D + 0.0025, -0.0025)       # posts' outer faces: 2.5 mm in, room for the bolt heads
    levels = [0.10 + k * (H - 0.12) / N for k in range(N)] + [H]
    for sx in (-1, 1):
        for Y in YS:
            ix, iy = -sx, (1 if Y < -D / 2 else -1)        # into the shelving
            x0 = sx * X
            for side in (True, False):                     # the flange in the side plane, the one in the front/back
                if side:
                    lo, hi = (min(x0, x0 + ix * t), min(Y, Y + iy * a), 0), (max(x0, x0 + ix * t), max(Y, Y + iy * a), H)
                    cx, cy, hx, hy = x0 + ix * t / 2, Y + iy * a / 2, 0.004, 0.004
                else:
                    lo, hi = (min(x0, x0 + ix * a), min(Y, Y + iy * t), 0), (max(x0, x0 + ix * a), max(Y, Y + iy * t), H)
                    cx, cy, hx, hy = x0 + ix * a / 2, Y + iy * t / 2, 0.004, 0.004
                o = cube(lo, hi, F)
                bm = bmesh.new()                           # a column of slots, 8 x 22 mm every 40 mm
                for k in range(44):
                    z = 0.03 + k * 0.04
                    for v in bmesh.ops.create_cube(bm, size=1)["verts"]:
                        v.co = (cx + v.co[0] * 2 * hx, cy + v.co[1] * 2 * hy, z + (v.co[2] + 0.5) * 0.022)
                me = bpy.data.meshes.new("slots")
                bm.to_mesh(me)
                bm.free()
                me.materials.append(F)
                sl = bpy.data.objects.new("slots", me)
                bpy.context.collection.objects.link(sl)
                sl.hide_render = True
                cut(o, sl)
            cube((min(x0, x0 + ix * a), min(Y, Y + iy * a), 0), (max(x0, x0 + ix * a), max(Y, Y + iy * a), 0.004), F, 0.001)
            for z in levels:                               # bolt heads through the board's edge
                cyl(0.0045, min(sx * X, sx * W / 2), max(sx * X, sx * W / 2), F, "x", (Y + iy * 0.018, z - lip / 2), 8)
                ye = -D if iy > 0 else 0
                cyl(0.0045, min(Y, ye), max(Y, ye), F, "y", (x0 + ix * 0.018, z - lip / 2), 8)
    x0, x1, y0, y1, s = -X + t, X - t, YS[0] + t, YS[1] - t, 0.0012
    for k, z in enumerate(levels):
        cube((x0, y0, z - s), (x1, y1, z), Bd, 0.0006)                                  # the sheet
        for lo, hi in (((x0, y0, z - lip), (x1, y0 + s, z)), ((x0, y1 - s, z - lip), (x1, y1, z)),
                       ((x0, y0, z - lip), (x0 + s, y1, z)), ((x1 - s, y0, z - lip), (x1, y1, z))):
            cube(lo, hi, Bd, 0.0005)                                                    # turned-down edges
        print(f"BOARD lsw_shelf_open {'top' if k == N else k} top {z:.4f}")
    save("lsw_shelf_open")


# ---------------------------------------------------------------- appliances
@model
def fridge():
    """Top-freezer fridge: rounded cabinet, two doors split at 1.20 with recessed grips by the left edge, grey gasket
    showing in the gaps, a kick grille, levelling feet."""
    reset()
    M = mats("Body", "Handle", "Seal", "Grille", Body=(lin(0.93, 0.93, 0.92), 0.25))
    B = M["Body"]
    bevel(cube((-0.325, -0.635, 0.012), (0.325, 0, 1.75), B), 0.025, 4)
    cube((-0.317, -0.642, 0.105), (0.317, -0.634, 1.741), M["Seal"], 0.003)
    for (z0, z1), (g0, g1) in (((0.10, 1.196), (0.93, 1.16)), ((1.204, 1.745), (1.225, 1.44))):
        d = bevel(cube((-0.325, -0.70, z0), (0.325, -0.642, z1), B), 0.012, 3)
        cut(d, rbox((-0.307, -0.72, g0), (-0.275, -0.676, g1), 0.009, 3, M["Handle"]))   # the grip pocket
    cube((0.27, -0.698, 1.195), (0.322, -0.65, 1.205), B, 0.002)          # middle hinge cover in the split
    cube((-0.30, -0.662, 0.02), (0.30, -0.652, 0.098), M["Grille"], 0.002)
    for k in range(5):
        z = 0.03 + k * 0.014
        cube((-0.29, -0.668, z), (0.29, -0.66, z + 0.006), M["Grille"], 0.0015)
    for x in (-0.29, 0.29):
        for y in (-0.6, -0.05):
            cyl(0.016, 0, 0.014, M["Grille"], "z", (x, y), 16, 0.002)
    save("lsw_fridge")


@model
def washer():
    """Top-loading washer: body on a recessed toe, top deck, smoked lid in a frame, raised sloping control panel at
    the back with a program dial, buttons, a display (Screen plane) and start button."""
    reset()
    M = mats("Body", "Glass", "Panel", "Screen", "Button", Body=(lin(0.93, 0.93, 0.92), 0.3),
             Glass=(lin(0.06, 0.07, 0.08), 0.05))
    B = M["Body"]
    cube((-0.27, -0.59, 0), (0.27, -0.01, 0.03), B, 0.003)
    cube((-0.28, -0.60, 0.03), (0.28, 0, 0.846), B, 0.006)
    cube((-0.28, -0.60, 0.844), (0.28, 0, 0.86), B, 0.004)                # top deck, a seam under it
    cube((-0.25, -0.585, 0.858), (0.25, -0.155, 0.866), B, 0.003)         # lid frame
    cube((-0.235, -0.57, 0.86), (0.235, -0.17, 0.873), M["Glass"], 0.005)
    cube((-0.06, -0.592, 0.856), (0.06, -0.578, 0.871), B, 0.004)         # lift tab
    # panel housing: a prism, its face sloping back from (y -0.145, z 0.872) to (y -0.11, z 0.92)
    prof = [(0, 0.86), (-0.145, 0.86), (-0.145, 0.872), (-0.11, 0.92), (0, 0.92)]
    bm = bmesh.new()
    L_, R_ = [bm.verts.new((-0.28, y, z)) for y, z in prof], [bm.verts.new((0.28, y, z)) for y, z in prof]
    bm.faces.new(L_[::-1])
    bm.faces.new(R_)
    for i in range(len(prof)):
        j = (i + 1) % len(prof)
        bm.faces.new((L_[i], L_[j], R_[j], R_[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("panel")
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new("panel", me)
    bpy.context.collection.objects.link(o)
    keep(o, B, 0.003)
    (ya, za), (yb, zb) = prof[2], prof[3]
    tilt = atan2(yb - ya, zb - za)                          # the face's lean back from vertical
    n = (0, -cos(tilt), sin(tilt))                          # its outward normal
    slen = ((yb - ya) ** 2 + (zb - za) ** 2) ** 0.5

    def on(s, off):                                         # a point on the face, s 0..1 up it, off out of it
        return (ya + s * (yb - ya) + off * n[1], za + s * (zb - za) + off * n[2])

    o = cube((-0.265, -0.0015, -slen * 0.42), (0.265, 0.0015, slen * 0.42), M["Panel"], 0.001)   # the fascia
    o.rotation_euler, o.location = (-tilt, 0, 0), (0, *on(0.5, 0.0012))
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0.13, *on(0.5, 0.0032)), rotation=(radians(90) - tilt, 0, 0))
    o = bpy.context.object
    o.scale = (0.10, slen * 0.5, 1)
    keep(o, M["Screen"])
    for x in (-0.11, -0.075, -0.04, -0.005, 0.03):          # a row of buttons
        o = cube((-0.013, -0.003, -0.0065), (0.013, 0.003, 0.0065), M["Button"], 0.002)
        o.rotation_euler, o.location = (-tilt, 0, 0), (x, *on(0.5, 0.003))
    for x, r, h in ((-0.2, 0.018, 0.011), (0.225, 0.012, 0.007)):   # program dial, start button
        bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=r, depth=h, location=(x, *on(0.5, h / 2)),
                                            rotation=(radians(90) - tilt, 0, 0))
        active(M["Button"], 0.003)
    save("lsw_washer")


for name, f in MODELS.items():
    if ONLY is None or name in ONLY or name[4:] in ONLY:
        f()
