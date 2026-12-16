"""Structures: Singapore HDB void decks and corridors, multi-storey car parks, an underground MRT platform, a
columbarium. Columns, a columbarium niche bay, a platform screen door bay, a letterbox bank, the void-deck chess table,
a hawker table and stool, two benches, a bollard, a car-park height bar, a traffic mirror, a kerb, a handrail, a grille
gate, lift doors, a hose reel, a litter bin, a rat bait station.
Metres; back on the wall at y = 0, front facing -Y, bottom at z = 0, centred on x = 0 (free-standing round things too,
spanning y in [-D, 0]). Material names are the slots the game recolours. One glTF per model in OUT_DIR/lsw_<name>/.
Run: blender -b --factory-startup --python tools/blender/structures.py -- <OUT_DIR> [name,name,...]"""
import bpy, bmesh, sys, os
from math import radians, sin, cos, pi, sqrt, floor
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import reset, mat, cube, keep, made, export

args = sys.argv[sys.argv.index("--") + 1:]
OUT = args[0]
ONLY = set(args[1].split(",")) if len(args) > 1 and args[1] else None
lin = lambda *c: tuple(v ** 2.2 for v in c)   # picked as sRGB; glTF base colours are linear
MODELS = {}


def model(f):
    MODELS[f.__name__] = f
    return f


# ---- parts ---------------------------------------------------------------------------------------------------------
def bev(o, w, s=2):
    m = o.modifiers.new("b", "BEVEL")
    m.width, m.segments, m.limit_method = w, s, "ANGLE"
    return o


def box(x0, x1, y0, y1, z0, z1, m, b=0.0, s=2):
    o = cube((x0, y0, z0), (x1, y1, z1), m)
    return bev(o, b, s) if b else o


def mesh_obj(bm, m, b=0.0, s=2):
    me = bpy.data.meshes.new("p")
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new("p", me)
    bpy.context.collection.objects.link(o)
    return keep(o, m, b, s)


def cyl(r, z0, z1, m, at=(0, 0), verts=32, r2=None, b=0.0, s=2, fill="NGON"):
    """Upright cylinder (or a cone, r at the foot, r2 at the top) at at = (x, y)."""
    loc = (at[0], at[1], (z0 + z1) / 2)
    if r2 is None:
        bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=z1 - z0, location=loc, end_fill_type=fill)
    else:
        bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r, radius2=r2, depth=z1 - z0, location=loc,
                                        end_fill_type=fill)
    return keep(bpy.context.object, m, b, s)


def ycyl(r, y0, y1, at, m, verts=32, r_front=None, b=0.0, s=2):
    """Cylinder facing -Y from y0 (front) to y1 (back) at at = (x, z); a cone if r_front (r is then the back's)."""
    loc, rot = (at[0], (y0 + y1) / 2, at[1]), (radians(90), 0, 0)
    if r_front is None:
        bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=y1 - y0, location=loc, rotation=rot)
    else:
        bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r, radius2=r_front, depth=y1 - y0, location=loc,
                                        rotation=rot)
    return keep(bpy.context.object, m, b, s)


def tube(p0, p1, r, m, verts=16, b=0.0, s=2):
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=d.length, location=(p0 + p1) / 2)
    o = bpy.context.object
    o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    return keep(o, m, b, s)


ROT = {"z": (0, 0, 0), "y": (radians(90), 0, 0), "x": (radians(90), 0, radians(90))}


def ring(R, r, at, m, axis="y", major=32, minor=8, stretch=1.0):
    """A torus round the given axis; stretch elongates it upward (or along Y for an upright axis)."""
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=major, minor_segments=minor,
                                     location=at, rotation=ROT[axis])
    o = bpy.context.object
    o.scale = (1, stretch, 1)
    return keep(o, m)


def prism(pts, a0, a1, m, b=0.0, axis="z", s=2):
    """A 2D outline extruded from a0 to a1 along axis; pts are (x, y) for z, (y, z) for x, (x, z) for y."""
    P = {"z": lambda u, v, w: (u, v, w), "x": lambda u, v, w: (w, u, v), "y": lambda u, v, w: (u, w, v)}[axis]
    bm = bmesh.new()
    lo = [bm.verts.new(P(u, v, a0)) for u, v in pts]
    hi = [bm.verts.new(P(u, v, a1)) for u, v in pts]
    bm.faces.new(lo)
    bm.faces.new(hi)
    for i in range(len(pts)):
        j = (i + 1) % len(pts)
        bm.faces.new((lo[i], lo[j], hi[j], hi[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return mesh_obj(bm, m, b, s)


def rrect(w, d, r, cx=0.0, cy=0.0, n=6):
    """Outline of a w x d rectangle with corners rounded r, centred on (cx, cy)."""
    pts = []
    for qx, qy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        ox, oy = cx + qx * (w / 2 - r), cy + qy * (d / 2 - r)
        pts += [(ox + r * cos(radians(a0 + 90 * k / n)), oy + r * sin(radians(a0 + 90 * k / n))) for k in range(n + 1)]
    return pts


def dome(r, z, h, m, at=(0, 0), segs=32):
    """The top half of a sphere of radius r, squashed to h high, its base at z."""
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segs, ring_count=segs // 2, radius=r, location=(at[0], at[1], z))
    o = bpy.context.object
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -1e-5], context="VERTS")
    bm.to_mesh(o.data)
    bm.free()
    o.scale.z = h / r
    return keep(o, m)


def cap(a, h, at, y0, m, rings=10, segs=64):
    """A spherical cap (a convex mirror): base radius a on the plane y = y0, bulging h toward -Y, at at = (x, z)."""
    R = (a * a + h * h) / (2 * h)
    bm = bmesh.new()
    apex, prev = bm.verts.new((at[0], y0 - h, at[1])), None
    for i in range(1, rings + 1):
        r = a * i / rings
        dy = sqrt(R * R - r * r) - (R - h)
        cur = [bm.verts.new((at[0] + r * cos(2 * pi * k / segs), y0 - dy, at[1] + r * sin(2 * pi * k / segs)))
               for k in range(segs)]
        for k in range(segs):
            k2 = (k + 1) % segs
            bm.faces.new((apex, cur[k], cur[k2]) if prev is None else (prev[k], cur[k], cur[k2], prev[k2]))
        prev = cur
    bm.faces.new(prev)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return mesh_obj(bm, m)


def lathe(prof, at, m, steps=48):
    """Spin an (r, z) profile, axis to axis, round the vertical through at = (x, y)."""
    bm = bmesh.new()
    vs = [bm.verts.new((r, 0, z)) for r, z in prof]
    es = [bm.edges.new((vs[i], vs[i + 1])) for i in range(len(vs) - 1)]
    bmesh.ops.spin(bm, geom=vs + es, angle=2 * pi, steps=steps, axis=(0, 0, 1), cent=(0, 0, 0))
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-6)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bmesh.ops.translate(bm, verts=bm.verts[:], vec=(at[0], at[1], 0))
    return mesh_obj(bm, m)


