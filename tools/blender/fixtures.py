"""Fittings for the HDB flats (living room, kitchen, bathroom, bedroom) and the void deck: two tables, a padded bench, a
digital piano, a kitchen worktop and cooker hood, the aircon, a set-top box, the family altar's dressing and a votive,
the bathroom's basin, mirror cabinet, shower set, towel rail, shelf, vent, squeegee and roll holder, a laundry basket,
a standing mirror, a ceiling lamp, a drying rack and the bike rack. Metres, back on the wall at y = 0, front on -Y
(UE +Y, "N"), bottom at z = 0, centred on x. Each model is snapped to its box (the game stretches it to the blocks'
box) and written to OUT_DIR/lsw_<name>/lsw_<name>.gltf.
Run: blender -b --factory-startup --python tools/blender/fixtures.py -- <OUT_DIR> [name,name,...]"""
import bpy, bmesh, sys, os, random
from math import radians, sin, cos, tan, asin, atan2, pi, sqrt
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import reset, mat, cube, active, keep, export, made

args = sys.argv[sys.argv.index("--") + 1:]
OUT = args[0]
ONLY = set(args[1].split(",")) if len(args) > 1 else None
lin = lambda *c: tuple(v ** 2.2 for v in c)   # picked as sRGB; glTF base colours are linear


def metal(name, rgb, rough=0.3):
    """Steel, chrome, brass: mostly dielectric, or it reads black under the game's night lighting."""
    return mat(name, lin(*rgb), rough, 0.3)


# ---- shapes -----------------------------------------------------------------------------------------------------------

def obj(verts, faces, m, bevel=0.0, segs=3):
    me = bpy.data.meshes.new("p")
    me.from_pydata([tuple(v) for v in verts], [], faces)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new("p", me)
    bpy.context.collection.objects.link(o)
    return keep(o, m, bevel, segs)


def loft(rings, m, bevel=0.0, cap0=False, cap1=False, wrap=False, skip=None):
    """Quads between closed rings of equal length; wrap: the last ring joins the first; skip(i, j): leave out the quad
    between rings i, i+1 at points j, j+1 (a hole)."""
    n, R = len(rings[0]), len(rings)
    faces = []
    for i in range(R if wrap else R - 1):
        a, b = i * n, (i + 1) % R * n
        for j in range(n):
            if not (skip and skip(i, j)):
                k = (j + 1) % n
                faces.append((a + j, a + k, b + k, b + j))
    if cap0:
        faces.append(tuple(range(n)))
    if cap1:
        faces.append(tuple(range((R - 1) * n, R * n)))
    return obj([p for r in rings for p in r], faces, m, bevel)


def extrude(poly, axis, a0, a1, m, bevel=0.0):
    """A prism: poly is a closed outline in the other two axes ("x": (y, z), "y": (x, z), "z": (x, y)), run a0 to a1."""
    put = {"x": lambda p, a: (a, p[0], p[1]), "y": lambda p, a: (p[0], a, p[1]), "z": lambda p, a: (p[0], p[1], a)}[axis]
    return loft([[put(p, a0) for p in poly], [put(p, a1) for p in poly]], m, bevel, True, True)


def rounded(pts, radii, seg=6):
    """A closed 2D outline with corner i filleted to radii[i] (0: sharp)."""
    n, out = len(pts), []
    radii = radii if isinstance(radii, (list, tuple)) else [radii] * n
    for i in range(n):
        p0, p1, p2, r = Vector(pts[i - 1]), Vector(pts[i]), Vector(pts[(i + 1) % n]), radii[i]
        if r <= 0:
            out.append(tuple(p1))
            continue
        d1, d2 = (p0 - p1).normalized(), (p2 - p1).normalized()
        ang = d1.angle(d2)
        c = p1 + (d1 + d2).normalized() * (r / sin(ang / 2))
        a, b = p1 + d1 * (r / tan(ang / 2)) - c, p1 + d2 * (r / tan(ang / 2)) - c
        t0 = atan2(a.y, a.x)
        dt = (atan2(b.y, b.x) - t0 + pi) % (2 * pi) - pi
        out += [(c.x + r * cos(t0 + dt * k / seg), c.y + r * sin(t0 + dt * k / seg)) for k in range(seg + 1)]
    return out


def rrect(cx, cy, hx, hy, r, seg=6):
    return rounded([(cx - hx, cy - hy), (cx + hx, cy - hy), (cx + hx, cy + hy), (cx - hx, cy + hy)], r, seg)


def resample(pts, n):
    """n points evenly spaced round a closed outline (so rings of different sizes line up point for point)."""
    P = [Vector(p) for p in pts] + [Vector(pts[0])]
    L = [0.0]
    for i in range(1, len(P)):
        L.append(L[-1] + (P[i] - P[i - 1]).length)
    out, j = [], 0
    for k in range(n):
        s = L[-1] * k / n
        while L[j + 1] < s:
            j += 1
        out.append(tuple(P[j].lerp(P[j + 1], (s - L[j]) / max(L[j + 1] - L[j], 1e-9))))
    return out


def supell(cx, cy, ax, ay, k, n=64, clip=None, s=1.0, about=(0.0, 0.0)):
    """A superellipse from the front centre round, y clipped at `clip` (a flat back), scaled s about `about`."""
    out = []
    for j in range(n):
        a = -pi / 2 + 2 * pi * j / n
        c, d = cos(a), sin(a)
        x = cx + ax * abs(c) ** (2 / k) * (1 if c >= 0 else -1)
        y = cy + ay * abs(d) ** (2 / k) * (1 if d >= 0 else -1)
        y = y if clip is None else min(y, clip)
        out.append((about[0] + (x - about[0]) * s, about[1] + (y - about[1]) * s))
    return out


def lathe(profile, m, at=(0, 0), n=32, sy=1.0, wrap=False, bevel=0.0):
    """Turn an (r, z) profile, bottom to top, round a vertical axis at `at`. An end at r = 0 is capped flat at the next
    ring; sy squashes it in y (an oval bottle); wrap: the profile is a closed loop (a ring, a roll)."""
    cap0, cap1 = not wrap and profile[0][0] == 0, not wrap and profile[-1][0] == 0
    prof = profile if wrap else [p for p in profile if p[0] > 0]
    rings = [[(at[0] + r * cos(2 * pi * j / n), at[1] + sy * r * sin(2 * pi * j / n), z) for j in range(n)] for r, z in prof]
    return loft(rings, m, bevel, cap0, cap1, wrap)


def moulding(x0, x1, z0, z1, prof, m, bevel=0.0):
    """A mitred picture frame standing in the x-z plane: prof is its section as (u in from the outer edge, y)."""
    rings = [[(x0 + u, y, z0 + u), (x1 - u, y, z0 + u), (x1 - u, y, z1 - u), (x0 + u, y, z1 - u)] for u, y in prof]
    return loft(rings, m, bevel, wrap=True)


def frustum(b, t, z0, z1, m, bevel=0.0):
    """A hipped block from rectangle b at z0 up to rectangle t at z1; b, t: (x0, y0, x1, y1)."""
    v = [(b[0], b[1], z0), (b[2], b[1], z0), (b[2], b[3], z0), (b[0], b[3], z0),
         (t[0], t[1], z1), (t[2], t[1], z1), (t[2], t[3], z1), (t[0], t[3], z1)]
    return obj(v, [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], m, bevel)


