"""The prologue's evening in the HDB flat: the built-in bath (filmed close), a takeaway paper bag with dinner in it, the
cat's donut bed, and the bathroom mirror's frame (its opening left empty: the game puts its own mirror surface there).
Metres, back on the wall at y = 0, front on -Y (UE +Y, "N"), bottom at z = 0, centred on x. Each model is snapped to its
box (the game stretches it to the blocks' box) and written to OUT_DIR/lsw_<name>/lsw_<name>.gltf.
Run: blender -b --factory-startup --python tools/blender/evening.py -- <OUT_DIR> [name,name,...]"""
import bpy, bmesh, sys, os
from math import radians, sin, cos, tan, atan2, pi, sqrt, exp
from mathutils import Vector, noise
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import reset, mat, cube, keep, export, made

args = sys.argv[sys.argv.index("--") + 1:]
OUT = args[0]
ONLY = {n.removeprefix("lsw_") for n in args[1].split(",")} if len(args) > 1 and args[1] else None
lin = lambda *c: tuple(v ** 2.2 for v in c)   # picked as sRGB; glTF base colours are linear
smooth = lambda e0, e1, x: (lambda t: t * t * (3 - 2 * t))(max(0.0, min(1.0, (x - e0) / (e1 - e0))))
nz = lambda p, f: noise.noise(Vector(p) * f)  # smooth, repeatable noise, about -1..1


# ---- shapes -----------------------------------------------------------------------------------------------------------

def obj(verts, faces, m):
    me = bpy.data.meshes.new("p")
    me.from_pydata([tuple(v) for v in verts], [], faces)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new("p", me)
    bpy.context.collection.objects.link(o)
    return keep(o, m)


def loft(rings, m, cap0=False, cap1=False, wrap=False):
    """Quads between closed rings of equal length; wrap: the last ring joins the first."""
    n, R = len(rings[0]), len(rings)
    faces = [(i * n + j, i * n + (j + 1) % n, (i + 1) % R * n + (j + 1) % n, (i + 1) % R * n + j)
             for i in range(R if wrap else R - 1) for j in range(n)]
    if cap0:
        faces.append(tuple(range(n)))
    if cap1:
        faces.append(tuple(range((R - 1) * n, R * n)))
    return obj([p for r in rings for p in r], faces, m)


def rounded(pts, radii, seg=6):
    """A closed 2D outline with corner i filleted to radii[i]."""
    n, out = len(pts), []
    radii = radii if isinstance(radii, (list, tuple)) else [radii] * n
    for i in range(n):
        p0, p1, p2, r = Vector(pts[i - 1]), Vector(pts[i]), Vector(pts[(i + 1) % n]), radii[i]
        d1, d2 = (p0 - p1).normalized(), (p2 - p1).normalized()
        ang = d1.angle(d2)
        c = p1 + (d1 + d2).normalized() * (r / sin(ang / 2))
        a, b = p1 + d1 * (r / tan(ang / 2)) - c, p1 + d2 * (r / tan(ang / 2)) - c
        t0 = atan2(a.y, a.x)
        dt = (atan2(b.y, b.x) - t0 + pi) % (2 * pi) - pi
        out += [(c.x + r * cos(t0 + dt * k / seg), c.y + r * sin(t0 + dt * k / seg)) for k in range(seg + 1)]
    return out


def revolve(prof, m, warp, n=64, wrap=False):
    """Turn an (r, z) profile, bottom to top, round a vertical axis; warp(phi, r, z) places each point (so soft things
    can sag and bulge). An end at r = 0 is capped flat at the next ring; wrap: the profile is a closed loop (a ring)."""
    cap0, cap1 = not wrap and prof[0][0] == 0, not wrap and prof[-1][0] == 0
    prof = prof if wrap else [p for p in prof if p[0] > 0]
    return loft([[warp(2 * pi * j / n, r, z) for j in range(n)] for r, z in prof], m, cap0, cap1, wrap)


def lathe(prof, m, at, axis=(0, 0, 1), n=32):
    q = Vector((0, 0, 1)).rotation_difference(Vector(axis))
    return revolve(prof, m, lambda f, r, z: Vector(at) + q @ Vector((r * cos(f), r * sin(f), z)), n)