def perforated(x0, x1, y0, y1, z, t, m, pitch, hole, margin):
    """A sheet t thick, its top at z, punched with square holes on a pitch, a solid margin round them."""
    def lines(a0, a1):
        n = int((a1 - a0 - 2 * margin + pitch - hole) / pitch)
        s0 = (a0 + a1 - (n * pitch - (pitch - hole))) / 2
        return [a0] + [v for i in range(n) for v in (s0 + i * pitch, s0 + i * pitch + hole)] + [a1]
    xs, ys = lines(x0, x1), lines(y0, y1)
    bm = bmesh.new()
    V = [[bm.verts.new((x, y, z)) for x in xs] for y in ys]
    for j in range(len(ys) - 1):
        for i in range(len(xs) - 1):
            if i % 2 and j % 2:
                continue                                   # a hole
            bm.faces.new((V[j][i], V[j][i + 1], V[j + 1][i + 1], V[j + 1][i]))
    o = mesh_obj(bm, m)
    sd = o.modifiers.new("s", "SOLIDIFY")
    sd.thickness, sd.offset = t, -1
    return o


def plane(x0, x1, z0, z1, y, m):
    """A face for an image (Screen/Print): facing -Y, UVs 0..1, u along +X, v up."""
    bpy.ops.mesh.primitive_plane_add(size=1, location=((x0 + x1) / 2, y, (z0 + z1) / 2), rotation=(radians(90), 0, 0))
    o = bpy.context.object
    o.scale = (x1 - x0, z1 - z0, 1)
    return keep(o, m)


def cutter(o):
    """Take a part out of the model and use it to cut: a boolean tool, not exported."""
    made.remove(o)
    o.hide_render, o.display_type = True, "WIRE"
    return o


def cut(o, c):
    md = o.modifiers.new("cut", "BOOLEAN")
    md.operation, md.object, md.solver = "DIFFERENCE", c, "EXACT"
    md.material_mode = "TRANSFER"                     # the cut's faces take the cutter's material
    return o


def rbox(lo, hi, m, r, segs=6):
    """A box rounded r on every edge but those round its foot, which get a small arris."""
    o = cube(lo, hi, m)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bw = bm.edges.layers.float.get("bevel_weight_edge") or bm.edges.layers.float.new("bevel_weight_edge")
    for e in bm.edges:
        e[bw] = 0.0 if all(abs(v.co.z - lo[2]) < 1e-6 for v in e.verts) else 1.0
    bm.to_mesh(o.data)
    bm.free()
    md = o.modifiers.new("r", "BEVEL")
    md.width, md.segments, md.limit_method = r, segs, "WEIGHT"
    return bev(o, 0.004, 2)