def soft_box(lo, hi, e, m, dome=0.0, level=2):
    """Upholstery: a cube cage with edge loops e in from each face, smoothed (so its edges round off to about e) and
    its top puffed up by `dome`."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=3, use_grid_fill=True)
    tabs = [(lo[i], lo[i] + e, (lo[i] + hi[i]) / 2, hi[i] - e, hi[i]) for i in range(3)]
    for v in bm.verts:
        ix = [round((v.co[i] + 0.5) * 4) for i in range(3)]
        v.co = Vector([tabs[i][ix[i]] for i in range(3)])
        if ix[2] == 4 and 0 < ix[0] < 4 and 0 < ix[1] < 4:
            v.co.z += dome * (1.0 if ix[0] == ix[1] == 2 else 0.7 if 2 in ix[:2] else 0.45)
    me = bpy.data.meshes.new("p")
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new("p", me)
    bpy.context.collection.objects.link(o)
    keep(o, m)
    s = o.modifiers.new("s", "SUBSURF")
    s.levels = s.render_levels = level
    return o


def cyl(r, z0, z1, m, at=(0, 0), n=32, r2=None, bevel=0.0):
    if r2 is None:
        bpy.ops.mesh.primitive_cylinder_add(vertices=n, radius=r, depth=z1 - z0, location=(*at, (z0 + z1) / 2))
    else:
        bpy.ops.mesh.primitive_cone_add(vertices=n, radius1=r, radius2=r2, depth=z1 - z0, location=(*at, (z0 + z1) / 2))
    return active(m, bevel)


def rod(p0, p1, r, m, n=16, r2=None, bevel=0.0):
    """A cylinder (or cone, r to r2) from p0 to p1."""
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    o = cyl(r, -d.length / 2, d.length / 2, m, (0, 0), n, r2, bevel)
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = d.to_track_quat("Z", "X" if abs(d.normalized().y) > 0.9 else "Y")
    o.location = (p0 + p1) / 2
    return o


def beam(p0, p1, w, t, m, bevel=0.0):
    """A box section from p0 to p1 (both at the same x): w across x, t across the other way."""
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    o = cube((-w / 2, -t / 2, -d.length / 2), (w / 2, t / 2, d.length / 2), m, bevel)
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = d.to_track_quat("Z", "Y")     # local Y kept nearest world Z, so w stays along x
    o.location = (p0 + p1) / 2
    return o


def sphere(at, r, m, seg=16, rings=10, scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings, radius=r, location=at)
    o = active(m)
    o.scale = scale
    return o


def torus(at, R, r, m, rot=(0, 0, 0), maj=32, mi=8):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=maj, minor_segments=mi,
                                     location=at, rotation=rot)
    return active(m)


def fillet(pts, r, seg=6):
    """Round the inside corners of an open 3D polyline to radius r (a bent tube)."""
    P = [Vector(p) for p in pts]
    out = [P[0]]
    for p0, p1, p2 in zip(P, P[1:], P[2:]):
        d1, d2 = (p0 - p1).normalized(), (p2 - p1).normalized()
        ang = d1.angle(d2)
        c = p1 + (d1 + d2).normalized() * (r / sin(ang / 2))
        a, b = p1 + d1 * (r / tan(ang / 2)) - c, p1 + d2 * (r / tan(ang / 2)) - c
        axis, tot = a.cross(b).normalized(), a.angle(b)
        out += [c + Matrix.Rotation(tot * k / seg, 3, axis) @ a for k in range(seg + 1)]
    return out + [P[-1]]


def pipe(pts, r, m, sides=12, round_r=0.0, closed=False, smooth=False):
    """A tube of radius r along pts: corners rounded to round_r, or a smooth spline through them."""
    if round_r:
        pts = fillet(pts, round_r)
    cu = bpy.data.curves.new("c", "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth, cu.bevel_resolution = r, max(0, (sides - 4) // 2)   # a round bevel has 4 + 2 * resolution sides
    cu.use_fill_caps = not closed
    if smooth:
        sp = cu.splines.new("BEZIER")
        sp.bezier_points.add(len(pts) - 1)
        for bp, p in zip(sp.bezier_points, pts):
            bp.co = p
            bp.handle_left_type = bp.handle_right_type = "AUTO"
        cu.resolution_u = 8
    else:
        sp = cu.splines.new("POLY")
        sp.points.add(len(pts) - 1)
        for pt, p in zip(sp.points, pts):
            pt.co = (*p, 1.0)
    sp.use_cyclic_u = closed
    o = bpy.data.objects.new("c", cu)
    bpy.context.collection.objects.link(o)
    return keep(o, m)


def plane(x0, x1, z0, z1, y, m):
    """A face for a picture: facing -Y, UVs 0..1 with u along +X and v up."""
    bpy.ops.mesh.primitive_plane_add(size=1, location=((x0 + x1) / 2, y, (z0 + z1) / 2), rotation=(radians(90), 0, 0))
    o = active(m)
    o.scale = (x1 - x0, z1 - z0, 1)
    return o


def xform(objs, M):
    bpy.context.view_layer.update()                        # matrix_world is stale until the view layer updates
    for o in objs:
        o.matrix_world = M @ o.matrix_world


def shift(prof, dz):
    return [(r, z + dz) for r, z in prof]


# ---- save -------------------------------------------------------------------------------------------------------------

def save(name, W, D, H):
    """Apply every modifier and transform, snap the whole to x [-W/2, W/2], y [-D, 0], z [0, H] (the RAW line says how
    far off it was built), and export."""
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
    print("RAW", name, " ".join(f"{a:.4f}..{b:.4f}" for a, b in zip(mn, mx)),
          "size", " x ".join(f"{b - a:.4f}" for a, b in zip(mn, mx)))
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


# ---- living room, dining ----------------------------------------------------------------------------------------------

@model(1.20, 0.80, 0.75)
def table():
    """Dining table: a 30 mm top with eased edges, an apron, four square legs tapered on their inside faces."""
    top, leg = mat("Top", lin(0.56, 0.39, 0.25), 0.45), mat("Leg", lin(0.48, 0.32, 0.2), 0.5)
    cube((-0.6, -0.8, 0.72), (0.6, 0, 0.75), top, 0.006)
    s, i = 0.055, 0.035                                    # leg section at the top; its inset from the top's edge
    for sx in (-1, 1):
        for cy, dy in ((-0.8 + i, 1), (-i, -1)):
            cx = sx * (0.6 - i)                            # the leg's outer corner
            o = cube((min(cx, cx - sx * s), min(cy, cy + dy * s), 0), (max(cx, cx - sx * s), max(cy, cy + dy * s), 0.72), leg, 0.003)
            for v in o.data.vertices:                      # 55 mm at the top to 33 mm at the foot
                if v.co.z < 0.01:
                    v.co.x, v.co.y = cx + (v.co.x - cx) * 0.6, cy + (v.co.y - cy) * 0.6
    a, t = 0.012, 0.02                                     # aprons: 20 mm boards set 12 mm in from the legs' faces
    for y0 in (-0.8 + i + a, -i - a - t):
        cube((-0.6 + i + s, y0, 0.62), (0.6 - i - s, y0 + t, 0.72), leg, 0.002)
    for sx in (-1, 1):
        x0 = sx * (0.6 - i - a)
        cube((min(x0, x0 - sx * t), -0.8 + i + s, 0.62), (max(x0, x0 - sx * t), -i - s, 0.72), leg, 0.002)


@model(1.20, 0.70, 0.75)
def table_metal():
    """Laminate-topped table with a PVC edge band, on four round steel tube legs with plate mounts and rubber feet."""
    top, frame = mat("Top", lin(0.9, 0.89, 0.86), 0.35), metal("Frame", (0.7, 0.71, 0.72), 0.32)
    edge, foot = mat("Edge", lin(0.32, 0.32, 0.33), 0.4), mat("Rubber", lin(0.04, 0.04, 0.04), 0.7)
    b = 0.0015
    cube((-0.6 + b, -0.7 + b, 0.725), (0.6 - b, -b, 0.75), top, 0.0015)
    for lo, hi in (((-0.6, -0.7), (0.6, -0.7 + b)), ((-0.6, -b), (0.6, 0)), ((-0.6, -0.7 + b), (-0.6 + b, -b)), ((0.6 - b, -0.7 + b), (0.6, -b))):
        cube((*lo, 0.725), (*hi, 0.75), edge, 0.0007)
    for x in (-0.53, 0.53):
        for y in (-0.63, -0.07):
            cyl(0.019, 0.012, 0.72, frame, (x, y), 24)
            cyl(0.0195, 0.0, 0.014, foot, (x, y), 24, bevel=0.003)
            cyl(0.036, 0.719, 0.725, frame, (x, y), 24, bevel=0.0015)


@model(1.20, 0.40, 0.45)
def padded_bench():
    """Upholstered bench: a soft block with piped seams top and bottom, on four turned wooden legs."""
    fab, leg = mat("Fabric", lin(0.44, 0.47, 0.5), 0.9), mat("Leg", lin(0.42, 0.27, 0.16), 0.5)
    e, z0, z1 = 0.03, 0.30, 0.436
    soft_box((-0.6, -0.4, z0), (0.6, 0.0, z1), e, fab, dome=0.018)
    for z in (z1 - 0.0015, z0 + 0.0035):                  # the smoothed edge's 45-degree line is ~5 mm in from each face
        ring = rrect(0, -0.2, 0.6 - 0.0035, 0.2 - 0.0035, 0.008, 4)
        pipe([(x, y, z) for x, y in ring], 0.004, fab, sides=8, closed=True)
    prof = [(0, 0), (0.013, 0), (0.016, 0.008), (0.019, 0.028), (0.0185, 0.04), (0.0135, 0.052), (0.0155, 0.17),
            (0.021, 0.198), (0.021, 0.21), (0.015, 0.226), (0.0185, 0.24), (0.021, 0.25), (0.021, 0.305), (0, 0.305)]
    for x in (-0.52, 0.52):
        for y in (-0.06, -0.34):
            lathe(prof, leg, (x, y), 24)


@model(1.40, 0.40, 0.80)
def digital_piano():
    """Slim-cabinet digital piano: side panels to the floor on stabiliser feet, 88 keys (52 white, 36 raised black in
    twos and threes), cheek blocks, key slip, red felt, the open key cover with its buttons, the music rest folded flat
    on the top board, back panel, pedal board and three pedals."""
    body, keys, black = mat("Body", lin(0.24, 0.13, 0.08), 0.4), mat("Keys", lin(0.93, 0.92, 0.89), 0.3), mat("Black", lin(0.025, 0.025, 0.025), 0.3)
    felt, pedal = mat("Felt", lin(0.45, 0.04, 0.05), 0.9), metal("Pedal", (0.82, 0.66, 0.36), 0.3)
    led = mat("Led", (0.2, 1.0, 0.4), 0.4, 0, 3.0)
    for s in (-1, 1):
        x0, x1 = sorted((s * 0.67, s * 0.70))
        extrude(rounded([(0, 0.035), (-0.365, 0.035), (-0.365, 0.775), (0, 0.775)], [0, 0.004, 0.035, 0]), "x", x0, x1, body, 0.003)
        x0, x1 = sorted((s * 0.665, s * 0.70))
        extrude(rounded([(-0.005, 0), (-0.40, 0), (-0.40, 0.035), (-0.005, 0.035)], [0, 0.006, 0.015, 0]), "x", x0, x1, body, 0.003)
        x0, x1 = sorted((s * 0.616, s * 0.67))                # cheek blocks either end of the keys
        extrude(rounded([(-0.188, 0.62), (-0.35, 0.62), (-0.35, 0.745), (-0.188, 0.745)], [0, 0.003, 0.02, 0]), "x", x0, x1, body, 0.003)
    extrude(rounded([(0, 0.775), (-0.215, 0.775), (-0.215, 0.79), (0, 0.79)], [0, 0.004, 0.006, 0]), "x", -0.70, 0.70, body, 0.002)
    cube((-0.40, -0.20, 0.79), (0.40, -0.03, 0.80), body, 0.003)                     # the music rest, folded down
    for x in (-0.3, 0.3):
        cube((x - 0.02, -0.036, 0.79), (x + 0.02, -0.024, 0.797), pedal, 0.002)      # its hinges
    extrude(rounded([(0, 0.70), (-0.188, 0.70), (-0.188, 0.762), (-0.17, 0.775), (0, 0.775)], [0, 0, 0.006, 0.004, 0]), "x", -0.67, 0.67, body, 0.002)
    cube((-0.67, -0.326, 0.62), (0.67, 0, 0.70), body, 0.003)                        # key bed
    cube((-0.67, -0.02, 0.10), (0.67, 0, 0.62), body, 0.002)                         # back panel
    cube((-0.616, -0.336, 0.655), (0.616, -0.326, 0.699), body, 0.002)               # key slip
    cube((-0.616, -0.191, 0.705), (0.616, -0.187, 0.724), felt)                      # felt behind the keys
    extrude(rounded([(-0.10, 0.035), (-0.24, 0.035), (-0.24, 0.11), (-0.10, 0.11)], [0, 0.005, 0.02, 0]), "x", -0.67, 0.67, body, 0.003)
    for x in (-0.065, 0, 0.065):
        cube((x - 0.016, -0.315, 0.06), (x + 0.016, -0.235, 0.074), pedal, 0.004)
    for k in range(4):                                                               # power and voice buttons, a LED
        cube((-0.60 + k * 0.024, -0.1898, 0.737), (-0.588 + k * 0.024, -0.187, 0.745), black, 0.0008)
    cube((-0.625, -0.1895, 0.739), (-0.619, -0.187, 0.743), led)
    n, span = 52, 1.232                                    # A0 to C8: a black key after every white but E, B and the last
    kw = span / n
    off = {"A": 0.15, "C": -0.12, "D": 0.12, "F": -0.15, "G": 0.0}   # where each black sits off the gap, in key widths
    for i in range(n):
        x = -span / 2 + i * kw
        cube((x + 0.0005, -0.340, 0.700), (x + kw - 0.0005, -0.190, 0.722), keys, 0.0012)
        nm = "ABCDEFG"[i % 7]
        if nm in off and i < n - 1:
            c = x + kw + off[nm] * kw
            o = cube((c - 0.0058, -0.288, 0.722), (c + 0.0058, -0.191, 0.735), black, 0.0012)
            for v in o.data.vertices:                      # narrower on top, its front sloped
                if v.co.z > 0.73:
                    v.co.x = c + (v.co.x - c) * 0.8
                    if v.co.y < -0.28:
                        v.co.y += 0.008


# ---- kitchen ----------------------------------------------------------------------------------------------------------

@model(1.00, 0.62, 0.04)
def worktop():
    """A 40 mm stone worktop, its front edge eased."""
    top = mat("Top", lin(0.6, 0.59, 0.56), 0.22)
    extrude(rounded([(0, 0), (-0.62, 0), (-0.62, 0.04), (0, 0.04)], [0, 0.004, 0.008, 0], 6), "x", -0.5, 0.5, top, 0.0015)


@model(0.70, 0.50, 0.60)
def hood():
    """Chimney cooker hood: a canopy (a box with a hipped top, 0.15 tall), a telescopic chimney up the wall, two
    baffle filters set in the underside, a touch strip on the front."""
    steel, filt = metal("Steel", (0.74, 0.74, 0.75), 0.32), metal("Filter", (0.6, 0.61, 0.62), 0.42)
    dark, panel, led = mat("Dark", lin(0.04, 0.04, 0.04), 0.6), mat("Panel", lin(0.03, 0.03, 0.035), 0.15), mat("Led", (0.3, 0.6, 1.0), 0.4, 0, 3.0)
    F = -0.498
    cube((-0.35, F, 0.012), (0.35, 0, 0.068), steel, 0.004)
    for lo, hi in (((-0.35, F), (0.35, F + 0.012)), ((-0.35, -0.012), (0.35, 0)), ((-0.35, F), (-0.338, 0)), ((0.338, F), (0.35, 0))):
        cube((*lo, 0), (*hi, 0.016), steel, 0.002)          # the rim round the underside
    frustum((-0.35, F, 0.35, 0), (-0.14, -0.24, 0.14, 0), 0.068, 0.15, steel, 0.003)
    cube((-0.13, -0.23, 0.15), (0.13, 0, 0.40), steel, 0.003)
    cube((-0.125, -0.225, 0.40), (0.125, 0, 0.60), steel, 0.003)    # the upper chimney, slid inside the lower
    cube((-0.338, F + 0.012, 0.0105), (0.338, -0.012, 0.0125), dark)
    for x0, x1 in ((-0.33, -0.004), (0.004, 0.33)):
        for lo, hi in (((x0, -0.478), (x1, -0.468)), ((x0, -0.042), (x1, -0.032)), ((x0, -0.468), (x0 + 0.01, -0.042)), ((x1 - 0.01, -0.468), (x1, -0.042))):
            cube((*lo, 0.004), (*hi, 0.0105), filt, 0.001)
        k = int((x1 - x0 - 0.02) / 0.019)
        for j in range(k):
            xr = x0 + 0.01 + (x1 - x0 - 0.02 - 0.019 * k) / 2 + 0.019 * j + 0.0035
            cube((xr, -0.468, 0.006), (xr + 0.012, -0.042, 0.0105), filt)
    cube((-0.09, F - 0.0018, 0.022), (0.09, F + 0.001, 0.046), panel, 0.002)
    for k in range(4):
        x = -0.054 + k * 0.036
        cube((x - 0.004, F - 0.002, 0.031), (x + 0.004, F - 0.0015, 0.037), led)


@model(0.90, 0.25, 0.30)
def aircon():
    """Wall split aircon, indoor unit: a rounded body, its front panel, the outlet's vanes behind a curved louvre flap,
    and a small display window with three LEDs."""
    body, louvre, led = mat("Body", lin(0.93, 0.93, 0.91), 0.35), mat("Louvre", lin(0.88, 0.88, 0.86), 0.35), mat("Led", (0.2, 0.75, 1.0), 0.4, 0, 3.0)
    dark, glass = mat("Dark", lin(0.05, 0.05, 0.05), 0.6), mat("Window", lin(0.02, 0.02, 0.025), 0.1)
    Fy = -0.2475
    prof = rounded([(0, 0.0), (-0.055, 0.0), (-0.215, 0.05), (Fy, 0.10), (Fy, 0.255), (-0.222, 0.30), (0, 0.30)],
                   [0, 0.015, 0.012, 0.05, 0.035, 0.02, 0], 8)
    extrude(prof, "x", -0.45, 0.45, body, 0.008)
    c = Vector((-0.12, 0.15))
    P = [Vector(p) for p in prof]

    def normal(i):
        t = P[(i + 1) % len(P)] - P[i - 1]
        nv = Vector((t.y, -t.x)).normalized()
        return nv if nv.dot(P[i] - c) > 0 else -nv
    front = [i for i, p in enumerate(P) if p.x < -0.2 and 0.11 < p.y < 0.285]
    out = [P[i] + normal(i) * 0.0015 for i in front]
    inn = [P[i] - normal(i) * 0.004 for i in front]
    extrude([tuple(p) for p in out + inn[::-1]], "x", -0.44, 0.44, body, 0.0015)     # the front panel, a step proud
    E, Fp = Vector((-0.215, 0.05)), Vector((-0.055, 0.0))
    u = (Fp - E).normalized()
    nv = Vector((u.y, -u.x)) if Vector((u.y, -u.x)).y < 0 else Vector((-u.y, u.x))  # the underside's outward normal
    A, B = E + (Fp - E) * 0.10, E + (Fp - E) * 0.80
    extrude([tuple(A + nv * 0.0006), tuple(B + nv * 0.0006), tuple(B - nv * 0.003), tuple(A - nv * 0.003)], "x", -0.41, 0.41, dark)
    for k in range(15):                                                               # vanes in the outlet
        x = -0.38 + k * 0.76 / 14
        a2, b2 = E + (Fp - E) * 0.2, E + (Fp - E) * 0.7
        extrude([tuple(a2), tuple(b2), tuple(b2 + nv * 0.0065), tuple(a2 + nv * 0.0065)], "x", x - 0.0008, x + 0.0008, dark)
    blade = []
    for k in range(13):                                                               # the louvre flap, bowed
        s = k / 12
        p = E + (Fp - E) * (0.04 + 0.68 * s)
        blade.append(p + nv * (0.0095 + 0.004 * sin(pi * s)))
    blade += [p - nv * 0.0025 for p in blade[::-1]]
    extrude([tuple(p) for p in blade], "x", -0.425, 0.425, louvre, 0.001)
    cube((0.26, Fy - 0.0023, 0.165), (0.34, Fy + 0.002, 0.19), glass, 0.001)          # display window
    for k in range(3):
        x = 0.272 + k * 0.014
        cube((x - 0.002, -0.25, 0.176), (x + 0.002, Fy - 0.0018, 0.179), led)


@model(0.22, 0.16, 0.05)
def settop():
    """Set-top box: a matt case on rubber feet, a gloss fascia with a green LED, vent slots in the top."""
    body, led = mat("Body", lin(0.07, 0.07, 0.075), 0.4), mat("Led", (0.1, 1.0, 0.25), 0.4, 0, 4.0)
    face, vent, rub = mat("Fascia", lin(0.02, 0.02, 0.022), 0.12), mat("Vent", lin(0.01, 0.01, 0.01), 0.8), mat("Rubber", lin(0.03, 0.03, 0.03), 0.7)
    cube((-0.11, -0.1585, 0.006), (0.11, 0, 0.0498), body, 0.004)
    cube((-0.106, -0.16, 0.0095), (0.106, -0.157, 0.046), face, 0.0012)
    rod((0.085, -0.1595, 0.028), (0.085, -0.1601, 0.028), 0.0022, led, 12)
    for x0 in (-0.095, 0.01):
        for k in range(10):
            x = x0 + k * 0.0085
            cube((x, -0.125, 0.046), (x + 0.0035, -0.035, 0.0501), vent)
    for sx in (-1, 1):
        for y in (-0.135, -0.025):
            cyl(0.008, 0.0, 0.0065, rub, (sx * 0.085, y), 16)


# ---- the altar ----------------------------------------------------------------------------------------------------------

@model(0.80, 0.30, 0.35)
def altar_items():
    """On the altar cabinet: a framed deity print leaning on the wall, the brass joss-stick urn bristling with burnt
    sticks, a plate of oranges, three cups of tea, and a red electric candle lamp at each end with its flame bulb lit."""
    brass, fruit, red = metal("Brass", (0.8, 0.6, 0.28), 0.35), mat("Fruit", lin(0.96, 0.5, 0.07), 0.45), mat("Red", lin(0.72, 0.07, 0.05), 0.35)
    bulb, printm = mat("Bulb", lin(1.0, 0.62, 0.25), 0.4, 0, 4.0), mat("Print", lin(0.88, 0.82, 0.7), 0.6)
    ash, por, inc = mat("Ash", lin(0.56, 0.54, 0.5), 0.95), mat("Porcelain", lin(0.93, 0.93, 0.91), 0.2), mat("Incense", lin(0.3, 0.18, 0.1), 0.8)
    mark = len(made)                                       # the print, built upright, then leaned back on the wall
    fw, fh, w = 0.24, 0.35, 0.022
    moulding(-fw / 2, fw / 2, 0, fh, [(0, 0), (0, -0.016), (0.005, -0.02), (0.016, -0.02), (0.022, -0.015), (0.022, 0)], red, 0.0015)
    moulding(-fw / 2 + 0.021, fw / 2 - 0.021, 0.021, fh - 0.021, [(0, -0.006), (0, -0.013), (0.004, -0.011), (0.004, -0.006)], brass)
    cube((-fw / 2 + w, -0.006, w), (fw / 2 - w, 0, fh - w), red)
    plane(-fw / 2 + 0.026, fw / 2 - 0.026, 0.026, fh - 0.026, -0.0065, printm)
    xform(made[mark:], Matrix.Translation((0, -fh * sin(radians(7)), 0)) @ Matrix.Rotation(radians(-7), 4, "X"))
    U = (0, -0.227)                                        # the urn: a round belly on three ball feet, ears on the rim
    lathe([(0, 0.012), (0.045, 0.012), (0.06, 0.022), (0.071, 0.04), (0.073, 0.055), (0.069, 0.072), (0.064, 0.082),
           (0.066, 0.09), (0.072, 0.094), (0.072, 0.098), (0.066, 0.098), (0.062, 0.092), (0, 0.092)], brass, U, 40)
    lathe([(0, 0.088), (0.0625, 0.088), (0.0625, 0.092), (0.035, 0.095), (0.012, 0.096), (0, 0.096)], ash, U, 40)
    for a in (90, 210, 330):
        sphere((U[0] + 0.042 * cos(radians(a)), U[1] + 0.042 * sin(radians(a)), 0.009), 0.009, brass, 12, 8)
    for sx in (-1, 1):
        torus((sx * 0.066, U[1], 0.106), 0.011, 0.0028, brass, (radians(90), 0, 0), 16, 6)
    rng = random.Random(3)
    for k in range(13):                                    # burnt sticks: red stems, a few with their brown stub left
        a, r = rng.uniform(0, 2 * pi), 0.045 * sqrt(rng.random())
        x, y, top = U[0] + r * cos(a), U[1] + r * sin(a), 0.13 + 0.17 * rng.random()
        tip = Vector((x + rng.uniform(-0.012, 0.012), y + rng.uniform(-0.012, 0.012), top))
        base = Vector((x, y, 0.085))
        if k % 3 == 0:
            mid = base.lerp(tip, 0.88)
            rod(base, mid, 0.0013, red, 6)
            rod(mid, tip, 0.0019, inc, 6)
        else:
            rod(base, tip, 0.0013, red, 6)
    P = (0.20, -0.17)                                      # the plate of oranges, five in a pile
    lathe([(0, 0), (0.05, 0), (0.052, 0.006), (0.088, 0.016), (0.10, 0.024), (0.098, 0.027), (0.086, 0.02),
           (0.05, 0.011), (0, 0.011)], por, P, 40)
    for k in range(4):
        a = radians(45 + 90 * k)
        at = (P[0] + 0.04 * cos(a), P[1] + 0.04 * sin(a), 0.0425)
        sphere(at, 0.034, fruit, 18, 12, (1, 1, 0.92))
        cyl(0.003, at[2] + 0.029, at[2] + 0.034, inc, at[:2], 8)
    sphere((P[0], P[1], 0.096), 0.034, fruit, 18, 12, (1, 1, 0.92))
    cyl(0.003, 0.125, 0.13, inc, P, 8)
    for x in (-0.24, -0.185, -0.13):                       # three cups of tea
        lathe([(0, 0), (0.012, 0), (0.013, 0.004), (0.02, 0.012), (0.023, 0.03), (0.021, 0.03), (0.018, 0.014),
               (0.01, 0.009), (0, 0.009)], por, (x, -0.2), 24)
        cyl(0.0195, 0.0225, 0.0235, inc, (x, -0.2), 24)
    for sx in (-1, 1):                                     # the candle lamps
        L = (sx * 0.355, -0.16)
        lathe([(0, 0), (0.045, 0), (0.045, 0.006), (0.038, 0.016), (0.02, 0.026), (0.012, 0.034), (0.011, 0.085),
               (0.015, 0.092), (0.036, 0.098), (0.04, 0.104), (0.04, 0.108), (0, 0.108)], red, L, 32)
        lathe([(0, 0.106), (0.0185, 0.106), (0.0185, 0.21), (0.0195, 0.213), (0.016, 0.215), (0, 0.215)], red, L, 24)
        torus((*L, 0.105), 0.039, 0.0025, brass, maj=32, mi=6)
        torus((*L, 0.005), 0.043, 0.002, brass, maj=32, mi=6)
        torus((*L, 0.2), 0.0188, 0.0016, brass, maj=24, mi=6)
        lathe([(0, 0.214), (0.007, 0.217), (0.011, 0.226), (0.011, 0.234), (0.008, 0.245), (0.004, 0.253),
               (0.0015, 0.257), (0, 0.258)], bulb, L, 20)


@model(0.08, 0.08, 0.14)
def votive():
    """A red glass votive holder, its candle inside."""
    glass = mat("Glass", lin(0.78, 0.08, 0.06), 0.08, alpha=0.6)
    wax, wick = mat("Wax", lin(0.93, 0.9, 0.82), 0.6), mat("Wick", lin(0.05, 0.04, 0.03), 0.8)
    c = (0, -0.04)
    lathe([(0, 0), (0.034, 0), (0.037, 0.004), (0.0375, 0.014), (0.0395, 0.134), (0.04, 0.138), (0.0388, 0.14),
           (0.0368, 0.14), (0.0365, 0.134), (0.0345, 0.016), (0.031, 0.009), (0, 0.009)], glass, c, 40)
    lathe([(0, 0.009), (0.032, 0.009), (0.0335, 0.012), (0.034, 0.098), (0.031, 0.1), (0.01, 0.097), (0, 0.096)], wax, c, 40)
    cyl(0.0012, 0.096, 0.106, wick, c, 8)


# ---- bathroom ---------------------------------------------------------------------------------------------------------

@model(0.50, 0.42, 0.88)
def basin():
    """Pedestal wash basin: a flat-backed basin with a rounded front and an oval bowl, its drain, the pedestal, and a
    chrome single-lever pillar tap on the deck."""
    cer, chrome = mat("Ceramic", lin(0.93, 0.93, 0.92), 0.15), metal("Chrome", (0.8, 0.8, 0.82), 0.25)
    outer = lambda s: supell(0, -0.17, 0.25, 0.25, 2.6, 64, clip=0.0, s=s)                 # shrinks toward the wall
    bowl = lambda s: supell(0, -0.222, 0.19, 0.145, 2.3, 64, s=s, about=(0, -0.222))
    rings = [[(x, y, z) for x, y in outer(s)] for z, s in ((0.655, 0.42), (0.672, 0.6), (0.70, 0.76), (0.74, 0.9),
                                                            (0.772, 0.97), (0.786, 1.0), (0.797, 0.995), (0.80, 0.985))]
    rings += [[(x, y, z) for x, y in bowl(s)] for z, s in ((0.80, 1.0), (0.796, 0.985), (0.785, 0.95), (0.765, 0.87),
                                                           (0.742, 0.74), (0.722, 0.56), (0.709, 0.36), (0.704, 0.18))]
    loft(rings, cer, cap0=True, cap1=True)
    lathe([(0, 0), (0.092, 0), (0.094, 0.008), (0.088, 0.02), (0.07, 0.1), (0.06, 0.3), (0.058, 0.45), (0.062, 0.58),
           (0.068, 0.64), (0.068, 0.668), (0, 0.668)], cer, (0, -0.095), 48)
    cyl(0.019, 0.7035, 0.7065, chrome, (0, -0.222), 32, bevel=0.001)
    T = (0, -0.04)
    lathe([(0, 0.80), (0.023, 0.80), (0.023, 0.804), (0.018, 0.81), (0.0145, 0.818), (0.0145, 0.862), (0.016, 0.866),
           (0.016, 0.872), (0, 0.872)], chrome, T, 32)
    cyl(0.009, 0.871, 0.876, chrome, T, 16)
    rod((0, -0.04, 0.8745), (0, -0.079, 0.8755), 0.0045, chrome, 12)                    # the lever, to the front
    pipe([(0, -0.05, 0.852), (0, -0.112, 0.852), (0, -0.112, 0.832)], 0.0075, chrome, 16, round_r=0.014)
    cyl(0.0085, 0.826, 0.833, chrome, (0, -0.112), 16)


@model(0.50, 0.12, 0.60)
def mirror_cabinet():
    """Bathroom mirror cabinet: a white carcass with an open niche at the bottom, two mirror doors with shadow gaps."""
    frame, mirror = mat("Frame", lin(0.9, 0.9, 0.88), 0.4), metal("Mirror", (0.86, 0.88, 0.89), 0.04)
    cube((-0.25, -0.01, 0), (0.25, 0, 0.6), frame, 0.002)
    for s in (-1, 1):
        x0, x1 = sorted((s * 0.235, s * 0.25))
        cube((x0, -0.1, 0), (x1, -0.01, 0.6), frame, 0.002)
    for z0, z1 in ((0.585, 0.6), (0, 0.016), (0.068, 0.082)):
        cube((-0.235, -0.1, z0), (0.235, -0.01, z1), frame, 0.002)
    for x0, x1 in ((-0.2485, -0.0015), (0.0015, 0.2485)):
        cube((x0, -0.116, 0.085), (x1, -0.1015, 0.597), frame, 0.0015)
        cube((x0, -0.12, 0.085), (x1, -0.116, 0.597), mirror, 0.0012)


@model(0.15, 0.12, 2.05)
def shower_set():
    """Wall shower set: an exposed bar mixer at 1.0 m, a riser rail to 2.0 m on two brackets, the hand shower in its
    slider's cradle, the flexible hose looping down between them; the floor trap below (the box starts at the floor)."""
    chrome, hose = metal("Chrome", (0.8, 0.8, 0.82), 0.25), metal("Hose", (0.7, 0.7, 0.72), 0.38)
    face, dark = mat("Face", lin(0.82, 0.82, 0.8), 0.4), mat("Dark", lin(0.04, 0.04, 0.04), 0.7)
    cyl(0.05, 0.0, 0.0028, chrome, (0, -0.06), 32, bevel=0.001)        # floor trap: chrome rim, slotted grate
    cyl(0.041, 0.0026, 0.0031, dark, (0, -0.06), 32)
    for k in range(-4, 5):
        y = -0.06 + k * 0.0085
        hx = sqrt(max(0.041 ** 2 - (k * 0.0085) ** 2, 0)) - 0.001
        cube((-hx, y - 0.002, 0.0026), (hx, y + 0.002, 0.0036), chrome)
    zc, yc = 1.0, -0.045                                   # the mixer
    rod((-0.062, yc, zc), (0.062, yc, zc), 0.022, chrome, 32)
    for sx in (-1, 1):
        sphere((sx * 0.062, yc, zc), 0.022, chrome, 24, 12, (0.6, 1, 1))
        rod((sx * 0.045, 0, zc), (sx * 0.045, yc, zc), 0.009, chrome, 16)
        rod((sx * 0.045, 0, zc), (sx * 0.045, -0.012, zc), 0.024, chrome, 32, bevel=0.003)
    cyl(0.015, zc + 0.015, zc + 0.04, chrome, (0, yc), 24, bevel=0.002)
    rod((0, yc, zc + 0.034), (0, -0.108, zc + 0.046), 0.005, chrome, 12)
    cyl(0.009, zc - 0.035, zc - 0.015, chrome, (0, yc), 16)
    cyl(0.012, zc - 0.05, zc - 0.033, chrome, (0, yc), 6)
    ry = -0.03                                             # the rail and its brackets
    rod((0, ry, 1.15), (0, ry, 1.995), 0.0095, chrome, 20)
    for z in (1.165, 1.98):
        rod((0, 0, z), (0, -0.01, z), 0.02, chrome, 24, bevel=0.002)
        rod((0, -0.01, z), (0, ry, z), 0.008, chrome, 16)
    for z0, z1 in ((1.145, 1.15), (1.995, 2.0)):
        cyl(0.0105, z0, z1, chrome, (0, ry), 20, bevel=0.002)
    t = radians(15)                                        # the hand shower, tilted 15 degrees out of its cradle
    d, nrm = Vector((0, -sin(t), cos(t))), Vector((0, -cos(t), -sin(t)))
    C = Vector((0, -0.066, 2.05 - 0.17 * cos(t) - 0.011 * sin(t)))
    cyl(0.016, C.z - 0.022, C.z + 0.022, chrome, (0, ry), 24, bevel=0.002)            # slider
    cube((-0.008, -0.05, C.z - 0.012), (0.008, -0.04, C.z + 0.012), chrome, 0.002)
    rod(C - d * 0.016, C + d * 0.016, 0.019, chrome, 24, bevel=0.002)                 # cradle
    rod((0.014, ry, C.z), (0.028, ry, C.z), 0.006, chrome, 12)                        # its clamp knob
    B = C - d * 0.09
    rod(B, C + d * 0.09, 0.012, chrome, 20, r2=0.016)                                 # handle
    Hc = C + d * 0.12
    rod(Hc - nrm * 0.011, Hc + nrm * 0.011, 0.05, chrome, 32, bevel=0.004)            # head
    rod(Hc + nrm * 0.011, Hc + nrm * 0.0125, 0.042, face, 32)                         # its spray plate
    rod(B - d * 0.012, B, 0.011, chrome, 6)                                           # hose nut
    pipe([(0, yc, zc - 0.05), (0.004, -0.05, 0.85), (0.016, -0.065, 0.68), (0.032, -0.08, 0.585), (0.048, -0.09, 0.62),
          (0.054, -0.093, 0.8), (0.05, -0.093, 1.05), (0.03, -0.08, 1.4), (0.008, -0.06, 1.65), tuple(B - d * 0.012)],
         0.0065, hose, 12, smooth=True)