def moulding(x0, x1, z0, z1, prof, m):
    """A mitred frame standing in the x-z plane: prof is its closed section as (u in from the outer edge, y)."""
    return loft([[(x0 + u, y, z0 + u), (x1 - u, y, z0 + u), (x1 - u, y, z1 - u), (x0 + u, y, z1 - u)] for u, y in prof],
                m, wrap=True)


def flip_up(o):
    """Turn an open shell's faces so its biggest face (a floor) looks up: the side that is seen."""
    bm = bmesh.new()
    bm.from_mesh(o.data)
    if max(bm.faces, key=lambda f: f.calc_area()).normal.z < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.to_mesh(o.data)
    bm.free()


# ---- save -------------------------------------------------------------------------------------------------------------

def save(name, W, D, H):
    """Apply every transform, snap the whole to x [-W/2, W/2], y [-D, 0], z [0, H] (RAW says how far off it was built;
    every part then has its origin at the world origin, so the glTF node has no translation), and export."""
    bpy.ops.object.select_all(action="DESELECT")
    for o in made:
        o.select_set(True)
    bpy.context.view_layer.objects.active = made[0]
    bpy.ops.object.convert(target="MESH")
    made[:] = list(bpy.context.selected_objects)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    vs = [v.co for o in made for v in o.data.vertices]
    mn = [min(v[i] for v in vs) for i in range(3)]
    mx = [max(v[i] for v in vs) for i in range(3)]
    lo, hi = (-W / 2, -D, 0.0), (W / 2, 0.0, H)
    print("RAW", name, "size", " x ".join(f"{b - a:.4f}" for a, b in zip(mn, mx)))
    for o in made:
        for v in o.data.vertices:
            v.co = Vector([lo[i] + (v.co[i] - mn[i]) * (hi[i] - lo[i]) / (mx[i] - mn[i]) for i in range(3)])
    os.makedirs(os.path.join(OUT, name), exist_ok=True)
    export(name, os.path.join(OUT, name, f"{name}.gltf"))
    o = bpy.context.view_layer.objects.active
    print("DONE", name, f"{W} x {D} x {H}", "tris", sum(len(p.vertices) - 2 for p in o.data.polygons),
          "slots", ",".join(m.name for m in o.data.materials))


MODELS = {}


def model(W, D, H):
    def reg(f):
        MODELS[f.__name__] = (f, W, D, H)
        return f
    return reg


# ---- the models -------------------------------------------------------------------------------------------------------

