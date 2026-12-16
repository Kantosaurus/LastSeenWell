"""Smalls: the hand-held and tabletop things the player looks at up close (0.3-1 m), and a few soft and wall-hung pieces.
Phone, tablet, laptop, keyboard and mouse, radio, clicker, pen, keys, badge; mug, kopitiam tea glass, paper kopi cup,
water jug, tea urn, biscuit tin, tray, peanut cups; desk bell, switch, card reader, exit sign, pilot lamp, plunger box,
smart speaker; folder, clipboard, condolence book, greeting card, photo frame, rosary, mahjong; glove, boots, shoes,
cardigan, lap blanket, curtain, apron, key rack, plinth, door frame.
Metres, back on the wall at y = 0, front on -Y (UE +Y, "N"), bottom at z = 0, centred on x. Things that lie flat on a
table have their top face (and any Screen/Print plane on it) up, +Z, UVs u along +X, v along +Y; standing ones face -Y.
save() seats each model in its box and fits it to the listed size exactly (it prints the small fit it needed).
One glTF per model in OUT_DIR/lsw_<name>/. Material names are the slots the game recolours.
Run: blender -b --factory-startup --python tools/blender/smalls.py -- <OUT_DIR> [name,name,...]"""
import bpy, bmesh, sys, os, random
from math import radians, degrees, sin, cos, tan, asin, pi, sqrt, atan2, exp, tanh, copysign
from mathutils import Vector, Matrix, noise
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import reset, mat, cube, keep, made, export

ARGS = sys.argv[sys.argv.index("--") + 1:]
OUT = ARGS[0]
ONLY = set(ARGS[1].split(",")) if len(ARGS) > 1 and ARGS[1] else None
lin = lambda *c: tuple(v ** 2.2 for v in c)   # picked as sRGB; glTF base colours are linear
FONT = "/usr/share/fonts/noto/NotoSans-Bold.ttf"          # system fonts if present, else Blender's own
CJK = "/usr/share/fonts/noto-cjk/NotoSansCJK-Bold.ttc"


# ---------------------------------------------------------------- parts
def mesh_obj(bm, m, bevel=0.0, segs=3, solid=0.0):
    me = bpy.data.meshes.new("p")
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new("p", me)
    bpy.context.collection.objects.link(o)
    if solid:   # centred on the sheet
        s = o.modifiers.new("s", "SOLIDIFY")
        s.thickness, s.offset = solid, 0.0
    return keep(o, m, bevel, segs)


def to3(p, q, a, axis):
    """A point of an outline (p, q) at a along the axis it is extruded on: z (outline in x, y), y (x, z), x (y, z)."""
    return (p, q, a) if axis == "z" else (p, a, q) if axis == "y" else (a, p, q)