@model(0.50, 0.08, 0.06)
def towel_rail():
    """Chrome towel bar on two wall posts, domed end caps."""
    chrome = metal("Chrome", (0.8, 0.8, 0.82), 0.25)
    z, y = 0.03, -0.068
    rod((-0.238, y, z), (0.238, y, z), 0.01, chrome, 24)
    for s in (-1, 1):
        rod((s * 0.236, y, z), (s * 0.25, y, z), 0.0112, chrome, 24, bevel=0.004)
        rod((s * 0.205, 0, z), (s * 0.205, -0.009, z), 0.03, chrome, 32, bevel=0.003)
        rod((s * 0.205, -0.009, z), (s * 0.205, y, z), 0.011, chrome, 20, r2=0.0085)
        rod((s * 0.193, y, z), (s * 0.217, y, z), 0.012, chrome, 24, bevel=0.003)


@model(0.40, 0.12, 0.22)
def bath_shelf():
    """Glass shelf on chrome clamp brackets with a guard rail; a pump bottle of shampoo, a conditioner, a body wash."""
    chrome, glass = metal("Chrome", (0.8, 0.8, 0.82), 0.25), mat("Glass", lin(0.8, 0.9, 0.88), 0.05, alpha=0.35)
    b1, b2 = mat("Bottle1", lin(0.2, 0.45, 0.75), 0.3), mat("Bottle2", lin(0.92, 0.6, 0.72), 0.3)
    cap, label = mat("Cap", lin(0.95, 0.95, 0.95), 0.4), mat("Label", lin(0.96, 0.95, 0.9), 0.6)
    extrude(rounded([(-0.186, -0.112), (0.186, -0.112), (0.186, -0.006), (-0.186, -0.006)], [0.012, 0.012, 0, 0]), "z", 0.03, 0.038, glass, 0.002)
    for s in (-1, 1):
        x0, x1 = sorted((s * 0.175, s * 0.20))
        cube((x0, -0.008, 0.0), (x1, 0, 0.07), chrome, 0.003)
        x0, x1 = sorted((s * 0.18, s * 0.198))
        cube((x0, -0.116, 0.024), (x1, -0.008, 0.044), chrome, 0.004)
        cyl(0.005, 0.044, 0.075, chrome, (s * 0.189, -0.1138), 16)
        sphere((s * 0.189, -0.1138, 0.075), 0.0062, chrome, 16, 8)
    rod((-0.189, -0.1138, 0.07), (0.189, -0.1138, 0.07), 0.004, chrome, 12)
    z0 = 0.038
    X, Y = -0.105, -0.058                                  # shampoo, with a pump
    lathe(shift([(0, 0), (0.028, 0), (0.031, 0.005), (0.031, 0.118), (0.027, 0.132), (0.017, 0.142), (0.011, 0.145), (0, 0.145)], z0), b1, (X, Y), 32, 0.68)
    lathe(shift([(0.0305, 0.03), (0.0313, 0.03), (0.0313, 0.095), (0.0305, 0.095)], z0), label, (X, Y), 32, 0.68, wrap=True)
    lathe(shift([(0, 0.143), (0.0125, 0.143), (0.0125, 0.156), (0.010, 0.158), (0, 0.158)], z0), cap, (X, Y), 24)
    cyl(0.0035, z0 + 0.157, z0 + 0.171, cap, (X, Y), 12)
    cube((X - 0.011, Y - 0.009, z0 + 0.17), (X + 0.011, Y + 0.009, z0 + 0.182), cap, 0.004)
    rod((X, Y - 0.005, z0 + 0.177), (X, Y - 0.03, z0 + 0.177), 0.0032, cap, 12)
    X, Y = 0.0, -0.055                                     # conditioner, flip cap
    lathe(shift([(0, 0), (0.026, 0), (0.03, 0.006), (0.031, 0.09), (0.026, 0.115), (0.016, 0.125), (0, 0.125)], z0), b2, (X, Y), 32, 0.6)
    lathe(shift([(0.0295, 0.025), (0.0313, 0.025), (0.0313, 0.08), (0.0295, 0.08)], z0), label, (X, Y), 32, 0.6, wrap=True)
    lathe(shift([(0, 0.123), (0.017, 0.123), (0.017, 0.142), (0.015, 0.145), (0, 0.145)], z0), cap, (X, Y), 24, 0.8)
    X, Y = 0.105, -0.06                                    # body wash
    lathe(shift([(0, 0), (0.027, 0), (0.03, 0.005), (0.03, 0.085), (0.022, 0.1), (0.012, 0.105), (0, 0.105)], z0), b1, (X, Y), 32)
    lathe(shift([(0, 0.103), (0.0135, 0.103), (0.0135, 0.122), (0.012, 0.124), (0, 0.124)], z0), cap, (X, Y), 24)