@model(1.70, 0.75, 0.53)
def bath():
    """Built-in acrylic bath in a recess (walls at the back and both ends): a 5 cm rolled rim, a rounded basin with a
    reclining back at -X and a flat floor, the chrome pop-up plug and overflow plate at the +X end; the apron panel
    tucked under the rim's front, a shadow gap above the floor."""
    enamel = mat("Enamel", lin(0.95, 0.95, 0.94), 0.15)
    chrome = mat("Chrome", lin(0.84, 0.85, 0.87), 0.25, 0.3)
    panel = mat("Panel", lin(0.94, 0.94, 0.93), 0.25)
    X, Y, TOP = 0.85, -0.75, 0.53
    ZF, ZW, RR, SEG = 0.13, 0.518, 0.012, 10     # the floor, the top of the basin's walls, the rim's inner roll
    # each wall: where its top is, its lean from vertical (degrees), the cove's radius into the floor
    wall = {"L": (-0.788, 24, 0.08), "R": (0.788, 5, 0.07), "F": (-0.688, 7, 0.07), "B": (-0.062, 9, 0.075)}

    def h(s, z):
        """How far a wall stands out past the floor's edge at height z above the floor: a cove, then the leaning wall
        tangent to it."""
        th, R = radians(wall[s][1]), wall[s][2]
        zt = R * (1 - sin(th))
        return sqrt(max(0.0, R * R - (R - z) ** 2)) if z <= zt else R * cos(th) + tan(th) * (z - zt)

    zw = ZW - ZF
    WL, WR, WF, WB = (h(s, zw) for s in "LRFB")
    xa, xb, ya, yb = wall["L"][0] + WL, wall["R"][0] - WR, wall["F"][0] + WF, wall["B"][0] - WB   # the flat floor
    print("BATH floor x %.3f..%.3f y %.3f..%.3f" % (xa, xb, ya, yb))

    def ring(x0, x1, y0, y1, r, z):
        """A rounded rectangle at height z, its straight sides cut into short spans (long thin faces shade badly)."""
        c, k, out = rounded([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], r, SEG), SEG + 1, []
        for i, n in enumerate((12, 4, 12, 4)):
            p, q = Vector(c[i * k + SEG]), Vector(c[(i + 1) % 4 * k])
            out += c[i * k:(i + 1) * k] + [tuple(p.lerp(q, j / n)) for j in range(1, n)]
        return [(x, y, z) for x, y in out]

    def basin(dL, dR, dF, dB, z):
        """The floor's outline grown by d on each side, its corners rounding out as it grows."""
        r = [0.09 + 0.4 * (a + b) for a, b in ((dL, dF), (dR, dF), (dR, dB), (dL, dB))]
        return ring(xa - dL, xb + dR, ya - dF, yb + dB, r, z)

    rings = []
    for o, z in ((0.02, 0.485), (0.006, 0.487), (0.001, 0.493), (0, 0.501), (0, 0.515), (0.0025, 0.5255),
                 (0.0075, 0.5292), (0.014, 0.53)):          # the rim's front bullnose, from under its lip
        e = 0.15 * o                                         # the back and ends meet the walls nearly square
        rings.append(ring(-X + e, X - e, Y + o, -e, 0.004 + e, z))
    for e, z in [(RR + 0.006, 0.5298)] + [(RR * (1 + cos(radians(a))), TOP - RR + RR * sin(radians(a)))
                                          for a in (90, 112.5, 135, 157.5, 180)]:   # the deck rolls into the basin
        rings.append(basin(WL + e, WR + e, WF + e, WB + e, z))
    for z in (0.33, 0.25, 0.18, 0.13, 0.095, 0.07, 0.05, 0.035, 0.022, 0.012, 0.005, 0.0015, 0.0):
        rings.append(basin(h("L", z), h("R", z), h("F", z), h("B", z), ZF + z))
    flip_up(loft(rings, enamel, cap1=True))

    px, py = xb - 0.085, (ya + yb) / 2                    # the pop-up plug, on the floor at the +X end
    lathe([(0, -0.002), (0.036, -0.002), (0.036, 0.0012), (0.033, 0.0032), (0.024, 0.0047), (0.012, 0.0056),
           (0, 0.0058)], chrome, (px, py, ZF), n=40)
    th = radians(wall["R"][1])                             # the overflow, square to the end wall
    n = Vector((-cos(th), 0, sin(th)))
    at = Vector((xb + h("R", 0.28), py, ZF + 0.28)) - 0.0015 * n
    lathe([(0, -0.002), (0.033, -0.002), (0.033, 0.001), (0.0305, 0.0033), (0.02, 0.0047), (0, 0.005)], chrome, at, n, 40)
    lathe([(0, 0.004), (0.011, 0.004), (0.011, 0.0085), (0.0092, 0.0106), (0, 0.011)], chrome, at, n, 24)

    for lo, hi, w in (((-0.8495, -0.738, 0.018), (0.8495, -0.70, 0.492), 0.004),    # the apron, up under the lip
                      ((-0.8495, -0.712, 0.0), (0.8495, -0.69, 0.02), 0.002)):       # the plinth set back: a shadow gap
        b = cube(lo, hi, panel).modifiers.new("b", "BEVEL")   # 2 segments: hard enough that the big face stays flat
        b.width, b.segments, b.limit_method = w, 2, "ANGLE"
    for x0, x1 in ((-0.845, -0.84), (0.84, 0.845)):                          # the carcass, just off the recess's walls
        cube((x0, -0.70, 0.0), (x1, -0.005, 0.49), panel)
    cube((-0.845, -0.01, 0.0), (0.845, -0.005, 0.49), panel)