def prism(pts, a0, a1, m, axis="z", bevel=0.0, segs=3):
    """A closed outline extruded from a0 to a1 along an axis."""
    bm = bmesh.new()
    lo = [bm.verts.new(to3(p, q, a0, axis)) for p, q in pts]
    hi = [bm.verts.new(to3(p, q, a1, axis)) for p, q in pts]
    bm.faces.new(lo[::-1])
    bm.faces.new(hi)
    for i in range(len(pts)):
        j = (i + 1) % len(pts)
        bm.faces.new((lo[i], lo[j], hi[j], hi[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return mesh_obj(bm, m, bevel, segs)


def ring2d(outer, inner, a0, a1, m, axis="y", bevel=0.0, segs=3):
    """A frame: the band between two closed outlines of the same point count, extruded."""
    bm = bmesh.new()
    n = len(outer)
    oa, ob, ia, ib = ([bm.verts.new(to3(p, q, a, axis)) for p, q in pts] for pts, a in
                      ((outer, a0), (outer, a1), (inner, a0), (inner, a1)))
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((oa[i], oa[j], ia[j], ia[i]))
        bm.faces.new((ob[i], ib[i], ib[j], ob[j]))
        bm.faces.new((oa[i], ob[i], ob[j], oa[j]))
        bm.faces.new((ia[i], ia[j], ib[j], ib[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return mesh_obj(bm, m, bevel, segs)


def rrect(x0, x1, y0, y1, r, n=6):
    """A rounded rectangle's outline, counter-clockwise, n segments a corner."""
    pts = []
    for cx, cy, a0 in ((x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180), (x1 - r, y0 + r, 270)):
        for k in range(n + 1):
            a = radians(a0 + 90 * k / n)
            pts.append((cx + r * cos(a), cy + r * sin(a)))
    return pts


def ellipse(cx, cy, a, b, n=32, p=2.0, rot=0.0):
    """A superellipse outline (p = 2 an ellipse, larger squarer), turned rot degrees."""
    pts, cr, sr = [], cos(radians(rot)), sin(radians(rot))
    for k in range(n):
        t = 2 * pi * k / n
        c, s = cos(t), sin(t)
        x, y = a * abs(c) ** (2 / p) * (1 if c >= 0 else -1), b * abs(s) ** (2 / p) * (1 if s >= 0 else -1)
        pts.append((cx + x * cr - y * sr, cy + x * sr + y * cr))
    return pts


def rod(p0, p1, r, m, verts=16, bevel=0.0, segs=2, r2=None):
    """A cylinder (a cone if r2 is given, r at p0) from p0 to p1."""
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    rot = d.to_track_quat("Z", "Y").to_euler()
    if r2 is None:
        bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=d.length, location=(p0 + p1) / 2, rotation=rot)
    else:
        bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r, radius2=r2, depth=d.length, location=(p0 + p1) / 2,
                                        rotation=rot)
    return keep(bpy.context.object, m, bevel, segs)


def ball(c, r, m, segs=16, scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segs, ring_count=max(4, segs // 2), radius=r, location=c)
    o = bpy.context.object
    o.scale = scale
    return keep(o, m)


def torus(c, R, r, m, rot=(0, 0, 0), major=32, minor=8, scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=major, minor_segments=minor,
                                     location=c, rotation=tuple(radians(a) for a in rot))
    o = bpy.context.object
    o.scale = scale
    return keep(o, m)


def lathe(prof, m, steps=32, at=(0, 0, 0), bevel=0.0, segs=2, closed=False):
    """Spin an (r, z) profile round the vertical through at. Run it axis to axis, or closed, so it is a solid."""
    if closed:
        prof = list(prof) + [prof[0]]
    bm = bmesh.new()
    vs = [bm.verts.new((r, 0, z)) for r, z in prof]
    es = [bm.edges.new((vs[i], vs[i + 1])) for i in range(len(vs) - 1)]
    bmesh.ops.spin(bm, geom=vs + es, angle=2 * pi, steps=steps, axis=(0, 0, 1), cent=(0, 0, 0))
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-7)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bmesh.ops.translate(bm, verts=bm.verts[:], vec=at)
    return mesh_obj(bm, m, bevel, segs)


def loft(rings, m, cap0=True, cap1=True, bevel=0.0, segs=2, solid=0.0):
    """Skin a run of closed rings (lists of 3D points, all the same count), capping the ends."""
    bm = bmesh.new()
    vs = [[bm.verts.new(p) for p in r] for r in rings]
    n = len(rings[0])
    for a, b in zip(vs, vs[1:]):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((a[i], a[j], b[j], b[i]))
    if cap0:
        bm.faces.new(vs[0][::-1])
    if cap1:
        bm.faces.new(vs[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return mesh_obj(bm, m, bevel, segs, solid)


def sheet(f, nu, nv, m, solid=0.0, bevel=0.0):
    """A grid surface f(u, v) -> point, u and v in 0..1, UVs (u, v): a Print on a curved page, a cloth."""
    bm = bmesh.new()
    V = [[bm.verts.new(f(i / nu, j / nv)) for i in range(nu + 1)] for j in range(nv + 1)]
    uvl = bm.loops.layers.uv.new("UVMap")
    for j in range(nv):
        for i in range(nu):
            fc = bm.faces.new((V[j][i], V[j][i + 1], V[j + 1][i + 1], V[j + 1][i]))
            for lp, (a, b) in zip(fc.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))):
                lp[uvl].uv = (a / nu, b / nv)
    return mesh_obj(bm, m, bevel, 2, solid)


def strap(pts, w, t, m, up=(0, 0, 1)):
    """A flat band w wide (a lanyard, webbing, a printed stroke) along pts, its face square to up, t thick."""
    pts = [Vector(p) for p in pts]
    ups = [Vector(u) for u in up] if isinstance(up, list) else [Vector(up)] * len(pts)
    bm = bmesh.new()
    L, R = [], []
    for i, p in enumerate(pts):
        tg = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        s = ups[i].cross(tg).normalized() * (w / 2)
        L.append(bm.verts.new(p + s))
        R.append(bm.verts.new(p - s))
    for i in range(len(pts) - 1):
        bm.faces.new((L[i], R[i], R[i + 1], L[i + 1]))
    return mesh_obj(bm, m, solid=t)


def smooth(pts, n=6, closed=False):
    """A Catmull-Rom curve through pts, n points a span."""
    P = [Vector(p) for p in pts]
    ext = ([P[-1]] + P + [P[0], P[1]]) if closed else ([P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]])
    out = []
    for i in range(len(P) if closed else len(P) - 1):
        p0, p1, p2, p3 = ext[i:i + 4]
        for k in range(n):
            t = k / n
            out.append(0.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t +
                              (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
    if not closed:
        out.append(P[-1])
    return out


def pipe(pts, r, m, closed=False, sides=12):
    """A round tube along the polyline pts, its open ends capped."""
    cu = bpy.data.curves.new("pipe", "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.use_fill_caps = "3D", r, max(0, sides // 4 - 1), True
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for q, c in zip(sp.points, pts):
        q.co = (*c, 1)
    sp.use_cyclic_u = closed
    co = bpy.data.objects.new("pipe", cu)
    bpy.context.collection.objects.link(co)
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(co.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(co)
    o = bpy.data.objects.new("p", me)
    bpy.context.collection.objects.link(o)
    return keep(o, m)


def plane_up(x0, x1, y0, y1, z, m):
    """A face for an image lying flat (Screen/Print): facing +Z, UVs 0..1, u along +X, v along +Y."""
    bpy.ops.mesh.primitive_plane_add(size=1, location=((x0 + x1) / 2, (y0 + y1) / 2, z))
    o = bpy.context.object
    o.scale = (x1 - x0, y1 - y0, 1)
    return keep(o, m)


def face_up(pts, z, m):
    """A flat outline facing +Z as one face, UVs 0..1 over its bounding box (u along +X, v along +Y): a Screen or
    Print with rounded corners."""
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    fc = bm.faces.new([bm.verts.new((x, y, z)) for x, y in pts])
    for lp in fc.loops:
        lp[uvl].uv = ((lp.vert.co.x - x0) / (x1 - x0), (lp.vert.co.y - y0) / (y1 - y0))
    return mesh_obj(bm, m)


def plane_front(x0, x1, z0, z1, y, m):
    """A face for an image standing up: facing -Y, UVs 0..1, u along +X, v up."""
    bpy.ops.mesh.primitive_plane_add(size=1, location=((x0 + x1) / 2, y, (z0 + z1) / 2), rotation=(radians(90), 0, 0))
    o = bpy.context.object
    o.scale = (x1 - x0, z1 - z0, 1)
    return keep(o, m)


def dots(items, r, m, sides=6):
    """Flat n-gons in one mesh (holes, grilles): items of (centre, normal, u)."""
    bm = bmesh.new()
    angs = [2 * pi * k / sides for k in range(sides)]
    for c, nrm, u in items:
        c, nrm, u = Vector(c), Vector(nrm).normalized(), Vector(u).normalized()
        v = nrm.cross(u)
        bm.faces.new([bm.verts.new(c + r * (cos(a) * u + sin(a) * v)) for a in angs])
    return mesh_obj(bm, m)


def text(s, c, size, m, rot=(90, 0, 0), font=None, extrude=0.0002):
    """Lettering, by default standing and facing -Y."""
    bpy.ops.object.text_add(location=c, rotation=tuple(radians(a) for a in rot))
    o = bpy.context.object
    if font and os.path.exists(font):
        o.data.font = bpy.data.fonts.load(font, check_existing=True)
    o.data.body, o.data.size, o.data.extrude = s, size, extrude
    o.data.align_x, o.data.align_y = "CENTER", "CENTER"
    bpy.ops.object.convert(target="MESH")
    return keep(bpy.context.object, m)


def xform(objs, M):
    bpy.context.view_layer.update()   # so matrix_world holds any location/scale set since the part was made
    for o in objs:
        o.matrix_world = M @ o.matrix_world
    return objs


def place(objs, loc=(0, 0, 0), rz=0.0, rx=0.0, ry=0.0):
    """Turn a group of parts built about the origin (degrees: about X, then Y, then Z) and move it to loc."""
    return xform(objs, Matrix.Translation(loc) @ Matrix.Rotation(radians(rz), 4, "Z") @
                 Matrix.Rotation(radians(ry), 4, "Y") @ Matrix.Rotation(radians(rx), 4, "X"))


def since(k):
    return made[k:]


def evaluated(o):
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    me.transform(o.matrix_world)
    return me


def bvh(objs):
    """A ray-cast tree of the parts as they will be exported (world space)."""
    bm = bmesh.new()
    for o in objs:
        me = evaluated(o)
        bm.from_mesh(me)
        bpy.data.meshes.remove(me)
    t = BVHTree.FromBMesh(bm)
    bm.free()
    return t


def mirror_copy(objs, dx=0.0):
    """Copies of the parts, modifiers applied, mirrored in x = 0 and moved dx: the other shoe of a pair."""
    out = []
    for me in [evaluated(o) for o in objs]:
        me.transform(Matrix.Translation((dx, 0, 0)) @ Matrix.Diagonal((-1, 1, 1, 1)))
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
        bm.to_mesh(me)
        bm.free()
        c = bpy.data.objects.new("p", me)
        bpy.context.collection.objects.link(c)
        made.append(c)
        out.append(c)
    return out


def cutter(o):
    """Take a part out of the model and use it to cut: a boolean tool, not exported."""
    made.remove(o)
    o.hide_render, o.display_type = True, "WIRE"
    return o


def bake(o):
    """Apply a part's modifiers (a boolean's cutter stays where it is: bake before moving the part)."""
    me = evaluated(o)
    o.modifiers.clear()
    o.data = me
    o.matrix_world = Matrix.Identity(4)
    return o


def cut(o, c):
    md = o.modifiers.new("cut", "BOOLEAN")
    md.operation, md.object, md.solver = "DIFFERENCE", c, "EXACT"
    md.material_mode = "TRANSFER"   # the cut's faces take the cutter's material
    o.modifiers.move(len(o.modifiers) - 1, 0)
    return o


def thick(path, t):
    """A 2D polyline given thickness t (half each side): one closed outline, for a prism (a cover board, a clip)."""
    P = [Vector((p[0], p[1])) for p in path]
    L, R = [], []
    for i, p in enumerate(P):
        tg = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
        nrm = Vector((-tg.y, tg.x)) * (t / 2)
        L.append(tuple(p + nrm))
        R.append(tuple(p - nrm))
    return L + R[::-1]


def sweep(path, prof, m, y0=0.0, vy=-1.0, closed=False, bevel=0.0, segs=2):
    """A moulding: the profile (u out from the path, away from the opening; v off the wall face, toward vy) run along
    a path in the XZ plane that goes up the left, across the top and down the right, its corners mitred."""
    P = [Vector(p) for p in path]
    n = len(P)
    nrm = lambda a, b: Vector((-(b - a).normalized().y, (b - a).normalized().x))
    rings = []
    for i in range(n):
        ns = []
        if closed or i > 0:
            ns.append(nrm(P[i - 1], P[i]))
        if closed or i < n - 1:
            ns.append(nrm(P[i], P[(i + 1) % n]))
        mv = ns[0] if len(ns) == 1 else (ns[0] + ns[1]) / (1 + ns[0].dot(ns[1]))
        rings.append([(P[i].x + u * mv.x, y0 + v * vy, P[i].y + u * mv.y) for u, v in prof])
    if closed:
        rings.append(rings[0])
        o = loft(rings, m, False, False, bevel, segs)
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-7)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        bm.to_mesh(o.data)
        bm.free()
        return o
    return loft(rings, m, True, True, bevel, segs)


def resample(pts, step):
    """A polyline re-spaced to about step along its length."""
    P = [Vector(p) for p in pts]
    out, acc = [P[0]], 0.0
    for a, b in zip(P, P[1:]):
        d = (b - a).length
        while acc + d >= step:
            a = a + (b - a) * ((step - acc) / d)
            d = (b - a).length
            acc = 0.0
            out.append(a)
        acc += d
    if (out[-1] - P[-1]).length > step * 0.3:
        out.append(P[-1])
    return out


def stack(pts, w, base, t, slope=0.25, skip=None):
    """Heights for something w wide laid along pts (a strap, a bead chain): where it crosses its own earlier run it
    rides over it, t higher, ramping up and down at slope."""
    P = [Vector((p[0], p[1])) for p in pts]
    s = [0.0]
    for a, b in zip(P, P[1:]):
        s.append(s[-1] + (b - a).length)
    skip = skip if skip is not None else 1.6 * w
    z = [base] * len(P)
    for _ in range(3):
        need = list(z)
        for i in range(len(P)):
            for j in range(i):
                if s[i] - s[j] > skip and (P[i] - P[j]).length < w:
                    need[i] = max(need[i], z[j] + t)
        z = [max(need[j] - slope * abs(s[i] - s[j]) for j in range(len(P))) for i in range(len(P))]
    return z


def save(name, dims):
    """Apply every part's modifiers and transform, fit the whole to dims (W, D, H) and seat it (centred on x, back at
    y = 0, bottom at z = 0), export, and print its size, the fit it took, triangles and slots."""
    meshes = [evaluated(o) for o in made]
    for o, me in zip(made, meshes):
        o.modifiers.clear()
        o.data = me
        o.matrix_world = Matrix.Identity(4)
    vs = [v.co for o in made for v in o.data.vertices]
    mn = Vector([min(v[i] for v in vs) for i in range(3)])
    mx = Vector([max(v[i] for v in vs) for i in range(3)])
    size = mx - mn
    f = [dims[i] / size[i] for i in range(3)]
    M = Matrix.Diagonal((*f, 1)) @ Matrix.Translation(-Vector(((mn.x + mx.x) / 2, mx.y, mn.z)))
    for o in made:
        o.data.transform(M)
    os.makedirs(os.path.join(OUT, name), exist_ok=True)
    export(name, os.path.join(OUT, name, f"{name}.gltf"))
    me = bpy.context.view_layer.objects.active.data
    tris = sum(len(p.vertices) - 2 for p in me.polygons)
    warn = " FIT!" if any(abs(k - 1) > 0.06 for k in f) else ""
    print(f"SMALLS {name} built {size.x:.4f} x {size.y:.4f} x {size.z:.4f} fit {f[0]:.3f} {f[1]:.3f} {f[2]:.3f}{warn} "
          f"tris {tris} slots {[m.name for m in me.materials]}")


MODELS = []


def model(w, d, h, name=None):
    def reg(fn):
        MODELS.append((name or fn.__name__, fn, (w, d, h)))
        return fn
    return reg


# ---------------------------------------------------------------- shared looks
def steel(name="Steel", rgb=(0.74, 0.75, 0.76), rough=0.3):
    return mat(name, lin(*rgb), rough, 0.3)   # mostly dielectric: fully metallic reads black at night


def black_glass(name="Glass"):
    return mat(name, lin(0.025, 0.025, 0.03), 0.06)


# ---------------------------------------------------------------- devices
@model(0.075, 0.155, 0.009)
def phone():
    """Face up: aluminium frame, front glass, the screen inset 2.8 mm, a camera bump underneath, buttons, port."""
    BODY, GLASS = mat("Body", lin(0.20, 0.21, 0.23), 0.35, 0.3), black_glass()
    SCREEN = mat("Screen", lin(0.012, 0.012, 0.016), 0.04)
    W, L, r = 0.0745, 0.155, 0.0105
    prism(rrect(-W / 2, W / 2, -L, 0, r, 10), 0.0011, 0.0081, BODY, bevel=0.0016)       # frame
    i = 0.0005
    prism(rrect(-W / 2 + i, W / 2 - i, -L + i, -i, r - i, 10), 0.0079, 0.0088, GLASS)
    b = 0.0028
    face_up(rrect(-W / 2 + b, W / 2 - b, -L + b, -b, r - b, 10), 0.00882, SCREEN)
    rod((0, -0.0105, 0.00882), (0, -0.0105, 0.00888), 0.0016, GLASS, 20)              # front camera
    bx0, bx1, by0, by1 = W / 2 - 0.0355, W / 2 - 0.0045, -0.0355, -0.0045             # the bump, top right from the front
    prism(rrect(bx0, bx1, by0, by1, 0.0075, 6), 0.0003, 0.0014, BODY, bevel=0.0005, segs=2)
    for x, y in ((bx0 + 0.0085, by1 - 0.0085), (bx0 + 0.0085, by0 + 0.0085), (bx1 - 0.0078, (by0 + by1) / 2)):
        rod((x, y, 0.0005), (x, y, 0.0), 0.0058, BODY, 24, 0.0003)                     # lens rings
        rod((x, y, 0.0001), (x, y, -0.00002), 0.0044, GLASS, 24)
    rod((bx1 - 0.0075, by1 - 0.004, 0.0003), (bx1 - 0.0075, by1 - 0.004, 0.0001), 0.0015, mat("Flash", lin(0.9, 0.85, 0.7), 0.3), 12)
    for y0, y1 in ((-0.026, -0.033), (-0.042, -0.054), (-0.059, -0.071)):              # action, volume up, down
        cube((-W / 2 - 0.0005, y1, 0.0037), (-W / 2 + 0.001, y0, 0.0055), BODY, 0.0003)
    cube((W / 2 - 0.001, -0.072, 0.0037), (W / 2 + 0.0005, -0.05, 0.0055), BODY, 0.0003)  # power
    prism(rrect(-0.0045, 0.0045, 0.0037, 0.0055, 0.0009, 3), -L - 0.0002, -L + 0.002, GLASS, axis="y")  # USB-C
    dots([((s * x, -L - 0.0002, 0.0046), (0, -1, 0), (1, 0, 0)) for s in (-1, 1) for x in (0.009, 0.0115, 0.014, 0.0165, 0.019)],
         0.0006, GLASS, 8)


@model(0.25, 0.18, 0.008)
def tablet():
    """Landscape, face up: silver body, black bezel 9.5 mm, front camera on the long edge, the bump underneath."""
    BODY, GLASS = mat("Body", lin(0.64, 0.65, 0.67), 0.35, 0.3), black_glass()
    SCREEN = mat("Screen", lin(0.012, 0.012, 0.016), 0.04)
    W, L, r = 0.2485, 0.179, 0.017
    prism(rrect(-W / 2, W / 2, -L, 0, r, 8), 0.001, 0.0072, BODY, bevel=0.0018)
    i = 0.0005
    prism(rrect(-W / 2 + i, W / 2 - i, -L + i, -i, r - i, 8), 0.007, 0.0078, GLASS, bevel=0.0004, segs=2)
    b = 0.0095
    plane_up(-W / 2 + b, W / 2 - b, -L + b, -b, 0.00782, SCREEN)
    rod((0, -0.0048, 0.00782), (0, -0.0048, 0.00786), 0.0013, BODY, 16)
    rod((0, -0.0048, 0.00786), (0, -0.0048, 0.0079), 0.0008, GLASS, 16)
    cx, cy = W / 2 - 0.0125, -0.0125                                                    # rear camera, top right from the front
    prism(rrect(cx - 0.0075, cx + 0.0075, cy - 0.0075, cy + 0.0075, 0.0065, 6), 0.0002, 0.0012, BODY, bevel=0.0004, segs=2)
    rod((cx, cy, 0.0004), (cx, cy, 0.0), 0.0045, GLASS, 24)
    cube((-0.09, -0.0004, 0.0032), (-0.072, 0.0001, 0.0049), BODY, 0.0003)              # top button on the long edge
    for y0, y1 in ((-0.03, -0.042), (-0.046, -0.058)):                                   # volume on the right
        cube((W / 2 - 0.0008, y1, 0.0032), (W / 2 + 0.0004, y0, 0.0049), BODY, 0.0003)
    prism(rrect(-L / 2 - 0.0045, -L / 2 + 0.0045, 0.0033, 0.0049, 0.0008, 3), -W / 2 - 0.0002, -W / 2 + 0.002, GLASS, axis="x")  # port
    dots([((s * (W / 2 + 0.0002), -0.06 - 0.003 * k, 0.0041), (s, 0, 0), (0, 1, 0)) for s in (-1, 1) for k in range(6)]
         + [((s * (W / 2 + 0.0002), -0.119 + 0.003 * k, 0.0041), (s, 0, 0), (0, 1, 0)) for s in (-1, 1) for k in range(6)],
         0.0006, GLASS, 8)


def keycaps(x0, y0, z, u, gap, rows, m, h=0.0009, bevel=0.0007, sculpt=0.0):
    """A key grid from its back-left corner: rows of (height in units, [widths in units]); 'ud' is a split up/down
    pair. sculpt > 0 makes desktop caps (tops inset that much, taller); z may be a function of y (a raked board)."""
    zf = z if callable(z) else (lambda y: z)
    y = y0
    for hu, keys in rows:
        x = x0
        for k in keys:
            w = 1 if k == "ud" else k
            boxes = ([(y - g * hu * u / 2 - gap / 2, y - g * hu * u / 2 - hu * u / 2 + gap / 2) for g in (0, 1)] if k == "ud"
                     else [(y - gap / 2, y - hu * u + gap / 2)])
            for ya, yb in boxes:
                xa, xb = x + gap / 2, x + w * u - gap / 2
                zb = zf((ya + yb) / 2)
                if sculpt:
                    s = sculpt
                    loft([[(xa, yb, zb), (xb, yb, zb), (xb, ya, zb), (xa, ya, zb)],
                          [(xa + s, yb + s * 1.3, zb + h), (xb - s, yb + s * 1.3, zb + h), (xb - s, ya - s * 0.7, zb + h),
                           (xa + s, ya - s * 0.7, zb + h)]], m, bevel=bevel, segs=2)
                else:
                    cube((xa, yb, zb), (xb, ya, zb + h), m, bevel)
            x += w * u
        y -= hu * u


@model(0.32, 0.24, 0.22)
def laptop():
    """A 14-inch laptop open at about 102 degrees: aluminium base on rubber feet, a black keyboard well with 79 chiclet
    keys, trackpad, speaker grilles, ports; the lid on its hinge bar at the back, black bezel, webcam, Screen."""
    BODY, KEYS = mat("Body", lin(0.66, 0.67, 0.69), 0.35, 0.3), mat("Keys", lin(0.04, 0.04, 0.045), 0.45)
    SCREEN, BEZEL = mat("Screen", lin(0.01, 0.012, 0.016), 0.05), black_glass("Bezel")
    RUB = mat("Rubber", lin(0.05, 0.05, 0.05), 0.8)
    W, D, T = 0.32, 0.205, 0.015                                                         # the base, front at y = -D
    prism(rrect(-W / 2, W / 2, -D, 0, 0.01, 8), 0.0015, T, BODY, bevel=0.0025)
    for x in (-0.135, 0.135):
        for y in (-0.19, -0.02):
            rod((x, y, 0), (x, y, 0.0017), 0.005, RUB, 16)
    u, g = 0.0175, 0.0022
    kw = 14.5 * u
    prism(rrect(-kw / 2 - 0.003, kw / 2 + 0.003, -0.117, -0.0125, 0.003, 3), T - 0.0004, T + 0.0001, KEYS)  # the well
    keycaps(-kw / 2, -0.0155, T, u, g, [(0.6, [14.5 / 14] * 14), (1, [1] * 13 + [1.5]), (1, [1.5] + [1] * 13),
                                        (1, [1.75] + [1] * 11 + [1.75]), (1, [2.25] + [1] * 10 + [2.25]),
                                        (1, [1, 1, 1, 1.25, 5, 1.25, 1, 1, "ud", 1])], KEYS)
    prism(rrect(-0.066, 0.066, -0.196, -0.122, 0.0065, 6), T - 0.0003, T + 0.00005, KEYS)  # trackpad seam
    prism(rrect(-0.0655, 0.0655, -0.1955, -0.1225, 0.006, 6), T - 0.0003, T + 0.0003, BODY, bevel=0.0002, segs=1)
    dots([((s * (0.137 + 0.0028 * i), -0.02 - 0.0028 * j, T + 0.00002), (0, 0, 1), (1, 0, 0))
          for s in (-1, 1) for i in range(6) for j in range(32)], 0.0006, KEYS)            # speaker grilles
    for y0, y1 in ((-0.06, -0.051), (-0.045, -0.036)):                                    # two USB-C, a jack
        prism(rrect(y0, y1, 0.0058, 0.0084, 0.0012, 3), -W / 2 - 0.0002, -W / 2 + 0.002, KEYS, axis="x")
    rod((W / 2 + 0.0002, -0.05, 0.0072), (W / 2 - 0.002, -0.05, 0.0072), 0.0017, KEYS, 16)
    rod((-0.125, -0.0068, T - 0.0012), (0.125, -0.0068, T - 0.0012), 0.0045, KEYS, 20)    # hinge bar
    k = len(made)                                                                         # the lid, built upright
    LH = 0.207
    prism(rrect(-W / 2, W / 2, 0, LH, 0.01, 8), 0.0009, 0.0055, BODY, axis="y", bevel=0.0018)
    prism(rrect(-W / 2 + 0.0004, W / 2 - 0.0004, 0.0004, LH - 0.0004, 0.0096, 8), 0.0, 0.0012, BEZEL, axis="y",
          bevel=0.0003, segs=1)
    plane_front(-0.1485, 0.1485, 0.012, 0.1976, -0.0002, SCREEN)                          # 16:10
    rod((0, 0.0, 0.2025), (0, -0.0004, 0.2025), 0.0012, KEYS, 16)                         # webcam
    rod((0, -0.0004, 0.2025), (0, -0.0006, 0.2025), 0.0006, mat("Lens", lin(0.08, 0.1, 0.2), 0.1), 12)
    place(since(k), (0, -0.0075, T - 0.0005), rx=-12)


@model(0.44, 0.16, 0.03)
def keyboard():
    """A compact office keyboard (no number pad) raked on its feet, sculpted caps, and a slim mouse to its right with
    its cable running off the back."""
    BODY, KEYS = mat("Body", lin(0.1, 0.1, 0.11), 0.5), mat("Keys", lin(0.13, 0.13, 0.14), 0.45)
    LEG, LED = mat("Legend", lin(0.75, 0.75, 0.76), 0.5), mat("Led", lin(0.3, 1.0, 0.4), 0.3, emit=2.0)
    KW, KD, Y1 = 0.358, 0.132, -0.014                                                    # Y1: the board's back edge
    x0 = -0.22
    rake = lambda y: 0.0115 + (y - Y1 + KD) * 0.06                                       # the case top rises to the back
    o = prism(rrect(Y1 - KD, Y1, 0, 0.01, 0.004, 4), x0, x0 + KW, BODY, axis="x", bevel=0.004)
    for v in o.data.vertices:
        if v.co.z > 0.005:
            v.co.z = rake(v.co.y) + (0.0035 if v.co.y > Y1 - 0.012 else 0)
        else:
            v.co.z = 0.004
    cube((x0 + 0.005, Y1 - KD + 0.006, 0.0), (x0 + KW - 0.005, Y1 - 0.004, 0.004), BODY, 0.0015)   # base tray
    for x in (x0 + 0.03, x0 + KW - 0.03):
        cube((x - 0.012, Y1 - 0.016, 0.0), (x + 0.012, Y1 - 0.004, 0.0045), BODY, 0.0015)            # flip-out feet
    u, g = 0.0186, 0.0018
    keycaps(x0 + 0.0065, Y1 - 0.012, lambda y: rake(y) - 0.002, u, g,
            [(1, [1] + [0.25] + [1] * 4 + [0.25] + [1] * 4 + [0.25] + [1] * 4 + [0.25] + [1] * 3), (0.25, []),
             (1, [1] * 13 + [2, 0.25, 1, 1, 1]), (1, [1.5] + [1] * 12 + [1.5, 0.25, 1, 1, 1]),
             (1, [1.75] + [1] * 11 + [2.25]), (1, [2.25] + [1] * 10 + [2.75, 1.25, 1]),
             (1, [1.25, 1.25, 1.25, 6.25, 1.25, 1.25, 1.25, 1.25, 0.25, 1, 1, 1])], KEYS, h=0.0075, bevel=0.0009, sculpt=0.0016)
    for k, x in enumerate((x0 + KW - 0.04, x0 + KW - 0.028, x0 + KW - 0.016)):            # lock lights
        rod((x, Y1 - 0.0065, rake(Y1 - 0.0065) + 0.0035), (x, Y1 - 0.0065, rake(Y1 - 0.0065) + 0.0038), 0.0009, LED if k == 0 else BODY, 8)
    # the mouse: a soft loaf, two buttons and a wheel, its cable curling off to the back
    mx, my, ML = 0.188, -0.1075, 0.105                                                  # buttons to +Y, palm to -Y
    rings = []
    for i in range(17):
        t = i / 16
        y = my - ML / 2 + ML * t
        hw = 0.031 * sqrt(max(0.0, 1 - (2 * t - 1) ** 6)) * (0.9 + 0.1 * t) + 0.001
        hz = 0.004 + 0.026 * sqrt(max(0.0, 1 - (2 * (t - 0.42) / 1.16) ** 2)) * (1 if t < 0.98 else 0.4)
        rings.append([(mx + hw * c, y, max(0.0005, hz * s)) for c, s in
                      ((cos(a), sin(a)) for a in (2 * pi * j / 24 for j in range(24))) if True])
    for r in rings:                                     # flatten the underside
        for j, p in enumerate(r):
            if p[2] < 0.002:
                r[j] = (p[0], p[1], 0.0005)
    loft(rings, BODY)
    top = lambda t: 0.004 + 0.026 * sqrt(max(0.0, 1 - (2 * (t - 0.42) / 1.16) ** 2))
    strap([(mx, my - ML / 2 + ML * t, top(t) + 0.0001) for t in (0.5, 0.6, 0.7, 0.8, 0.88, 0.94)], 0.0012, 0.0004,
          mat("Seam", lin(0.03, 0.03, 0.03), 0.8))                                   # the split between the buttons
    rod((mx - 0.003, my + 0.024, top(0.73) - 0.002), (mx + 0.003, my + 0.024, top(0.73) - 0.002), 0.0042, KEYS, 16, 0.0008)  # wheel
    pts = [(mx, my + ML / 2 - 0.001, 0.006), (mx + 0.002, my + ML / 2 + 0.012, 0.003), (mx - 0.008, -0.03, 0.0025),
           (mx - 0.02, -0.012, 0.0025), (mx - 0.024, -0.0025, 0.0025)]
    pipe(smooth(pts, 6), 0.0018, BODY, sides=8)


@model(0.06, 0.18, 0.04)
def radio():
    """A handheld two-way radio lying on its back: rubberised body over a battery pack and belt clip, speaker grille,
    the LCD (Screen) and a small keypad, PTT on the side; the stubby antenna and two knurled knobs off the top end."""
    BODY, RUB = mat("Body", lin(0.08, 0.08, 0.085), 0.55), mat("Rubber", lin(0.05, 0.05, 0.05), 0.75)
    SCREEN, HOLE = mat("Screen", lin(0.25, 0.32, 0.22), 0.2), mat("Hole", lin(0.01, 0.01, 0.01), 0.9)
    KEY, LED = mat("Key", lin(0.3, 0.3, 0.31), 0.5), mat("Led", lin(1.0, 0.15, 0.05), 0.3, emit=2.0)
    W, L = 0.058, 0.118                                                                   # body along Y, top end at y = 0
    cube((-0.012, -0.095, 0.0), (0.012, -0.03, 0.007), BODY, 0.0015)                     # belt clip
    prism(rrect(-W / 2 + 0.0025, W / 2 - 0.0025, -L + 0.002, -0.006, 0.007, 6), 0.0065, 0.018, BODY, bevel=0.003)  # battery
    prism(rrect(-W / 2, W / 2, -L - 0.001, 0, 0.008, 6), 0.0175, 0.038, BODY, bevel=0.004)  # front housing
    cube((-W / 2 + 0.003, -L + 0.004, 0.0175), (W / 2 - 0.003, -0.003, 0.0182), HOLE)       # the seam between them
    Z = 0.038
    prism(rrect(-0.019, 0.019, -0.112, -0.064, 0.004, 4), Z - 0.0003, Z + 0.0002, HOLE)     # grille: ribs over the dark
    for j in range(10):
        y = -0.1095 + 0.0047 * j
        cube((-0.0175, y - 0.0012, Z), (0.0175, y + 0.0012, Z + 0.0009), BODY, 0.0004)
    prism(rrect(-0.02, 0.02, -0.035, -0.011, 0.002, 3), Z - 0.0003, Z + 0.0004, HOLE)       # the screen's window
    plane_up(-0.0185, 0.0185, -0.0335, -0.0125, Z + 0.00045, SCREEN)
    for i in range(3):                                                                    # keypad
        for j in range(2):
            y = -0.039 - 0.0105 * j
            cube((-0.0165 + 0.0122 * i, y - 0.0075, Z - 0.0002), (-0.0165 + 0.0122 * i + 0.009, y, Z + 0.0014), KEY, 0.0008)
    cube((-W / 2 - 0.0025, -0.07, 0.021), (-W / 2 + 0.002, -0.04, 0.033), RUB, 0.002)     # PTT
    cube((-W / 2 - 0.0015, -0.032, 0.023), (-W / 2 + 0.002, -0.024, 0.031), RUB, 0.0015)
    for x, r, h in ((-0.0125, 0.0085, 0.013), (0.0125, 0.0075, 0.011)):                    # knobs, knurled
        star = [(x + (r if k % 2 else r * 0.92) * cos(2 * pi * k / 36), 0.028 + (r if k % 2 else r * 0.92) * sin(2 * pi * k / 36)) for k in range(36)]
        prism(star, 0.0, h, KEY if r > 0.008 else BODY, axis="y", bevel=0.0007, segs=2)
        rod((x, -0.001, 0.028), (x, 0.0005, 0.028), r + 0.0015, BODY, 24)
    rod((0.0, 0.0, 0.028), (0.0, 0.009, 0.028), 0.0068, RUB, 20, 0.001)                    # antenna: collar, whip, tip
    rod((0.0, 0.009, 0.028), (0.0, 0.058, 0.028), 0.0055, RUB, 20, r2=0.0042)
    ball((0.0, 0.058, 0.028), 0.0042, RUB, 16)
    rod((0.022, -0.002, 0.032), (0.022, 0.0012, 0.032), 0.0015, LED, 10)


@model(0.04, 0.12, 0.02)
def clicker():
    """A presentation remote lying flat, laser to the front (-Y): a tapered soft-touch body, a seam round it, the
    laser button, forward and back with arrows, the blank-screen key, a power slide on the side."""
    BODY, BTN = mat("Body", lin(0.09, 0.09, 0.1), 0.55), mat("Button", lin(0.2, 0.2, 0.22), 0.4)
    HOLE, LED = mat("Hole", lin(0.01, 0.01, 0.01), 0.9), mat("Led", lin(0.2, 1.0, 0.35), 0.3, emit=2.0)
    L = 0.12
    w = lambda t: 0.0162 + 0.0028 * sin(pi * min(1, t * 1.25)) + 0.0024 * t        # half width, t = 0 front .. 1 back
    h = lambda t: 0.0135 + 0.0085 * t ** 1.2                                      # height
    rings = []
    N = 26
    for i in range(N + 1):
        t = i / N
        e = sqrt(max(0.0, 1 - (2 * t - 1) ** 12))                                # round the two ends
        y = -L + L * t
        rings.append([(w(t) * (0.35 + 0.65 * e) * c, y, h(t) * (0.5 + 0.5 * e) * (0.5 + 0.5 * s)) for c, s in
                      ((cos(a) * abs(cos(a)) ** -0.4 if abs(cos(a)) > 1e-6 else 0.0, sin(a) * abs(sin(a)) ** -0.3 if abs(sin(a)) > 1e-6 else 0.0)
                       for a in (2 * pi * j / 28 for j in range(28)))])
    for r in rings:
        for j, p in enumerate(r):
            r[j] = (p[0], p[1], max(p[2], 0.0004))
    loft(rings, BODY)
    top = lambda t: h(t) * (0.5 + 0.5 * sqrt(max(0.0, 1 - (2 * t - 1) ** 12)))
    def key(t, x, hw, hd, shape="r"):
        y = -L + L * t
        z = top(t)
        slope = (top(t + 0.01) - top(t - 0.01)) / (0.02 * L)
        k = len(made)
        if shape == "o":
            rod((0, 0, -0.001), (0, 0, 0.0009), hw, BTN, 24, 0.0005)
        else:
            prism(rrect(-hw, hw, -hd, hd, min(hw, hd) * 0.6, 5), -0.001, 0.0009, BTN, bevel=0.0005, segs=2)
        place(since(k), (x, y, z), rx=-sin(slope) * 57.3)
    key(0.13, 0, 0.0055, 0, "o")                                                        # laser
    key(0.36, -0.0078, 0.0058, 0.011)                                                   # back, forward
    key(0.36, 0.0078, 0.0058, 0.011)
    key(0.56, 0, 0.009, 0.0035)                                                         # blank screen
    for s in (-1, 1):                                                                   # arrows on forward/back
        y, z = -L + L * 0.36, top(0.36) + 0.0011
        strap([(s * 0.0062, y - 0.003, z), (s * 0.0096, y, z), (s * 0.0062, y + 0.003, z)], 0.0009, 0.0002, BODY)
    rod((0, -L + 0.0003, 0.007), (0, -L - 0.0003, 0.007), 0.002, HOLE, 16)              # laser window
    rod((0, -L + L * 0.06, top(0.06) - 0.0002), (0, -L + L * 0.06, top(0.06) + 0.0003), 0.0009, LED, 10)
    cube((w(0.8) - 0.0006, -0.03, 0.006), (w(0.8) + 0.0012, -0.02, 0.009), BTN, 0.0004)  # power slide


@model(0.10, 0.10, 0.17)
def smart_speaker():
    """A fabric-wrapped cylinder, its top edge rolled; the flat top with four buttons and a thin light ring round the
    rim; a rubber foot and the power socket at the back."""
    FAB, TOP = mat("Fabric", lin(0.22, 0.22, 0.23), 0.95), mat("Top", lin(0.06, 0.06, 0.065), 0.35)
    RING, RUB = mat("Ring", lin(0.35, 0.75, 1.0), 0.3, emit=4.0), mat("Rubber", lin(0.05, 0.05, 0.05), 0.8)
    lathe([(0, 0.004), (0.046, 0.004), (0.0485, 0.0055), (0.0498, 0.009), (0.05, 0.015), (0.05, 0.155), (0.0497, 0.159),
           (0.0488, 0.1625), (0.0472, 0.1652), (0.045, 0.1672), (0.0425, 0.168), (0, 0.168)], FAB, 64)
    lathe([(0, 0.0, ), (0.045, 0.0), (0.046, 0.002), (0.0462, 0.0045), (0, 0.0045)], RUB, 48)
    lathe([(0, 0.1676), (0.0418, 0.1676), (0.042, 0.1695), (0.0414, 0.1702), (0, 0.1702)], TOP, 64)
    lathe([(0.0419, 0.1678), (0.0449, 0.1668), (0.0449, 0.1677), (0.0420, 0.1688)], RING, 64, closed=True)
    ICON = mat("Icon", lin(0.35, 0.35, 0.37), 0.5)
    for k in range(4):
        a = radians(45 + 90 * k)
        x, y = 0.021 * cos(a), 0.021 * sin(a)
        rod((x, y, 0.1700), (x, y, 0.1709), 0.0048, TOP, 24, 0.0003)
        rod((x, y, 0.1709), (x, y, 0.17095), 0.0018 if k % 2 else 0.0026, ICON, 12)
    prism(rrect(-0.006, 0.006, 0.012, 0.02, 0.002, 3), 0.0488, 0.0503, mat("Hole", lin(0.01, 0.01, 0.01), 0.9), axis="y")


# ---------------------------------------------------------------- cups and kitchen things
@model(0.12, 0.09, 0.10)
def mug():
    """A stoneware mug, glazed: foot ring, a slight taper, rolled rim, a D handle on +X; two fingers of tea."""
    CER, TEA = mat("Ceramic", lin(0.93, 0.92, 0.89), 0.25), mat("Tea", lin(0.42, 0.22, 0.09), 0.08)
    lathe([(0, 0.0035), (0.030, 0.0035), (0.032, 0.0008), (0.034, 0), (0.037, 0), (0.0395, 0.002), (0.0405, 0.006),
           (0.0425, 0.04), (0.0445, 0.085), (0.045, 0.096), (0.0447, 0.0988), (0.0438, 0.1), (0.0427, 0.0997),
           (0.0418, 0.0985), (0.0412, 0.095), (0.0395, 0.03), (0.0385, 0.012), (0.036, 0.0085), (0.03, 0.0078),
           (0, 0.0078)], CER, 48)
    lathe([(0, 0.0082), (0.0393, 0.0082), (0.0393, 0.032), (0, 0.032)], TEA, 48)
    h = pipe(smooth([(0.0425, 0, 0.083), (0.056, 0, 0.0835), (0.0672, 0, 0.075), (0.0698, 0, 0.055), (0.0648, 0, 0.036),
                     (0.0545, 0, 0.027), (0.0425, 0, 0.025)], 6), 0.0056, CER, sides=12)
    h.scale = (1, 1.45, 1)                                                     # the handle oval in section


@model(0.08, 0.08, 0.12)
def tea_glass():
    """A kopitiam glass mug of teh tarik: thick heavy base, a gentle taper, rolled rim, the glass loop handle turned to
    the front right; milky tea to 1 cm under the rim, a froth head with bubbles."""
    GLASS = mat("Glass", lin(0.86, 0.92, 0.9), 0.04, alpha=0.22)
    TEA, FROTH = mat("Tea", lin(0.74, 0.53, 0.33), 0.2), mat("Froth", lin(0.9, 0.8, 0.64), 0.6)
    ro = lambda z: 0.028 + 0.006 * z / 0.116                                    # the outer wall
    ri = lambda z: ro(z) - 0.0028
    lathe([(0, 0.0012), (0.023, 0.0012), (0.0262, 0.0), (0.0276, 0.0008), (0.0281, 0.004)] + [(ro(z), z) for z in (0.03, 0.07, 0.112)]
          + [(0.0341, 0.1175), (0.0336, 0.1197), (0.0326, 0.12), (0.0317, 0.1192), (0.0313, 0.117)]
          + [(ri(z), z) for z in (0.104, 0.07, 0.04)] + [(0.0256, 0.0175), (0.0235, 0.0142), (0.016, 0.0128), (0, 0.0125)], GLASS, 48)
    lathe([(0, 0.0129), (0.016, 0.0132), (0.0232, 0.0146), (0.0252, 0.0178)] + [(ri(z) - 0.0003, z) for z in (0.04, 0.07, 0.0995)]
          + [(0, 0.0995)], TEA, 48)
    lathe([(0, 0.0995), (ri(0.0995) - 0.0003, 0.0995), (ri(0.103) - 0.0003, 0.1026), (0.026, 0.1042), (0.014, 0.1048),
           (0, 0.105)], FROTH, 48)
    rnd = random.Random(7)
    for _ in range(26):                                                        # bubbles in the head
        a, rr = rnd.uniform(0, 2 * pi), 0.026 * sqrt(rnd.random())
        r = rnd.uniform(0.0006, 0.0016)
        ball((rr * cos(a), rr * sin(a), 0.1046 - 0.0012 * (rr / 0.026) ** 2), r, FROTH, 10, (1, 1, 0.6))
    d = Vector((cos(radians(-45)), sin(radians(-45)), 0))
    pts = [(0.0319, 0.104), (0.046, 0.106), (0.0565, 0.098), (0.0592, 0.08), (0.0585, 0.058), (0.0535, 0.042),
           (0.042, 0.034), (0.0285, 0.032)]
    pipe(smooth([d * p + Vector((0, 0, z)) for p, z in pts], 6), 0.006, GLASS, sides=12)


@model(0.08, 0.08, 0.11)
def paper_cup():
    """A 12 oz takeaway kopi cup: the paper wall with its glued seam and recessed bottom, a sip lid snapped on."""
    PAP, LID = mat("Paper", lin(0.93, 0.9, 0.84), 0.6), mat("Lid", lin(0.95, 0.95, 0.94), 0.3)
    KOPI = mat("Kopi", lin(0.22, 0.12, 0.06), 0.15)
    rw = lambda z: 0.0285 + (0.0393 - 0.0285) * z / 0.097
    lathe([(0, 0.0045), (0.0276, 0.0045), (0.0281, 0.0002), (0.0285, 0.0), (rw(0.002), 0.002)] + [(rw(z), z) for z in (0.03, 0.06, 0.097)]
          + [(rw(0.097) - 0.0005, 0.097), (rw(0.005) - 0.0005, 0.005), (0.0279, 0.0049), (0, 0.0049)], PAP, 64)
    torus((0, 0, 0.0972), 0.0396, 0.0012, PAP, major=64)
    a = radians(200)
    strap([(cos(a) * (rw(z) + 0.00015), sin(a) * (rw(z) + 0.00015), z) for z in (0.002, 0.095)], 0.005, 0.0003, PAP,
          up=(cos(a), sin(a), 0))
    lathe([(0.0398, 0.0935), (0.0406, 0.0938), (0.0409, 0.097), (0.0405, 0.1005), (0.0395, 0.1015), (0.0385, 0.1075),
           (0.0375, 0.1095), (0.0355, 0.1102), (0.0335, 0.1095), (0.0325, 0.1065), (0.031, 0.1038), (0.029, 0.1035),
           (0, 0.1035), (0, 0.1027), (0.0287, 0.1027), (0.0313, 0.1031), (0.0322, 0.1068), (0.0338, 0.1088),
           (0.0372, 0.1088), (0.0379, 0.1072), (0.0389, 0.101), (0.0399, 0.0946)], LID, 64, closed=True)
    for r in (0.012, 0.022):                                                   # stiffening rings in the deck
        torus((0, 0, 0.1035), r, 0.0006, LID, major=48, minor=6, scale=(1, 1, 0.6))
    prism(ellipse(0, -0.0355, 0.006, 0.0022, 20), 0.1099, 0.11035, KOPI)       # sip hole, vent
    rod((0, 0.0355, 0.1099), (0, 0.0355, 0.11035), 0.0009, KOPI, 10)


@model(0.12, 0.12, 0.25)
def water_jug():
    """A glass water jug, half full, standing on a folded napkin: pinched spout to the front, a glass loop handle on
    the right."""
    GLASS = mat("Glass", lin(0.86, 0.92, 0.92), 0.03, alpha=0.18)
    WATER, NAP = mat("Water", lin(0.72, 0.85, 0.9), 0.02, alpha=0.35), mat("Napkin", lin(0.95, 0.94, 0.9), 0.9)
    cx = -0.014
    NZ = 0.006                                                                   # the napkin's height
    ro = lambda z: 0.043 - 0.003 * sin(pi * min(1, z / 0.2)) + 0.004 * max(0, (z - 0.17) / 0.07) ** 2
    prof = ([(0, NZ + 0.0015), (0.036, NZ + 0.0015), (0.040, NZ), (0.0425, NZ + 0.0015), (ro(0.01), NZ + 0.006)]
            + [(ro(z), NZ + z) for z in (0.04, 0.08, 0.12, 0.16, 0.19, 0.215, 0.236)]
            + [(ro(0.24) + 0.0004, NZ + 0.2395), (ro(0.24) - 0.0008, NZ + 0.2405), (ro(0.24) - 0.002, NZ + 0.2395)]
            + [(ro(z) - 0.0025, NZ + z) for z in (0.236, 0.2, 0.16, 0.12, 0.08, 0.04)]
            + [(0.038, NZ + 0.0095), (0.03, NZ + 0.0085), (0, NZ + 0.0085)])
    o = lathe(prof, GLASS, 48, at=(cx, 0, 0))
    for v in o.data.vertices:                                                    # pinch the spout out at the front
        d = Vector((v.co.x - cx, v.co.y, 0))
        if d.length < 1e-6:
            continue
        w = max(0.0, -d.normalized().y) ** 8
        rise = max(0.0, (v.co.z - NZ - 0.19) / 0.05)
        k = 1 + 0.32 * w * rise ** 2
        v.co.x, v.co.y = cx + d.x * k, d.y * k
        v.co.z += 0.006 * w * rise ** 2
    lathe([(0, NZ + 0.0088), (0.0298, NZ + 0.0088), (0.0378, NZ + 0.0098)] + [(ro(z) - 0.0028, NZ + z) for z in (0.04, 0.08, 0.11)]
          + [(ro(0.111) - 0.0028, NZ + 0.111), (0, NZ + 0.111)], WATER, 48, at=(cx, 0, 0))
    pipe(smooth([(cx + ro(0.215) - 0.0012, 0, NZ + 0.212), (cx + 0.058, 0, NZ + 0.208), (cx + 0.0675, 0, NZ + 0.18),
                 (cx + 0.065, 0, NZ + 0.12), (cx + 0.055, 0, NZ + 0.085), (cx + ro(0.07) - 0.0012, 0, NZ + 0.07)], 6),
         0.0062, GLASS, sides=12)
    # the napkin: folded in four, its open corner turned back
    s = 0.06
    prism([(-s, -s), (s, -s), (s, s), (-s, s)], 0.0, 0.0036, NAP, bevel=0.0012, segs=2)
    prism([(s - 0.05, -s + 0.0015), (s - 0.0015, -s + 0.0015), (s - 0.0015, -s + 0.05)], 0.0036, 0.0052, NAP, bevel=0.001, segs=2)
    for y in (-0.03, 0.0, 0.03):                                                  # pressed fold lines
        cube((-s + 0.002, y - 0.0004, 0.0036), (s - 0.002, y + 0.0004, 0.00365), NAP)


@model(0.28, 0.28, 0.42)
def tea_urn():
    """A catering hot-water urn: black plastic base with its pilot lamp, the stainless drum beaded top and bottom,
    domed lid and knob, black side handles, and the tap at the front with its hex nut, nozzle and lever."""
    ST, PL = steel(), mat("Plastic", lin(0.06, 0.06, 0.065), 0.45)
    LAMP = mat("Lamp", lin(1.0, 0.45, 0.1), 0.3, emit=3.0)
    lathe([(0, 0.0), (0.098, 0.0), (0.104, 0.003), (0.106, 0.01), (0.105, 0.036), (0.1035, 0.042), (0.1, 0.044), (0, 0.044)], PL, 64)
    lathe([(0, 0.04), (0.104, 0.04), (0.109, 0.044), (0.11, 0.05), (0.11, 0.355), (0.1085, 0.362), (0.104, 0.366),
           (0.1, 0.367), (0, 0.367)], ST, 64)
    for z in (0.058, 0.343):
        torus((0, 0, z), 0.1101, 0.0017, ST, major=64)
    lathe([(0, 0.366), (0.1025, 0.366), (0.1035, 0.369), (0.102, 0.373), (0.09, 0.382), (0.07, 0.389), (0.045, 0.3935),
           (0.02, 0.395), (0, 0.3955)], ST, 64)
    lathe([(0, 0.395), (0.009, 0.395), (0.009, 0.402), (0.017, 0.405), (0.0185, 0.41), (0.017, 0.416), (0.011, 0.419),
           (0, 0.42)], PL, 32)
    for s in (-1, 1):
        pipe(smooth([(s * 0.107, 0, 0.338), (s * 0.127, 0, 0.335), (s * 0.135, 0, 0.32), (s * 0.135, 0, 0.298),
                     (s * 0.127, 0, 0.284), (s * 0.107, 0, 0.281)], 6), 0.0075, PL, sides=12)
        for z in (0.338, 0.281):
            rod((s * 0.104, 0, z), (s * 0.115, 0, z), 0.0105, PL, 20, 0.002)
    rod((0, -0.108, 0.085), (0, -0.119, 0.085), 0.0145, ST, 6, 0.001)            # hex nut
    rod((0, -0.119, 0.085), (0, -0.168, 0.085), 0.0115, PL, 24, 0.002)           # barrel
    rod((0, -0.156, 0.085), (0, -0.156, 0.057), 0.0078, PL, 20, 0.0015)          # nozzle
    rod((0, -0.156, 0.0575), (0, -0.156, 0.0545), 0.0062, ST, 16)
    k = len(made)
    cube((-0.0115, -0.0035, 0.0), (0.0115, 0.0035, 0.048), PL, 0.003)            # lever, leaning back
    place(since(k), (0, -0.152, 0.093), rx=18)
    ball((0, -0.1045, 0.022), 0.0042, LAMP, 12, (1, 0.6, 1))
    rod((0.03, -0.1048, 0.022), (0.03, -0.1065, 0.022), 0.006, PL, 20, 0.001)    # thermostat dial

@model(0.09, 0.09, 0.07)
def desk_bell():
    """A reception bell: black cast base, the chrome dome, the plunger through its crown."""
    MET, BASE = steel("Metal", (0.82, 0.82, 0.81), 0.25), mat("Base", lin(0.05, 0.05, 0.055), 0.35)
    lathe([(0, 0), (0.042, 0), (0.0448, 0.0015), (0.045, 0.006), (0.0443, 0.0095), (0.042, 0.0125), (0.0395, 0.0145),
           (0.0388, 0.016), (0.012, 0.016), (0.012, 0.019), (0, 0.019)], BASE, 48)
    lathe([(0.0375, 0.016), (0.0398, 0.016), (0.0403, 0.0172), (0.0399, 0.021), (0.0375, 0.031), (0.0335, 0.039),
           (0.027, 0.0455), (0.019, 0.0495), (0.0095, 0.0515), (0, 0.052), (0, 0.0505), (0.0093, 0.05), (0.0185, 0.048),
           (0.026, 0.0442), (0.032, 0.038), (0.036, 0.0305), (0.038, 0.021)], MET, 48, closed=True)
    rod((0, 0, 0.0512), (0, 0, 0.0545), 0.0055, MET, 24, 0.0008)
    rod((0, 0, 0.0545), (0, 0, 0.0625), 0.0022, MET, 16)
    lathe([(0, 0.062), (0.0075, 0.062), (0.0082, 0.0635), (0.0082, 0.066), (0.0072, 0.0688), (0.004, 0.0698), (0, 0.07)], MET, 32)


@model(0.14, 0.14, 0.10)
def biscuit_tin():
    """A round butter-cookie tin: the can beaded and rolled at its foot, a painted band, the deep lid with an embossed
    ring and rolled edges."""
    TIN, RIM = mat("Tin", lin(0.62, 0.08, 0.07), 0.3, 0.3), mat("Rim", lin(0.85, 0.7, 0.4), 0.3, 0.35)
    lathe([(0, 0.0015), (0.064, 0.0015), (0.0675, 0.0), (0.0688, 0.002), (0.0685, 0.005), (0.068, 0.006), (0.068, 0.012),
           (0.0688, 0.0135), (0.068, 0.015), (0.068, 0.072), (0.0665, 0.074), (0.0665, 0.0825), (0.064, 0.0825),
           (0.064, 0.003), (0, 0.003)], TIN, 64)
    lathe([(0.0679, 0.06), (0.0683, 0.06), (0.0683, 0.065), (0.0679, 0.065)], RIM, 64, closed=True)
    lathe([(0.0688, 0.0772), (0.07, 0.0785), (0.07, 0.0965), (0.0693, 0.0984), (0.0672, 0.0991), (0.058, 0.0991),
           (0.051, 0.0991), (0.044, 0.0991), (0.0425, 0.0996), (0, 0.0996), (0, 0.0975), (0.0675, 0.0975),
           (0.0675, 0.0772)], TIN, 64, closed=True)
    lathe([(0.0508, 0.0988), (0.0525, 0.1), (0.0565, 0.1), (0.0582, 0.0988)], RIM, 64, closed=True)
    torus((0, 0, 0.0779), 0.0697, 0.0011, RIM, major=64, minor=8)
    torus((0, 0, 0.0975), 0.0687, 0.0012, RIM, major=64, minor=8)
    torus((0, 0, 0.0013), 0.0675, 0.0012, RIM, major=64, minor=8)


@model(0.36, 0.26, 0.03)
def tray():
    """A hawker-centre tray: rounded oblong, sloped walls under a rolled lip, ribs across its floor."""
    P = mat("Plastic", lin(0.55, 0.22, 0.14), 0.45)
    rr = lambda hx, hy, r, z: [(x, y, z) for x, y in rrect(-hx, hx, -hy, hy, r, 8)]
    loft([rr(0.165, 0.115, 0.03, 0.0), rr(0.1675, 0.1175, 0.032, 0.0015), rr(0.177, 0.127, 0.038, 0.0255),
          rr(0.18, 0.13, 0.04, 0.0272), rr(0.18, 0.13, 0.04, 0.0292), rr(0.179, 0.129, 0.0395, 0.03),
          rr(0.1765, 0.1265, 0.0375, 0.0298), rr(0.1745, 0.1245, 0.0365, 0.028), rr(0.1655, 0.1155, 0.029, 0.007),
          rr(0.1625, 0.1125, 0.0265, 0.0045), rr(0.159, 0.109, 0.023, 0.0038)], P)
    for k in range(9):
        y = -0.072 + 0.018 * k
        prism(rrect(-0.13, 0.13, y - 0.0016, y + 0.0016, 0.0015, 3), 0.0034, 0.005, P, bevel=0.0006, segs=2)


@model(0.086, 0.015, 0.086)
def switch():
    """A two-gang wall switch: 86 mm square plate, rounded front, the rockers in their opening, one up one down."""
    PL, RK = mat("Plate", lin(0.95, 0.95, 0.93), 0.35), mat("Rocker", lin(0.97, 0.97, 0.95), 0.3)
    GAP = mat("Gap", lin(0.2, 0.2, 0.2), 0.8)
    prism(rrect(-0.043, 0.043, 0, 0.086, 0.004, 6), -0.0085, 0, PL, axis="y", bevel=0.003)
    prism(rrect(-0.0285, 0.0285, 0.0155, 0.0705, 0.002, 4), -0.0087, -0.0084, GAP, axis="y")
    for x, tilt in ((-0.0138, 4), (0.0138, -4)):
        k = len(made)
        cube((-0.0124, -0.0025, -0.026), (0.0124, 0.0025, 0.026), RK, 0.0016)
        cube((-0.002, -0.0029, 0.019), (0.002, -0.0024, 0.021), GAP)                    # the 'on' mark
        place(since(k), (x, -0.011, 0.043), rx=tilt)


@model(0.05, 0.03, 0.14)
def card_reader():
    """A mullion access-card reader: wall plate, the rounded housing, gloss black face with the contactless mark, the
    status LED at the top."""
    BODY, GL = mat("Body", lin(0.1, 0.1, 0.11), 0.45), black_glass()
    LED, ICON = mat("Led", lin(1.0, 0.12, 0.08), 0.3, emit=4.0), mat("Icon", lin(0.62, 0.64, 0.67), 0.4)
    prism(rrect(-0.025, 0.025, 0, 0.14, 0.008, 6), -0.006, 0, BODY, axis="y", bevel=0.0015)
    prism(rrect(-0.0238, 0.0238, 0.0012, 0.1388, 0.0075, 6), -0.0285, -0.0055, BODY, axis="y", bevel=0.005, segs=4)
    prism(rrect(-0.0185, 0.0185, 0.028, 0.122, 0.005, 6), -0.0298, -0.027, GL, axis="y", bevel=0.0006, segs=2)
    prism(rrect(-0.007, 0.007, 0.1285, 0.1315, 0.0014, 4), -0.0292, -0.027, LED, axis="y", bevel=0.0004)
    for r in (0.0045, 0.008, 0.0115, 0.015):                                             # contactless waves
        strap([(-0.009 + r * cos(radians(a)), -0.0299, 0.08 + r * sin(radians(a))) for a in range(-45, 50, 10)],
              0.0012, 0.0002, ICON, up=(0, -1, 0))
    ball((-0.009, -0.0299, 0.08), 0.0013, ICON, 12, (1, 0.15, 1))
    prism(rrect(-0.011, 0.011, 0.045, 0.06, 0.0015, 3), -0.0299, -0.0297, ICON, axis="y")  # a card, drawn
    prism(rrect(-0.0102, 0.0102, 0.0458, 0.0592, 0.001, 3), -0.03, -0.0298, GL, axis="y")
    rod((0, -0.015, 0.0006), (0, -0.015, 0.0016), 0.0016, mat("Screw", lin(0.5, 0.5, 0.52), 0.35, 0.3), 12)


@model(0.10, 0.05, 0.10)
def pilot_lamp():
    """A panel indicator: square bezel screwed to its box, a stepped collar and the domed, ringed lens."""
    BZ, LENS = mat("Bezel", lin(0.12, 0.12, 0.13), 0.35, 0.3), mat("Lens", lin(1.0, 0.5, 0.08), 0.2, emit=2.5)
    SC = steel("Screw", (0.7, 0.7, 0.72))
    prism(rrect(-0.04, 0.04, 0.01, 0.09, 0.004, 4), -0.03, 0, BZ, axis="y", bevel=0.002)
    prism(rrect(-0.05, 0.05, 0, 0.1, 0.007, 6), -0.041, -0.029, BZ, axis="y", bevel=0.003)
    k = len(made)
    lathe([(0.0325, 0.0), (0.0385, 0.0), (0.0392, 0.002), (0.038, 0.0035), (0.0335, 0.0038), (0.0325, 0.003)], BZ, 48, closed=True)
    prof = [(0, 0.009)]
    for r in [0.004 * i for i in range(1, 9)] + [0.0325]:
        z = 0.009 * (1 - (r / 0.0326) ** 2) ** 0.6
        step = 0.0004 if r in (0.012, 0.02, 0.028) else 0
        prof += [(r - 0.0004, z + step), (r, z)] if step else [(r, z)]
    lathe(prof + [(0.0325, 0.0), (0, 0.0)], LENS, 48)
    place(since(k), (0, -0.041, 0.05), rx=90)
    for x in (-0.04, 0.04):
        for z in (0.01, 0.09):
            rod((x, -0.04, z), (x, -0.0425, z), 0.0028, SC, 16, 0.0008)
            cube((x - 0.0019, -0.0427, z - 0.0003), (x + 0.0019, -0.0423, z + 0.0003), BZ)


@model(0.36, 0.06, 0.15)
def exit_sign():
    """A self-contained exit light: white housing, the lit green face (Screen) with the running man, the door and
    EXIT in white (Legend), the charge LED and test button in the frame."""
    BODY, SCR = mat("Body", lin(0.92, 0.92, 0.9), 0.4), mat("Screen", lin(0.0, 0.55, 0.22), 0.3, emit=2.5)
    LEG, IND = mat("Legend", lin(0.97, 1.0, 0.97), 0.3, emit=3.0), mat("Indicator", lin(1.0, 0.1, 0.05), 0.3, emit=3.0)
    W, H = 0.36, 0.15
    prism(rrect(-W / 2, W / 2, 0, H, 0.006, 4), -0.054, 0, BODY, axis="y", bevel=0.003)
    ring2d(rrect(-W / 2, W / 2, 0, H, 0.006, 4), rrect(-0.168, 0.168, 0.012, 0.138, 0.002, 4), -0.06, -0.053, BODY,
           axis="y", bevel=0.0015)
    plane_front(-0.168, 0.168, 0.012, 0.138, -0.0545, SCR)
    Y = -0.0548
    for lo, hi in (((-0.158, 0.022), (-0.153, 0.128)), ((-0.158, 0.123), (-0.122, 0.128)), ((-0.127, 0.022), (-0.122, 0.128))):
        cube((lo[0], Y - 0.0002, lo[1]), (hi[0], Y, hi[1]), LEG)                         # the doorway
    X = lambda nx, nz: (-0.118 + 0.075 * nx, Y - 0.0001, 0.022 + 0.106 * nz)             # the man, running into it
    for stroke in (((0.50, 0.74), (0.62, 0.42)), ((0.50, 0.70), (0.30, 0.60), (0.16, 0.70)),
                   ((0.52, 0.69), (0.72, 0.60), (0.84, 0.44)), ((0.62, 0.42), (0.38, 0.30), (0.32, 0.06), (0.16, 0.04)),
                   ((0.62, 0.42), (0.80, 0.24), (1.00, 0.20))):
        strap([X(*p) for p in stroke], 0.0092, 0.0002, LEG, up=(0, -1, 0))
        for p in stroke[1:-1]:
            rod(X(*p), Vector(X(*p)) + Vector((0, -0.0002, 0)), 0.0046, LEG, 12)
    rod(X(0.40, 0.88), Vector(X(0.40, 0.88)) + Vector((0, -0.0002, 0)), 0.0088, LEG, 20)
    text("EXIT", (0.058, Y - 0.0001, 0.075), 0.068, LEG, font=FONT)
    rod((0.155, -0.0598, 0.006), (0.155, -0.0605, 0.006), 0.0016, IND, 12)
    rod((0.143, -0.0598, 0.006), (0.143, -0.0605, 0.006), 0.0024, BODY, 16, 0.0003)


def pen(BODY, CLIP):
    """A capped ballpoint along +X from the cap's end (x = 0) to the barrel's end (0.14), its axis at y = z = 0, the
    clip turned down to the front so it rests on clip and barrel. Returns its parts."""
    k = len(made)
    lathe([(0, 0.0), (0.0022, 0.0002), (0.0042, 0.0012), (0.0054, 0.003), (0.0058, 0.0055), (0.0058, 0.0505),
           (0, 0.0505)], BODY, 24)
    lathe([(0, 0.0505), (0.006, 0.0505), (0.0061, 0.0515), (0.0061, 0.054), (0.0055, 0.0548), (0, 0.0548)], CLIP, 24)
    lathe([(0, 0.0548), (0.0052, 0.0548), (0.0052, 0.08), (0.0048, 0.131), (0, 0.131)], BODY, 24)
    lathe([(0, 0.131), (0.0049, 0.131), (0.0049, 0.135), (0.0043, 0.1385), (0.0025, 0.1398), (0, 0.14)], CLIP, 24)
    strap([(0.0050, 0, 0.0035), (0.0068, 0, 0.0055), (0.0074, 0, 0.011), (0.0073, 0, 0.03), (0.0069, 0, 0.039)],
          0.0034, 0.0008, CLIP, up=(1, 0, 0))
    ball((0.0066, 0, 0.0405), 0.0013, CLIP, 12, (1, 1.3, 1.2))
    parts = since(k)
    xform(parts, Matrix.Diagonal((0.93, 0.93, 1, 1)))
    place(parts, ry=90)
    place(parts, rx=-45)
    return parts


@model(0.14, 0.012, 0.012, "pen")
def pen_model():
    pen(mat("Body", lin(0.08, 0.12, 0.3), 0.3), steel("Clip", (0.8, 0.8, 0.8), 0.25))


def key_parts(m, style=0, L=0.056, cut=(1, 3, 2, 4, 1, 3), cap=None):
    """One house key lying flat (z 0..2 mm): the hole in its bow at the origin, the blade along +X with its cuts.
    style: 0 round bow, 1 rounded square, 2 wide oval. cap: a material for a rubber head over the bow."""
    k = len(made)
    a, b, p = ((0.0125, 0.0125, 2.0), (0.0115, 0.012, 4.0), (0.011, 0.0138, 2.4))[style]
    cx = a - 0.0053                                                     # the hole near the bow's end
    def reach(ang):                                                     # outline distance from the hole along ang
        lo, hi = 0.0, 0.03
        for _ in range(30):
            t = (lo + hi) / 2
            x, y = t * cos(ang) - cx, t * sin(ang)
            lo, hi = (t, hi) if abs(x / a) ** p + abs(y / b) ** p < 1 else (lo, t)
        return lo
    n = 28
    angs = [2 * pi * i / n for i in range(n)]
    outer = [(reach(t) * cos(t), reach(t) * sin(t)) for t in angs]
    ring2d(outer, [(0.0024 * cos(t), 0.0024 * sin(t)) for t in angs], 0, 0.002, m, axis="z", bevel=0.0004, segs=1)
    top, x0 = 0.0045, 2 * a - 0.0053 - 0.003
    pts = [(x0, -0.0045), (L - 0.004, -0.0045), (L, -0.0012), (L - 0.0012, 0.0025)]
    for i, d in enumerate(cut):                                          # the bitting, tip to shoulder
        xc = L - 0.0065 - 0.0045 * i
        pts += [(xc + 0.0017, top), (xc + 0.0005, top - 0.0006 * d), (xc - 0.0005, top - 0.0006 * d), (xc - 0.0017, top)]
    pts += [(x0 + 0.0055, top), (x0 + 0.005, 0.0065), (x0, 0.0065)]
    prism(pts, 0, 0.002, m, bevel=0.0003, segs=1)
    cube((x0 + 0.007, -0.0016, 0.0019), (L - 0.005, -0.0008, 0.0023), m)    # the keyway ridge
    if cap:                                                              # a rubber head over the bow
        capo = [(reach(t) * 1.12 * cos(t) - 0.0004, reach(t) * 1.12 * sin(t)) for t in angs]
        ring2d(capo, [(0.0028 * cos(t), 0.0028 * sin(t)) for t in angs], -0.0008, 0.0028, cap, axis="z", bevel=0.0008, segs=2)
    return since(k)


def key_tag(m, paper, L=0.05):
    """A plastic key tag lying flat, its hole at the origin and its body along +X, a paper slip under a clear rim."""
    k = len(made)
    n = 24
    ring2d([(0.0052 * cos(2 * pi * i / n), 0.0052 * sin(2 * pi * i / n)) for i in range(n)],
           [(0.0022 * cos(2 * pi * i / n), 0.0022 * sin(2 * pi * i / n)) for i in range(n)], 0, 0.0028, m, axis="z", bevel=0.0005)
    prism(rrect(0.0035, L, -0.0105, 0.0105, 0.004, 4), 0, 0.0032, m, bevel=0.0008, segs=2)
    face_up(rrect(0.0095, L - 0.004, -0.0072, 0.0072, 0.0015, 3), 0.00322, paper)
    ring2d(rrect(0.0085, L - 0.003, -0.0082, 0.0082, 0.002, 3), rrect(0.0095, L - 0.004, -0.0072, 0.0072, 0.0015, 3),
           0.0031, 0.0037, m, axis="z", bevel=0.0003, segs=1)
    return since(k)


@model(0.09, 0.06, 0.015)
def keys():
    """Four house keys and a plastic tag on a split ring, dropped on a table: the keys bunched on the ring's low side
    and fanned out, the ring leaning up on their bows."""
    MET, BR = steel("Metal", (0.78, 0.78, 0.76), 0.3), mat("Brass", lin(0.8, 0.64, 0.33), 0.32, 0.35)
    TAG, PAP = mat("Tag", lin(0.15, 0.4, 0.75), 0.4), mat("Paper", lin(0.95, 0.94, 0.9), 0.8)
    R, t, zc = 0.0125, radians(27), 0.0071
    P = lambda th: Vector((R * cos(th), R * sin(th) * cos(t), zc + R * sin(th) * sin(t)))
    for off in (0.0, 0.0013):
        torus(tuple(Vector((0, -sin(t), cos(t))) * off + Vector((0, 0, zc))), R, 0.0006, MET, rot=(30, 0, 0), major=40, minor=6)
    for i, (zk, phi, style, m, cutp, cap) in enumerate((
            (0.0011, -15, 0, MET, (2, 4, 1, 3, 2, 4), TAG), (0.0032, -6, 1, BR, (3, 1, 4, 2, 3, 1), None),
            (0.0053, 2, 2, MET, (1, 2, 4, 3, 1, 2), None), (0.0074, 10, 0, BR, (4, 2, 3, 1, 4, 2), None))):
        th = -pi / 2 if zk <= zc - R * sin(t) + 1e-6 else asin((zk - zc) / (R * sin(t)))
        h = P(th)
        tilt = degrees(asin(max(0.0, h.z - 0.001) / 0.062))
        place(key_parts(m, style, L=0.062, cut=cutp, cap=cap), (h.x, h.y, h.z - 0.001), rz=phi, ry=tilt)
    h = P(radians(40))
    place(key_tag(TAG, PAP), (h.x, h.y, h.z - 0.0016), rz=19, ry=degrees(asin((h.z - 0.0016) / 0.05)))


@model(0.18, 0.18, 0.08)
def headphones():
    """Over-ear headphones put down on their back: the cups stand on their rims facing each other, the band lies back
    from them, the whole tipped until it rests on the cups' back edges and the band's crown."""
    BODY, PAD = mat("Body", lin(0.13, 0.13, 0.14), 0.4), mat("Pad", lin(0.07, 0.07, 0.075), 0.65)
    MET, HOLE = steel("Metal", (0.72, 0.72, 0.74), 0.3), mat("Hole", lin(0.02, 0.02, 0.02), 0.8)
    A, B, CY, CZ, XA = 0.047, 0.0375, -0.134, 0.0375, -0.075
    ring = lambda x, sc: [(x, y, z) for y, z in ellipse(CY, CZ, A * sc, B * sc, 48, 2.3)]
    k = len(made)
    loft([ring(-0.09, 0.78), ring(-0.0897, 0.86), ring(-0.0888, 0.92), ring(-0.0872, 0.965), ring(-0.0845, 0.993),
          ring(-0.081, 1.0), ring(-0.064, 1.0), ring(-0.0615, 0.985), ring(-0.0605, 0.965)], BODY)     # the shell
    loft([ring(-0.0607, 0.955), ring(-0.058, 0.995), ring(-0.052, 1.0), ring(-0.046, 0.985), ring(-0.0425, 0.94),
          ring(-0.0405, 0.86), ring(-0.04, 0.76), ring(-0.0408, 0.66), ring(-0.0435, 0.6)], PAD)      # the cushion
    loft([ring(-0.0438, 0.6), ring(-0.0433, 0.6)], BODY)                                         # the cloth inside it
    ring2d(ellipse(CY, CZ, A * 0.56, B * 0.56, 48, 2.3), ellipse(CY, CZ, A * 0.52, B * 0.52, 48, 2.3),
           -0.0906, -0.0898, MET, axis="x")                                                      # trim on the cap
    rod((XA, CY + A + 0.0025, CZ - 0.009), (XA, CY + A + 0.0025, CZ + 0.009), 0.0052, BODY, 20, 0.001)  # swivel
    cube((XA - 0.0035, CY + A - 0.004, CZ - 0.005), (XA + 0.0035, CY + A + 0.001, CZ + 0.005), BODY, 0.0012)
    strap([(XA, CY + A + 0.006, CZ), (XA - 0.001, -0.062, CZ)], 0.0095, 0.0022, MET, up=(1, 0, 0))   # slider
    side = since(k)
    mirror_copy(side)
    for dz in (0.008, 0.0):                                                     # buttons and a port on the right cup
        rod((0.077, CY - A * 0.97, CZ + dz), (0.077, CY - A * 0.97 - 0.0016, CZ + dz), 0.0021, BODY, 12, 0.0005)
    cube((0.0745, CY - A * 0.97 - 0.0003, CZ - 0.0135), (0.0795, CY - A * 0.97 + 0.002, CZ - 0.011), HOLE)
    path = [Vector((-0.0752, -0.072, CZ))] + [Vector((-0.077 * cos(f), -0.062 + 0.0595 * sin(f), CZ))
                                               for f in [pi * i / 48 for i in range(49)]] + [Vector((0.0752, -0.072, CZ))]
    tg = lambda i: (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
    inward = [Vector((tg(i).y, -tg(i).x, 0)) for i in range(len(path))]
    strap(path, 0.026, 0.004, BODY, up=inward)                                                     # the band
    j = range(12, 38)
    strap([path[i] + inward[i] * 0.0055 for i in j], 0.02, 0.007, PAD, up=[inward[i] for i in j])  # its cushion
    bpy.context.view_layer.update()
    cups = [v for o in made[k:] if o not in made[-2:] for v in (o.matrix_world @ w.co for w in o.data.vertices)]
    band = [v for o in made[-2:] for v in (o.matrix_world @ w.co for w in o.data.vertices)]
    low = lambda vs, th: min(v.z * cos(th) + v.y * sin(th) for v in vs)
    th = min((abs(low(cups, -radians(a / 4)) - low(band, -radians(a / 4))), a / 4) for a in range(0, 100))[1]
    place(made[k:], rx=-th)


@model(0.10, 0.14, 0.01)
def badge():
    """A staff pass in a hard clear holder, the lanyard dropped round it in a loose double loop (the two turns crossing
    at head and foot, its breakaway buckle on the far side), the swivel clip between."""
    CARD, STRAP = mat("Card", lin(0.95, 0.95, 0.95), 0.5), mat("Strap", lin(0.1, 0.25, 0.6), 0.7)
    CLIP, PAP = steel("Clip", (0.78, 0.78, 0.78), 0.3), mat("Paper", lin(0.92, 0.92, 0.9), 0.6)
    HOLD = mat("Holder", lin(0.9, 0.93, 0.95), 0.15, alpha=0.3)
    BUCK = mat("Buckle", lin(0.05, 0.05, 0.055), 0.45)
    k = len(made)
    o = prism(rrect(-0.03, 0.03, -0.047, 0.047, 0.003, 3), 0, 0.0032, HOLD, bevel=0.0009, segs=2)
    cut(o, cutter(cube((-0.0065, 0.0395, -0.001), (0.0065, 0.0425, 0.005), HOLD)))            # the clip slot
    cube((-0.027, -0.0428, 0.0012), (0.027, 0.0428, 0.002), PAP)
    plane_up(-0.027, 0.027, -0.0428, 0.0428, 0.00202, CARD)
    place(since(k), (0.004, -0.074, 0), rz=12)
    HC, HA = Vector((0.004, -0.074)), radians(12)
    hold = lambda p: (lambda q: Vector((q.x * cos(HA) + q.y * sin(HA), -q.x * sin(HA) + q.y * cos(HA))))(p - HC)
    over = lambda p: (lambda q: max(abs(q.x) - 0.03, abs(q.y) - 0.047))(hold(p.xy))   # < 0 inside the holder
    th = [4 * pi * i / 260 for i in range(261)]
    pts = [Vector((0.0115 * cos(t / 2) + 0.034 * (1 + 0.04 * sin(3 * t + 1)) * sin(t),
                   -0.0705 + 0.0605 * (1 + 0.03 * sin(2 * t)) * cos(t), 0)) for t in th]
    zs = stack(pts, 0.014, 0.0007, 0.0013, slope=0.2)
    lift = [0.0034 * min(1.0, max(0.0, (0.007 - over(p)) / 0.006)) for p in pts]
    zs = [z + l for z, l in zip(zs, lift)]
    strap([(p.x, p.y, z) for p, z in zip(pts, zs)], 0.014, 0.0012, STRAP)
    i = max(range(40, 120), key=lambda j: zs[j])                                # the breakaway buckle, riding high
    tg = (pts[i + 1] - pts[i - 1]).normalized()
    k = len(made)
    prism(rrect(-0.013, 0.0005, -0.0095, 0.0095, 0.004, 4), -0.0028, 0.0034, BUCK, bevel=0.0012, segs=2)
    prism(rrect(0.0005, 0.013, -0.0095, 0.0095, 0.004, 4), -0.0028, 0.0034, BUCK, bevel=0.0012, segs=2)
    cube((-0.0045, -0.006, 0.0033), (-0.0015, 0.006, 0.0037), BUCK, 0.0004)
    place(since(k), (pts[i].x, pts[i].y, zs[i]), rz=degrees(atan2(tg.y, tg.x)))
    top = pts[0].y
    cube((-0.008, top - 0.004, zs[0] - 0.0018), (0.008, top + 0.004, zs[0] + 0.0018), CLIP, 0.001)  # the crimp
    torus((0, top - 0.0085, 0.0028), 0.0045, 0.0008, CLIP, major=24, minor=6)                # the ring
    rod((0, top - 0.013, 0.003), (0, top - 0.018, 0.003), 0.0024, CLIP, 12, 0.0004)          # the swivel
    sx, sy = HC.x - 0.041 * sin(HA), HC.y + 0.041 * cos(HA)                                    # the slot, in plan
    hook = [(sx - 0.003, sy + 0.001), (sx - 0.0035, top - 0.02), (sx * 0.5 - 0.003, top - 0.0185),
            (sx * 0.5 + 0.003, top - 0.0185), (sx + 0.0035, top - 0.02), (sx + 0.003, sy + 0.001)]
    pipe([(x, y, 0.004) for x, y in smooth(hook, 4)], 0.0008, CLIP, sides=8)
    pipe(smooth([(sx - 0.003, sy + 0.001, 0.004), (sx, sy - 0.0005, 0.0043), (sx + 0.003, sy + 0.001, 0.004)], 3),
         0.0008, CLIP, sides=8)


@model(0.24, 0.31, 0.03)
def folder():
    """A closed A4 ring binder lying flat, front cover up: the wrap-round board, the paper inside, the rings on the back
    board, a metal-rimmed finger hole in the spine, a clear label pocket on the front."""
    COV, RING = mat("Cover", lin(0.12, 0.22, 0.45), 0.55), steel("Ring", (0.78, 0.78, 0.78), 0.28)
    LAB, PAP = mat("Label", lin(0.95, 0.95, 0.92), 0.6), mat("Paper", lin(0.93, 0.93, 0.9), 0.75)
    CLR, HOLE = mat("Pocket", lin(0.9, 0.92, 0.95), 0.15, alpha=0.3), mat("Hole", lin(0.03, 0.03, 0.035), 0.8)
    L = 0.31
    arc = [(-0.104 - 0.014 * sin(radians(a)), 0.015 - 0.014 * cos(radians(a))) for a in range(10, 180, 10)]
    prism(thick([(0.12, 0.001), (-0.104, 0.001)] + arc + [(-0.104, 0.029), (0.12, 0.029)], 0.002), -L, 0, COV,
          axis="y", bevel=0.0007, segs=2)
    cube((-0.1, -0.303, 0.0022), (0.117, -0.007, 0.0272), PAP, 0.0006)
    cube((-0.1, -0.235, 0.002), (-0.082, -0.075, 0.0045), RING, 0.001)          # the ring mechanism, inside
    for yc in (-0.115, -0.195):
        pipe(smooth([(-0.088, yc, 0.004), (-0.088, yc, 0.022), (-0.082, yc, 0.026), (-0.074, yc, 0.022),
                     (-0.074, yc, 0.004)], 4), 0.0013, RING, sides=8)
    torus((-0.1195, -0.045, 0.015), 0.0075, 0.0013, RING, rot=(0, 90, 0), major=32, minor=8)  # finger hole
    rod((-0.1205, -0.045, 0.015), (-0.117, -0.045, 0.015), 0.0072, HOLE, 24)
    pocket = rrect(-0.04, 0.056, -0.076, -0.034, 0.003, 3)
    ring2d(rrect(-0.043, 0.059, -0.079, -0.031, 0.004, 3), pocket, 0.029, 0.0306, COV, axis="z", bevel=0.0004, segs=1)
    plane_up(-0.039, 0.055, -0.075, -0.035, 0.03015, LAB)
    prism(pocket, 0.0302, 0.0305, CLR)


@model(0.23, 0.32, 0.012)
def clipboard():
    """A hardboard clipboard, an A4 sheet held under the steel lever clip at its head."""
    BOARD, CLIP = mat("Board", lin(0.45, 0.3, 0.18), 0.6), steel("Clip", (0.8, 0.8, 0.8), 0.28)
    PAPER = mat("Paper", lin(0.95, 0.95, 0.93), 0.7)
    prism(rrect(-0.115, 0.115, -0.32, 0, 0.008, 6), 0, 0.003, BOARD, bevel=0.0008, segs=2)
    plane_up(-0.105, 0.105, -0.314, -0.017, 0.0031, PAPER)
    cube((-0.06, -0.016, 0.003), (0.06, -0.003, 0.0038), CLIP, 0.0004)                    # base plate
    for x in (-0.045, 0.045):
        ball((x, -0.0065, 0.0038), 0.0019, CLIP, 12, (1, 1, 0.5))                           # rivets
    rod((-0.061, -0.012, 0.0058), (0.061, -0.012, 0.0058), 0.0019, CLIP, 16, 0.0004)        # hinge
    prism(thick([(-0.012, 0.0068), (-0.02, 0.0062), (-0.03, 0.0048), (-0.037, 0.0039), (-0.0405, 0.0041)], 0.0009),
          -0.058, 0.058, CLIP, axis="x", bevel=0.0003, segs=1)                                # the jaw on the paper
    prism(thick([(-0.0125, 0.0066), (-0.008, 0.0086), (-0.0045, 0.0106), (-0.0018, 0.0114), (-0.0006, 0.0108)], 0.0009),
          -0.044, 0.044, CLIP, axis="x", bevel=0.0003, segs=1)                                # the lever
    pipe([(-0.02, -0.002, 0.0112), (-0.02, 0.0, 0.0104), (0.02, 0.0, 0.0104), (0.02, -0.002, 0.0112)], 0.0009, CLIP,
         sides=8)                                                                             # wire loop on the lever


@model(0.15, 0.10, 0.20)
def card_standing():
    """A greeting card stood open on a shelf: the front panel square to -Y (its Print on the front), the back panel
    swung out behind it on the fold at the left edge, the board bowing a little."""
    CARD, PRINT = mat("Card", lin(0.95, 0.93, 0.88), 0.7), mat("Print", lin(0.88, 0.84, 0.8), 0.6)
    W, H, Y0, a = 0.15, 0.20, -0.0997, radians(42)
    bow = lambda u: 0.0022 * sin(pi * u)
    sheet(lambda u, v: (-W / 2 + W * u, Y0 + bow(u), H * v), 16, 6, CARD, solid=0.0005)
    sheet(lambda u, v: (-W / 2 + W * u, Y0 - 0.0003 + bow(u), H * v), 16, 6, PRINT)
    n = Vector((-sin(a), cos(a), 0))
    sheet(lambda u, v: tuple(Vector((-W / 2 + W * u * cos(a), Y0 + 0.0006 + W * u * sin(a), H * v)) -
                             n * 0.003 * sin(pi * u)), 16, 6, CARD, solid=0.0005)
    rod((-W / 2 - 0.0001, Y0 + 0.0003, 0), (-W / 2 - 0.0001, Y0 + 0.0003, H), 0.00045, CARD, 8)   # the fold


@model(0.15, 0.08, 0.20)
def photo_frame():
    """A standing photo frame: a rounded wood moulding mitred round the glass, the photo behind it, a hardboard back
    and its fold-out easel leg, the frame leaning back on it."""
    FR, PR = mat("Frame", lin(0.35, 0.22, 0.13), 0.45), mat("Print", lin(0.8, 0.8, 0.8), 0.6)
    GL, BK = mat("Glass", lin(0.9, 0.93, 0.95), 0.08, alpha=0.18), mat("Back", lin(0.3, 0.24, 0.18), 0.8)
    W, H, M, T, tilt = 0.15, 0.20, 0.02, 0.013, -14
    x0, x1, z0, z1 = -W / 2 + M, W / 2 - M, M, H - M
    prof = [(0, 0.0045), (0.0015, 0.0018), (0.004, 0.0004), (0.0065, 0), (0.0145, 0), (0.018, 0.001), (0.0198, 0.003),
            (0.02, 0.005), (0.02, T), (0.005, T), (0.005, 0.0065), (0, 0.0065)]
    k = len(made)
    sweep([(x0, z0), (x0, z1), (x1, z1), (x1, z0)], prof, FR, y0=0, vy=1, closed=True)
    cube((x0 - 0.0045, 0.0066, z0 - 0.0045), (x1 + 0.0045, 0.0076, z1 + 0.0045), GL)
    plane_front(x0 - 0.0045, x1 + 0.0045, z0 - 0.0045, z1 + 0.0045, 0.0078, PR)
    cube((x0 - 0.0045, 0.0079, z0 - 0.0045), (x1 + 0.0045, 0.0105, z1 + 0.0045), BK)
    place(since(k), rx=tilt)
    R = Matrix.Rotation(radians(tilt), 4, "X")
    hinge = R @ Vector((0, 0.0105, 0.125))
    zlow = -T * sin(radians(-tilt))
    foot = Vector((0, hinge.y + (hinge.z - zlow) * 0.31, zlow))
    d = (foot - hinge).normalized()
    up = Vector((0, -d.z, d.y))
    strap([hinge + up * 0.0015, foot + up * 0.0015 + d * 0.0], 0.026, 0.003, BK, up=up)        # the easel leg
    rod(hinge + Vector((-0.012, 0, 0)), hinge + Vector((0.012, 0, 0)), 0.0018, FR, 12)       # its hinge


@model(0.40, 0.28, 0.03)
def condolence_book():
    """A condolence book lying open: hard boards and spine under two page blocks curving down into the gutter, one
    Page print across both pages, a ribbon marker over the foot, and a pen lying on the right page."""
    COV, PAGE = mat("Cover", lin(0.08, 0.08, 0.09), 0.5), mat("Page", lin(0.96, 0.95, 0.92), 0.7)
    PAP, RIB = mat("Paper", lin(0.92, 0.9, 0.85), 0.8), mat("Ribbon", lin(0.45, 0.05, 0.07), 0.5)
    D, Wp, zb = 0.28, 0.186, 0.003
    top = lambda d: zb + 0.0015 + 0.0145 * (1 - exp(-d / 0.011)) - 0.005 * (d / Wp) ** 1.5
    for sx in (-1, 1):
        cube((min(sx * 0.003, sx * 0.2), -D, 0), (max(sx * 0.003, sx * 0.2), 0, zb), COV, 0.001)   # boards
        ds = [0, 0.002, 0.005, 0.01, 0.015, 0.02, 0.03, 0.045, 0.06, 0.08, 0.1, 0.12, 0.14, 0.16, 0.175, Wp]
        prism([(sx * (0.002 + d), top(d)) for d in ds] + [(sx * (0.002 + Wp), zb), (sx * 0.002, zb)],
              -D + 0.005, -0.005, PAP, axis="y")
    cube((-0.006, -D, 0), (0.006, 0, 0.0024), COV, 0.0008)                                         # spine
    for y in (-D + 0.0045, -0.0045):
        rod((-0.004, y, 0.003), (0.004, y, 0.003), 0.0012, RIB, 8)                                  # headbands
    xs = lambda u: -0.188 + 0.376 * u
    sheet(lambda u, v: (xs(u), -D + 0.005 + (D - 0.01) * v, top(max(0.0, abs(xs(u)) - 0.002)) + 0.0002), 128, 4, PAGE)
    rib = [(0.004, -0.03), (0.012, -0.08), (0.03, -0.15), (0.05, -0.22), (0.062, -0.272)]
    strap([(x, y, top(max(0.0, x - 0.002)) + 0.0006) for x, y in rib] + [(0.064, -0.2772, 0.007), (0.066, -0.2792, 0.0015)],
          0.006, 0.0004, RIB)
    parts = pen(mat("Pen", lin(0.05, 0.05, 0.06), 0.3), steel("Metal", (0.82, 0.72, 0.5), 0.3))
    place(parts, (0.045, -0.085, top(0.043) + 0.0056), rz=-28)


@model(0.40, 0.40, 1.00)
def plinth():
    """A gallery plinth: a painted box on a dark recessed base (the shadow gap), a small brass label plate."""
    BODY, PL = mat("Body", lin(0.93, 0.92, 0.9), 0.55), mat("Plate", lin(0.78, 0.6, 0.32), 0.3, 0.35)
    BASE = mat("Base", lin(0.1, 0.1, 0.1), 0.6)
    cube((-0.2, -0.4, 0.035), (0.2, 0, 1.0), BODY, 0.003)
    cube((-0.188, -0.388, 0), (0.188, -0.012, 0.036), BASE, 0.001)
    prism(rrect(-0.06, 0.06, 0.865, 0.905, 0.002, 3), -0.4025, -0.3995, PL, axis="y", bevel=0.0006, segs=2)
    for x in (-0.053, 0.053):
        rod((x, -0.4024, 0.885), (x, -0.4031, 0.885), 0.0018, PL, 12, 0.0003)


@model(1.20, 0.20, 2.20)
def door_frame():
    """A door opening's timber: jamb linings and door stops through the wall, moulded architraves mitred at the head on
    both faces, plinth blocks at their feet, the hinge leaves and the striker left on."""
    FR, MET = mat("Frame", lin(0.9, 0.88, 0.84), 0.5), steel("Metal", (0.72, 0.7, 0.66), 0.35)
    HOLE = mat("Hole", lin(0.05, 0.05, 0.05), 0.8)
    for sx in (-1, 1):
        cube((min(sx * 0.475, sx * 0.5), -0.182, 0), (max(sx * 0.475, sx * 0.5), -0.018, 2.095), FR, 0.002)   # linings
        cube((min(sx * 0.463, sx * 0.475), -0.135, 0), (max(sx * 0.463, sx * 0.475), -0.1, 2.07), FR, 0.002)  # stops
        for y0, y1 in ((-0.2, -0.176), (-0.024, 0.0)):
            cube((min(sx * 0.465, sx * 0.602), y0, 0), (max(sx * 0.465, sx * 0.602), y1, 0.16), FR, 0.003)    # plinths
    cube((-0.5, -0.182, 2.07), (0.5, -0.018, 2.095), FR, 0.002)
    cube((-0.475, -0.135, 2.058), (0.475, -0.1, 2.07), FR, 0.002)
    prof = [(0, 0), (0, 0.012), (0.002, 0.0155), (0.006, 0.0175), (0.012, 0.018), (0.03, 0.018), (0.033, 0.0165),
            (0.036, 0.0165), (0.115, 0.0135), (0.126, 0.012), (0.13, 0.009), (0.13, 0)]
    path = [(-0.47, 0.16), (-0.47, 2.065), (0.47, 2.065), (0.47, 0.16)]
    sweep(path, prof, FR, y0=-0.182, vy=-1)
    sweep(path, prof, FR, y0=-0.018, vy=1)
    for z in (0.22, 1.0, 1.86):                                                   # hinge leaves on the left jamb
        cube((-0.4752, -0.098, z), (-0.4744, -0.07, z + 0.1), MET, 0.0005)
        rod((-0.4745, -0.098, z - 0.002), (-0.4745, -0.098, z + 0.102), 0.0045, MET, 12)
    cube((0.4743, -0.096, 0.98), (0.4752, -0.07, 1.06), MET, 0.0005)              # striker
    cube((0.474, -0.088, 1.005), (0.4745, -0.078, 1.035), HOLE)


@model(0.70, 0.04, 0.12)
def key_rack():
    """A wall key board: a row of cup hooks, most with a ring of keys or a tag hanging, turned a little on the ring."""
    BOARD, MET = mat("Board", lin(0.55, 0.4, 0.25), 0.5), steel("Metal", (0.78, 0.78, 0.76), 0.3)
    TAG, BR = mat("Tag", lin(0.85, 0.2, 0.15), 0.4), mat("Brass", lin(0.8, 0.64, 0.33), 0.32, 0.35)
    PAP = mat("Paper", lin(0.95, 0.94, 0.9), 0.8)
    prism(rrect(-0.35, 0.35, 0, 0.12, 0.006, 4), -0.018, 0, BOARD, axis="y", bevel=0.004, segs=3)
    for x in (-0.33, 0.33):
        rod((x, -0.018, 0.105), (x, -0.0192, 0.105), 0.0035, BR, 16, 0.0005)               # screw caps
    HZ, R = 0.092, 0.0095
    rnd = random.Random(7)
    for i, what in enumerate(("KT", "K", "", "KKT", "T", "K", "KT", "", "KB", "KT", "KK", "")):
        x = -0.297 + 0.054 * i
        rod((x, -0.0178, HZ), (x, -0.0195, HZ), 0.0028, BR, 12)
        pipe(smooth([(x, -0.018, HZ), (x, -0.026, HZ), (x, -0.0305, HZ - 0.0032), (x, -0.0338, HZ - 0.0008),
                     (x, -0.0338, HZ + 0.0045)], 4), 0.0013, BR, sides=8)
        if not what:
            continue
        rr = rnd.uniform(35, 60) * rnd.choice((-1, 1))
        cz = HZ - 0.0045 - R
        torus((x, -0.0305, cz), R, 0.0006, MET, rot=(90, 0, rr), major=32, minor=6)
        n = len(what)
        for j, c in enumerate(what):
            off = (j - (n - 1) / 2) * 0.0035
            loc = (x + off * cos(radians(rr)), -0.0305 - off * sin(radians(rr)) - 0.0012 * j, cz - R + 0.0022)
            rz = rnd.uniform(-35, 35)
            if c == "T":
                place(key_tag(TAG, PAP, 0.045), loc, rx=90, ry=90, rz=rz)
            else:
                place(key_parts(BR if c == "B" or rnd.random() < 0.3 else MET, rnd.randrange(3), L=0.052,
                                cut=tuple(rnd.randrange(1, 5) for _ in range(6))), loc, rx=90, ry=90, rz=rz)


@model(0.20, 0.10, 0.25)
def plunger():
    """An MRT platform emergency stop plunger: the red box on its wall plate, the red mushroom button on a yellow collar
    under a clear flip-up cover hinged at the top, the white label (Print) below."""
    BODY, BTN = mat("Body", lin(0.75, 0.08, 0.06), 0.4), mat("Button", lin(0.85, 0.06, 0.05), 0.3)
    LAB, COL = mat("Label", lin(0.95, 0.95, 0.95), 0.5), mat("Collar", lin(0.95, 0.75, 0.05), 0.4)
    CLR, SC = mat("Cover", lin(0.92, 0.95, 0.97), 0.1, alpha=0.25), steel("Screw", (0.75, 0.75, 0.75))
    prism(rrect(-0.1, 0.1, 0, 0.25, 0.008, 4), -0.01, 0, BODY, axis="y", bevel=0.002)
    prism(rrect(-0.088, 0.088, 0.012, 0.238, 0.012, 4), -0.062, -0.009, BODY, axis="y", bevel=0.006, segs=3)
    for x in (-0.094, 0.094):
        for z in (0.006, 0.244):
            rod((x, -0.0098, z), (x, -0.0115, z), 0.0028, SC, 12, 0.0006)
    k = len(made)
    lathe([(0, 0), (0.04, 0), (0.0405, 0.002), (0.039, 0.006), (0.024, 0.0075), (0.016, 0.0075), (0, 0.0075)], COL, 48)
    lathe([(0, 0.0075), (0.011, 0.0075), (0.011, 0.02), (0.028, 0.021), (0.0305, 0.024), (0.0305, 0.028), (0.026, 0.033),
           (0.016, 0.0355), (0, 0.036)], BTN, 48)
    place(since(k), (0, -0.062, 0.148), rx=90)
    for lo, hi in (((-0.05, -0.1, 0.096), (0.05, -0.098, 0.2)), ((-0.05, -0.098, 0.096), (-0.048, -0.063, 0.2)),
                   ((0.048, -0.098, 0.096), (0.05, -0.063, 0.2)), ((-0.048, -0.098, 0.096), (0.048, -0.063, 0.098)),
                   ((-0.048, -0.098, 0.198), (0.048, -0.063, 0.2))):
        cube(lo, hi, CLR)                                                                  # the clear cover
    cube((-0.012, -0.1015, 0.094), (0.012, -0.0985, 0.1), CLR, 0.0008)                     # its lift tab
    rod((-0.046, -0.066, 0.205), (0.046, -0.066, 0.205), 0.0042, BODY, 16)                # hinge
    for x in (-0.05, 0.05):
        cube((x - 0.004, -0.07, 0.198), (x + 0.004, -0.061, 0.21), BODY, 0.0015)
    plane_front(-0.07, 0.07, 0.03, 0.085, -0.0621, LAB)


@model(1.00, 0.10, 2.00)
def curtain():
    """A lined curtain drawn across on a pole: the pole on two brackets with ball finials, a ring at each pleat, the
    pleated heading, soft folds that loosen toward the floor, a deeper hem at the foot."""
    FAB, RAIL = mat("Fabric", lin(0.55, 0.5, 0.42), 0.85), steel("Rail", (0.7, 0.68, 0.64), 0.35)
    ZR, YR, lam, X0 = 1.972, -0.058, 0.06, -0.42
    rod((-0.47, YR, ZR), (0.47, YR, ZR), 0.0125, RAIL, 24)
    for sx in (-1, 1):
        ball((sx * 0.478, YR, ZR), 0.022, RAIL, 20)
        rod((sx * 0.452, YR, ZR), (sx * 0.46, YR, ZR), 0.015, RAIL, 20)
        x = sx * 0.44
        rod((x, 0, ZR), (x, -0.007, ZR), 0.022, RAIL, 24, 0.002)
        rod((x, -0.007, ZR - 0.004), (x, YR, ZR - 0.004), 0.0055, RAIL, 12)
        torus((x, YR, ZR), 0.0145, 0.0025, RAIL, rot=(0, 90, 0), major=20, minor=6)
    for i in range(15):
        x = X0 + lam * i
        torus((x, YR, ZR - 0.0065), 0.019, 0.0028, RAIL, rot=(0, 90, 0), major=24, minor=6)
        pipe([(x, YR + 0.004, ZR - 0.026), (x, YR + 0.004, ZR - 0.037)], 0.0011, RAIL, sides=6)
    top = 1.935

    def fold(x, z):
        h = max(0.0, min(1.0, (1.85 - z) / 0.6))                       # 0 in the heading, 1 below it
        ph = 2 * pi * (x - X0) / lam + h * (1.2 * sin(2 * pi * x / (lam * 3.1) + 0.9 * z) + 0.6 * sin(2 * pi * x / 0.37 - 0.5 * z))
        a = 0.017 + 0.007 * h * (1 + 0.7 * sin(2 * pi * x / (lam * 2.3) + 1.7 * z))
        return YR + a * cos(ph) + h * 0.008 * sin(2 * pi * x / (lam * 2.7) + 0.8 * z)

    def surf(u, v):
        z = 0.004 + (top - 0.004) * v
        x = X0 + 0.84 * u + (u - 0.5) * 0.09 * (1 - v) ** 1.5           # the foot spreads a little
        return (x, fold(x, z), z)
    sheet(surf, 150, 26, FAB, solid=0.003)
    sheet(lambda u, v: (lambda p: (p[0], p[1] - 0.0028, p[2]))(surf(u, v * 0.035)), 150, 2, FAB, solid=0.003)   # hem


@model(0.32, 0.04, 0.48)
def apron():
    """A bib apron hung on a wall hook by its neck strap: the bib narrowing over curved armholes, the skirt hanging in
    soft folds against the wall, a patch pocket, the waist ties down its sides."""
    CL, ST = mat("Cloth", lin(0.25, 0.32, 0.45), 0.85), mat("Strap", lin(0.2, 0.26, 0.38), 0.8)
    HK = steel("Hook", (0.72, 0.72, 0.7), 0.3)
    prism(rrect(-0.012, 0.012, 0.43, 0.47, 0.004, 3), -0.004, 0, HK, axis="y", bevel=0.001)
    pipe(smooth([(0, -0.003, 0.452), (0, -0.02, 0.452), (0, -0.031, 0.456), (0, -0.036, 0.467)], 4), 0.0022, HK)
    ZB, ZW, ZT = 0.004, 0.27, 0.38
    hw = lambda z: 0.145 if z <= ZW else 0.078 + 0.067 * (1 - (z - ZW) / (ZT - ZW)) ** 1.7
    yc = lambda z: -0.007 - 0.019 * (z / ZT) ** 1.5
    fold = lambda x, z: 0.0055 * max(0.0, 1 - z / ZW) * sin(2 * pi * x / 0.075 + 0.6) if z < ZW else 0.0

    def surf(u, v, dy=0.0):
        z = ZB + (ZT - ZB) * v
        x = hw(z) * (2 * u - 1)
        return (x, yc(z) + fold(x, z) + dy, z)
    sheet(surf, 40, 60, CL, solid=0.0016)
    sheet(lambda u, v: surf(u, v * 0.04, -0.0016), 40, 2, CL, solid=0.0016)                 # hem
    sheet(lambda u, v: (lambda p: (p[0] * 0.6, yc(p[2]) + fold(p[0] * 0.6, p[2]) - 0.0017, p[2]))(
        surf(u, (0.085 + 0.1 * v - ZB) / (ZT - ZB))), 20, 6, CL, solid=0.0012)                   # pocket
    sheet(lambda u, v: (lambda p: (p[0], p[1] - 0.0016, p[2]))(surf(u, 1 - 0.035 * (1 - v))), 40, 2, CL, solid=0.0016)
    for sx in (-1, 1):
        L = [(sx * 0.074, yc(ZT) - 0.0005, ZT - 0.004), (sx * 0.055, -0.028, 0.415), (sx * 0.03, -0.028, 0.443),
             (sx * 0.006, -0.027, 0.4555), (0, -0.026, 0.4565)]
        pts = smooth(L, 5)
        ups = [Vector((0, -1, 0)).lerp(Vector((0, 0, 1)), max(0.0, min(1.0, (p.z - 0.43) / 0.025))).normalized() for p in pts]
        strap(pts, 0.022, 0.0016, ST, up=ups)
        strap(smooth([(sx * 0.145, yc(ZW) - 0.003, ZW + 0.01), (sx * 0.149, -0.012, 0.2), (sx * 0.143, -0.011, 0.12),
                      (sx * 0.147, -0.01, 0.045)], 5), 0.02, 0.0015, ST, up=(0, -1, 0))             # waist ties


def mj_tile(FACE, BACK, up):
    """A mahjong tile lying flat, centred in x and y, z 0..19 mm: its ivory face layer and green back layer, the face on
    top if up. Returns the part."""
    w, l, T = 0.013, 0.017, 0.019
    a = 0.0075 if up else 0.0115
    bm = bmesh.new()
    R = [[bm.verts.new((x, y, z)) for x, y in rrect(-w + i, w - i, -l + i, l - i, 0.0025 - i, 2)]
         for z, i in ((0.0, 0.0012), (0.0012, 0.0), (a, 0.0), (T - 0.0015, 0.0), (T, 0.0015))]
    n = len(R[0])
    for A, B in zip(R, R[1:]):
        for j in range(n):
            bm.faces.new((A[j], A[(j + 1) % n], B[(j + 1) % n], B[j]))
    bm.faces.new(R[0][::-1])
    bm.faces.new(R[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    o = mesh_obj(bm, BACK if up else FACE)
    o.data.materials.append(FACE if up else BACK)
    for f in o.data.polygons:                                       # (indices set before the slots exist are lost)
        f.material_index = 0 if f.center.z < a else 1
    return o


def mj_face(kind, n, INK, RED):
    """The marks on a face-up tile's face (z = 19 mm): dots, bamboo or an honour character."""
    k, z = len(made), 0.0191
    if kind == "dot":
        P = {1: [(0, 0)], 2: [(0, -0.008), (0, 0.008)], 3: [(-0.0065, -0.009), (0, 0), (0.0065, 0.009)],
             4: [(-0.0055, -0.0075), (0.0055, -0.0075), (-0.0055, 0.0075), (0.0055, 0.0075)],
             5: [(-0.0058, -0.0085), (0.0058, -0.0085), (0, 0), (-0.0058, 0.0085), (0.0058, 0.0085)],
             6: [(-0.0055, y) for y in (-0.009, 0, 0.009)] + [(0.0055, y) for y in (-0.009, 0, 0.009)]}[n]
        for i, (x, y) in enumerate(P):
            r = 0.0075 if n == 1 else 0.0032
            rod((x, y, z - 0.0002), (x, y, z + 0.0001), r, RED if n == 1 or (n == 5 and i == 2) else INK, 12)
    elif kind == "bam":
        cols = {2: [0], 3: [-0.004, 0.004], 4: [-0.004, 0.004]}[n]
        for x in cols:
            for y in ((-0.006, 0.006) if n != 3 or x < 0 else (0,)):
                cube((x - 0.0011, y - 0.0048, z - 0.0002), (x + 0.0011, y + 0.0048, z + 0.0001), INK)
    else:
        text(kind, (0, 0, z), 0.019, RED if kind == "中" else INK, rot=(0, 0, 0), font=CJK, extrude=0.00015)
    return since(k)


@model(0.70, 0.70, 0.04)
def mahjong():
    """A mahjong game in play, seen as it lies on the table: each player's rack with thirteen tiles stood on it, the
    walls of face-down tiles (some already drawn), the discards face up in the middle, a teacup in one corner."""
    TILE, BACK = mat("Tile", lin(0.93, 0.9, 0.8), 0.3), mat("Back", lin(0.1, 0.45, 0.3), 0.3)
    RACK, INK = mat("Rack", lin(0.45, 0.1, 0.08), 0.45), mat("Ink", lin(0.1, 0.2, 0.35), 0.4)
    RED, CUP = mat("InkRed", lin(0.75, 0.1, 0.08), 0.4), mat("Cup", lin(0.95, 0.95, 0.93), 0.2)
    TEA = mat("Tea", lin(0.45, 0.28, 0.08), 0.1)
    rnd = random.Random(11)
    C = (0, -0.35, 0)
    faces = [("dot", n) for n in range(1, 7)] + [("bam", n) for n in (2, 3, 4)] + [(c, 0) for c in "中發東南西北"]
    for side, (walls, discards) in enumerate(((12, 9), (9, 7), (15, 11), (7, 6))):
        k = len(made)
        prism([(-0.35, 0), (-0.305, 0), (-0.305, 0.0035), (-0.332, 0.004), (-0.337, 0.026), (-0.342, 0.028),
               (-0.35, 0.027)], -0.21, 0.21, RACK, axis="x", bevel=0.0012, segs=2)
        for i in range(13):
            o = mj_tile(TILE, BACK, True)
            place([o], (-0.156 + 0.026 * i, -0.3102, 0.0254), rx=105)
        for i in range(walls):
            for lvl in range(2 if i < walls - 1 else 1):
                place([mj_tile(TILE, BACK, False)], (-0.221 + 0.026 * i, -0.25, 0.019 * lvl))
        for i in range(discards):
            x, y = -0.065 + 0.026 * (i % 6), -0.19 + 0.0345 * (i // 6)
            kind, n = rnd.choice(faces)
            parts = [mj_tile(TILE, BACK, True)] + mj_face(kind, n, INK, RED)
            place(parts, (x + rnd.uniform(-0.001, 0.001), y, 0), rz=rnd.uniform(-3, 3))
        place(since(k), C, rz=90 * side)
    k = len(made)
    lathe([(0, 0), (0.016, 0), (0.0165, 0.002), (0.015, 0.0045), (0.021, 0.012), (0.026, 0.028), (0.0283, 0.0375),
           (0.0276, 0.038), (0.0255, 0.03), (0.0195, 0.0145), (0, 0.0125)], CUP, 40)
    rod((0, 0, 0.0268), (0, 0, 0.0272), 0.0248, TEA, 32)
    place(since(k), (0.295, -0.055, 0))


@model(0.08, 0.13, 0.01)
def rosary():
    """A rosary put down in a loose double coil: fifty small beads in decades between four larger, the centre medal
    where the loop closes, and the pendant of five beads and the cross lying in the middle."""
    BEAD, MET = mat("Bead", lin(0.36, 0.2, 0.12), 0.35), steel("Metal", (0.8, 0.8, 0.8), 0.28)
    cy, a, b = -0.065, 0.035, 0.058
    path = [Vector((a * (1 + 0.1 * cos(t / 2)) * sin(t), cy + b * (1 + 0.1 * cos(t / 2)) * cos(t), 0))
            for t in [4 * pi * i / 400 for i in range(401)]]
    L = sum((q - p).length for p, q in zip(path, path[1:]))
    pts = resample(path, L / 55)[:55]
    zs = stack(pts, 0.0055, 0.0026, 0.0045, slope=0.5)
    big = [i > 0 and (i - 1) % 11 == 10 for i in range(55)]
    zs = [max(z, 0.0033) if g else z for z, g in zip(zs, big)]
    for i in range(1, 55):
        ball((pts[i].x, pts[i].y, zs[i]), 0.0034 if big[i] else 0.0025, BEAD, 12)
    ring = [(p.x, p.y, z) for p, z in zip(pts, zs)]
    ring[0] = (pts[0].x, pts[0].y, 0.0016)
    pipe(ring, 0.00045, MET, closed=True, sides=6)
    m0 = Vector((pts[0].x, pts[0].y, 0))
    prism(ellipse(m0.x, m0.y - 0.002, 0.0055, 0.0072, 24), 0.0002, 0.0017, MET, bevel=0.0004, segs=1)   # the medal
    yb = [m0.y - 0.0115 - 0.0085 * j for j in range(5)]
    pipe([(m0.x, m0.y - 0.008, 0.0012)] + [(m0.x, y, 0.0028) for y in yb] + [(m0.x, yb[-1] - 0.0065, 0.0012)], 0.00045,
         MET, sides=6)
    for j, y in enumerate(yb):
        ball((m0.x, y, 0.0034 if j in (0, 4) else 0.0026), 0.0034 if j in (0, 4) else 0.0025, BEAD, 12)
    y0 = yb[-1] - 0.0065
    torus((m0.x, y0, 0.0009), 0.0013, 0.0004, MET, major=12, minor=4)
    prism(rrect(m0.x - 0.0018, m0.x + 0.0018, y0 - 0.034, y0 - 0.002, 0.0006, 2), 0, 0.0019, MET, bevel=0.0005, segs=1)
    prism(rrect(m0.x - 0.0115, m0.x + 0.0115, y0 - 0.0125, y0 - 0.0089, 0.0006, 2), 0, 0.0019, MET, bevel=0.0005, segs=1)


def pod(m, rnd, L=None):
    """One boiled peanut in its shell, along +Z from 0: two lobes and a waist, a little uneven."""
    L = L or rnd.uniform(0.026, 0.034)
    R = rnd.uniform(0.0056, 0.0068)
    prof = [(0, 0)]
    for i in range(1, 12):
        t = i / 12
        r = R * sqrt(max(0.0, 1 - (2 * t - 1) ** 2)) ** 0.8 * (1 - 0.24 * exp(-((t - 0.52) / 0.1) ** 2))
        prof.append((r * rnd.uniform(0.96, 1.04), L * t))
    return lathe(prof + [(0, L)], m, 10)


@model(0.30, 0.20, 0.06)
def peanut_cups():
    """Three pleated paper cups heaped with boiled peanuts on an oval fluted paper plate, a few loose on the plate."""
    PAP, NUT = mat("Paper", lin(0.95, 0.94, 0.9), 0.8), mat("Peanut", lin(0.66, 0.5, 0.33), 0.6)
    rnd = random.Random(3)

    def oval(ax, ay, z, fl=0.0, n=128):
        return [(ax * cos(t) * (1 + fl * sin(48 * t)), -0.1 + ay * sin(t) * (1 + fl * sin(48 * t)), z)
                for t in [2 * pi * i / n for i in range(n)]]
    loft([oval(0.118, 0.068, 0.0), oval(0.123, 0.073, 0.0012), oval(0.134, 0.084, 0.0055, 0.008),
          oval(0.144, 0.094, 0.0105, 0.012), oval(0.1485, 0.0985, 0.012, 0.012), oval(0.1495, 0.0995, 0.011, 0.01)],
         PAP, cap1=False, solid=0.0008)
    tri = lambda x: 2 * abs(x / (2 * pi) - round(x / (2 * pi)))                            # 0..1 triangle wave
    for cx, cy in ((-0.084, -0.106), (0.0, -0.091), (0.084, -0.107)):
        ring = lambda r, z: [(cx + r * (1 + 0.028 * tri(28 * t)) * cos(t), cy + r * (1 + 0.028 * tri(28 * t)) * sin(t), z)
                             for t in [2 * pi * i / 112 for i in range(112)]]
        loft([ring(0.026, 0.0015), ring(0.0272, 0.003), ring(0.031, 0.016), ring(0.0345, 0.031), ring(0.0368, 0.0445),
              ring(0.0372, 0.0458)], PAP, cap1=False, solid=0.0005)
        lathe([(0, 0.049), (0.016, 0.0478), (0.03, 0.0438), (0.035, 0.041), (0.035, 0.036), (0, 0.036)], NUT, 32,
              at=(cx, cy, 0))
        for j in range(14):
            rho, th = 0.027 * sqrt(rnd.random()), rnd.uniform(0, 2 * pi)
            z = 0.0495 - 0.009 * (rho / 0.03) ** 2
            place([pod(NUT, rnd)], (cx + rho * cos(th), cy + rho * sin(th), z), rz=rnd.uniform(0, 360),
                  ry=90 + rnd.uniform(-20, 20), rx=rnd.uniform(-25, 25))
    for x, y, a in ((-0.12, -0.05, 30), (0.115, -0.152, -60), (0.05, -0.165, 10), (-0.04, -0.163, 80)):
        k = len(made)
        pod(NUT, rnd)
        place(since(k), (x, y, 0.0072), rz=a, ry=90)


@model(0.40, 0.12, 0.08)
def blanket_folded():
    """A hand-knitted lap blanket, folded long and put over a chair arm: thick and soft over the arm's top, hanging a
    little down both sides (further on the front) with loose folds and an uneven hem, the knit's ribs running down."""
    KN = mat("Knit", lin(0.62, 0.38, 0.3), 0.9)
    sec = smooth([(-0.106, 0.003), (-0.1045, 0.03), (-0.101, 0.048), (-0.093, 0.06), (-0.08, 0.0665), (-0.058, 0.0682),
                  (-0.037, 0.0665), (-0.024, 0.06), (-0.0165, 0.048), (-0.0125, 0.03), (-0.0105, 0.013)], 6)
    sec = resample([(p.x, p.y, 0) for p in sec], 0.0062)
    nv = len(sec) - 1
    nrm = []
    for i in range(nv + 1):
        t = (sec[min(i + 1, nv)] - sec[max(i - 1, 0)]).normalized()
        nrm.append(Vector((-t.y, t.x)))                                                   # outward from the arm

    def surf(u, v):
        x = -0.2 + 0.4 * u
        i = min(nv, int(round(v * nv)))
        P, N = sec[i], nrm[i]
        hang = max(0.0, 1 - P.y / 0.05)
        d = 0.0004 * sin(2 * pi * x / 0.009)                                                # the knit's columns
        d += 0.0018 * sin(2 * pi * x / 0.071 + 9 * v) * sin(2 * pi * x / 0.13 + 2) + 0.001 * sin(23 * v + 40 * x)
        d += hang ** 1.5 * 0.0045 * sin(2 * pi * x / 0.12 + (0.7 if i < nv / 2 else 2.1) + 0.8 * sin(9 * x))
        z = P.y + hang ** 2 * (0.005 * sin(2 * pi * x / 0.17 + 1) + 0.003 * sin(2 * pi * x / 0.06) + 0.008 * (x + 0.2))
        return (x, P.x + N.x * d + 0.004 * sin(2 * pi * x / 0.35 + 0.5), z + N.y * d)
    sheet(surf, 180, nv, KN, solid=0.012)


@model(0.12, 0.22, 0.03)
def glove():
    """A used latex glove dropped flat: its two layers pressed together, the fingers a little splayed, the cuff rolled at
    its mouth, a crease lifted across the palm and the index finger curled up off the table."""
    LX = mat("Latex", lin(0.92, 0.88, 0.76), 0.35)
    mb = bpy.data.metaballs.new("glove")
    mb.resolution = mb.render_resolution = 0.002
    ob = bpy.data.objects.new("glove", mb)
    bpy.context.collection.objects.link(ob)

    def cap(p0, p1, r):
        p0, p1 = Vector((*p0, 0)), Vector((*p1, 0))
        e = mb.elements.new(type="CAPSULE")
        e.co, e.radius, e.size_x = (p0 + p1) / 2, r, (p1 - p0).length / 2
        e.rotation = Vector((1, 0, 0)).rotation_difference((p1 - p0).normalized())
    for x in (-0.022, 0.0, 0.022):
        cap((x, -0.165), (x * 1.15, -0.09), 0.021)                                  # palm
        cap((x * 0.8, -0.218), (x * 0.85, -0.17), 0.019)                             # cuff
    fingers = (((-0.027, -0.086), -9, 0.068), ((-0.008, -0.082), -2, 0.076), ((0.011, -0.084), 6, 0.071),
               ((0.029, -0.092), 15, 0.056))
    tips = []
    for (x, y), a, l in fingers:
        tip = (x + l * sin(radians(a)), y + l * cos(radians(a)))
        cap((x, y), tip, 0.0092)
        tips.append(((x, y), tip))
    cap((-0.03, -0.142), (-0.066, -0.103), 0.0105)                                   # thumb
    cap((-0.018, -0.165), (-0.036, -0.13), 0.016)
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(ob)
    (kx, ky), (tx, ty) = tips[0]
    for v in me.vertices:
        p = v.co
        z = 0.0032 * tanh(p.z / 0.0032)
        z = z * 0.45 if z < 0 else z + 0.0011 * noise.noise(p * 140)
        q = Vector((p.x + 0.05, p.y + 0.108))                                       # a crease across the palm
        dirn = Vector((0.095, -0.03)).normalized()
        along = q.dot(dirn)
        d = abs(q.x * dirn.y - q.y * dirn.x)
        z += 0.0155 * exp(-(d / 0.01) ** 2) * max(0.0, min(1.0, along / 0.02, (0.1 - along) / 0.02))
        ax, ay = tx - kx, ty - ky
        f = ((p.x - kx) * ax + (p.y - ky) * ay) / (ax * ax + ay * ay)
        dperp = abs((p.x - kx) * ay - (p.y - ky) * ax) / sqrt(ax * ax + ay * ay)
        z += 0.022 * max(0.0, min(1.0, f)) ** 2 * max(0.0, min(1.0, (0.0125 - dperp) / 0.004))   # index curls up
        if p.y < -0.2 and p.z > 0:
            z += 0.0035 * (-0.2 - p.y) / 0.02                                        # the cuff's mouth
        v.co = (p.x, p.y, z + 0.0016)
    o = bpy.data.objects.new("p", me)
    bpy.context.collection.objects.link(o)
    o.modifiers.new("s", "SUBSURF").levels = 1
    keep(o, LX)
    pipe([(0.037 * cos(t), -0.2195, 0.0034 + 0.0042 * sin(t)) for t in [2 * pi * i / 40 for i in range(40)]], 0.0014, LX,
         closed=True, sides=8)                                                       # the rolled bead


@model(0.32, 0.26, 0.08)
def cardigan():
    """A knitted cardigan folded square: the soft rounded block of it, the fronts meeting down the middle in a buttoned
    band, the V of the neck edged in rib, the rib hem across the front, five buttons."""
    KN, BT = mat("Knit", lin(0.55, 0.12, 0.14), 0.9), mat("Button", lin(0.85, 0.8, 0.7), 0.3)
    W, D, H, r = 0.32, 0.26, 0.068, 0.026
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=26, use_grid_fill=True)
    inner = Vector((W / 2 - r, D / 2 - r, H / 2 - r))
    for v in bm.verts:
        P = Vector((v.co.x * W, v.co.y * D, v.co.z * H))
        q = Vector((max(-inner.x, min(inner.x, P.x)), max(-inner.y, min(inner.y, P.y)), max(-inner.z, min(inner.z, P.z))))
        n = P - q
        P = q + (n.normalized() * r if n.length > 1e-9 else n)
        P.z += H / 2
        if P.z > 0.01:
            P.z += 0.007 * (1 - (2 * P.x / W) ** 2) * (1 - (2 * P.y / D) ** 2) * min(1.0, P.z / H)
            P.z += 0.0012 * noise.noise(P * 30) + 0.0005 * noise.noise(P * 160)
        P.z = max(P.z * (0.3 if P.z < 0.004 else 1.0), 0.0)
        v.co = (P.x, P.y - D / 2, P.z)
    body = mesh_obj(bm, KN)
    T = bvh([body])
    def on(x, y, lift=0.0):
        hit = T.ray_cast(Vector((x, y, 0.3)), Vector((0, 0, -1)))
        return hit[0] + hit[1] * lift, hit[1]
    def band(xy, w, t):
        pts, ups = zip(*[on(x, y, t / 2) for x, y in xy])
        strap(list(pts), w, t, KN, up=list(ups))
    band([(0, -0.116 - 0.0136 * i) for i in range(9)], 0.026, 0.003)                      # button band
    band([(-0.075 + 0.075 * i / 8, -0.008 - 0.103 * i / 8) for i in range(9)] +
         [(0.075 * i / 8, -0.111 + 0.103 * i / 8) for i in range(1, 9)], 0.019, 0.0032)    # V-neck rib
    def rib(u, v):                                                                         # the hem rib
        x, y = -0.142 + 0.284 * u, -0.2555 + 0.021 * v
        c, n = on(x, y, 0.0015 + 0.0011 * (0.5 + 0.5 * cos(2 * pi * x / 0.0055)))
        return tuple(c)
    sheet(rib, 214, 3, KN, solid=0.002)
    for y in (-0.119, -0.145, -0.171, -0.197, -0.223):
        c, n = on(0.0, y, 0.0035)
        k = len(made)
        rod((0, 0, -0.0012), (0, 0, 0.0012), 0.0066, BT, 20, 0.0008)
        dots([((sx * 0.0016, sy * 0.0016, 0.00125), (0, 0, 1), (1, 0, 0)) for sx in (-1, 1) for sy in (-1, 1)], 0.0007, KN)
        xform(since(k), Matrix.Translation(c) @ n.to_track_quat("Z", "Y").to_matrix().to_4x4())


def curve(keys):
    """A smooth function through (t, value) keys."""
    def f(t):
        for (t0, a), (t1, b) in zip(keys, keys[1:]):
            if t <= t1:
                u = max(0.0, (t - t0) / (t1 - t0))
                return a + (b - a) * u * u * (3 - 2 * u)
        return keys[-1][1]
    return f


def section(cx, y, w, zb, zt, n=48, p=2.8, tp=0.0):
    """A shoe's cross-section at y: a superellipse w either side of cx, from zb to zt, narrowing by tp toward its top."""
    pts = []
    for i in range(n):
        a = 2 * pi * i / n
        c, s_ = cos(a), sin(a)
        h = 0.5 + 0.5 * copysign(abs(s_) ** (2 / p), s_)
        pts.append((cx + w * (1 - tp * h) * copysign(abs(c) ** (2 / p), c), y, zb + (zt - zb) * h))
    return pts


def ends(t, w, h=None, a=0.08, b=0.13):
    """Round a half-width (and a height above the sole) off at the heel (t = 0) and the toe (t = 1)."""
    k = 1.0
    if t < a:
        k = sqrt(max(0.0, 1 - (1 - t / a) ** 2))
    if t > 1 - b:
        k = sqrt(max(0.0, 1 - ((t - 1 + b) / b) ** 2))
    return max(0.0025, w * k)


def footwear(L, W, TOP, BASE, BOT, P, TP, M, SOLE, LIN, cuts, n=48, st=46):
    """One shoe, heel at y = 0, toe to -L: the upper lofted from sections (W half-width, TOP and BASE heights, P their
    squareness, TP their narrowing to the top), its toe rounding down to the sole, the sole lofted under it (BOT its
    underside). cuts: (t0, t1, half-width(t), bottom(t), top(t, upper's top)) cutters taken out of the upper (their
    faces Lining). Returns (upper, sole, the centre line x(t), the upper's top(t))."""
    ts = [0.002 + 0.996 * (0.5 - 0.5 * cos(pi * i / st)) for i in range(st + 1)]
    cxf = lambda t: 0.005 * sin(pi * t)
    ztop = lambda t: max(BASE(t) + 0.004, BASE(t) + (TOP(t) - BASE(t)) *
                         (sqrt(max(0.0, 1 - ((t - 0.86) / 0.14) ** 2)) ** 0.7 if t > 0.86 else 1.0))
    upper = loft([section(cxf(t), -L * t, ends(t, W(t)), BASE(t), ztop(t), n, P(t), TP(t)) for t in ts], M)
    for t0, t1, wf, zbf, ztf in cuts:
        cut(upper, cutter(loft([section(cxf(t), -L * t, wf(t), zbf(t), ztf(t, ztop(t)), n, P(t), TP(t))
                                for t in [t0 + (t1 - t0) * i / 24 for i in range(25)]], LIN)))
    bake(upper)
    sole = loft([section(cxf(t), -L * t * 1.012 + 0.003, ends(t, W(t) + 0.0055, a=0.06, b=0.1), BOT(t),
                         BASE(t) + 0.002, n, 6.0) for t in ts], SOLE)
    return upper, sole, cxf, ztop


@model(0.30, 0.32, 0.16)
def boots():
    """A pair of black leather work boots stood side by side, toes to the front: the six-inch shaft open at the top with
    a padded collar, laces criss-crossed up the instep through metal eyelets and tied, a stitched toe cap, the welted lug
    sole with its heel."""
    LE, SO = mat("Leather", lin(0.06, 0.055, 0.05), 0.45), mat("Sole", lin(0.04, 0.04, 0.04), 0.7)
    LA, MET = mat("Lace", lin(0.12, 0.1, 0.08), 0.7), steel("Metal", (0.6, 0.58, 0.55), 0.35)
    LIN = mat("Lining", lin(0.25, 0.2, 0.16), 0.8)
    L = 0.3
    W = curve([(0, 0.031), (0.12, 0.037), (0.3, 0.0385), (0.5, 0.043), (0.7, 0.0495), (0.82, 0.05), (0.92, 0.045), (1, 0.04)])
    TOP = curve([(0, 0.157), (0.36, 0.157), (0.43, 0.141), (0.52, 0.112), (0.62, 0.088), (0.72, 0.077), (0.84, 0.07),
                 (1, 0.064)])
    BASE = curve([(0, 0.032), (0.22, 0.032), (0.32, 0.017), (0.88, 0.016), (1, 0.021)])
    BOT = curve([(0, 0.0), (0.22, 0.0), (0.25, 0.007), (0.4, 0.007), (0.5, 0.0), (0.9, 0.0), (1, 0.007)])
    P = curve([(0, 3.6), (0.34, 3.6), (0.55, 2.6), (1, 2.5)])
    TP = curve([(0, 0.1), (0.34, 0.12), (0.55, 0.32), (1, 0.3)])
    tc, hl = 0.19, 0.165
    hole = lambda t: max(0.004, (ends(t, W(t)) - 0.0075) * sqrt(max(0.0, 1 - ((t - tc) / hl) ** 2)) ** 0.5)
    k = len(made)
    upper, sole, cxf, ztop = footwear(L, W, TOP, BASE, BOT, P, TP, LE, SO, LIN,
                                      [(tc - hl + 0.006, tc + hl - 0.006, hole, lambda t: 0.05, lambda t, z: 0.3)])
    T = bvh([upper])
    def on(x, y, lift=0.0):
        hit = T.ray_cast(Vector((x, y, 0.4)), Vector((0, 0, -1)))
        return (hit[0] + hit[1] * lift, hit[1]) if hit[0] else (Vector((x, y, 0.1)), Vector((0, 0, 1)))
    rows = [0.405, 0.445, 0.485, 0.525, 0.565, 0.605]
    eye = {}
    for t in rows:
        for sx in (-1, 1):
            c, n = on(0.005 * sin(pi * t) + sx * 0.0135, -L * t, 0.0004)
            eye[t, sx] = (c, n)
            torus(tuple(c), 0.0029, 0.0008, MET, rot=tuple(degrees(a) for a in n.to_track_quat("Z", "Y").to_euler()),
                  major=14, minor=5)
    lace = lambda a, b: pipe([tuple(a[0] + a[1] * 0.0012), tuple((a[0] + b[0]) / 2 + (a[1] + b[1]) * 0.0022),
                              tuple(b[0] + b[1] * 0.0012)], 0.0013, LA, sides=6)
    lace(eye[rows[-1], -1], eye[rows[-1], 1])
    for t0, t1 in zip(rows[1:][::-1], rows[:-1][::-1]):
        lace(eye[t0, -1], eye[t1, 1])
        lace(eye[t0, 1], eye[t1, -1])
    c, n = eye[rows[0], -1][0].lerp(eye[rows[0], 1][0], 0.5), eye[rows[0], 1][1]
    up = n.cross(Vector((1, 0, 0))).normalized()
    for sx in (-1, 1):                                                         # the bow: two loops and two ends
        pipe(smooth([c, c + Vector((sx * 0.014, 0, 0)) + up * 0.006 + n * 0.004, c + Vector((sx * 0.026, 0, 0)) + n * 0.003,
                     c + Vector((sx * 0.014, 0, 0)) - up * 0.004 + n * 0.003, c], 4), 0.0013, LA, sides=6)
        pipe(smooth([c, c + Vector((sx * 0.01, -0.004, 0)) - up * 0.012 + n * 0.002,
                     c + Vector((sx * 0.024, -0.006, -0.03))], 4), 0.0013, LA, sides=6)
    ball(tuple(c + n * 0.002), 0.0028, LA, 10)
    ring = section(cxf(0.8), -L * 0.8, ends(0.8, W(0.8)), BASE(0.8), ztop(0.8), 48, P(0.8), TP(0.8))
    seam = [Vector(p) for p in ring if p[2] > BASE(0.8) + 0.004]
    seam.sort(key=lambda p: atan2(p.z - BASE(0.8), p.x))
    pipe([tuple(p + (p - Vector((0.005 * sin(pi * 0.8), -L * 0.8, BASE(0.8)))).normalized() * 0.0006) for p in seam],
         0.0011, LE, sides=6)                                                            # toe cap seam
    rim = []
    for i in range(48):                                                                  # padded collar round the hole
        a = 2 * pi * i / 48
        t = tc + (hl - 0.004) * cos(a)
        x = cxf(t) + (hole(t) + 0.0045) * (1 if sin(a) >= 0 else -1) * abs(sin(a)) ** 0.35
        c, nrm = on(x, -L * t)
        rim.append((x, -L * t, c.z + 0.002))
    pipe(rim, 0.005, LE, closed=True, sides=10)
    strap([(0, 0.0005, 0.112), (0, 0.0005, 0.155)], 0.016, 0.002, LE, up=(0, 1, 0))       # heel pull tab, sewn flat
    parts = since(k)
    place(parts, (-0.079, 0.0, 0.0), rz=-4)
    other = mirror_copy(parts)
    xform(other, Matrix.Translation((0, -0.012, 0)))


@model(0.26, 0.28, 0.10)
def shoes():
    """A pair of black leather ballet flats, kicked off: one stands, the other has tipped over on its side beside it.
    Each a soft low upper with a little bow at the vamp, the thin sole with a small heel."""
    LE, SO = mat("Leather", lin(0.05, 0.045, 0.045), 0.35), mat("Sole", lin(0.12, 0.09, 0.07), 0.6)
    LIN = mat("Lining", lin(0.55, 0.45, 0.38), 0.7)
    L = 0.245
    W = curve([(0, 0.027), (0.15, 0.031), (0.35, 0.032), (0.6, 0.038), (0.72, 0.041), (0.85, 0.039), (0.95, 0.033),
               (1, 0.027)])
    TOP = curve([(0, 0.056), (0.3, 0.054), (0.6, 0.055), (0.75, 0.051), (0.9, 0.044), (1, 0.034)])
    BASE = curve([(0, 0.014), (0.2, 0.014), (0.3, 0.008), (1, 0.007)])
    BOT = curve([(0, 0.0), (0.19, 0.0), (0.21, 0.004), (0.45, 0.004), (0.55, 0.0), (1, 0.0)])
    LINE = curve([(0, 0.05), (0.12, 0.045), (0.3, 0.034), (0.5, 0.034), (0.62, 0.042)])
    P, TP = (lambda t: 2.6), (lambda t: 0.3)
    k = len(made)
    upper, sole, cxf, ztop = footwear(
        L, W, TOP, BASE, BOT, P, TP, LE, SO, LIN,
        [(-0.05, 0.64, lambda t: 0.08 * (sqrt(max(0.0, 1 - ((t - 0.55) / 0.095) ** 2)) if t > 0.55 else 1.0) + 0.004,
          LINE, lambda t, z: 0.2),
         (0.025, 0.93, lambda t: ends(t, W(t), a=0.08, b=0.13) - 0.0032, lambda t: BASE(t) + 0.0035,
          lambda t, z: 0.2 if t < 0.6 else z - 0.0035)])
    T = bvh([upper])
    hit = T.ray_cast(Vector((cxf(0.665), -L * 0.665, 0.3)), Vector((0, 0, -1)))
    c, n = hit[0], hit[1]
    for sx in (-1, 1):                                                                # the bow
        pipe(smooth([c + n * 0.002, c + n * 0.004 + Vector((sx * 0.009, 0.003, 0)), c + n * 0.003 + Vector((sx * 0.013, 0, 0)),
                     c + n * 0.004 + Vector((sx * 0.009, -0.003, 0)), c + n * 0.002], 4), 0.0016, LE, sides=8)
    ball(tuple(c + n * 0.0028), 0.0026, LE, 10)
    parts = since(k)
    place(parts, (-0.062, 0.0, 0.0), rz=-5)
    other = mirror_copy(parts)
    xform(other, Matrix.Translation((0.062, 0, 0)) @ Matrix.Rotation(radians(78), 4, "Y") @ Matrix.Translation((-0.062, 0, 0)))
    bpy.context.view_layer.update()
    zmin = min((o.matrix_world @ v.co).z for o in other for v in o.data.vertices)
    xform(other, Matrix.Translation((0.024, -0.022, -zmin)) @ Matrix.Rotation(radians(-14), 4, "Z"))


# ---------------------------------------------------------------- build
for key, fn, dims in MODELS:
    name = f"lsw_{key}"
    if ONLY and key not in ONLY and name not in ONLY:
        continue
    reset()
    fn()
    save(name, dims)