@model(0.30, 0.03, 0.30)
def vent():
    """Bathroom exhaust fan grille: a mounting flange, a raised cover with a square opening, angled slats in front of
    the dark duct."""
    body, dark = mat("Body", lin(0.92, 0.92, 0.9), 0.45), mat("Dark", lin(0.03, 0.03, 0.03), 0.8)
    extrude(rrect(0, 0.15, 0.15, 0.15, 0.022, 6), "y", -0.006, 0, body, 0.002)
    ring = lambda h, r, y: [(x, y, z) for x, z in resample(rrect(0, 0.15, h, h, r, 8), 96)]
    loft([ring(0.145, 0.02, -0.006), ring(0.142, 0.018, -0.024), ring(0.135, 0.013, -0.03), ring(0.105, 0.006, -0.03),
          ring(0.103, 0.005, -0.014)], body, cap1=True)
    extrude(rrect(0, 0.15, 0.104, 0.104, 0.005), "y", -0.0148, -0.0142, dark)
    for k in range(13):
        o = cube((-0.104, -0.008, -0.0012), (0.104, 0.008, 0.0012), body)
        o.rotation_euler = (radians(40), 0, 0)
        o.location = (0, -0.022, 0.054 + k * 0.016)


@model(0.40, 0.08, 1.10)
def squeegee():
    """Floor squeegee standing on its rubber blade, leaning on the wall: the head, its socket, the long handle, a grip
    and a hang cap."""
    handle, rubber = mat("Handle", lin(0.16, 0.36, 0.72), 0.45), mat("Rubber", lin(0.03, 0.03, 0.03), 0.7)
    cube((-0.2, -0.003, 0), (0.2, 0.003, 0.034), rubber, 0.0012)
    cube((-0.19, -0.014, 0.024), (0.19, 0.014, 0.056), handle, 0.007)
    cyl(0.019, 0.055, 0.10, handle, (0, 0), 24, r2=0.0135, bevel=0.002)
    cyl(0.0105, 0.095, 0.95, handle, (0, 0), 16)
    cyl(0.0135, 0.93, 1.085, handle, (0, 0), 20, bevel=0.003)
    lathe([(0, 1.083), (0.0135, 1.083), (0.0128, 1.092), (0.009, 1.098), (0.004, 1.1), (0, 1.1)], handle, (0, 0), 20)
    a = asin(0.051 / 1.09)                                # lean: the cap on the wall, the blade 8 cm out
    xform(list(made), Matrix.Rotation(-a, 4, "X"))


