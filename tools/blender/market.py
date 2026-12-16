"""The market family: a hawker centre (a stall's shell, a drinks chiller, the tray return, a phone shop's glass counter),
a void-deck wake (offering table, wreath, paper house, joss-paper bin, clothed and round tables, the marquee) and a
getai (stage deck, truss span and tower, PAR can, generator, mixing desk).
Metres, back of each model at y = 0, its front to -Y, bottom at z = 0, centred on x; one glTF each in
OUT_DIR/lsw_<name>/. Each model is fitted to its listed W x D x H at the end (a few mm at most; FIT prints how far).
Run: blender -b --factory-startup --python tools/blender/market.py -- <OUT_DIR> [name,name,...]"""
import bpy, bmesh, sys, os, random
from math import radians, sin, cos, pi, hypot, exp, tan, atan, atan2, acos
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import reset, mat, keep, made, export

ARGS = sys.argv[sys.argv.index("--") + 1:]
OUT = ARGS[0]
ONLY = set(ARGS[1].split(",")) if len(ARGS) > 1 else None
lin = lambda *c: tuple(v ** 2.2 for v in c)   # picked as sRGB; glTF base colours are linear
MODELS = {}


def model(name, w, d, h):
    def add(f):
        MODELS[name] = (f, (w, d, h))
        return f
    return add


# ---------------------------------------------------------------- shapes

def K(o, m, bevel=0.0, segs=3):
    keep(o, m, bevel, segs)
    if bevel:
        o.modifiers[-1].angle_limit = radians(40)   # 12-sided rods stay unbevelled along their sides
    return o


def obj(bm, m, bevel=0.0, segs=3):
    me = bpy.data.meshes.new("p")
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new("p", me)
    bpy.context.collection.objects.link(o)
    return K(o, m, bevel, segs)


def box(lo, hi, m, bevel=0.0, segs=3):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts:
        v.co = [lo[i] + (v.co[i] + 0.5) * (hi[i] - lo[i]) for i in range(3)]
    return obj(bm, m, bevel, segs)


def turn(o, M):
    """Move a part's mesh by M (its vertices are world positions)."""
    o.data.transform(M)
    return o


def about(p, angle, axis):
    p = Vector(p)
    return Matrix.Translation(p) @ Matrix.Rotation(radians(angle), 4, axis) @ Matrix.Translation(-p)