def striped(lo, hi, m1, m2, width, n, b=0.004):
    """A box painted in alternate m1 / m2 stripes, width apart along the normal n of the planes between them."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts:
        v.co = [lo[i] + (v.co[i] + 0.5) * (hi[i] - lo[i]) for i in range(3)]
    n = Vector(n).normalized()
    sv = [n.dot(v.co) for v in bm.verts]
    for k in range(floor(min(sv) / width), floor(max(sv) / width) + 2):
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=n * (k * width), plane_no=n)
    for f in bm.faces:
        f.material_index = floor(n.dot(f.calc_center_median()) / width) % 2
    o = mesh_obj(bm, None, b)
    o.data.materials.append(m1)
    o.data.materials.append(m2)
    return o


def save(name):
    """Bake every part's transform into its mesh (origin = the model's foot on the wall), join, export."""
    bpy.ops.object.select_all(action="DESELECT")
    for o in made:
        o.select_set(True)
    bpy.context.view_layer.objects.active = made[0]
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    os.makedirs(os.path.join(OUT, name), exist_ok=True)
    export(name, os.path.join(OUT, name, f"{name}.gltf"))
    o = bpy.context.view_layer.objects.active
    print("TRIS", name, sum(len(p.vertices) - 2 for p in o.data.polygons), [m.name for m in o.data.materials])


STEEL_RGB = lin(0.72, 0.73, 0.74)   # stainless: mostly dielectric, or it reads black at night


# ---- models --------------------------------------------------------------------------------------------------------
@model
def column():
    """Void-deck square column: plastered body, corners chamfered 3 cm, a tiled skirting band 5 mm proud."""
    BODY, SKIRT = mat("Body", lin(0.86, 0.85, 0.81), 0.8), mat("Skirt", lin(0.46, 0.46, 0.45), 0.35)

    def octo(h, c, cy=-0.30):
        return [(-h + c, cy - h), (h - c, cy - h), (h, cy - h + c), (h, cy + h - c),
                (h - c, cy + h), (-h + c, cy + h), (-h, cy + h - c), (-h, cy - h + c)]
    prism(octo(0.295, 0.03), 0.14, 3.0, BODY, 0.003)
    prism(octo(0.30, 0.03 + 0.005 * (2 - sqrt(2))), 0.0, 0.15, SKIRT, 0.003)   # same chamfer, offset 5 mm


@model
def column_round():
    """Round column with a skirting band and a shadow-gap ring where it meets the ceiling."""
    BODY, SKIRT = mat("Body", lin(0.86, 0.85, 0.81), 0.8), mat("Skirt", lin(0.46, 0.46, 0.45), 0.35)
    GAP = mat("Gap", lin(0.06, 0.06, 0.06), 0.8)
    C = (0, -0.40)
    cyl(0.40, 0.0, 0.15, SKIRT, C, 64, b=0.003)
    cyl(0.395, 0.14, 2.955, BODY, C, 64, b=0.002)
    cyl(0.386, 2.95, 2.975, GAP, C, 64)
    cyl(0.395, 2.97, 3.0, BODY, C, 64, b=0.002)


@model
def niche_wall():
    """Columbarium bay: granite stiles, plinth, head and dividers; 4 x 5 marble plaques, each with an oval photo in a
    brass rim, a brass name plate and gilt lines of inscription; vase holders on some."""
    FRAME, MARBLE = mat("Frame", lin(0.86, 0.85, 0.82), 0.35), mat("Marble", lin(0.80, 0.80, 0.77), 0.15)
    BRASS, PHOTO = mat("Brass", lin(0.78, 0.60, 0.30), 0.3, 0.35), mat("Photo", lin(0.16, 0.14, 0.12), 0.2)
    D = 0.40
    box(-0.98, -0.92, -D, 0, 0, 2.20, FRAME, 0.004)
    box(0.92, 0.98, -D, 0, 0, 2.20, FRAME, 0.004)
    box(-0.92, 0.92, -D, 0, 0, 0.30, FRAME, 0.004)
    box(-0.92, 0.92, -D, 0, 2.10, 2.20, FRAME, 0.004)
    cw, ch, t = 0.43, 0.328, 0.04
    rows = [0.30 + r * (ch + t) for r in range(5)]             # cell bottoms
    cols = [-0.92 + c * (cw + t) for c in range(4)]             # cell lefts
    for z in rows[1:]:
        box(-0.92, 0.92, -D, -0.34, z - t, z, FRAME, 0.003)
    for x in cols[1:]:
        for z in rows:
            box(x - t, x, -D, -0.34, z, z + ch, FRAME, 0.003)
    for c, x in enumerate(cols):
        for r, z in enumerate(rows):
            cx, pz = x + cw / 2, z + ch * 0.64
            box(x, x + cw, -0.36, -0.34, z, z + ch, MARBLE, 0.003)     # plaque, 4 cm back in its cell
            ycyl(0.034, -0.3625, -0.3595, (cx, pz), PHOTO, 24).scale = (1, 1.3, 1)
            ring(0.037, 0.0042, (cx, -0.3615, pz), BRASS, "y", 24, 4, stretch=1.3)
            box(cx - 0.08, cx + 0.08, -0.3625, -0.3595, z + 0.07, z + 0.115, BRASS, 0.001, 1)
            for dx in (-0.125, -0.105, 0.105, 0.125):                 # gilt columns of characters
                box(cx + dx - 0.0015, cx + dx + 0.0015, -0.3605, -0.3598, pz - 0.06, pz + 0.05, BRASS)
            if (c * 7 + r * 3) % 4 == 0:                              # a vase holder on its bracket
                vx, vz = cx + 0.165, z + 0.07
                cyl(0.011, vz, vz + 0.075, BRASS, (vx, -0.381), 16, r2=0.016)
                box(vx - 0.004, vx + 0.004, -0.372, -0.3595, vz + 0.03, vz + 0.045, BRASS)


@model
def psd():
    """One bay of an MRT platform screen door wall: half-posts at its ends, two fixed glass panes each side, the
    1.45 m bi-parting door (framed leaves, a rubber seal where they meet), a header with an amber door light."""
    GLASS = mat("Glass", lin(0.62, 0.70, 0.70), 0.05, alpha=0.25)
    FRAME, HEAD = mat("Frame", STEEL_RGB, 0.3, 0.3), mat("Header", lin(0.22, 0.23, 0.25), 0.45)
    LED, RUB = mat("Led", lin(1.0, 0.58, 0.08), 0.4, 0, 4.0), mat("Rubber", lin(0.03, 0.03, 0.03), 0.7)
    X = 2.91
    for x0, x1 in ((-X, -X + 0.04), (X - 0.04, X), (-0.81, -0.73), (0.73, 0.81)):
        box(x0, x1, -0.10, 0, 0, 2.40, FRAME, 0.003)
    for s in (-1, 1):                                          # the fixed side: sill, a slim mullion, two panes
        xa, xb = sorted((s * 0.81, s * 2.87))
        xm = s * 1.84
        box(xa, xb, -0.09, -0.01, 0, 0.06, FRAME, 0.003)
        box(xm - 0.015, xm + 0.015, -0.06, 0, 0.06, 2.40, FRAME, 0.002)
        box(xa, xm - 0.015, -0.036, -0.024, 0.06, 2.40, GLASS)
        box(xm + 0.015, xb, -0.036, -0.024, 0.06, 2.40, GLASS)
    box(-0.73, 0.73, -0.10, 0, 0, 0.02, FRAME, 0.002)          # door track
    for s in (-1, 1):                                          # the leaves, closed
        xa, xb = sorted((s * 0.006, s * 0.73))
        box(xa, xb, -0.08, -0.06, 2.35, 2.40, FRAME, 0.002)
        box(xa, xb, -0.08, -0.06, 0.02, 0.10, FRAME, 0.002)
        box(xa, xa + 0.035, -0.08, -0.06, 0.10, 2.35, FRAME, 0.002)
        box(xb - 0.035, xb, -0.08, -0.06, 0.10, 2.35, FRAME, 0.002)
        box(xa + 0.035, xb - 0.035, -0.076, -0.064, 0.10, 2.35, GLASS)
    box(-0.006, 0.006, -0.088, -0.052, 0.02, 2.40, RUB, 0.003)
    for x0, x1 in ((-X, -0.8115), (-0.8085, 0.8085), (0.8115, X)):   # header panels
        box(x0, x1, -0.095, 0, 2.40, 3.0, HEAD, 0.004)
    box(-X, X, -0.10, -0.09, 2.40, 2.43, FRAME, 0.003)          # stainless trim along its foot
    box(-0.15, 0.15, -0.099, -0.093, 2.50, 2.545, FRAME, 0.002)   # the door light's bezel and lens
    box(-0.13, 0.13, -0.10, -0.097, 2.51, 2.535, LED, 0.001, 1)


@model
def letterboxes():
    """HDB letterbox bank: a steel body on a recessed plinth, 3 x 5 hinged doors, each with a hooded letter slot,
    a lock and a number label."""
    BODY, DOOR = mat("Body", lin(0.56, 0.58, 0.60), 0.4, 0.25), mat("Door", lin(0.70, 0.72, 0.74), 0.35, 0.3)
    LABEL, DARK = mat("Label", lin(0.93, 0.93, 0.90), 0.6), mat("Dark", lin(0.03, 0.03, 0.03), 0.8)
    LOCK = mat("Lock", lin(0.78, 0.76, 0.70), 0.3, 0.35)
    box(-0.58, 0.58, -0.37, -0.01, 0, 0.08, DARK, 0.003)
    box(-0.60, 0.60, -0.385, 0, 0.08, 1.60, BODY, 0.004)
    for c in range(3):
        for r in range(5):
            x0, z0 = -0.57 + c * 0.38 + 0.003, 0.20 + r * 0.27 + 0.003
            x1, z1, cx = x0 + 0.374, z0 + 0.264, x0 + 0.187
            box(x0, x1, -0.395, -0.383, z0, z1, DOOR, 0.003)
            box(cx - 0.11, cx + 0.11, -0.3955, -0.39, z1 - 0.075, z1 - 0.052, DARK)          # letter slot
            box(cx - 0.125, cx + 0.125, -0.40, -0.392, z1 - 0.052, z1 - 0.044, DOOR, 0.002)  # its hood
            box(cx - 0.125, cx + 0.125, -0.398, -0.392, z1 - 0.083, z1 - 0.075, DOOR, 0.002)  # its sill
            kx, kz = x1 - 0.045, (z0 + z1) / 2 - 0.03
            ycyl(0.011, -0.399, -0.394, (kx, kz), LOCK, 16, b=0.001)
            box(kx - 0.0015, kx + 0.0015, -0.3995, -0.398, kz - 0.006, kz + 0.006, DARK)
            box(x0 + 0.03, x0 + 0.11, -0.3962, -0.394, z0 + 0.03, z0 + 0.062, LABEL)
            for hz in (z0 + 0.03, z1 - 0.07):                                             # hinge knuckles
                cyl(0.0045, hz, hz + 0.04, DOOR, (x0 + 0.002, -0.3955), 12)


@model
def chess_table():
    """Void-deck terrazzo table: a 90 cm top on a thick pedestal, a xiangqi board inlaid in its top (9 x 10 lines,
    the river band, the palaces' diagonals, a border)."""
    STONE, INLAY = mat("Stone", lin(0.64, 0.62, 0.58), 0.45), mat("Inlay", lin(0.13, 0.13, 0.13), 0.4)
    C = (0, -0.45)
    cyl(0.45, 0.68, 0.75, STONE, C, 64, b=0.014, s=4)
    cyl(0.15, 0.60, 0.68, STONE, C, 40, r2=0.24)
    cyl(0.15, 0.08, 0.605, STONE, C, 40)
    cyl(0.25, 0.018, 0.085, STONE, C, 40, r2=0.155, b=0.004)
    cyl(0.25, 0.0, 0.02, STONE, C, 40, b=0.004)
    sp, w, z0, z1 = 0.055, 0.004, 0.7494, 0.7504
    bx = 4 * sp
    ys = [C[1] - 4.5 * sp + j * sp for j in range(10)]
    xs = [-bx + i * sp for i in range(9)]
    for y in ys:
        box(-bx - w / 2, bx + w / 2, y - w / 2, y + w / 2, z0, z1, INLAY)
    for i, x in enumerate(xs):
        for ya, yb in ((ys[0], ys[9]),) if i in (0, 8) else ((ys[0], ys[4]), (ys[5], ys[9])):
            box(x - w / 2, x + w / 2, ya, yb, z0, z1, INLAY)
    for j0 in (0, 7):                                          # the palaces
        for a in (45, -45):
            o = box(-sp * sqrt(2), sp * sqrt(2), -w / 2, w / 2, z0, z1, INLAY)
            o.location, o.rotation_euler = (0, ys[j0] + sp, 0), (0, 0, radians(a))
    box(-bx + 0.01, bx - 0.01, ys[4] + 0.01, ys[5] - 0.01, z0, z1, INLAY)   # the river
    e, bw = 0.014, 0.006
    X0, X1, Y0, Y1 = -bx - e, bx + e, ys[0] - e, ys[9] + e
    box(X0 - bw, X1 + bw, Y0 - bw, Y0, z0, z1, INLAY)
    box(X0 - bw, X1 + bw, Y1, Y1 + bw, z0, z1, INLAY)
    box(X0 - bw, X0, Y0, Y1, z0, z1, INLAY)
    box(X1, X1 + bw, Y0, Y1, z0, z1, INLAY)


@model
def hawker_table():
    """Hawker-centre round table: white laminate top in a stainless edge band, a steel pedestal, a cross foot."""
    TOP, FRAME = mat("Top", lin(0.92, 0.92, 0.90), 0.3), mat("Frame", STEEL_RGB, 0.3, 0.3)
    RUB = mat("Rubber", lin(0.04, 0.04, 0.04), 0.7)
    C = (0, -0.375)
    cyl(0.371, 0.722, 0.748, TOP, C, 64, b=0.002)
    sd = cyl(0.375, 0.716, 0.75, FRAME, C, 64, fill="NOTHING").modifiers.new("s", "SOLIDIFY")
    sd.thickness, sd.offset = 0.005, -1
    box(-0.20, 0.20, C[1] - 0.02, C[1] + 0.02, 0.702, 0.722, FRAME, 0.003)   # the spider under the top
    box(-0.02, 0.02, C[1] - 0.20, C[1] + 0.20, 0.700, 0.722, FRAME, 0.003)
    cyl(0.07, 0.688, 0.702, FRAME, C, 32, b=0.002)
    cyl(0.0381, 0.06, 0.69, FRAME, C, 32)
    cyl(0.055, 0.012, 0.075, FRAME, C, 32, b=0.004)
    box(-0.33, 0.33, C[1] - 0.025, C[1] + 0.025, 0.012, 0.045, FRAME, 0.004)
    box(-0.025, 0.025, C[1] - 0.33, C[1] + 0.33, 0.012, 0.043, FRAME, 0.004)
    for dx, dy in ((0.31, 0), (-0.31, 0), (0, 0.31), (0, -0.31)):
        cyl(0.02, 0.0, 0.012, RUB, (dx, C[1] + dy), 16)


@model
def hawker_stool():
    """Hawker-centre fixed stool: a round moulded seat, slightly dished, rolled edge, on a steel pole with a round
    floor flange and 3 bolts."""
    SEAT, FRAME = mat("Seat", lin(0.18, 0.50, 0.34), 0.35), mat("Frame", STEEL_RGB, 0.3, 0.3)
    C = (0, -0.18)
    roll = [(0.168 + 0.012 * cos(radians(a)), 0.438 + 0.012 * sin(radians(a))) for a in range(120, -91, -30)]
    lathe([(0.0, 0.434), (0.05, 0.4343), (0.10, 0.4363), (0.14, 0.441), (0.158, 0.4455)] + roll
          + [(0.155, 0.428), (0.10, 0.4255), (0.0, 0.424)], C, SEAT, 48)
    cyl(0.06, 0.414, 0.4245, FRAME, C, 32, b=0.002)
    cyl(0.0254, 0.012, 0.416, FRAME, C, 24)
    cyl(0.07, 0.0, 0.012, FRAME, C, 40, b=0.003)
    cyl(0.034, 0.012, 0.028, FRAME, C, 24, r2=0.0254)
    for a in (90, 210, 330):
        cyl(0.0075, 0.012, 0.019, FRAME, (0.052 * cos(radians(a)), C[1] + 0.052 * sin(radians(a))), 6, b=0.001)


@model
def bench():
    """Park / void-deck bench: three timber slats on two cast-iron end frames, a tie bar, carriage bolts."""
    SLAT, FRAME = mat("Slat", lin(0.55, 0.36, 0.20), 0.6), mat("Frame", lin(0.10, 0.10, 0.10), 0.55, 0.3)
    for y0, y1 in ((-0.45, -0.31), (-0.295, -0.155), (-0.14, 0.0)):
        box(-0.90, 0.90, y0, y1, 0.41, 0.45, SLAT, 0.006, 3)
    arch = [(-0.225 + 0.115 * cos(pi - pi * k / 10), 0.25 + 0.08 * sin(pi - pi * k / 10)) for k in range(11)]
    prof = ([(-0.43, 0.0), (-0.36, 0.0), (-0.345, 0.2)] + arch
            + [(-0.105, 0.2), (-0.09, 0.0), (-0.02, 0.0), (-0.05, 0.355), (-0.02, 0.37), (-0.02, 0.41),
               (-0.43, 0.41), (-0.43, 0.37), (-0.40, 0.355)])
    for xc in (-0.70, 0.70):
        prism(prof, xc - 0.025, xc + 0.025, FRAME, 0.003, axis="x")
        for yb in (-0.38, -0.225, -0.07):
            cyl(0.009, 0.449, 0.4515, FRAME, (xc, yb), 12)
    box(-0.675, 0.675, -0.235, -0.215, 0.285, 0.305, FRAME, 0.002)


@model
def bench_steel():
    """MRT platform bench: a perforated stainless seat pan with folded edges on two pedestal legs."""
    STEEL = mat("Steel", STEEL_RGB, 0.3, 0.3)
    perforated(-0.88, 0.88, -0.43, -0.02, 0.46, 0.003, STEEL, 0.03, 0.015, 0.02)
    box(-0.90, 0.90, -0.45, -0.43, 0.415, 0.46, STEEL, 0.006, 3)
    box(-0.90, 0.90, -0.02, 0.0, 0.415, 0.46, STEEL, 0.006, 3)
    for x0, x1 in ((-0.90, -0.88), (0.88, 0.90)):
        box(x0, x1, -0.43, -0.02, 0.415, 0.46, STEEL, 0.004)
    box(-0.86, 0.86, -0.25, -0.20, 0.41, 0.457, STEEL, 0.003)
    for xc in (-0.55, 0.55):
        box(xc - 0.03, xc + 0.03, -0.425, -0.025, 0.41, 0.457, STEEL, 0.003)
        cyl(0.04, 0.01, 0.41, STEEL, (xc, -0.225), 32)
        box(xc - 0.10, xc + 0.10, -0.325, -0.125, 0.0, 0.01, STEEL, 0.003)
        for dx in (-0.075, 0.075):
            for dy in (-0.075, 0.075):
                cyl(0.008, 0.01, 0.016, STEEL, (xc + dx, -0.225 + dy), 6)


@model
def bollard():
    """Steel bollard, domed top, a reflective band."""
    BODY, BAND = mat("Body", lin(0.55, 0.56, 0.57), 0.4, 0.3), mat("Band", lin(0.95, 0.80, 0.08), 0.3)
    C = (0, -0.075)
    cyl(0.0735, 0.0, 0.86, BODY, C, 32)
    dome(0.0735, 0.86, 0.04, BODY, C)
    cyl(0.075, 0.70, 0.78, BAND, C, 32, b=0.001)
    cyl(0.075, 0.0, 0.015, BODY, C, 32, b=0.002)


@model
def height_bar():
    """Car-park height bar: a 15 cm square bar painted in diagonal yellow / black stripes, hung on two chains."""
    S1, S2 = mat("Stripe1", lin(0.95, 0.78, 0.05), 0.45), mat("Stripe2", lin(0.05, 0.05, 0.05), 0.45)
    CH = mat("Chain", lin(0.62, 0.62, 0.62), 0.4, 0.3)
    striped((-2.0, -0.15, 0), (2.0, 0, 0.15), S1, S2, 0.20 / sqrt(2), (1, 0, 1))   # stripes 20 cm along the bar
    for xc in (-1.40, 1.40):
        box(xc - 0.02, xc + 0.02, -0.095, -0.055, 0.15, 0.155, CH, 0.001)     # eye plate on the bar
        ring(0.008, 0.003, (xc, -0.075, 0.157), CH, "y", 12, 6)
        for k in range(22):
            ring(0.008, 0.003, (xc, -0.075, 0.175 + k * 0.021), CH, "x" if k % 2 == 0 else "y", 12, 6, 1.8)
        ring(0.008, 0.003, (xc, -0.075, 0.632), CH, "x", 12, 6)
        box(xc - 0.04, xc + 0.04, -0.115, -0.035, 0.64, 0.65, CH, 0.002)    # ceiling plate


@model
def traffic_mirror():
    """Convex traffic mirror: orange back shell, rim and hood, on a grey pole with two clamps."""
    FRAME, MIRROR = mat("Frame", lin(0.95, 0.42, 0.06), 0.4), mat("Mirror", lin(0.86, 0.87, 0.89), 0.25, 0.35)
    POLE = mat("Pole", lin(0.55, 0.56, 0.57), 0.45, 0.25)
    P, Z = (0, -0.035), 2.50
    cyl(0.03, 0.0, 2.62, POLE, P, 24)
    dome(0.03, 2.62, 0.012, POLE, P, 24)
    cyl(0.035, 0.0, 0.05, POLE, P, 24, b=0.003)
    for z in (2.40, 2.56):
        cyl(0.035, z, z + 0.05, POLE, P, 24, b=0.003)
        box(-0.025, 0.025, -0.085, -0.06, z, z + 0.05, POLE, 0.003)
    ycyl(0.25, -0.10, -0.075, (0, Z), FRAME, 64, r_front=0.29, b=0.004)
    ring(0.285, 0.015, (0, -0.108, Z), FRAME, "y", 64, 8)
    cap(0.274, 0.026, (0, Z), -0.106, MIRROR)
    A = [radians(20 + 140 * k / 24) for k in range(25)]
    hood = [(0.30 * cos(a), Z + 0.30 * sin(a)) for a in A] + [(0.294 * cos(a), Z + 0.294 * sin(a)) for a in A[::-1]]
    prism(hood, -0.15, -0.095, FRAME, 0.002, axis="y")


@model
def kerb():
    """Precast concrete kerb, its top front edge chamfered, a slight arris on the rest."""
    prism([(0, 0), (-0.40, 0), (-0.40, 0.09), (-0.34, 0.15), (0, 0.15)], -0.50, 0.50,
          mat("Stone", lin(0.62, 0.61, 0.58), 0.85), 0.005, axis="x")


@model
def rail():
    """Handrail module: round top rail, a mid rail, a post at each end on its base flange."""
    METAL = mat("Metal", STEEL_RGB, 0.3, 0.3)
    Y = -0.03
    tube((-0.75, Y, 0.976), (0.75, Y, 0.976), 0.024, METAL, 32, b=0.008, s=3)
    tube((-0.72, Y, 0.50), (0.72, Y, 0.50), 0.016, METAL, 24)
    for x in (-0.72, 0.72):
        cyl(0.021, 0.008, 0.976, METAL, (x, Y), 24)
        cyl(0.03, 0.0, 0.008, METAL, (x, Y), 32, b=0.002)
        cyl(0.028, 0.008, 0.03, METAL, (x, Y), 32, r2=0.022)


@model
def gate():
    """HDB grille gate: box-section frame, square bars, a band of rings between two rails, a lock box, hinges."""
    METAL, LOCK = mat("Metal", lin(0.13, 0.13, 0.13), 0.5, 0.3), mat("Lock", lin(0.74, 0.74, 0.75), 0.3, 0.35)
    DARK = mat("Dark", lin(0.02, 0.02, 0.02), 0.8)
    box(-0.50, -0.46, -0.03, 0, 0, 2.0, METAL, 0.003)
    box(0.46, 0.50, -0.03, 0, 0, 2.0, METAL, 0.003)
    box(-0.46, 0.46, -0.03, 0, 1.96, 2.0, METAL, 0.003)
    box(-0.46, 0.46, -0.03, 0, 0, 0.04, METAL, 0.003)
    for z in (1.04, 1.16):
        box(-0.46, 0.46, -0.025, -0.005, z, z + 0.02, METAL, 0.002)
    p = 0.92 / 9
    for k in range(1, 9):
        x = -0.46 + k * p
        box(x - 0.006, x + 0.006, -0.021, -0.009, 0.04, 1.96, METAL, 0.0015)
    for k in range(9):
        ring(0.045, 0.005, (-0.46 + (k + 0.5) * p, -0.015, 1.11), METAL, "y", 24, 6)
    box(0.39, 0.50, -0.045, 0, 0.84, 1.00, LOCK, 0.005)
    ycyl(0.008, -0.047, -0.044, (0.445, 0.96), DARK, 16)
    ycyl(0.022, -0.05, -0.045, (0.445, 0.89), LOCK, 24, b=0.0015)
    ycyl(0.013, -0.06, -0.05, (0.445, 0.89), LOCK, 20, b=0.003)
    for z in (0.22, 1.0, 1.75):
        cyl(0.01, z, z + 0.10, METAL, (-0.49, -0.03), 16, b=0.002)


@model
def lift_doors():
    """HDB lift doors: two brushed-steel leaves set back in a deep steel portal, a landing sill, the floor indicator
    (a Screen) in the head, a call-button panel on the wall beside."""
    STEEL, FRAME = mat("Steel", lin(0.70, 0.71, 0.72), 0.35, 0.3), mat("Frame", lin(0.52, 0.53, 0.55), 0.35, 0.3)
    SCREEN, DARK = mat("Screen", lin(0.06, 0.06, 0.07), 0.25), mat("Dark", lin(0.02, 0.02, 0.02), 0.6)
    BUTTON = mat("Button", lin(0.95, 0.92, 0.85), 0.3, 0, 0.4)
    box(-0.70, -0.60, -0.15, 0, 0, 2.10, FRAME, 0.004)
    box(0.30, 0.40, -0.15, 0, 0, 2.10, FRAME, 0.004)
    box(-0.70, 0.40, -0.15, 0, 2.10, 2.40, FRAME, 0.004)
    box(-0.60, 0.30, -0.01, 0, 0, 2.10, DARK)                  # the shaft, seen through the leaves' gaps
    box(-0.597, -0.1515, -0.05, -0.03, 0.008, 2.097, STEEL, 0.002)
    box(-0.1485, 0.297, -0.05, -0.03, 0.008, 2.097, STEEL, 0.002)
    box(-0.60, 0.30, -0.15, -0.01, 0, 0.008, FRAME, 0.001)     # landing sill and its track groove
    box(-0.60, 0.30, -0.058, -0.052, 0, 0.0085, DARK)
    box(-0.31, 0.01, -0.1515, -0.146, 2.19, 2.33, DARK, 0.002)
    plane(-0.29, -0.01, 2.20, 2.32, -0.152, SCREEN)
    box(0.58, 0.70, -0.012, 0, 0.95, 1.25, STEEL, 0.003)
    for z in (1.14, 1.06):
        ycyl(0.02, -0.016, -0.012, (0.64, z), STEEL, 32, b=0.001)
        ycyl(0.014, -0.02, -0.016, (0.64, z), BUTTON, 32, b=0.0015)


@model
def hose_reel():
    """Fire hose reel cabinet: red box with a glazed door and its label; inside, the reel's back plate and drum,
    the coiled hose, the valve with its handwheel, the supply pipe, the nozzle in its clip."""
    BODY, GLASS = mat("Body", lin(0.74, 0.08, 0.06), 0.35), mat("Glass", lin(0.62, 0.70, 0.70), 0.05, alpha=0.25)
    HOSE, LABEL = mat("Hose", lin(0.68, 0.10, 0.07), 0.6), mat("Label", lin(0.94, 0.94, 0.92), 0.6)
    CHROME, DARK = mat("Chrome", lin(0.76, 0.76, 0.77), 0.3, 0.35), mat("Dark", lin(0.03, 0.03, 0.03), 0.6)
    X, D, H = 0.375, 0.25, 0.75
    box(-X, X, -0.015, 0, 0, H, BODY, 0.003)
    for x0, x1 in ((-X, -X + 0.015), (X - 0.015, X)):
        box(x0, x1, -0.235, -0.015, 0, H, BODY, 0.003)
    for z0, z1 in ((0, 0.015), (H - 0.015, H)):
        box(-X + 0.015, X - 0.015, -0.235, -0.015, z0, z1, BODY, 0.003)
    box(-X, X, -D, -0.235, H - 0.04, H, BODY, 0.003)           # the door
    box(-X, X, -D, -0.235, 0, 0.04, BODY, 0.003)
    box(-X, -X + 0.04, -D, -0.235, 0.04, H - 0.04, BODY, 0.003)
    box(X - 0.04, X, -D, -0.235, 0.04, H - 0.04, BODY, 0.003)
    box(-X + 0.04, X - 0.04, -0.244, -0.240, 0.04, H - 0.04, GLASS)
    box(-0.15, 0.15, -0.2447, -0.2441, 0.62, 0.68, LABEL)
    box(X - 0.03, X - 0.012, -0.2505, -0.249, 0.32, 0.43, CHROME, 0.001)
    Zc, rh = 0.375, 0.0115
    ycyl(0.29, -0.04, -0.03, (0, Zc), BODY, 64, b=0.002)
    ycyl(0.10, -0.16, -0.04, (0, Zc), BODY, 48)
    ycyl(0.05, -0.17, -0.16, (0, Zc), CHROME, 32, b=0.002)
    ycyl(0.015, -0.18, -0.17, (0, Zc), CHROME, 16, b=0.002)
    rad = [0.10 + rh + i * 2 * rh for i in range(6)]
    ys = [-0.04 - rh - j * 2 * rh for j in range(5)]
    for R in rad:                                              # the coil: its front layer and its outer turns
        ring(R, rh, (0, ys[-1], Zc), HOSE, "y", 48, 8)
    for y in ys[:-1]:
        ring(rad[-1], rh, (0, y, Zc), HOSE, "y", 48, 8)
    vx, vz = -0.30, 0.64
    tube((vx, -0.06, H - 0.015), (vx, -0.06, vz), 0.012, CHROME, 16)
    ycyl(0.02, -0.10, -0.02, (vx, vz), CHROME, 20, b=0.003)
    ring(0.03, 0.005, (vx, -0.105, vz), BODY, "y", 24, 6)
    box(vx - 0.028, vx + 0.028, -0.107, -0.103, vz - 0.003, vz + 0.003, BODY)
    box(vx - 0.003, vx + 0.003, -0.107, -0.103, vz - 0.028, vz + 0.028, BODY)
    tube((vx, -0.0225, vz), (0, -0.0225, Zc), 0.012, CHROME, 16)
    a = radians(-35)
    tube((rad[-1] * cos(a), ys[-1], Zc + rad[-1] * sin(a)), (0.30, -0.13, 0.26), rh, HOSE, 16)
    cyl(0.01, 0.15, 0.265, DARK, (0.30, -0.13), 20, r2=0.016)
    box(0.31, 0.36, -0.14, -0.12, 0.20, 0.22, CHROME, 0.002)


@model
def litter_bin():
    """Singapore public litter bin: green body on a dark foot, with its emptying door; a grey rounded top with the
    mouth in its front and an ashtray grille set in its crown."""
    BODY, LID = mat("Body", lin(0.10, 0.42, 0.24), 0.45), mat("Lid", lin(0.55, 0.56, 0.57), 0.5)
    DARK = mat("Dark", lin(0.03, 0.03, 0.03), 0.7)
    cy = -0.225
    prism(rrect(0.44, 0.39, 0.04, 0, cy), 0, 0.03, DARK, 0.003)
    prism(rrect(0.48, 0.43, 0.05, 0, cy), 0.03, 0.73, BODY, 0.004)
    box(-0.17, 0.17, -0.445, -0.437, 0.14, 0.60, BODY, 0.003)
    ycyl(0.008, -0.447, -0.444, (0.13, 0.56), DARK, 16)
    lid = rbox((-0.25, -0.45, 0.70), (0.25, 0.0, 0.95), LID, 0.07, 6)
    cut(lid, cutter(box(-0.17, 0.17, -0.50, -0.30, 0.76, 0.86, DARK, 0.02, 3)))
    cut(lid, cutter(box(-0.10, 0.10, -0.19, -0.08, 0.93, 1.0, LID)))
    for k in range(6):
        x = -0.075 + k * 0.03
        box(x - 0.004, x + 0.004, -0.19, -0.08, 0.935, 0.948, DARK, 0.001)
    for y in (-0.165, -0.105):
        box(-0.10, 0.10, y - 0.004, y + 0.004, 0.935, 0.946, DARK, 0.001)


@model
def rat_bait():
    """Black lockable rodent bait station: a tray with two entry holes, its lid, a lock, a label."""
    PLASTIC, LABEL = mat("Plastic", lin(0.05, 0.05, 0.05), 0.55), mat("Label", lin(0.92, 0.88, 0.40), 0.6)
    DARK, LOCK = mat("Dark", lin(0.01, 0.01, 0.01), 0.9), mat("Lock", lin(0.62, 0.62, 0.64), 0.4, 0.3)
    base = box(-0.123, 0.123, -0.198, -0.002, 0, 0.085, PLASTIC, 0.012, 4)
    for x in (-0.075, 0.075):
        cut(base, cutter(ycyl(0.022, -0.23, -0.15, (x, 0.042), DARK, 24)))
    box(-0.125, 0.125, -0.20, 0, 0.08, 0.12, PLASTIC, 0.012, 4)
    box(-0.09, 0.04, -0.16, -0.05, 0.1196, 0.1203, LABEL)
    cyl(0.011, 0.118, 0.1205, LOCK, (0.085, -0.10), 20)
    box(0.0835, 0.0865, -0.106, -0.094, 0.1203, 0.1207, DARK)


@model
def dry_riser():
    """HDB corridor dry riser: a red 100 mm pipe up the wall on two clamp brackets, a coupling, at 0.9 m the twin
    landing valve (two oblique outlets, each with a handwheel and a blank cap on a chain) and a DRY RISER plate."""
    from mathutils import Quaternion
    PIPE, VALVE = mat("Pipe", lin(0.72, 0.08, 0.06), 0.4), mat("Valve", lin(0.78, 0.60, 0.30), 0.3, 0.35)
    LABEL = mat("Label", lin(0.94, 0.94, 0.92), 0.6)
    P = (0, -0.08)
    cyl(0.05, 0.0, 1.90, PIPE, P, 32)
    cyl(0.056, 1.20, 1.245, PIPE, P, 32, b=0.004)              # a grooved coupling
    for z in (0.30, 1.55):                                     # clamp brackets back to the wall
        ring(0.054, 0.006, (0, P[1], z), PIPE, "z", 32, 6)
        for sx in (-1, 1):
            box(sx * 0.054 - 0.004, sx * 0.054 + 0.004, P[1], -0.008, z - 0.02, z + 0.02, PIPE, 0.002)
        box(-0.08, 0.08, -0.008, 0, z - 0.04, z + 0.04, PIPE, 0.002)
        for sx in (-1, 1):
            ycyl(0.007, -0.012, -0.008, (sx * 0.068, z), VALVE, 6)
    V = -0.155                                                  # the valve body's centre line, out from the wall
    tube((0, P[1], 0.9), (0, V + 0.01, 0.9), 0.035, PIPE, 24)   # the tee out to the valve
    ycyl(0.055, -0.125, -0.115, (0, 0.9), VALVE, 24, b=0.002)
    cyl(0.04, 0.86, 0.94, VALVE, (0, V), 24, b=0.004)
    for sx in (-1, 1):
        d = Vector((sx * 1.2, -1, -0.5)).normalized()
        S = Vector((sx * 0.035, V + 0.01, 0.90))
        E = S + 0.09 * d
        tube(S, E, 0.034, VALVE, 20)                           # the outlet and its blank cap
        tube(E, E + 0.03 * d, 0.042, VALVE, 24, b=0.003)
        cyl(0.018, 0.92, 0.97, VALVE, (sx * 0.045, V - 0.005), 16, b=0.002)    # bonnet and handwheel
        ring(0.03, 0.004, (sx * 0.045, V - 0.005, 0.975), VALVE, "z", 24, 6)
        box(sx * 0.045 - 0.03, sx * 0.045 + 0.03, V - 0.007, V - 0.003, 0.973, 0.977, VALVE)
        box(sx * 0.045 - 0.002, sx * 0.045 + 0.002, V - 0.035, V + 0.025, 0.973, 0.977, VALVE)
        A = E + 0.015 * d - Vector((0, 0, 0.035))              # the cap's chain, sagging back to the body
        B = Vector((sx * 0.03, V, 0.855))
        n = 7
        for k in range(n):
            t = (k + 0.5) / n
            p = A.lerp(B, t) - Vector((0, 0, 0.12 * t * (1 - t)))
            tan = (B - A) + Vector((0, 0, -0.12 * (1 - 2 * t)))
            q = tan.normalized().to_track_quat("Y", "Z")
            if k % 2:
                q = q @ Quaternion((0, 1, 0), radians(90))
            o = ring(0.005, 0.0013, p, VALVE, "z", 10, 4, 1.6)
            o.rotation_mode, o.rotation_quaternion = "QUATERNION", q
    box(-0.10, 0.10, -0.137, -0.128, 1.08, 1.15, PIPE, 0.002)    # the plate, strapped to the pipe's front
    plane(-0.095, 0.095, 1.085, 1.145, -0.1375, LABEL)


@model
def height_gantry():
    """Car-park entry height-limit gantry: two square steel posts on base plates, hazard-striped at the foot, a top
    beam, the striped bar hung from it on two short chains (its underside at 2.10), a HEADROOM plate on the bar."""
    POST, S1 = mat("Post", lin(0.46, 0.47, 0.49), 0.45, 0.3), mat("Stripe1", lin(0.95, 0.78, 0.05), 0.45)
    S2, CH = mat("Stripe2", lin(0.05, 0.05, 0.05), 0.45), mat("Chain", lin(0.62, 0.62, 0.62), 0.4, 0.3)
    LABEL = mat("Label", lin(0.94, 0.94, 0.92), 0.6)
    for sx in (-1, 1):
        xa, xb = sorted((sx * 1.99, sx * 1.83))
        pa, pb = sorted((sx * 2.0, sx * 1.78))
        box(pa, pb, -0.20, 0, 0, 0.015, POST, 0.003)                       # base plate and its anchor bolts
        for bx in (pa + 0.02, pb - 0.02):
            for by in (-0.18, -0.02):
                cyl(0.009, 0.015, 0.025, POST, (bx, by), 6, b=0.001)
        striped((xa, -0.18, 0.015), (xb, -0.02, 0.90), S1, S2, 0.10, (1, 1, 1))
        box(xa, xb, -0.18, -0.02, 0.90, 2.28, POST, 0.004)
    box(-2.0, 2.0, -0.175, -0.025, 2.28, 2.40, POST, 0.004)               # top beam
    striped((-1.78, -0.15, 2.10), (1.78, -0.05, 2.20), S1, S2, 0.15 / sqrt(2), (1, 0, 1))
    for xc in (-1.2, 1.2):                                                 # eye, three links, eye
        box(xc - 0.02, xc + 0.02, -0.12, -0.08, 2.20, 2.204, CH, 0.001)
        ring(0.008, 0.003, (xc, -0.10, 2.204), CH, "y", 12, 6)
        for k in range(3):
            ring(0.008, 0.003, (xc, -0.10, 2.219 + k * 0.021), CH, "x" if k % 2 == 0 else "y", 12, 6, 1.8)
        ring(0.008, 0.003, (xc, -0.10, 2.274), CH, "x", 12, 6)
        box(xc - 0.02, xc + 0.02, -0.12, -0.08, 2.276, 2.28, CH, 0.001)
    box(-0.27, 0.27, -0.156, -0.15, 2.11, 2.19, POST, 0.002)             # the HEADROOM plate
    plane(-0.26, 0.26, 2.115, 2.185, -0.1565, LABEL)


for name, build in MODELS.items():
    if ONLY and name not in ONLY:
        continue
    reset()
    build()
    save("lsw_" + name)