@model(0.45, 0.35, 0.55)
def laundry_basket():
    """Plastic laundry basket, tapered, with rows of holes, a hand slot at each end and a rolled rim; clothes heaped in
    it, a folded towel and a sleeve on top."""
    plast = mat("Plastic", lin(0.36, 0.66, 0.74), 0.45)
    cloth, cloth2 = mat("Cloth", lin(0.86, 0.83, 0.77), 0.9), mat("Cloth2", lin(0.3, 0.38, 0.55), 0.9)
    cy, N, ZT = -0.175, 120, 0.47

    def plan(z):
        f = z / ZT
        return 0.19 + f * 0.023, 0.145 + f * 0.018, 0.04 + f * 0.01

    def ring(z):
        hx, hy, r = plan(z)
        return [(x, y, z) for x, y in resample(rrect(0, cy, hx, hy, r, 8), N)]
    zs, rows = [0.0, 0.035, 0.07], []
    for k in range(7):
        rows.append(len(zs) - 1)
        zs += [0.07 + 0.045 * k + 0.03, 0.07 + 0.045 * (k + 1)]
    zs.pop()
    zs += [0.385, 0.41, 0.445, ZT]
    handle_row = zs.index(0.41)
    base = ring(0.0)
    hx, hy, r = plan(0.0)

    def side(j):   # which flat side a point is on ("x" ends, "y" front/back), None on a corner
        x, y = base[j][0], base[j][1] - cy
        return "x" if abs(y) < hy - r - 0.008 else "y" if abs(x) < hx - r - 0.008 else None

    def skip(i, j):
        k = (j + 1) % N
        s = side(j)
        if s is None or side(k) != s:
            return False
        if i == handle_row:
            return s == "x" and abs(base[j][1] - cy) < 0.05 and abs(base[k][1] - cy) < 0.05
        if i in rows:
            return (j + rows.index(i) % 2) % 3 != 2
        return False
    o = loft([ring(z) for z in zs], plast, cap0=True, skip=skip)
    sm = o.modifiers.new("s", "SOLIDIFY")
    sm.thickness, sm.offset = 0.0035, 0
    hx, hy, r = plan(ZT)
    pipe([(x, y, ZT - 0.002) for x, y in resample(rrect(0, cy, hx + 0.004, hy + 0.004, r + 0.004, 8), 96)], 0.008, plast, 8, closed=True)
    tex = bpy.data.textures.new("crumple", "CLOUDS")      # creases a few cm across, in world space
    tex.noise_scale, tex.noise_depth = 0.055, 2
    for at, sc, rz, m in (((0, cy, 0.425), (0.178, 0.132, 0.075), 0, cloth), ((0.07, cy - 0.035, 0.478), (0.12, 0.085, 0.04), 25, cloth2),
                          ((-0.085, cy + 0.045, 0.478), (0.10, 0.075, 0.038), -35, cloth), ((-0.03, cy - 0.06, 0.492), (0.085, 0.055, 0.03), 60, cloth2),
                          ((0.1, cy + 0.06, 0.47), (0.08, 0.06, 0.035), 10, cloth)):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4 if sc[0] > 0.15 else 3, radius=1, location=at, rotation=(0, 0, radians(rz)), scale=sc)
        o = active(m)
        bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
        dm = o.modifiers.new("d", "DISPLACE")
        dm.texture, dm.texture_coords, dm.strength, dm.mid_level = tex, "GLOBAL", 0.07, 0.5
        sm = o.modifiers.new("sm", "SMOOTH")                  # soft folds, not crumpled paper
        sm.factor, sm.iterations = 0.6, 2
    mark = len(made)
    soft_box((-0.07, cy - 0.11, 0.515), (0.07, cy - 0.01, 0.545), 0.01, cloth, dome=0.003)   # a folded towel
    c = Vector((0, cy - 0.06, 0))
    xform(made[mark:], Matrix.Translation(c + Vector((-0.06, 0.02, 0))) @ Matrix.Rotation(radians(18), 4, "Z") @ Matrix.Translation(-c))
    mark = len(made)                                       # a sleeve across the heap, flattened
    pipe([(-0.15, cy + 0.07, 0.0), (-0.06, cy + 0.035, 0.022), (0.04, cy + 0.04, 0.026), (0.13, cy - 0.02, 0.006)], 0.022, cloth2, 12, smooth=True)
    xform(made[mark:], Matrix.Translation((0, 0, 0.488)) @ Matrix.Diagonal((1, 1, 0.45, 1)))