def solid(ring, d, m, bevel=0.0):
    """A ring of 3D points swept along the vector d into a closed prism."""
    bm = bmesh.new()
    a = [bm.verts.new(p) for p in ring]
    b = [bm.verts.new(Vector(p) + Vector(d)) for p in ring]
    bm.faces.new(a)
    bm.faces.new(b[::-1])
    for k in range(len(ring)):
        j = (k + 1) % len(ring)
        bm.faces.new((a[k], a[j], b[j], b[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return obj(bm, m, bevel)


def prism(poly, lo, hi, m, bevel=0.0, axis="x"):
    """A polygon in the two other axes (y z for x, x z for y, x y for z) extruded along `axis` from lo to hi."""
    i = "xyz".index(axis)
    d = [0.0, 0.0, 0.0]
    d[i] = hi - lo
    return solid([list(p[:i]) + [lo] + list(p[i:]) for p in poly], d, m, bevel)


def plate(poly, M, t, m, bevel=0.0):
    """A polygon [(u, v)] in the local XY plane of M, t thick along its Z."""
    return solid([M @ Vector((u, v, 0)) for u, v in poly], M.to_3x3() @ Vector((0, 0, t)), m, bevel)


def lathe(prof, m, at=(0, 0, 0), verts=24, bevel=0.0, M=None, closed=False):
    """A surface of revolution about local Z: prof [(r, z)], bottom to top; r = 0 closes it on the axis; closed joins the
    last ring to the first (a torus)."""
    T = M if M is not None else Matrix.Translation(at)
    bm = bmesh.new()
    rings = []
    for r, z in prof:
        pts = [(0, 0, z)] if r == 0 else [(r * cos(2 * pi * k / verts), r * sin(2 * pi * k / verts), z) for k in range(verts)]
        rings.append([bm.verts.new(T @ Vector(p)) for p in pts])
    for a, b in list(zip(rings, rings[1:])) + ([(rings[-1], rings[0])] if closed else []):
        if len(a) == 1 and len(b) == 1:
            continue
        for k in range(verts):
            j = (k + 1) % verts
            if len(a) == 1:
                bm.faces.new((a[0], b[j], b[k]))
            elif len(b) == 1:
                bm.faces.new((a[k], a[j], b[0]))
            else:
                bm.faces.new((a[k], a[j], b[j], b[k]))
    return obj(bm, m, bevel)


def cyl(r, z0, z1, m, at=(0, 0), verts=24, bevel=0.0):
    return lathe([(0, z0), (r, z0), (r, z1), (0, z1)], m, (at[0], at[1], 0), verts, bevel)


def axis_to(p0, d):
    """The matrix putting local Z along d, its origin at p0."""
    return Matrix.Translation(Vector(p0)) @ Vector((0, 0, 1)).rotation_difference(Vector(d)).to_matrix().to_4x4()


def rod(p0, p1, r, m, verts=12, bevel=0.0, prof=None):
    """A cylinder from p0 to p1, or a lathe profile [(r, distance from p0)] along that line."""
    d = Vector(p1) - Vector(p0)
    return lathe(prof or [(0, 0), (r, 0), (r, d.length), (0, d.length)], m, verts=verts, bevel=bevel, M=axis_to(p0, d))


def torus(R, r, z, m, at=(0, 0), verts=36, sides=8, M=None):
    return lathe([(R + r * cos(2 * pi * k / sides), z + r * sin(2 * pi * k / sides)) for k in range(sides)], m,
                 (at[0], at[1], 0), verts, M=M, closed=True)


def fillet(pts, rad, n=4, closed=False):
    """A polyline with its corners rounded (quadratic arcs of about radius rad)."""
    P = [Vector(p) for p in pts]
    out = []
    for i, b in enumerate(P):
        if not closed and i in (0, len(P) - 1):
            out.append(b)
            continue
        a, c = P[i - 1], P[(i + 1) % len(P)]
        u, v = (a - b).normalized(), (c - b).normalized()
        t = min(rad / max(tan(u.angle(v) / 2), 1e-3), (a - b).length / 2, (c - b).length / 2)
        p0, p1 = b + u * t, b + v * t
        out += [(1 - s) ** 2 * p0 + 2 * (1 - s) * s * b + s ** 2 * p1 for s in (k / n for k in range(n + 1))]
    return out


def sweep(pts, r, m, sides=10, closed=False):
    """A round tube along a path (parallel-transported rings), capped at its ends."""
    P = [Vector(p) for p in pts]
    n = len(P)
    T = [((P[(i + 1) % n] if closed or i < n - 1 else P[i]) - (P[i - 1] if closed or i > 0 else P[i])).normalized() for i in range(n)]
    nrm = T[0].cross(Vector((0, 0, 1)))
    if nrm.length < 1e-3:
        nrm = T[0].cross(Vector((1, 0, 0)))
    bm = bmesh.new()
    rings = []
    for p, t in zip(P, T):
        nrm = (nrm - t * nrm.dot(t)).normalized()
        bi = t.cross(nrm)
        rings.append([bm.verts.new(p + (nrm * cos(2 * pi * k / sides) + bi * sin(2 * pi * k / sides)) * r) for k in range(sides)])
    for a, b in list(zip(rings, rings[1:])) + ([(rings[-1], rings[0])] if closed else []):
        for k in range(sides):
            j = (k + 1) % sides
            bm.faces.new((a[k], a[j], b[j], b[k]))
    if not closed:
        bm.faces.new(rings[0][::-1])
        bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return obj(bm, m)


def ball(M, m, seg=16, rings=8, ico=0, jitter=0.0, rng=None):
    """A unit sphere (UV, or an icosphere of `ico` subdivisions with its vertices jittered) placed by M."""
    bm = bmesh.new()
    if ico:
        bmesh.ops.create_icosphere(bm, subdivisions=ico, radius=1.0)
    else:
        bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=1.0)
    for v in bm.verts:
        if jitter:
            v.co *= 1 + rng.uniform(-jitter, jitter)
        v.co = M @ v.co
    return obj(bm, m)


def rosette(M, r, m, rng):
    """A chrysanthemum head facing local +Z: a flat star of petals under a smaller domed star, ridges between petals."""
    for sc, seg, rings, pull, zr, h, bumpy in ((1.0, 14, 3, rng.uniform(0.74, 0.84), 0.3, 0.0, False), (0.7, 12, 5, 0.84, 0.75, 0.15, True)):
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=1.0)
        R = M @ Matrix.Translation((0, 0, h * r)) @ Matrix.Rotation(rng.uniform(0, 6.3), 4, "Z") @ Matrix.Diagonal((r * sc, r * sc, r * zr, 1))
        for v in bm.verts:
            lat = round(acos(max(-1.0, min(1.0, v.co.z))) / (pi / rings)) if bumpy else 0   # the dome: a checker of florets
            if (round(atan2(v.co.y, v.co.x) / (2 * pi / seg)) + lat) % 2:
                v.co.x *= pull
                v.co.y *= pull
            v.co = R @ v.co
        obj(bm, m)


def frame_of(u, v, n, at):
    M = Matrix((u, v, n)).transposed().to_4x4()
    M.translation = Vector(at)
    return M


def loop(hx, hy, cy, r, seg, nc=4):
    """Columns round a rounded rectangle (half sizes hx, hy, centred on (0, cy), corner radius r), anticlockwise from
    the front-left: dicts of x, y, outward normal nx ny, side (0-3 front right back left, 4-7 the corners after them),
    i of n on that side, dc (distance along the edge from the nearest corner's middle) and s (along the whole loop).
    seg(length) gives a side's number of segments."""
    sides = [((-hx + r, cy - hy), (hx - r, cy - hy), (0, -1)), ((hx, cy - hy + r), (hx, cy + hy - r), (1, 0)),
             ((hx - r, cy + hy), (-hx + r, cy + hy), (0, 1)), ((-hx, cy + hy - r), (-hx, cy - hy + r), (-1, 0))]
    centres = [(hx - r, cy - hy + r), (hx - r, cy + hy - r), (-hx + r, cy + hy - r), (-hx + r, cy - hy + r)]
    cols, s = [], 0.0
    for k, ((ax, ay), (bx, by), (nx, ny)) in enumerate(sides):
        L = hypot(bx - ax, by - ay)
        n = seg(L)
        for i in range(n):
            u = i / n
            cols.append(dict(x=ax + (bx - ax) * u, y=ay + (by - ay) * u, nx=nx, ny=ny, side=k, i=i, n=n,
                             dc=min(u, 1 - u) * L + r * pi / 4, s=s + u * L))
        s += L
        a0 = -pi / 2 + k * pi / 2
        for i in range(nc):
            a = a0 + pi / 2 * i / nc
            cols.append(dict(x=centres[k][0] + r * cos(a), y=centres[k][1] + r * sin(a), nx=cos(a), ny=sin(a), side=4 + k,
                             i=i, n=nc, dc=abs(a - a0 - pi / 4) * r, s=s + r * (a - a0)))
        s += r * pi / 2
    return cols


def rrect(hx, hy, cy, r, nc=4):
    return [(c["x"], c["y"]) for c in loop(hx, hy, cy, r, lambda L: 1, nc)]


def rlathe(cols, prof, m, cap0=True, cap1=True, bevel=0.0):
    """A lathe round a rounded rectangle: prof [(outward offset, z)] swept round the columns of loop()."""
    bm = bmesh.new()
    rings = [[bm.verts.new((c["x"] + c["nx"] * d, c["y"] + c["ny"] * d, z)) for c in cols] for d, z in prof]
    n = len(cols)
    for a, b in zip(rings, rings[1:]):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((a[i], a[j], b[j], b[i]))
    if cap0:
        bm.faces.new(rings[0][::-1])
    if cap1:
        bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return obj(bm, m, bevel)


def drape(cols, z_top, zb, off, mats, pick=lambda c: 0, rows=6, thick=0.003):
    """Cloth hanging round loop() columns from z_top to each column's hem zb(c), pushed out off(c, t) (t 0 top, 1 hem),
    faces in mats[pick(c)]; solidified thick."""
    bm = bmesh.new()
    grid = []
    for c in cols:
        col = []
        for k in range(rows + 1):
            t = k / rows
            d = off(c, t)
            col.append(bm.verts.new((c["x"] + c["nx"] * d, c["y"] + c["ny"] * d, z_top + (zb(c) - z_top) * t)))
        grid.append(col)
    for i, c in enumerate(cols):
        a, b = grid[i], grid[(i + 1) % len(cols)]
        for k in range(rows):
            bm.faces.new((a[k], a[k + 1], b[k + 1], b[k])).material_index = pick(c)
    me = bpy.data.meshes.new("p")
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new("p", me)
    bpy.context.collection.objects.link(o)
    for m in mats:
        o.data.materials.append(m)
    s = o.modifiers.new("s", "SOLIDIFY")
    s.thickness, s.offset = thick, 0.0
    return keep(o, None)


def cloth_off(amp, lam=0.075, w=0.11, base=0.003, wave=0.003):
    """Soft folds: cones of cloth at the corners (in and out round each corner), a slow wave along the sides."""
    def off(c, t):
        bell = exp(-(c["dc"] / w) ** 2)
        return base + t ** 1.2 * (amp * bell * cos(2 * pi * c["dc"] / lam) + wave * sin(2 * pi * c["s"] / 0.31 + 1.3 * sin(7.1 * c["s"])))
    return off


def save(name, dims):
    """Apply every part, fit the whole to W x D x H exactly (x centred, back at y = 0, bottom at z = 0), export."""
    bpy.ops.object.select_all(action="DESELECT")
    for o in made:
        o.select_set(True)
    bpy.context.view_layer.objects.active = made[0]
    bpy.ops.object.convert(target="MESH")
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    W, D, H = dims
    vs = [v.co for o in made for v in o.data.vertices]
    mn = [min(v[i] for v in vs) for i in range(3)]
    mx = [max(v[i] for v in vs) for i in range(3)]
    lo, hi = (-W / 2, -D, 0.0), (W / 2, 0.0, H)
    s = [(hi[i] - lo[i]) / (mx[i] - mn[i]) for i in range(3)]
    print("FIT", name, "raw", tuple(round(mx[i] - mn[i], 4) for i in range(3)), "from", tuple(round(v, 4) for v in mn),
          "scale", tuple(round(v, 4) for v in s))
    for o in made:
        for v in o.data.vertices:
            v.co = Vector([lo[i] + (v.co[i] - mn[i]) * s[i] for i in range(3)])
    path = os.path.join(OUT, name)
    os.makedirs(path, exist_ok=True)
    export(name, os.path.join(path, f"{name}.gltf"))
    o = bpy.context.view_layer.objects.active
    print("TRIS", name, sum(len(p.vertices) - 2 for p in o.data.polygons), "SLOTS", [m.name for m in o.data.materials])


STEEL_RGB = lin(0.72, 0.73, 0.74)


# ---------------------------------------------------------------- the hawker centre

@model("stall_shell", 3.10, 3.30, 2.50)
def stall_shell():
    """Tiled partition (-X) and back wall, a stainless front counter with a glass display case, a back counter with
    doors and a splash-back; the +X side left open for the next stall's partition."""
    TILE, STEEL = mat("Tile", lin(0.93, 0.93, 0.91), 0.25), mat("Steel", STEEL_RGB, 0.3, 0.3)
    GLASS = mat("Glass", lin(0.86, 0.92, 0.92), 0.04, alpha=0.18)
    X0, X1 = -1.47, 1.55
    box((-1.55, -3.288, 0), (X0, 0, 2.5), TILE, 0.004)              # side partition
    box((-1.55, -3.30, 0), (X0, -3.288, 2.5), STEEL, 0.003)         # the steel nosing on its end
    box((X0, -0.08, 0), (X1, 0, 2.5), TILE, 0.004)                  # back wall

    y0, y1 = -3.30, -2.70                                            # the front counter, open shelves to the cook's side
    box((X0, y0, 0.86), (X1, y1, 0.90), STEEL, 0.004)
    box((X0, y0, 0.82), (X1, y0 + 0.015, 0.86), STEEL, 0.003)       # the worktop's turned-down front
    box((X0, y0 + 0.02, 0.10), (X1 - 0.015, y0 + 0.032, 0.82), STEEL)
    n, g = 4, 0.003
    w = (X1 - 0.018 - X0 - (n - 1) * g) / n
    for k in range(n):                                               # face panels, shadow gaps between them
        x = X0 + k * (w + g)
        box((x, y0 + 0.008, 0.11), (x + w, y0 + 0.02, 0.815), STEEL, 0.003)
    box((X1 - 0.015, y0 + 0.008, 0.0), (X1, y1, 0.86), STEEL, 0.003)   # end panel
    box((X0, y0 + 0.06, 0.0), (X1 - 0.015, y0 + 0.072, 0.11), STEEL, 0.002)  # kick plate, set back
    for z in (0.10, 0.46):                                           # shelves, a lip on the cook's edge
        box((X0, y0 + 0.032, z), (X1 - 0.015, y1 - 0.01, z + 0.018), STEEL, 0.002)
        box((X0, y1 - 0.028, z + 0.018), (X1 - 0.015, y1 - 0.01, z + 0.045), STEEL, 0.002)
    for x in (-0.45, 0.55):                                          # square legs under the cook's edge
        box((x, y1 - 0.04, 0.0), (x + 0.04, y1, 0.86), STEEL, 0.003)

    xa, xb, ya, yb, yt, zb, zt = -1.40, 0.60, -3.27, -2.86, -3.05, 0.92, 1.36   # the display case on it
    box((xa, ya, 0.90), (xb, yb, zb), STEEL, 0.003)
    prism([(ya + 0.006, zb), (ya + 0.012, zb), (yt + 0.006, zt), (yt, zt)], xa + 0.006, xb - 0.006, GLASS)  # sloped front
    box((xa + 0.006, yt, zt), (xb - 0.006, yb, zt + 0.006), GLASS)                                            # top
    for x in (xa, xb - 0.006):                                                                                # ends
        prism([(ya + 0.006, zb), (yb, zb), (yb, zt + 0.006), (yt, zt + 0.006)], x, x + 0.006, GLASS)
    for x in (xa + 0.004, xb - 0.004):
        rod((x, ya + 0.009, zb), (x, yt + 0.003, zt + 0.003), 0.007, STEEL)
        rod((x, yb, zb), (x, yb, zt + 0.003), 0.007, STEEL)
    for y in (yt + 0.003, yb):
        rod((xa + 0.004, y, zt + 0.003), (xb - 0.004, y, zt + 0.003), 0.007, STEEL)

    b0, b1 = -0.68, -0.08                                            # the back counter: doors, a splash-back
    box((X0, b0, 0.86), (X1, b1, 0.90), STEEL, 0.004)
    box((X0, b0, 0.82), (X1, b0 + 0.015, 0.86), STEEL, 0.003)
    box((X0, b1 - 0.02, 0.90), (X1, b1, 1.035), STEEL, 0.004)       # upstand
    box((X0, b1 - 0.035, 1.035), (X1, b1, 1.05), STEEL, 0.004)      # its lip
    box((X0, b0 + 0.025, 0.10), (X1, b1, 0.82), STEEL)
    w = (X1 - X0 - (n - 1) * g) / n
    for k in range(n):
        x = X0 + k * (w + g)
        box((x, b0 + 0.012, 0.115), (x + w, b0 + 0.025, 0.812), STEEL, 0.003)
        hx = x + w - 0.05 if k % 2 == 0 else x + 0.05                 # pull handles at each pair's meeting stiles
        rod((hx, b0 - 0.006, 0.60), (hx, b0 - 0.006, 0.76), 0.006, STEEL)
        for z in (0.61, 0.75):
            box((hx - 0.005, b0 - 0.006, z - 0.005), (hx + 0.005, b0 + 0.012, z + 0.005), STEEL)
    box((X0, b0 + 0.045, 0.0), (X1, b0 + 0.057, 0.10), STEEL, 0.002)


@model("drink_chiller", 0.70, 0.70, 1.90)
def drink_chiller():
    """An upright one-door drinks chiller: lit header, glass door with a bar handle, white liner, LED strips, four
    wire shelves, cans and bottles in rows."""
    BODY, GLASS = mat("Body", lin(0.72, 0.07, 0.07), 0.35), mat("Glass", lin(0.82, 0.9, 0.93), 0.04, alpha=0.18)
    LED = mat("Led", lin(0.92, 0.96, 1.0), 0.4, emit=4.0)
    CAN1, CAN2 = mat("Can1", lin(0.78, 0.07, 0.09), 0.3, 0.3), mat("Can2", lin(0.15, 0.5, 0.78), 0.3, 0.3)
    BOTTLE = mat("Bottle", lin(0.62, 0.72, 0.28), 0.2)
    LINER, ALU, DARK = mat("Liner", lin(0.92, 0.93, 0.94), 0.4), mat("Alu", lin(0.8, 0.81, 0.82), 0.3, 0.35), mat("Dark", lin(0.04, 0.04, 0.045), 0.6)
    box((-0.35, -0.665, 0.03), (0.35, 0, 0.16), BODY, 0.005)                 # base, louvres in front
    box((-0.30, -0.668, 0.05), (0.30, -0.66, 0.14), DARK)
    for k in range(5):
        z = 0.058 + k * 0.017
        box((-0.30, -0.672, z), (0.30, -0.664, z + 0.007), BODY, 0.002)
    for x in (-0.30, 0.30):
        for y in (-0.6, -0.06):
            cyl(0.018, 0.0, 0.03, DARK, (x, y), 16)
    for x0 in (-0.35, 0.31):                                                  # sides and back
        box((x0, -0.62, 0.16), (x0 + 0.04, 0, 1.68), BODY, 0.004)
    box((-0.31, -0.04, 0.16), (0.31, 0, 1.68), BODY)
    box((-0.35, -0.665, 1.68), (0.35, 0, 1.90), BODY, 0.006)                 # header, its lit panel standing proud
    box((-0.32, -0.668, 1.71), (0.32, -0.66, 1.87), LED, 0.003)
    for x0 in (-0.31, 0.302):                                                 # the liner
        box((x0, -0.62, 0.16), (x0 + 0.008, -0.04, 1.68), LINER)
    box((-0.302, -0.048, 0.16), (0.302, -0.04, 1.68), LINER)
    box((-0.302, -0.62, 1.672), (0.302, -0.048, 1.68), LINER)
    box((-0.302, -0.62, 0.16), (0.302, -0.048, 0.168), LINER)
    for x in (-0.294, 0.294):                                                 # LED strips up the front corners
        box((x - 0.004, -0.605, 0.18), (x + 0.004, -0.595, 1.66), LED)

    for x0, x1 in ((-0.347, -0.297), (0.297, 0.347)):                        # the door: frame, glass, gasket
        box((x0, -0.665, 0.165), (x1, -0.625, 1.675), BODY, 0.004)
    box((-0.297, -0.665, 1.62), (0.297, -0.625, 1.675), BODY, 0.004)
    box((-0.297, -0.665, 0.165), (0.297, -0.625, 0.235), BODY, 0.004)
    box((-0.30, -0.648, 0.23), (0.30, -0.642, 1.625), GLASS)
    for lo, hi in (((-0.345, -0.625, 0.168), (-0.325, -0.62, 1.672)), ((0.325, -0.625, 0.168), (0.345, -0.62, 1.672)),
                   ((-0.325, -0.625, 1.652), (0.325, -0.62, 1.672)), ((-0.325, -0.625, 0.168), (0.325, -0.62, 0.188))):
        box(lo, hi, DARK)
    rod((0.322, -0.688, 0.80), (0.322, -0.688, 1.20), 0.011, ALU, 16)       # bar handle on its standoffs
    for z in (0.82, 1.16):
        box((0.315, -0.688, z), (0.329, -0.665, z + 0.02), ALU, 0.002)
    for z in (0.17, 1.64):                                                    # hinges
        box((-0.349, -0.672, z), (-0.33, -0.62, z + 0.035), DARK, 0.002)

    xs = [-0.252 + 0.072 * i for i in range(8)]
    for z in (0.43, 0.71, 0.99, 1.27):                                        # shelves and their price rails
        box((-0.30, -0.585, z - 0.008), (0.30, -0.06, z), ALU, 0.002)
        box((-0.30, -0.592, z - 0.028), (0.30, -0.585, z), LINER, 0.001)

    def can(x, y, z, m):
        lathe([(0, z), (0.027, z), (0.033, z + 0.01), (0.033, z + 0.106), (0, z + 0.106)], m, (x, y, 0), 12)
        lathe([(0, z + 0.106), (0.033, z + 0.106), (0.028, z + 0.118), (0.027, z + 0.121), (0, z + 0.12)], ALU, (x, y, 0), 12)

    def bottle(x, y, z):
        lathe([(0, z), (0.029, z), (0.032, z + 0.006), (0.032, z + 0.15), (0.026, z + 0.175), (0.0135, z + 0.195),
               (0.0125, z + 0.205), (0, z + 0.205)], BOTTLE, (x, y, 0), 12)
        lathe([(0.0328, z + 0.05), (0.0328, z + 0.12)], LINER, (x, y, 0), 12)   # the label band
        cyl(0.0145, z + 0.205, z + 0.222, LINER, (x, y), 12)

    for z in (0.168, 0.43):
        for y in (-0.545, -0.47):
            for x in xs:
                bottle(x, y, z)
    for z, pick in ((0.71, lambda i: CAN2), (0.99, lambda i: CAN1), (1.27, lambda i: (CAN1, CAN2)[i % 2])):
        for y in (-0.55, -0.48, -0.41):
            for i, x in enumerate(xs):
                can(x, y, z, pick(i))


@model("tray_rack", 1.50, 0.50, 1.70)
def tray_rack():
    """A tray-return station: green square-tube frame in three bays, angle ledges every 9 cm, trays slid in at odd
    depths, a stack of trays on the bottom shelf, a header panel for the poster."""
    FRAME, TRAY = mat("Frame", lin(0.17, 0.43, 0.28), 0.45, 0.15), mat("Tray", lin(0.56, 0.34, 0.2), 0.4)
    RUB = mat("Rubber", lin(0.05, 0.05, 0.05), 0.6)
    rng = random.Random(3)
    t, X = 0.04, 0.75
    b = (2 * X - 4 * t) / 3
    px = [-X + k * (b + t) for k in range(4)]
    for k, x in enumerate(px):
        box((x, -0.50, 0.02), (x + t, -0.46, 1.70 if k in (0, 3) else 1.50), FRAME, 0.004)
        box((x, -0.04, 0.02), (x + t, 0.0, 1.50), FRAME, 0.004)
        for z in (0.06, 1.46):
            box((x + 0.004, -0.46, z), (x + t - 0.004, -0.04, z + 0.03), FRAME, 0.003)
        for y in (-0.50, -0.04):
            box((x + 0.004, y + 0.004, 0.0), (x + t - 0.004, y + t - 0.004, 0.02), RUB)
    box((-X + t, -0.50, 1.50), (X - t, -0.47, 1.69), FRAME, 0.006)          # header
    for k in range(3):
        x0, x1 = px[k] + t, px[k + 1]
        for y in (-0.50, -0.04):
            box((x0, y, 0.06), (x1, y + t, 0.09), FRAME, 0.003)
        box((x0, -0.50, 1.46), (x1, -0.46, 1.50), FRAME, 0.003)
        box((x0, -0.04, 1.46), (x1, 0.0, 1.50), FRAME, 0.003)
        box((x0, -0.46, 0.07), (x1, -0.04, 0.09), FRAME, 0.002)            # bottom shelf
        box((x0, -0.46, 1.47), (x1, -0.04, 1.49), FRAME, 0.002)            # top
        for z in (0.62, 1.10):                                              # back stops
            rod((x0, -0.02, z), (x1, -0.02, z), 0.006, FRAME)

    def tray(xc, y0, z):
        c = loop(0.205, 0.155, y0 + 0.165, 0.03, lambda L: 1, 4)
        turn(rlathe(c, [(0.0, z), (0.01, z + 0.025), (0.006, z + 0.027), (0.002, z + 0.025), (-0.008, z + 0.004)], TRAY),
             Matrix.Translation((xc, 0, 0)))

    for k in range(3):
        x0, x1 = px[k] + t, px[k + 1]
        xc = (x0 + x1) / 2
        for j in range(13):
            z = 0.30 + 0.09 * j
            box((x0, -0.46, z - 0.004), (x0 + 0.016, -0.04, z), FRAME)
            box((x1 - 0.016, -0.46, z - 0.004), (x1, -0.04, z), FRAME)
            if rng.random() < 0.68:
                tray(xc, -0.375 if rng.random() < 0.55 else rng.uniform(-0.49, -0.40), z)
    for i in range(7):                                                      # the stack on the middle bay's shelf
        tray((px[1] + t + px[2]) / 2 + rng.uniform(-0.006, 0.006), -0.40 + rng.uniform(-0.01, 0.01), 0.09 + 0.013 * i)


@model("glass_counter", 1.20, 0.55, 0.95)
def glass_counter():
    """A phone shop's glass showcase: aluminium frame, glass top and sides, sliding glass doors at the back, two
    glass shelves, LED strips under the top, a few boxes."""
    FRAME, GLASS = mat("Frame", lin(0.78, 0.79, 0.8), 0.3, 0.35), mat("Glass", lin(0.84, 0.91, 0.93), 0.04, alpha=0.15)
    LED, BOX = mat("Led", lin(0.95, 0.97, 1.0), 0.4, emit=5.0), mat("Box", lin(0.95, 0.95, 0.94), 0.45)
    DECK, DARK = mat("Deck", lin(0.88, 0.88, 0.87), 0.6), mat("Dark", lin(0.04, 0.04, 0.045), 0.45)
    box((-0.58, -0.53, 0), (0.58, -0.02, 0.07), DARK, 0.003)                  # kick plinth, set back
    box((-0.6, -0.55, 0.07), (0.6, 0, 0.11), FRAME, 0.004)
    box((-0.575, -0.525, 0.11), (0.575, -0.025, 0.118), DECK)
    for x in (-0.6, 0.575):                                                    # posts and the top frame
        for y in (-0.55, -0.025):
            box((x, y, 0.11), (x + 0.025, y + 0.025, 0.94), FRAME, 0.003)
    for y in (-0.55, -0.025):
        box((-0.575, y, 0.915), (0.575, y + 0.025, 0.94), FRAME, 0.003)
    for x in (-0.6, 0.575):
        box((x, -0.525, 0.915), (x + 0.025, -0.025, 0.94), FRAME, 0.003)
    box((-0.598, -0.548, 0.94), (0.598, -0.002, 0.95), GLASS, 0.002)        # glass top, front, ends
    box((-0.575, -0.545, 0.11), (0.575, -0.539, 0.915), GLASS)
    for x in (-0.597, 0.591):
        box((x, -0.525, 0.11), (x + 0.006, -0.025, 0.915), GLASS)
    box((-0.575, -0.025, 0.11), (0.575, 0.0, 0.125), FRAME, 0.002)          # the sliding doors in their tracks
    box((-0.575, -0.025, 0.905), (0.575, 0.0, 0.915), FRAME, 0.002)
    for x0, x1, y in ((-0.575, 0.012, -0.020), (-0.012, 0.575, -0.010)):
        box((x0, y, 0.125), (x1, y + 0.006, 0.905), GLASS)
        xe = x1 - 0.012 if x0 < 0 else x0
        box((xe, y - 0.002, 0.125), (xe + 0.012, y + 0.008, 0.905), FRAME, 0.002)   # meeting stiles
    rod((0.0, -0.022, 0.83), (0.0, -0.002, 0.83), 0.008, FRAME, 16)       # the lock where the doors overlap
    for z in (0.40, 0.66):                                                    # glass shelves on clips
        box((-0.57, -0.52, z), (0.57, -0.035, z + 0.008), GLASS, 0.002)
        for x in (-0.57, 0.555):
            for y in (-0.52, -0.05):
                box((x, y, z - 0.012), (x + 0.015, y + 0.015, z), FRAME)
    for y in (-0.524, -0.04):                                                 # LED strips under the top rails
        box((-0.56, y, 0.905), (0.56, y + 0.012, 0.915), LED)
    for x, y, z, w, d, h in ((-0.46, -0.40, 0.408, 0.085, 0.16, 0.035), (-0.20, -0.42, 0.408, 0.085, 0.16, 0.035),
                             (-0.20, -0.42, 0.443, 0.085, 0.16, 0.035), (0.18, -0.38, 0.408, 0.16, 0.085, 0.035),
                             (-0.30, -0.36, 0.668, 0.075, 0.075, 0.09), (0.25, -0.40, 0.668, 0.085, 0.16, 0.035),
                             (-0.40, -0.40, 0.118, 0.21, 0.28, 0.045), (0.10, -0.36, 0.118, 0.16, 0.20, 0.06)):
        box((x, y, z), (x + w, y + d, z + h), BOX, 0.003)


# ---------------------------------------------------------------- the wake

@model("offering_table", 1.20, 0.60, 0.90)
def offering_table():
    """An altar table under a red cloth to the floor: two plates of oranges, two red candles in brass holders, the
    brass joss-stick urn with burnt sticks in its ash."""
    CLOTH, FRUIT = mat("Cloth", lin(0.62, 0.05, 0.06), 0.85), mat("Fruit", lin(0.95, 0.5, 0.08), 0.45)
    CANDLE, FLAME = mat("Candle", lin(0.75, 0.06, 0.05), 0.4), mat("Flame", lin(1.0, 0.75, 0.35), 0.5, emit=8.0)
    BRASS, PLATE = mat("Brass", lin(0.78, 0.6, 0.28), 0.3, 0.35), mat("Plate", lin(0.95, 0.95, 0.93), 0.25)
    ASH, STICK = mat("Ash", lin(0.55, 0.53, 0.5), 0.9), mat("Stick", lin(0.55, 0.12, 0.08), 0.7)
    rng = random.Random(5)
    cy, top, hx, hy = -0.30, 0.72, 0.585, 0.285
    rlathe(loop(hx, hy, cy, 0.02, lambda L: 1, 4), [(0.0, top - 0.03), (0.0, top - 0.008), (-0.003, top - 0.002), (-0.008, top)], CLOTH)
    drape(loop(hx, hy, cy, 0.02, lambda L: max(1, round(L / 0.02)), 4), top - 0.006,
          lambda c: 0.014 * (1 - exp(-(c["dc"] / 0.08) ** 2)), cloth_off(0.012), [CLOTH], rows=12)

    ux, uy = 0.0, cy + 0.02                                                   # the urn
    lathe([(0, top + 0.012), (0.045, top + 0.012), (0.062, top + 0.025), (0.072, top + 0.045), (0.072, top + 0.062),
           (0.064, top + 0.075), (0.066, top + 0.082), (0.073, top + 0.088), (0.071, top + 0.092), (0.063, top + 0.09),
           (0.061, top + 0.077), (0, top + 0.077)], BRASS, (ux, uy, 0), 32)
    cyl(0.061, top + 0.074, top + 0.078, ASH, (ux, uy), 32)
    for k in range(3):
        a = 2 * pi * k / 3 + pi / 2
        lathe([(0, top), (0.007, top), (0.01, top + 0.018), (0, top + 0.018)], BRASS, (ux + 0.042 * cos(a), uy + 0.042 * sin(a), 0), 12)
    for s in (-1, 1):
        sweep(fillet([(s * 0.066, uy - 0.018, top + 0.086), (s * 0.066, uy - 0.018, top + 0.112),
                      (s * 0.066, uy + 0.018, top + 0.112), (s * 0.066, uy + 0.018, top + 0.086)], 0.006), 0.004, BRASS, 8)
    for k in range(26):                                                       # burnt-down sticks, a few still lit
        r, a = 0.052 * rng.random() ** 0.5, rng.uniform(0, 2 * pi)
        x, y, z = ux + r * cos(a), uy + r * sin(a), top + 0.076
        lit = k < 3
        L = rng.uniform(0.07, 0.095) if lit else rng.uniform(0.02, 0.06)
        d = Vector((rng.uniform(-0.12, 0.12), rng.uniform(-0.12, 0.12), 1)).normalized()
        rod((x, y, z), Vector((x, y, z)) + d * L, 0.0016, STICK, 6)
        if lit:
            p = Vector((x, y, z)) + d * L
            rod(p, p + d * 0.012, 0.0024, ASH, 6)
            rod(p + d * 0.012, p + d * 0.0145, 0.0024, FLAME, 6)

    for s in (-1, 1):                                                         # candles
        x, y = s * 0.44, cy + 0.03
        lathe([(0, top), (0.042, top), (0.045, top + 0.004), (0.03, top + 0.01), (0.01, top + 0.016), (0.009, top + 0.03),
               (0.026, top + 0.036), (0.03, top + 0.042), (0.024, top + 0.044), (0, top + 0.044)], BRASS, (x, y, 0), 24)
        lathe([(0, top + 0.044), (0.021, top + 0.044), (0.021, top + 0.14), (0.017, top + 0.145), (0, top + 0.142)], CANDLE, (x, y, 0), 20)
        lathe([(0.0214, top + 0.08), (0.0214, top + 0.095)], BRASS, (x, y, 0), 20)
        cyl(0.0012, top + 0.141, top + 0.151, STICK, (x, y), 6)
        lathe([(0, top + 0.147), (0.006, top + 0.151), (0.0075, top + 0.157), (0.005, top + 0.167), (0, top + 0.178)], FLAME, (x, y, 0), 12)

    for s in (-1, 1):                                                         # plates of oranges
        x, y = s * 0.22, cy - 0.02
        lathe([(0, top), (0.05, top), (0.052, top + 0.004), (0.10, top + 0.012), (0.11, top + 0.02), (0.105, top + 0.021),
               (0.095, top + 0.015), (0.05, top + 0.008), (0, top + 0.008)], PLATE, (x, y, 0), 32)
        spots = [(0.052 * cos(pi / 4 + k * pi / 2), 0.052 * sin(pi / 4 + k * pi / 2), top + 0.04) for k in range(4)] + [(0, 0, top + 0.084)]
        for dx, dy, z in spots:
            r = 0.036 * rng.uniform(0.95, 1.04)
            ball(Matrix.Translation((x + dx, y + dy, z)) @ Matrix.Diagonal((r, r, r * 0.88, 1)), FRUIT, 16, 10)
            cyl(0.003, z + r * 0.86, z + r * 0.9, STICK, (x + dx, y + dy), 6)


@model("wreath", 0.70, 0.40, 1.60)
def wreath():
    """A funeral wreath on its tripod: a round of white chrysanthemums with a yellow heart on a leaf-green base, leaves
    round the rim, two white ribbons edged in blue hanging down, a wooden easel stand."""
    FLOWER, FLOWER2 = mat("Flower", lin(0.95, 0.95, 0.92), 0.7), mat("Flower2", lin(0.98, 0.82, 0.2), 0.7)
    LEAF, RIBBON = mat("Leaf", lin(0.16, 0.36, 0.14), 0.55), mat("Ribbon", lin(0.96, 0.96, 0.96), 0.5)
    FRAME, EDGE = mat("Frame", lin(0.55, 0.42, 0.28), 0.6), mat("RibbonEdge", lin(0.15, 0.3, 0.7), 0.5)
    rng = random.Random(11)
    th = radians(10)                                                          # the round leans back 10 degrees
    u, v, n = Vector((1, 0, 0)), Vector((0, sin(th), cos(th))), Vector((0, -cos(th), sin(th)))
    M = frame_of(u, v, n, (0, -0.25, 1.25))
    lathe([(0, -0.04), (0.33, -0.04), (0.335, -0.03), (0.335, -0.005), (0.33, 0.0), (0, 0.0)], LEAF, M=M, verts=48)
    for k in range(40):                                                       # leaves round the rim
        a, rho = 2 * pi * k / 40 + rng.uniform(-0.04, 0.04), 0.312 + rng.uniform(-0.006, 0.006)
        ball(M @ Matrix.Translation((rho * cos(a), rho * sin(a), -0.006)) @ Matrix.Rotation(a, 4, "Z")
             @ Matrix.Rotation(radians(rng.uniform(8, 20)), 4, "Y") @ Matrix.Diagonal((0.036, 0.014, 0.0025, 1)), LEAF, 8, 4)
    sp = 0.05
    for j in range(-7, 8):                                                    # flowers, hex-packed, a low dome
        for i in range(-7, 8):
            a, b = (i + 0.5 * (j % 2)) * sp + rng.uniform(-0.006, 0.006), j * sp * 0.866 + rng.uniform(-0.006, 0.006)
            rho = hypot(a, b)
            if rho > 0.305:
                continue
            r = 0.033 * rng.uniform(0.92, 1.1)
            rosette(M @ Matrix.Translation((a, b, 0.006 + 0.02 * (1 - (rho / 0.31) ** 2))) @ Matrix.Rotation(radians(rng.uniform(-8, 8)), 4, "X"),
                    r, FLOWER2 if rho < 0.13 else FLOWER, rng)
    for s in (-1, 1):                                                         # the ribbons
        T, B = Vector((s * 0.255, -0.27, 1.06)), Vector((s * 0.275, -0.372, 0.30))
        dv = (B - T).normalized()
        uu = (u - dv * u.dot(dv)).normalized()
        nf = -uu.cross(dv)
        L = (B - T).length
        R = frame_of(uu, dv, nf, T)
        plate([(-0.035, 0), (0.035, 0), (0.035, L), (0, L - 0.04), (-0.035, L)], R, 0.0015, RIBBON)
        for a0 in (-0.031, 0.025):
            plate([(a0, 0), (a0 + 0.006, 0), (a0 + 0.006, L - 0.045), (a0, L - 0.045)], frame_of(uu, dv, nf, T + nf * 0.0015), 0.001, EDGE)
    for s in (-1, 1):                                                         # the easel: two front legs, one behind
        rod((s * 0.31, -0.385, 0.0), (s * 0.06, -0.15, 1.50), 0.012, FRAME, 12)
    rod((0, -0.012, 0.0), (0, -0.13, 1.50), 0.012, FRAME, 12)
    for z in (0.35, 0.88):
        f = z / 1.5
        x, y = 0.31 - 0.25 * f, -0.385 + 0.235 * f
        rod((-x, y, z), (x, y, z), 0.01, FRAME, 12)


@model("paper_house", 0.60, 0.50, 1.20)
def paper_house():
    """A joss-paper mansion: two storeys on a red base, gold columns and balcony, windows framed in gold, a tiled gable
    roof with a gold pearl and horns on its ridge, a fenced front yard with a gold gate."""
    WALL, ROOF = mat("Wall", lin(0.93, 0.72, 0.75), 0.8), mat("Roof", lin(0.62, 0.12, 0.08), 0.6)
    GOLD, WINDOW = mat("Gold", lin(0.9, 0.7, 0.25), 0.35, 0.35), mat("Window", lin(0.35, 0.6, 0.8), 0.3)
    box((-0.30, -0.50, 0), (0.30, 0, 0.03), ROOF, 0.003)
    box((-0.25, -0.40, 0.03), (0.25, -0.04, 0.42), WALL, 0.003)               # ground floor
    box((-0.26, -0.41, 0.42), (0.26, -0.03, 0.45), GOLD, 0.003)
    box((-0.20, -0.47, 0.42), (0.20, -0.41, 0.45), WALL, 0.003)                # the balcony slab
    box((-0.24, -0.39, 0.45), (0.24, -0.05, 0.80), WALL, 0.003)               # first floor
    box((-0.255, -0.405, 0.80), (0.255, -0.035, 0.83), GOLD, 0.003)
    box((-0.08, -0.43, 0.03), (0.08, -0.40, 0.045), WALL, 0.002)              # front step
    for x in (-0.17, 0.17):                                                    # portico columns
        cyl(0.013, 0.045, 0.41, GOLD, (x, -0.45), 16)
        box((x - 0.02, -0.47, 0.03), (x + 0.02, -0.43, 0.045), GOLD, 0.002)
        box((x - 0.02, -0.47, 0.405), (x + 0.02, -0.43, 0.42), GOLD, 0.002)
    box((-0.20, -0.47, 0.52), (0.20, -0.462, 0.528), GOLD)                    # balcony rail and balusters
    for x in (-0.20, 0.192):
        box((x, -0.47, 0.45), (x + 0.008, -0.39, 0.528), GOLD)
    for k in range(13):
        x = -0.183 + k * 0.0305
        box((x - 0.003, -0.469, 0.45), (x + 0.003, -0.463, 0.52), GOLD)

    def face(name):
        if name == "front1":
            return lambda a, z, d: (a, -0.40 - d, z)
        if name == "front2":
            return lambda a, z, d: (a, -0.39 - d, z)
        s, xf = (1 if name[0] == "r" else -1), (0.25 if name[1] == "1" else 0.24)
        return lambda a, z, d: (s * (xf + d), a, z)

    def fbox(P, a0, a1, z0, z1, d0, d1, m):
        p, q = P(a0, z0, d0), P(a1, z1, d1)
        box([min(p[i], q[i]) for i in range(3)], [max(p[i], q[i]) for i in range(3)], m)

    def window(P, a0, a1, z0, z1, door=False):
        fbox(P, a0, a1, z0, z1, 0, 0.003, ROOF if door else WINDOW)
        w = 0.008
        for b0, b1, c0, c1 in ((a0 - w, a1 + w, z1, z1 + w), (a0 - w, a0, z0 - (0 if door else w), z1), (a1, a1 + w, z0 - (0 if door else w), z1)) + \
                (() if door else ((a0 - w, a1 + w, z0 - w, z0),)):
            fbox(P, b0, b1, c0, c1, 0, 0.005, GOLD)
        am = (a0 + a1) / 2
        fbox(P, am - 0.003, am + 0.003, z0, z1, 0, 0.004, GOLD)
        if not door:
            fbox(P, a0, a1, (z0 + z1) / 2 - 0.003, (z0 + z1) / 2 + 0.003, 0, 0.004, GOLD)

    P1, P2 = face("front1"), face("front2")
    window(P1, -0.055, 0.055, 0.045, 0.30, door=True)
    for x in (-0.17, 0.12):
        window(P1, x, x + 0.05, 0.15, 0.30)
    window(P2, -0.05, 0.05, 0.45, 0.72, door=True)
    for x in (-0.19, 0.14):
        window(P2, x, x + 0.05, 0.56, 0.72)
    for nm, z0, z1 in (("r1", 0.16, 0.30), ("l1", 0.16, 0.30), ("r2", 0.56, 0.72), ("l2", 0.56, 0.72)):
        window(face(nm), -0.25, -0.17, z0, z1)
        window(face(nm), -0.14, -0.06, z0, z1)

    ye, yr, ze, zr = -0.44, -0.22, 0.83, 1.10                                  # the roof: ridge along x
    prism([(-0.39, 0.83), (-0.05, 0.83), (-0.22, 1.06)], -0.24, 0.24, WALL)    # attic gable
    for sgn in (-1, 1):
        y0 = yr + sgn * (yr - ye)                                             # this slope's eave (front -0.44, back 0.0)
        prism([(y0, ze), (yr, zr), (yr, zr + 0.012), (y0, ze + 0.012)], -0.29, 0.29, ROOF, 0.002)
        for k in range(20):                                                   # tile ribs down the slope
            x = -0.28 + k * 0.0295
            prism([(y0, ze + 0.012), (yr, zr + 0.012), (yr, zr + 0.021), (y0, ze + 0.021)], x, x + 0.012, ROOF, 0.003)
        prism([(y0, ze - 0.012), (y0 - sgn * 0.012, ze - 0.012), (y0 - sgn * 0.012, ze + 0.02), (y0, ze + 0.02)],
              -0.29, 0.29, GOLD, 0.002)                                       # gold eave fascia
    prism([(yr - 0.018, zr), (yr + 0.018, zr), (yr + 0.014, zr + 0.032), (yr - 0.014, zr + 0.032)], -0.27, 0.27, ROOF, 0.004)  # ridge
    for s in (-1, 1):
        sweep([(s * 0.255, yr, zr + 0.026), (s * 0.272, yr, zr + 0.034), (s * 0.283, yr, zr + 0.052), (s * 0.286, yr, zr + 0.075),
               (s * 0.279, yr, zr + 0.092)], 0.007, GOLD, 8)
    ball(Matrix.Translation((0, yr, zr + 0.062)) @ Matrix.Diagonal((0.022, 0.022, 0.022, 1)), GOLD, 16, 8)
    cyl(0.01, zr + 0.03, zr + 0.045, GOLD, (0, yr), 12)

    for x0, x1 in ((-0.29, -0.09), (0.09, 0.29)):                              # fence and gate
        box((x0, -0.495, 0.03), (x1, -0.487, 0.04), GOLD)
        box((x0, -0.495, 0.12), (x1, -0.487, 0.128), GOLD)
        for k in range(int((x1 - x0) / 0.025) + 1):
            x = x0 + 0.0125 + k * 0.025
            if x < x1:
                box((x - 0.0025, -0.494, 0.04), (x + 0.0025, -0.488, 0.12), GOLD)
    for s in (-1, 1):
        box((s * 0.29 - 0.004, -0.495, 0.03), (s * 0.29 + 0.004, -0.40, 0.04), GOLD)
        box((s * 0.29 - 0.004, -0.495, 0.12), (s * 0.29 + 0.004, -0.40, 0.128), GOLD)
        box((s * 0.075 - 0.015, -0.50, 0.03), (s * 0.075 + 0.015, -0.47, 0.22), WALL, 0.002)   # gate pillars
        box((s * 0.075 - 0.018, -0.503 + 0.003, 0.22), (s * 0.075 + 0.018, -0.467, 0.235), GOLD, 0.002)
    for x in [-0.054 + k * 0.012 for k in range(10)]:                          # the gate's two leaves
        box((x - 0.002, -0.488, 0.045), (x + 0.002, -0.482, 0.18), GOLD)
    for z in (0.045, 0.11, 0.175):
        box((-0.06, -0.489, z), (0.06, -0.481, z + 0.007), GOLD)
    sweep([(0.07 * cos(a), -0.485, 0.205 + 0.05 * sin(a)) for a in (pi * k / 12 for k in range(13))], 0.004, GOLD, 8)


@model("joss_bin", 0.50, 0.50, 0.80)
def joss_bin():
    """A joss-paper burner: a rusty perforated steel drum on four short legs, rolled rim and hoops, two loop handles
    on the rim, a third full of ash with charred scraps."""
    METAL, ASH = mat("Metal", lin(0.26, 0.16, 0.11), 0.75, 0.3), mat("Ash", lin(0.5, 0.48, 0.46), 0.95)
    CHAR = mat("Char", lin(0.05, 0.045, 0.04), 0.9)
    rng = random.Random(8)
    R, cy, na = 0.237, -0.25, 48
    zs = [0.06] + [0.10 + 0.035 * i for i in range(17)] + [0.72]
    bm = bmesh.new()
    P = lambda a, z: bm.verts.new((R * cos(a), cy + R * sin(a), z))
    da = 2 * pi / na
    rings = [[P(k * da, z) for k in range(na)] for z in zs]
    for r in range(len(zs) - 1):
        for k in range(na):
            A, B, C, D = rings[r][k], rings[r][(k + 1) % na], rings[r + 1][(k + 1) % na], rings[r + 1][k]
            if r in (1, 2, 3, 4, 5, 8, 9, 10, 11, 14, 15, 16) and (r + k) % 2 == 0:   # a round hole, staggered
                ac, zc, rho = (k + 0.5) * da, (zs[r] + zs[r + 1]) / 2, 0.0085
                o8 = [P(ac + rho * cos(f) / R, zc + rho * sin(f)) for f in (radians(-135 + 45 * j) for j in range(8))]
                for quad in ((A, B, o8[2], o8[1], o8[0]), (B, C, o8[4], o8[3], o8[2]), (C, D, o8[6], o8[5], o8[4]), (D, A, o8[0], o8[7], o8[6])):
                    bm.faces.new(quad)
            else:
                bm.faces.new((A, B, C, D))
    o = obj(bm, METAL)
    s = o.modifiers.new("s", "SOLIDIFY")
    s.thickness, s.offset = 0.0025, 0.0
    lathe([(0, 0.058), (R, 0.058), (R, 0.064), (0, 0.064)], METAL, (0, cy, 0), na)      # bottom
    torus(R, 0.013, 0.715, METAL, (0, cy), na)                                         # rolled rim
    for z, r in ((0.065, 0.008), (0.31, 0.006), (0.52, 0.006)):
        torus(R, r, z, METAL, (0, cy), na)
    for k in range(4):                                                                 # legs
        a = pi / 4 + k * pi / 2
        x, y = 0.205 * cos(a), cy + 0.205 * sin(a)
        box((x - 0.016, y - 0.016, 0.0), (x + 0.016, y + 0.016, 0.066), METAL, 0.003)
    for s_ in (-1, 1):                                                                 # handles
        sweep(fillet([(s_ * 0.226, cy - 0.07, 0.70), (s_ * 0.226, cy - 0.07, 0.786), (s_ * 0.226, cy + 0.07, 0.786),
                      (s_ * 0.226, cy + 0.07, 0.70)], 0.02), 0.007, METAL, 10)
    bm = bmesh.new()                                                                   # the ash, lumpy, a body under it
    Ri, nr = R - 0.004, 7
    centre = bm.verts.new((0, cy, 0.335))
    ash = [[bm.verts.new(((Ri * i / nr) * cos(2 * pi * k / na), cy + (Ri * i / nr) * sin(2 * pi * k / na),
                          0.30 + 0.03 * (1 - (i / nr) ** 2) + rng.uniform(-0.008, 0.008) * (i < nr))) for k in range(na)] for i in range(1, nr + 1)]
    for k in range(na):
        bm.faces.new((centre, ash[0][k], ash[0][(k + 1) % na]))
    for a, b in zip(ash, ash[1:]):
        for k in range(na):
            bm.faces.new((a[k], b[k], b[(k + 1) % na], a[(k + 1) % na]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.faces.ensure_lookup_table()
    if bm.faces[0].normal.z < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    o = obj(bm, ASH)
    s = o.modifiers.new("s", "SOLIDIFY")
    s.thickness, s.offset = 0.2, -1.0
    for k in range(16):                                                                # charred scraps
        r, a = 0.19 * rng.random() ** 0.5, rng.uniform(0, 2 * pi)
        x, y = r * cos(a), cy + r * sin(a)
        z = 0.30 + 0.03 * (1 - (r / Ri) ** 2) + 0.004
        Mx = Matrix.Translation((x, y, z)) @ Matrix.Rotation(rng.uniform(0, 6.3), 4, "Z") @ Matrix.Rotation(radians(rng.uniform(-35, 35)), 4, "X")
        w, h = rng.uniform(0.025, 0.05), rng.uniform(0.02, 0.04)
        plate([(-w / 2, -h / 2), (w / 2, -h / 2 + 0.004), (w / 2 - 0.006, h / 2), (-w / 2, h / 2 - 0.003)], Mx, 0.0015, CHAR)


def _cloth_table(top, hem, cloth, hx, hy, cy):
    rlathe(loop(hx, hy, cy, 0.015, lambda L: 1, 4), [(0.0, top - 0.03), (0.0, top - 0.008), (-0.003, top - 0.002), (-0.008, top)], cloth)
    drape(loop(hx, hy, cy, 0.015, lambda L: max(1, round(L / 0.02)), 4), top - 0.006,
          lambda c: hem - 0.03 * exp(-(c["dc"] / 0.07) ** 2), cloth_off(0.012), [cloth], rows=10)


@model("clothed_table", 1.80, 0.75, 0.75)
def clothed_table():
    """A folding table under a white cloth that falls to 30 cm off the floor (its corners a little lower, in soft
    folds); the steel legs, their bottom stretchers and fold braces show below."""
    CLOTH, FRAME = mat("Cloth", lin(0.93, 0.93, 0.9), 0.85), mat("Frame", lin(0.25, 0.26, 0.27), 0.4, 0.3)
    RUB = mat("Rubber", lin(0.04, 0.04, 0.04), 0.6)
    cy = -0.375
    _cloth_table(0.75, 0.30, CLOTH, 0.888, 0.36, cy)
    for x in (-0.76, 0.76):
        for y in (cy - 0.31, cy + 0.31):
            rod((x, y, 0.02), (x, y, 0.72), 0.0125, FRAME, 16)
            cyl(0.016, 0.0, 0.025, RUB, (x, y), 16)
        rod((x, cy - 0.31, 0.12), (x, cy + 0.31, 0.12), 0.011, FRAME, 12)
        rod((x, cy - 0.31, 0.69), (x, cy + 0.31, 0.69), 0.011, FRAME, 12)
        rod((x, cy, 0.12), (x * 0.52, cy, 0.71), 0.009, FRAME, 12)


@model("round_table", 1.30, 1.30, 0.75)
def round_table():
    """A round banquet table: a plain 1.3 m top with a rounded edge on two folding steel leg frames, braces to the
    centre, rubber feet."""
    TOP, FRAME = mat("Top", lin(0.9, 0.9, 0.88), 0.45), mat("Frame", lin(0.3, 0.31, 0.32), 0.4, 0.3)
    RUB = mat("Rubber", lin(0.04, 0.04, 0.04), 0.6)
    cy, R = -0.65, 0.65
    lathe([(0, 0.72), (R - 0.008, 0.72), (R - 0.002, 0.723), (R, 0.73), (R, 0.742), (R - 0.002, 0.748), (R - 0.008, 0.75), (0, 0.75)], TOP, (0, cy, 0), 64)
    for s in (-1, 1):
        y = cy + s * 0.30
        box((-0.45, y - 0.016, 0.70), (0.45, y + 0.016, 0.72), FRAME, 0.003)    # the frame rails under the top
        for x in (-0.33, 0.33):
            rod((x, y, 0.02), (x, y, 0.70), 0.0125, FRAME, 16)
            cyl(0.016, 0.0, 0.025, RUB, (x, y), 16)
        rod((-0.33, y, 0.10), (0.33, y, 0.10), 0.011, FRAME, 12)
        rod((0, y, 0.10), (0, cy + s * 0.06, 0.70), 0.009, FRAME, 12)
    box((-0.04, cy - 0.08, 0.69), (0.04, cy + 0.08, 0.72), FRAME, 0.003)       # centre bracket


@model("marquee", 6.00, 4.00, 3.00)
def marquee():
    """A wake tent: four steel poles, eave rails, four rafters to a ridge, a white canvas roof sagging a little between
    the rafters, closed gables, a scalloped valance in blue and white stripes all round."""
    ROOF, S1, S2 = mat("Roof", lin(0.95, 0.95, 0.93), 0.8), mat("Stripe1", lin(0.1, 0.25, 0.6), 0.8), mat("Stripe2", lin(0.95, 0.95, 0.95), 0.8)
    FRAME = mat("Frame", lin(0.75, 0.76, 0.77), 0.4, 0.3)
    xe, ye0, ye1, cy, ze, zr = 2.94, -0.06, -3.94, -2.0, 2.49, 2.955
    rafters = (-xe, -0.98, 0.98, xe)
    for x in (-xe, xe):
        for y in (ye0, ye1):
            rod((x, y, 0.012), (x, y, ze), 0.025, FRAME, 16)
            box((x - 0.06, y - 0.06, 0.0), (x + 0.06, y + 0.06, 0.012), FRAME, 0.003)
            box((x - 0.035, y - 0.035, ze - 0.05), (x + 0.035, y + 0.035, ze + 0.02), FRAME, 0.004)
    for y in (ye0, ye1):
        rod((-xe, y, ze), (xe, y, ze), 0.02, FRAME, 12)
    for x in (-xe, xe):
        rod((x, ye0, ze), (x, ye1, ze), 0.02, FRAME, 12)
    for x in rafters:
        rod((x, ye0, ze), (x, cy, zr), 0.02, FRAME, 12)
        rod((x, ye1, ze), (x, cy, zr), 0.02, FRAME, 12)
    for x in (-0.98, 0.98):
        rod((x, ye0, ze), (x, ye1, ze), 0.015, FRAME, 12)
    rod((-xe, cy, zr), (xe, cy, zr), 0.02, FRAME, 12)

    nx, nv = 60, 16                                                           # the canvas: one sheet, eave to eave
    bm = bmesh.new()
    grid = []
    for i in range(nx + 1):
        x = -3.0 + 6.0 * i / nx
        k = max(j for j in range(3) if rafters[j] <= x) if -xe <= x < xe else None
        fx = 0.0 if k is None else (x - rafters[k]) / (rafters[k + 1] - rafters[k])
        col = []
        for j in range(nv + 1):
            s = j / nv
            y = -4.0 + 4.0 * s
            vl = 2 * s if s <= 0.5 else 2 - 2 * s
            z = 2.52 + 0.48 * vl - 0.035 * sin(pi * fx) * sin(pi * vl) - 0.0015
            col.append(bm.verts.new((x, y, z)))
        grid.append(col)
    for i in range(nx):
        for j in range(nv):
            bm.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]))
    o = obj(bm, ROOF)
    s = o.modifiers.new("s", "SOLIDIFY")
    s.thickness, s.offset = 0.003, 0.0
    for x in (-3.0, 2.996):
        prism([(-4.0, 2.52), (0.0, 2.52), (-2.0, 2.997)], x, x + 0.004, ROOF)

    odd = lambda L: (lambda n: n + 1 - n % 2)(round(L / 0.4))
    cols = loop(2.9985, 1.9985, cy, 0.01, lambda L: odd(L) * 6, 2)
    drape(cols, 2.53, lambda c: 2.25 + (0.05 * (1 - sin(pi * (c["i"] % 6) / 6)) if c["side"] < 4 else 0.05),
          lambda c, t: 0.0, [S1, S2], pick=lambda c: (c["i"] // 6) % 2 if c["side"] < 4 else 0, rows=3, thick=0.002)


# ---------------------------------------------------------------- the getai

@model("stage", 4.00, 3.00, 1.00)
def stage():
    """A getai stage deck: timber planks with staggered butt joints over a dark subfloor (deck top at 0.95), a pleated
    red skirt all round under its header band, a row of eight low footlights on the deck's front edge (to 1.00)."""
    DECK, SKIRT = mat("Deck", lin(0.45, 0.32, 0.2), 0.6), mat("Skirt", lin(0.62, 0.04, 0.05), 0.85)
    LAMP, DARK = mat("Lamp", lin(1.0, 0.85, 0.6), 0.3, emit=6.0), mat("Dark", lin(0.03, 0.03, 0.03), 0.6)
    box((-1.99, -2.99, 0.905), (1.99, -0.01, 0.915), DARK)
    for j in range(20):
        y0 = -2.995 + j * 0.1495
        cut = -0.6 if j % 2 else 0.8
        for x0, x1 in ((-1.995, cut - 0.002), (cut + 0.002, 1.995)):
            box((x0, y0 + 0.002, 0.915), (x1, y0 + 0.1475, 0.95), DECK, 0.002, 2)
    cols = loop(1.976, 1.476, -1.5, 0.01, lambda L: 2 * round(L / 0.1), 2)
    drape(cols, 0.90, lambda c: 0.0, lambda c, t: 0.002 + (0.018 * (c["i"] % 2) if c["side"] < 4 else 0.009), [SKIRT], rows=2)
    for lo, hi in (((-2.0, -3.0, 0.86), (2.0, -2.99, 0.915)), ((-2.0, -0.01, 0.86), (2.0, 0.0, 0.915)),
                   ((-2.0, -2.99, 0.86), (-1.99, -0.01, 0.915)), ((1.99, -2.99, 0.86), (2.0, -0.01, 0.915))):
        box(lo, hi, SKIRT, 0.002)
    for k in range(1, 9):                                                     # footlights: a black wedge, its lens up and back
        x = -2.0 + 4.0 * k / 9
        prism([(-2.985, 0.95), (-2.90, 0.95), (-2.90, 0.975), (-2.985, 1.0)], x - 0.08, x + 0.08, DARK, 0.004)
        prism([(-2.975, 0.9968), (-2.91, 0.9777), (-2.91, 0.9797), (-2.975, 0.9988)], x - 0.065, x + 0.065, LAMP)
        for s in (-1, 1):
            box((x + s * 0.08 - 0.006, -2.96, 0.95), (x + s * 0.08 + 0.006, -2.92, 0.99), DARK, 0.002)


def _truss(P, L, chord, plate_m, plates=True, pitch=0.25):
    """A 30 cm box truss along a local axis a in [0, L]: P(a, b, c) maps it into the model, b c across in [-0.15, 0.15]."""
    q = 0.15 - 0.024
    corners = [(-q, -q), (q, -q), (q, q), (-q, q)]
    a0, a1 = (0.012, L - 0.012) if plates else (0.0, L)
    for b, c in corners:
        rod(P(a0, b, c), P(a1, b, c), 0.024, chord, 16)
    n = max(2, round((a1 - a0 - 0.05) / pitch))
    for f in range(4):
        (b0, c0), (b1, c1) = corners[f], corners[(f + 1) % 4]
        for i in range(n):
            s0, s1 = a0 + 0.025 + (a1 - a0 - 0.05) * i / n, a0 + 0.025 + (a1 - a0 - 0.05) * (i + 1) / n
            p, r = ((b0, c0), (b1, c1)) if (i + f) % 2 == 0 else ((b1, c1), (b0, c0))
            rod(P(s0, *p), P(s1, *r), 0.008, chord, 8)
    for a in (a0 + 0.012, a1 - 0.012):                                        # end frames
        for f in range(4):
            (b0, c0), (b1, c1) = corners[f], corners[(f + 1) % 4]
            rod(P(a, b0, c0), P(a, b1, c1), 0.008, chord, 8)
    if plates:
        ch = 0.02
        sq = [(-0.15 + ch, -0.15), (0.15 - ch, -0.15), (0.15, -0.15 + ch), (0.15, 0.15 - ch), (0.15 - ch, 0.15), (-0.15 + ch, 0.15),
              (-0.15, 0.15 - ch), (-0.15, -0.15 + ch)]
        for a, b in ((0.0, 0.012), (L - 0.012, L)):
            o = solid([P(a, u, v) for u, v in sq], Vector(P(b, 0, 0)) - Vector(P(a, 0, 0)), plate_m, 0.002)
            inside = (a + 0.012, a + 0.022) if a == 0.0 else (a - 0.01, a)
            for u, v in corners:                                              # a bolt inboard of each chord
                u, v = 0.085 * (1 if u > 0 else -1), 0.085 * (1 if v > 0 else -1)
                rod(P(inside[0], u, v), P(inside[1], u, v), 0.008, plate_m, 6)


@model("truss", 3.00, 0.30, 0.30)
def truss():
    """A 3 m aluminium box-truss span along X: four 48 mm chords, zig-zag lacing on all four faces, end frames, bolted
    end plates."""
    METAL = mat("Metal", lin(0.8, 0.81, 0.82), 0.35, 0.35)
    _truss(lambda a, b, c: (a - 1.5, -0.15 + b, 0.15 + c), 3.0, METAL, METAL)


@model("truss_tower", 0.30, 0.30, 6.50)
def truss_tower():
    """A 6.5 m vertical box-truss tower for a stage corner: four chords, zig-zag lacing on every face, a square steel
    base plate (bolted, with levelling feet) and a top plate where the span meets it."""
    TRUSS, PLATE = mat("Truss", lin(0.8, 0.81, 0.82), 0.35, 0.35), mat("Plate", lin(0.42, 0.43, 0.44), 0.4, 0.3)
    P = lambda a, b, c: (b, -0.15 + c, a)
    _truss(lambda a, b, c: P(a + 0.02, b, c), 6.46, TRUSS, PLATE, plates=False)
    box((-0.15, -0.30, 0.0), (0.15, 0.0, 0.02), PLATE, 0.003)                 # base plate, gussets
    box((-0.15, -0.30, 6.48), (0.15, 0.0, 6.50), PLATE, 0.003)                # top plate
    q = 0.126
    for b, c in ((-q, -q), (q, -q), (q, q), (-q, q)):                          # welded sockets round each chord's ends
        for z0, z1 in ((0.02, 0.075), (6.425, 6.48)):
            x, y = b, -0.15 + c
            box((x - 0.022, y - 0.022, z0), (x + 0.022, y + 0.022, z1), PLATE, 0.003)


@model("par_can", 0.22, 0.30, 0.32)
def par_can():
    """A PAR can on its yoke: black can with a rolled front rim, gel-frame clips, the lit lens facing -Y, a cable gland
    behind, T-knobs at the pivots and a hook clamp above for a 48 mm truss tube."""
    BODY, LENS = mat("Body", lin(0.05, 0.05, 0.055), 0.45, 0.2), mat("Lens", lin(1.0, 0.88, 0.7), 0.15, emit=6.0)
    STEEL = mat("Steel", lin(0.62, 0.63, 0.64), 0.35, 0.3)
    zc, yf, yp = 0.09, -0.30, -0.17
    rod((0, yf, zc), (0, 0, zc), 0, BODY, 32, prof=[(0.074, 0.008), (0.074, 0.0), (0.09, 0.0), (0.09, 0.02), (0.084, 0.03),
                                                    (0.084, 0.19), (0.075, 0.22), (0.05, 0.245), (0, 0.25)])
    rod((0, yf, zc), (0, 0, zc), 0, LENS, 32, prof=[(0, 0.010), (0.075, 0.010), (0.075, 0.014), (0, 0.014)])
    rod((0, yf + 0.25, zc), (0, 0, zc), 0, BODY, 16, prof=[(0, 0), (0.014, 0), (0.012, 0.03), (0, 0.03)])
    rod((0, -0.02, zc), (0, 0.0, zc), 0.005, BODY, 8)
    for s in (-1, 1):                                                         # gel-frame clips either side of the rim
        x0, x1 = sorted((s * 0.086, s * 0.096))
        box((x0, yf, zc - 0.04), (x1, yf + 0.016, zc + 0.04), BODY, 0.002)
    for s in (-1, 1):
        x0, x1 = sorted((s * 0.096, s * 0.102))
        box((x0, yp - 0.015, zc - 0.02), (x1, yp + 0.015, 0.215), BODY, 0.002)
        rod((s * 0.102, yp, zc), (s * 0.11, yp, zc), 0.014, BODY, 16)
        rod((s * 0.106, yp, zc - 0.02), (s * 0.106, yp, zc + 0.02), 0.004, BODY, 8)
    box((-0.102, yp - 0.015, 0.205), (0.102, yp + 0.015, 0.215), BODY, 0.002)
    cyl(0.006, 0.215, 0.236, STEEL, (0, yp), 12)
    box((-0.016, yp - 0.012, 0.236), (0.016, yp + 0.012, 0.25), STEEL, 0.002)
    for x in (-0.009, 0.009):                                                 # the hook round the tube
        sweep([(x, yp + 0.032 * cos(a), 0.28 + 0.032 * sin(a)) for a in (radians(-90 + 13 * k) for k in range(24))], 0.006, STEEL, 8)
    rod((0, yp + 0.062, 0.262), (0, yp + 0.03, 0.272), 0.005, STEEL, 8)       # wing bolt
    box((-0.018, yp + 0.06, 0.258), (0.018, yp + 0.066, 0.272), STEEL, 0.002)


@model("generator", 1.00, 0.60, 0.80)
def generator():
    """An open-frame portable generator: black tube cage on rubber feet, the engine (finned barrel, recoil starter,
    air cleaner, muffler) on the left, the alternator on the right, fuel tank on top, control panel at the front."""
    BODY, FRAME = mat("Body", lin(0.12, 0.42, 0.22), 0.4), mat("Frame", lin(0.08, 0.08, 0.085), 0.45, 0.3)
    PANEL, ENGINE = mat("Panel", lin(0.15, 0.15, 0.16), 0.45), mat("Engine", lin(0.2, 0.2, 0.21), 0.5, 0.3)
    STEEL, RUB, SOCK = mat("Steel", lin(0.7, 0.71, 0.72), 0.35, 0.3), mat("Rubber", lin(0.04, 0.04, 0.04), 0.7), mat("Socket", lin(0.86, 0.86, 0.82), 0.4)
    r = 0.016
    for x in (-0.484, 0.484):                                                 # the cage
        sweep(fillet([(x, -0.584, 0.05), (x, -0.016, 0.05), (x, -0.016, 0.784), (x, -0.584, 0.784)], 0.07, 6, closed=True), r, FRAME, 12, closed=True)
    for y, z in ((-0.50, 0.05), (-0.10, 0.05), (-0.46, 0.784), (-0.14, 0.784)):
        rod((-0.484, y, z), (0.484, y, z), r, FRAME, 12)
    for x in (-0.25, 0.20):
        rod((x, -0.50, 0.05), (x, -0.10, 0.05), r, FRAME, 12)
    for x in (-0.42, 0.42):
        for y in (-0.50, -0.10):
            cyl(0.024, 0.0, 0.036, RUB, (x, y), 16)
    for x, y in ((-0.25, -0.42), (-0.25, -0.18), (0.20, -0.40), (0.20, -0.20)):        # mounts
        cyl(0.018, 0.064, 0.10, RUB, (x, y), 12)

    box((-0.44, -0.46, 0.10), (-0.08, -0.14, 0.34), ENGINE, 0.02)            # crankcase, barrel, fins, head
    box((-0.34, -0.40, 0.34), (-0.16, -0.20, 0.50), ENGINE, 0.006)
    for k in range(9):
        z = 0.35 + k * 0.016
        box((-0.36, -0.42, z), (-0.14, -0.18, z + 0.006), ENGINE, 0.002)
    box((-0.37, -0.43, 0.50), (-0.13, -0.17, 0.54), ENGINE, 0.012)
    cyl(0.012, 0.54, 0.565, RUB, (-0.25, -0.30), 12)
    rod((-0.47, -0.30, 0.25), (-0.44, -0.30, 0.25), 0, BODY, 32, prof=[(0, 0), (0.11, 0), (0.13, 0.012), (0.13, 0.03), (0, 0.03)])
    rod((-0.475, -0.30, 0.25), (-0.47, -0.30, 0.25), 0.03, ENGINE, 16)
    box((-0.47, -0.52, 0.30), (-0.44, -0.47, 0.33), RUB, 0.006)              # starter grip
    box((-0.33, -0.55, 0.36), (-0.15, -0.43, 0.50), BODY, 0.015)             # air cleaner
    rod((-0.42, -0.10, 0.42), (-0.10, -0.10, 0.42), 0, STEEL, 24, prof=[(0, 0), (0.055, 0), (0.065, 0.02), (0.065, 0.30), (0.055, 0.32), (0, 0.32)])
    rod((-0.10, -0.10, 0.42), (-0.07, -0.10, 0.42), 0.015, STEEL, 12)
    rod((0.0, -0.30, 0.27), (0.42, -0.30, 0.27), 0, ENGINE, 32, prof=[(0, 0), (0.15, 0), (0.15, 0.34), (0, 0.34)])   # alternator
    rod((0.34, -0.30, 0.27), (0.42, -0.30, 0.27), 0, BODY, 32, prof=[(0, 0), (0.153, 0), (0.153, 0.04), (0.12, 0.075), (0, 0.08)])
    for k in range(8):                                                        # its vents
        a = 2 * pi * k / 8
        box((0.415, -0.30 + 0.07 * cos(a) - 0.012, 0.27 + 0.07 * sin(a) - 0.012), (0.422, -0.30 + 0.07 * cos(a) + 0.012,
                                                                                  0.27 + 0.07 * sin(a) + 0.012), RUB)
    rlathe(loop(0.42, 0.20, -0.30, 0.06, lambda L: 1, 6), [(-0.02, 0.585), (0.0, 0.60), (0.0, 0.735), (-0.012, 0.756), (-0.035, 0.762)], BODY)  # tank
    cyl(0.04, 0.755, 0.772, RUB, (0.12, -0.30), 24)
    lathe([(0, 0.772), (0.036, 0.772), (0.036, 0.783), (0.03, 0.79), (0, 0.79)], RUB, (0.12, -0.30, 0), 24)
    cyl(0.025, 0.758, 0.765, SOCK, (-0.18, -0.30), 20)
    box((0.04, -0.585, 0.30), (0.44, -0.47, 0.56), PANEL, 0.006)            # control panel and what is on it
    for x in (0.12, 0.24):
        rod((x, -0.585, 0.38), (x, -0.598, 0.38), 0, SOCK, 24, prof=[(0, 0), (0.032, 0), (0.032, 0.008), (0.028, 0.013), (0, 0.013)])
        box((x - 0.008, -0.5985, 0.384), (x + 0.008, -0.597, 0.388), RUB)
    box((0.33, -0.596, 0.36), (0.40, -0.585, 0.43), RUB, 0.003)
    box((0.355, -0.60, 0.40), (0.375, -0.596, 0.42), SOCK, 0.002)
    rod((0.12, -0.585, 0.49), (0.12, -0.592, 0.49), 0.03, RUB, 24)
    rod((0.12, -0.592, 0.49), (0.12, -0.594, 0.49), 0.026, SOCK, 24)
    rod((0.24, -0.585, 0.49), (0.24, -0.598, 0.49), 0.016, RUB, 16)
    rod((0.36, -0.585, 0.49), (0.36, -0.597, 0.49), 0.008, STEEL, 12)


@model("mixing_desk", 0.90, 0.60, 0.12)
def mixing_desk():
    """A 16-channel live mixer: a sloped body with end cheeks and a meter bridge, per channel seven knobs, mute and solo,
    a fader in its slot and a signal LED; a master section with four faders and LED meters."""
    BODY, KNOB = mat("Body", lin(0.14, 0.15, 0.17), 0.45, 0.2), mat("Knob", lin(0.22, 0.22, 0.23), 0.4)
    FADER, LED = mat("Fader", lin(0.82, 0.82, 0.8), 0.35), mat("Led", lin(0.3, 1.0, 0.35), 0.4, emit=5.0)
    DARK, MARK = mat("Dark", lin(0.02, 0.02, 0.02), 0.5), mat("Mark", lin(0.9, 0.9, 0.9), 0.5)
    rng = random.Random(16)
    prof = [(-0.60, 0.0), (0.0, 0.0), (0.0, 0.116), (-0.11, 0.116), (-0.125, 0.095), (-0.585, 0.055), (-0.60, 0.045)]
    prism(prof, -0.43, 0.43, BODY, bevel=0.003)
    big = [(-0.60, 0.0), (0.0, 0.0), (0.0, 0.12), (-0.11, 0.12), (-0.125, 0.099), (-0.585, 0.059), (-0.60, 0.049)]
    for x0 in (-0.45, 0.43):
        prism(big, x0, x0 + 0.02, DARK, 0.004)
    a = atan(0.04 / 0.46)
    S = lambda y: 0.055 + (y + 0.585) * 0.04 / 0.46

    def on(x, y, h=0.0):
        """The matrix standing a part on the sloped top at (x, y)."""
        return Matrix.Translation((x, y, S(y) + h)) @ Matrix.Rotation(a, 4, "X")

    def flat(x0, x1, y0, y1, h, m):
        """A thin box on the slope: x0..x1 by y0..y1 (along it), h proud."""
        L = (y1 - y0) / cos(a)
        plate([(x0, 0), (x1, 0), (x1, L), (x0, L)], Matrix.Translation((0, y0, S(y0) - 0.0005)) @ Matrix.Rotation(a, 4, "X"), h, m)

    def knob(x, y):
        lathe([(0.0085, 0), (0.0085, 0.004), (0.0072, 0.006), (0.0065, 0.016), (0, 0.017)], KNOB, M=on(x, y), verts=12)
        t = rng.uniform(-2.3, 2.3)
        plate([(-0.0007, 0.001), (0.0007, 0.001), (0.0007, 0.0062), (-0.0007, 0.0062)], on(x, y, 0.0) @ Matrix.Translation((0, 0, 0.0171))
              @ Matrix.Rotation(t, 4, "Z"), 0.0006, MARK)

    def fader(x, y0, y1, pos):
        flat(x - 0.0015, x + 0.0015, y0, y1, 0.0012, DARK)
        y = y0 + (y1 - y0) * pos
        box((-0.007, -0.011, 0.0), (0.007, 0.011, 0.013), FADER, 0.002)
        turn(made[-1], on(x, y, 0.001))
        box((-0.0065, -0.0008, 0.013), (0.0065, 0.0008, 0.0134), DARK)
        turn(made[-1], on(x, y, 0.001))

    flat(-0.415, 0.185, -0.438, -0.422, 0.0008, MARK)                        # scribble strip
    for i in range(16):
        x = -0.41 + 0.0375 * (i + 0.5)
        fader(x, -0.565, -0.445, rng.uniform(0.45, 0.8))
        for k, y in enumerate((-0.405, -0.388)):
            box((-0.006, -0.005, 0), (0.006, 0.005, 0.006), KNOB if k == 0 else MARK, 0.0015)
            turn(made[-1], on(x - 0.004, y))
        box((-0.0018, -0.0018, 0), (0.0018, 0.0018, 0.002), LED)
        turn(made[-1], on(x + 0.010, -0.405))
        for k in range(7):
            knob(x, -0.36 + 0.0335 * k)
        for k in range(4):                                                    # its meter on the bridge
            box((x - 0.004, -0.09 + 0.011 * k, 0.1155), (x + 0.004, -0.083 + 0.011 * k, 0.12), LED)
    for x, pos in ((0.24, 0.6), (0.28, 0.6), (0.355, 0.72), (0.395, 0.72)):    # master section
        fader(x, -0.565, -0.445, pos)
    for j in range(5):
        for x in (0.235, 0.275, 0.315, 0.355, 0.395):
            knob(x, -0.33 + 0.04 * j)
    for x in (0.235, 0.275, 0.355, 0.395):
        box((-0.007, -0.005, 0), (0.007, 0.005, 0.006), KNOB, 0.0015)
        turn(made[-1], on(x, -0.40))
    for x in (0.33, 0.345):
        for k in range(8):
            box((x - 0.004, -0.098 + 0.011 * k, 0.1155), (x + 0.004, -0.091 + 0.011 * k, 0.12), LED)


for name, (build, dims) in MODELS.items():
    if ONLY and name not in ONLY:
        continue
    reset()
    build()
    save(f"lsw_{name}", dims)