@model(0.24, 0.16, 0.28)
def paper_bag():
    """Brown kraft takeaway bag with dinner in it: the panels pushed out a little by the food, the side gussets creased,
    folding in at the shoulders where the top closes flat, and the top folded over twice toward the front; a printed
    patch on the front."""
    paper = mat("Paper", lin(0.70, 0.54, 0.38), 0.85)
    ink = mat("Print", lin(0.93, 0.91, 0.86), 0.75)
    XH, F0, B0, ZS, ZN = 0.1188, -0.1572, -0.0028, 0.185, 0.246   # half width, front, back, shoulder, neck
    YC, T, NF, NS = -0.083, 0.003, 25, 9                           # the closed neck's middle and half thickness
    G = (B0 - F0) / 2                                              # half the gusset's width

    def belly(z, u):
        return 0.0028 * sin(pi * min(1.0, z / 0.2)) * sqrt(max(0.0, 1 - u * u))

    def panel(z, side):
        t = max(0.0, min(1.0, (z - ZS) / (ZN - ZS)))
        s = 0.5 * smooth(0, 1, t) + 0.5 * (1 - (1 - t) ** 2)    # a fold at the shoulder, easing into the neck
        return s, (F0 + s * (YC - T - F0)) if side < 0 else (B0 + s * (YC + T - B0))

    def crumple(x, z, k):
        """Soft dents and a few sharper creases (where the ridged noise crosses zero)."""
        return 0.0016 * nz((x + k, 0.4 * k, z), 16) + 0.0009 * (0.5 - abs(nz((x - k, 1.3 * k, z), 34)))

    def front_y(x, z):
        s, y = panel(z, -1)
        return y - belly(z, x / XH) * (1 - s) + crumple(x, z, 3.1)

    def back_y(x, z):
        s, y = panel(z, 1)
        return y + belly(z, x / XH) * (1 - s) - crumple(x, z, -2.3)

    def section(z):
        (s, yf), (_, yb) = panel(z, -1), panel(z, 1)
        g = sqrt(max(0.0, G * G - ((yb - yf) / 2) ** 2)) + 0.0025   # the gusset folds in as the top closes
        pts = [(XH * (-1 + 2 * i / (NF - 1)), 0, z) for i in range(NF)]
        pts = [(x, front_y(x, z), z) for x, _, z in pts]
        for sx, y0, y1 in ((1, yf, yb), (-1, yb, yf)):
            for j in range(1, NS + 1):
                v = j / (NS + 1)
                y = y0 + (y1 - y0) * v
                pts.append((sx * (XH - g * (1 - abs(2 * v - 1)) + crumple(y, z, 5.0 * sx)), y, z))
            if sx == 1:
                pts += [(x, back_y(x, z), z) for x in (XH * (1 - 2 * i / (NF - 1)) for i in range(NF))]
        return pts

    zs = [0.0, 0.004] + [0.012 + 0.01 * k for k in range(18)] + [0.19, 0.197, 0.204, 0.21, 0.216, 0.222, 0.228,
                                                                 0.233, 0.238, 0.242, 0.246, 0.252, 0.26, 0.266, 0.272]
    loft([section(z) for z in zs], paper, cap0=True, cap1=True)

    BB, secs = YC + T - 0.0012, []                         # the folded-over top: a flattened roll on the front
    for i in range(33):
        u = -1 + 2 * i / 32
        x, e = 0.1195 * u, smooth(0.8, 1.0, abs(u))
        yf = YC - T - 0.0065 - 0.0012 * nz((x, 7.0, 1.0), 20) - 0.0015 * (1 - u * u) + 0.0025 * e
        zb = 0.248 + 0.0018 * nz((x, 5.0, 0.0), 25) + 0.002 * e
        zt = 0.2795 - 0.001 * abs(nz((x, 9.0, 2.0), 30)) - 0.0015 * e
        secs.append([(x, y, z) for y, z in rounded([(yf, zb), (BB, zb + 0.008), (BB, zt), (yf, zt)],
                                                   [0.0025, 0.002, 0.005, 0.005], 4)])
    loft(secs, paper, cap0=True, cap1=True)

    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0.112), rotation=(radians(90), 0, 0))
    o = keep(bpy.context.object, ink)                       # the printed patch, laid on the front's crumples
    o.scale = (0.12, 0.085, 1)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=11, use_grid_fill=True)
    for v in bm.verts:
        v.co.y = front_y(v.co.x, v.co.z) - 0.0012
    bm.to_mesh(o.data)
    bm.free()