@model(0.40, 0.05, 1.50)
def mirror_stand():
    """Full-length mirror in a deep moulded wooden frame, the glass set back behind its lip."""
    frame, mirror = mat("Frame", lin(0.46, 0.31, 0.19), 0.5), metal("Mirror", (0.86, 0.88, 0.89), 0.04)
    moulding(-0.2, 0.2, 0.0, 1.5, [(0, 0), (0, -0.04), (0.005, -0.048), (0.014, -0.05), (0.032, -0.05), (0.042, -0.045),
                                   (0.05, -0.036), (0.052, -0.026), (0.052, -0.02), (0.046, -0.02), (0.046, 0)], frame, 0.0015)
    cube((-0.153, -0.0195, 0.047), (0.153, -0.016, 1.453), mirror, 0.001)
    cube((-0.153, -0.016, 0.047), (0.153, -0.004, 1.453), frame)


@model(0.40, 0.40, 0.06)
def ceiling_light():
    """Round LED ceiling lamp, upright as mounted: the base drum on top, the opal dome hanging under it, a trim ring."""
    body, diff = mat("Body", lin(0.93, 0.93, 0.92), 0.4), mat("Diffuser", lin(1.0, 0.97, 0.92), 0.5, 0, 3.0)
    c = (0, -0.2)
    lathe([(0, 0.034), (0.196, 0.034), (0.2, 0.04), (0.2, 0.056), (0.196, 0.06), (0, 0.06)], body, c, 64)
    lathe([(0, 0), (0.02, 0.0), (0.06, 0.0012), (0.12, 0.007), (0.16, 0.015), (0.185, 0.025), (0.193, 0.033),
           (0.193, 0.036), (0, 0.036)], diff, c, 64)
    torus((*c, 0.034), 0.195, 0.0035, body, maj=64, mi=8)


@model(1.10, 0.45, 1.65)
def clothes_rack():
    """Steel garment and drying rack: an upright U at each end on castored feet, a hanging rail across the top, two
    lower rails, a rod shelf at the bottom."""
    frame = metal("Frame", (0.76, 0.77, 0.78), 0.32)
    rub, plas = mat("Rubber", lin(0.04, 0.04, 0.04), 0.7), mat("Plastic", lin(0.1, 0.1, 0.11), 0.5)
    r, X, top = 0.0125, 0.53, 1.65 - 0.0125
    yf, yb = -0.075, -0.375
    for s in (-1, 1):
        x = s * X
        pipe([(x, 0.0, 0.06), (x, -0.45, 0.06)], r, frame, 12)
        pipe([(x, yf, 0.06), (x, yf, top), (x, yb, top), (x, yb, 0.06)], r, frame, 12, round_r=0.07)
        pipe([(x, yf, 0.26), (x, yb, 0.26)], 0.009, frame, 12)
        for y in (-0.03, -0.42):                           # castors
            cyl(0.006, 0.044, 0.06, frame, (x, y), 12)
            cube((x - 0.014, y - 0.012, 0.03), (x + 0.014, y + 0.012, 0.047), plas, 0.003)
            rod((x - 0.009, y, 0.022), (x + 0.009, y, 0.022), 0.022, rub, 20, bevel=0.003)
        rod((s * 0.538, -0.225, top), (s * 0.55, -0.225, top), 0.0122, plas, 16, bevel=0.003)
    pipe([(-0.538, -0.225, top), (0.538, -0.225, top)], 0.011, frame, 12)
    for y in (yf, yb):
        pipe([(-X, y, 1.30), (X, y, 1.30)], 0.009, frame, 12)
    for k in range(6):
        pipe([(-X, yf + (yb - yf) * (k + 0.5) / 6, 0.269), (X, yf + (yb - yf) * (k + 0.5) / 6, 0.269)], 0.005, frame, 8)