@model(0.54, 0.54, 0.14)
def cat_bed():
    """Round plush donut bed: a fat bolster ring, flat where it sits, its top rolling inward over a sunken round cushion;
    squashed and uneven, lowest at the front where the cat steps in."""
    fabric = mat("Fabric", lin(0.70, 0.64, 0.58), 0.95)
    pad = mat("Cushion", lin(0.86, 0.82, 0.77), 0.95)
    CY, RC, A, ZC, B = -0.27, 0.197, 0.068, 0.067, 0.067

    prof = []
    for k in range(44):                                    # the bolster's section, from the floor round the outside
        t = -pi / 2 + 2 * pi * k / 44
        c, s = cos(t), sin(t)
        e = 2 / (3.5 if s < 0 else 2.2)                    # squarer below (it sits), rounder on top
        z = ZC + B * abs(s) ** e * (1 if s >= 0 else -1)
        r = RC + A * abs(c) ** e * (1 if c >= 0 else -1) - 0.016 * max(0.0, (z - ZC) / B) ** 1.5
        prof.append((r, z))

    def bolster(f, r, z):
        d = atan2(sin(f + pi / 2), cos(f + pi / 2))         # angle from the front
        hz = 1 + 0.035 * sin(2 * f + 0.6) + 0.025 * sin(3 * f + 1.9) - 0.1 * exp(-(d / 0.55) ** 2)
        w = 1 + 0.03 * sin(2 * f + 2.2) + 0.06 * exp(-(d / 0.55) ** 2)
        rc = RC + 0.004 * sin(2 * f + 1.1)
        dr, dz = Vector((r - RC, z - ZC)).normalized()
        p = (r * cos(f), r * sin(f), z)                      # lumps in the stuffing, tufts in the pile
        fluff = 0.004 * nz(p, 11) + 0.0022 * nz(p, 32) + 0.001 * nz(p, 70) if z > 0.006 else 0.0
        rr = rc + (r - RC) * w + fluff * dr
        return (rr * cos(f), CY + rr * sin(f), max(0.0, z * hz + fluff * dz))

    revolve(prof, fabric, bolster, 96, wrap=True)

    def cushion(f, r, z):
        p = Vector((r * cos(f), r * sin(f), z))
        dz = 0.004 * nz((p.x, p.y, 0.3), 9) + 0.0012 * nz(p, 35) if z > 0.03 else 0.0
        return (p.x, CY + p.y, z + dz)

    revolve([(0, 0.004), (0.165, 0.004), (0.171, 0.012), (0.169, 0.03), (0.16, 0.044), (0.14, 0.053), (0.11, 0.057),
             (0.075, 0.056), (0.045, 0.053), (0.02, 0.0505), (0.005, 0.05), (0, 0.05)], pad, cushion, 96)


@model(0.64, 0.03, 0.74)
def mirror_frame():
    """Slim brushed-aluminium bathroom mirror frame: a 2 cm border, flat on the face then bevelled down toward the
    opening, mitred at the corners, on a dark backing plate that shows as a shadow line at the wall. The 0.60 x 0.70
    opening is empty, front to back."""
    metal = mat("Frame", lin(0.76, 0.77, 0.78), 0.4, 0.3)
    back = mat("Back", lin(0.17, 0.17, 0.18), 0.6)
    moulding(-0.32, 0.32, 0, 0.74, [(0, -0.004), (0, -0.027), (0.0009, -0.0292), (0.003, -0.03), (0.0085, -0.03),
                                    (0.0097, -0.0296), (0.0172, -0.0221), (0.0182, -0.0216), (0.0193, -0.0216),
                                    (0.0199, -0.0213), (0.02, -0.0206), (0.02, -0.004)], metal)
    moulding(-0.32, 0.32, 0, 0.74, [(0.003, 0), (0.003, -0.0035), (0.0035, -0.0042), (0.0185, -0.0042), (0.0185, 0)],
             back)


for name, (f, W, D, H) in MODELS.items():
    if ONLY and name not in ONLY:
        continue
    reset()
    f()
    save(f"lsw_{name}", W, D, H)