@model(3.20, 0.60, 0.70)
def bike_rack():
    """Galvanised bike rack: four Sheffield hoops with a low bar, on base plates welded to a rectangular ground frame."""
    m = metal("Metal", (0.63, 0.64, 0.63), 0.45)
    cube((-1.6, -0.05, 0), (1.6, 0, 0.03), m, 0.003)
    cube((-1.6, -0.6, 0), (1.6, -0.55, 0.03), m, 0.003)
    for s in (-1, 1):
        x0, x1 = sorted((s * 1.55, s * 1.6))
        cube((x0, -0.55, 0), (x1, -0.05, 0.025), m, 0.003)
    r = 0.024
    for x in (-1.2, -0.4, 0.4, 1.2):
        pipe([(x, -0.025, 0.03), (x, -0.025, 0.70 - r), (x, -0.575, 0.70 - r), (x, -0.575, 0.03)], r, m, 16, round_r=0.18)
        pipe([(x, -0.025, 0.30), (x, -0.575, 0.30)], 0.016, m, 12)
        for y in (-0.025, -0.575):
            cube((x - 0.04, y - 0.025, 0.03), (x + 0.04, y + 0.025, 0.036), m, 0.002)


@model(0.60, 0.50, 2.20)
def rolling_ladder():
    """Columbarium rolling ladder, the climbing side to -Y (the niche wall behind it at y = 0): an aluminium A-frame of
    two raked front stiles and round back legs, ribbed treads every 40 cm, a platform at 1.6 m with a hoop handrail
    each side, a cross-braced back, four locking castors, the row number stencilled on the rail under the platform."""
    frame, tread = metal("Frame", (0.78, 0.79, 0.8), 0.35), mat("Tread", lin(0.12, 0.12, 0.13), 0.6)
    rub, printm = mat("Rubber", lin(0.05, 0.05, 0.05), 0.7), mat("Print", lin(0.95, 0.95, 0.93), 0.6)
    lock = mat("Lock", lin(0.75, 0.12, 0.08), 0.5)
    X, zb, yb, r = 0.284, 0.122, -0.03, 0.016              # stile x, top of the base rails, back legs' y and radius
    y0, y1, z0, z1 = -0.44, -0.20, zb, 1.60                # front stiles: foot and top (the platform's front)
    ys = lambda z: y0 + (z - z0) / (z1 - z0) * (y1 - y0)
    for s in (-1, 1):
        x = s * X
        beam((x, y0 - 0.004, z0 - 0.02), (x, y1, z1 + 0.02), 0.025, 0.065, frame, 0.003)
        cube((x - 0.0125, -0.48, 0.096), (x + 0.0125, -0.02, zb), frame, 0.003)          # base rail
        pipe([(x, yb, 0.11), (x, yb, 2.2 - r), (x, y1, 2.2 - r), (x, y1, z1 + 0.02)], r, frame, 16, round_r=0.1)   # back leg into the hoop
        pipe([(x, ys(0.6), 0.6), (x, yb, 0.6)], 0.01, frame, 12)                         # spreader
        for y in (-0.46, -0.04):                                                         # locking castors
            cube((x - 0.016, y - 0.022, 0.086), (x + 0.016, y + 0.022, 0.096), frame, 0.002)
            cyl(0.012, 0.078, 0.086, frame, (x, y), 16)
            for fx in (-1, 1):
                cube((x + fx * 0.016 - 0.0015, y - 0.014, 0.036), (x + fx * 0.016 + 0.0015, y + 0.014, 0.08), frame, 0.001)
            cube((x - 0.0175, y - 0.014, 0.076), (x + 0.0175, y + 0.014, 0.082), frame, 0.001)
            rod((x - 0.0135, y, 0.04), (x + 0.0135, y, 0.04), 0.04, rub, 24, bevel=0.004)
            rod((x - 0.0175, y, 0.04), (x + 0.0175, y, 0.04), 0.008, frame, 12)
            x0, x1 = sorted((x - s * 0.018, x - s * 0.055))
            cube((x0, y - 0.008, 0.07), (x1, y + 0.008, 0.077), lock, 0.002)           # the brake pedal, turned in
    for y in ((-0.47, -0.445), (-0.045, -0.02)):
        cube((-X + 0.0125, y[0], 0.098), (X - 0.0125, y[1], zb - 0.002), frame, 0.002)   # base cross bars
    pipe([(-X, yb, 1.95), (X, yb, 1.95)], 0.012, frame, 12)                              # back top rail
    for sx in (-1, 1):
        pipe([(-sx * X, yb, 0.2), (sx * X, yb, 1.5)], 0.01, frame, 12)                    # back cross braces
    for z in (0.40, 0.80, 1.20):                                                         # treads, ribbed
        c = ys(z)
        cube((-X + 0.0125, c - 0.065, z - 0.03), (X - 0.0125, c + 0.065, z), tread, 0.003)
        for k in range(5):
            yk = c - 0.05 + k * 0.025
            cube((-X + 0.022, yk - 0.004, z), (X - 0.022, yk + 0.004, z + 0.004), tread, 0.0015)
    cube((-X + 0.0125, y1 - 0.015, 1.585), (X - 0.0125, yb - r, 1.62), tread, 0.003)    # the platform
    for k in range(6):
        yk = y1 - 0.002 + k * 0.026
        cube((-X + 0.022, yk - 0.004, 1.62), (X - 0.022, yk + 0.004, 1.624), tread, 0.0015)
    cube((-X + 0.0125, y1 - 0.025, 1.53), (X - 0.0125, y1 - 0.015, 1.585), frame, 0.002)  # the rail under it
    plane(-0.1, 0.1, 1.537, 1.578, y1 - 0.0255, printm)                                    # its stencilled row number


@model(1.20, 0.08, 0.06)
def batten():
    """Fluorescent batten, as on void deck, corridor and hawker centre ceilings (its top is the ceiling mount): a white
    folded-steel channel with end caps, one bare T8 tube (26 mm) in two lamp-holders under it."""
    body, holder = mat("Body", lin(0.93, 0.93, 0.92), 0.4), mat("Holder", lin(0.95, 0.95, 0.93), 0.45)
    tube, cap = mat("Tube", lin(0.88, 0.94, 1.0), 0.3, 0, 4.0), metal("Cap", (0.75, 0.76, 0.77), 0.35)
    prof = rounded([(0, 0.06), (-0.08, 0.06), (-0.068, 0.034), (-0.012, 0.034)], [0, 0.002, 0.004, 0.004])
    extrude(prof, "x", -0.585, 0.585, body, 0.0015)
    for s in (-1, 1):
        x0, x1 = sorted((s * 0.585, s * 0.60))
        extrude(prof, "x", x0, x1, holder, 0.003)                                        # end caps
        x0, x1 = sorted((s * 0.545, s * 0.575))
        cube((x0, -0.057, 0.002), (x1, -0.023, 0.036), holder, 0.003)                     # lamp-holders
        rod((s * 0.535, -0.04, 0.0135), (s * 0.548, -0.04, 0.0135), 0.0132, cap, 24)    # the tube's end caps
    rod((-0.535, -0.04, 0.0135), (0.535, -0.04, 0.0135), 0.013, tube, 24)


@model(0.14, 0.12, 0.13)
def roll_holder():
    """Chrome toilet-roll holder: a slim wall plate, an L arm with a stop knob, the roll on it."""
    chrome = metal("Chrome", (0.8, 0.8, 0.82), 0.25)
    paper, core = mat("Paper", lin(0.95, 0.95, 0.93), 0.85), mat("Core", lin(0.62, 0.48, 0.32), 0.8)
    cube((-0.07, -0.008, 0.025), (-0.044, 0, 0.13), chrome, 0.004)
    zc, yc, xa = 0.058, -0.062, -0.057
    pipe([(xa, -0.006, zc), (xa, yc, zc), (0.0635, yc, zc)], 0.0055, chrome, 12, round_r=0.012)
    sphere((0.0635, yc, zc), 0.0065, chrome, 16, 10)
    for prof, m in (([(0.0235, 0.0), (0.056, 0.0), (0.058, 0.002), (0.058, 0.098), (0.056, 0.1), (0.0235, 0.1)], paper),
                    ([(0.021, 0.001), (0.0237, 0.001), (0.0237, 0.099), (0.021, 0.099)], core)):
        o = lathe(prof, m, (0, 0), 48, wrap=True)
        o.rotation_euler = (0, radians(90), 0)
        o.location = (-0.04, yc, zc)


for name, (f, W, D, H) in MODELS.items():
    if ONLY and name not in ONLY:
        continue
    reset()
    f()
    save(f"lsw_{name}", W, D, H)
