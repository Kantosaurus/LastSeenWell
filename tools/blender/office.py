"""A Singapore government-linked company's office at night: the open-plan floor (desks, workstations, monitors, the
review booths of the call centre), the service centre out front (counter, queue kiosk, beam seating, info screen) and
the back rooms (whiteboard, noticeboard, lockers, the server rack, the cleaner's cart, the doors between them).
Metres, back on the wall at y = 0, front on -Y (UE +Y, "N"), bottom at z = 0, centred on x. One glTF per model in
OUT_DIR/lsw_<name>/. Material names are the slots the game recolours.
Run: blender -b --factory-startup --python tools/blender/office.py -- <OUT_DIR> [name,name,...]"""
import bpy, bmesh, sys, os, bisect
from math import radians, sin, cos, pi, atan2, sqrt
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import reset, mat, cube, keep, export, made

args = sys.argv[sys.argv.index("--") + 1:]
OUT = args[0]
ONLY = set(args[1].split(",")) if len(args) > 1 else None
lin = lambda *c: tuple(v ** 2.2 for v in c)   # picked as sRGB; glTF base colours are linear


# ---------------------------------------------------------------- parts
def mesh_obj(bm, m, bevel=0.0, segs=3):
    me = bpy.data.meshes.new("p")
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new("p", me)
    bpy.context.collection.objects.link(o)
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
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return mesh_obj(bm, m, bevel, segs)


def ring(outer, inner, a0, a1, m, axis="y", bevel=0.0, segs=3):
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
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return mesh_obj(bm, m, bevel, segs)


def rrect(x0, x1, y0, y1, r, n=6):
    """A rounded rectangle's outline, counter-clockwise, n segments a corner."""
    pts = []
    for cx, cy, a0 in ((x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180), (x1 - r, y0 + r, 270)):
        for k in range(n + 1):
            a = radians(a0 + 90 * k / n)
            pts.append((cx + r * cos(a), cy + r * sin(a)))
    return pts


def ellipse(cx, cy, a, b, n=40):
    return [(cx + a * cos(2 * pi * k / n), cy + b * sin(2 * pi * k / n)) for k in range(n)]


def rod(p0, p1, r, m, verts=16, bevel=0.0, segs=2):
    """A cylinder from p0 to p1."""
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=d.length, location=(p0 + p1) / 2,
                                        rotation=d.to_track_quat("Z", "Y").to_euler())
    return keep(bpy.context.object, m, bevel, segs)


def ball(c, r, m):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=r, location=c)
    return keep(bpy.context.object, m)


def plane(c, w, h, m, rx=90.0, turn=0.0):
    """A w x h plane centred at c, UVs 0..1 (u along its width): rx 90 stands it up facing -Y, less tips it back;
    turn spins it about the wall's normal (degrees)."""
    bpy.ops.mesh.primitive_plane_add(size=1, location=c, rotation=(radians(rx), radians(turn), 0))
    o = bpy.context.object
    o.scale = (w, h, 1)
    return keep(o, m)


def dots(items, r, m, sides=6, rot=90.0):
    """Flat n-gons in one mesh (perforations, LEDs): items of (centre, normal, u), u any direction in the face."""
    bm = bmesh.new()
    angs = [radians(rot + 360 * k / sides) for k in range(sides)]
    for c, nrm, u in items:
        c, nrm, u = Vector(c), Vector(nrm).normalized(), Vector(u).normalized()
        v = nrm.cross(u)
        bm.faces.new([bm.verts.new(c + r * (cos(a) * u + sin(a) * v)) for a in angs])
    return mesh_obj(bm, m)


def slots(items, w, h, m):
    """Flat rectangles in one mesh (vent slots): items of (centre, normal, u), w along u."""
    bm = bmesh.new()
    for c, nrm, u in items:
        c, nrm, u = Vector(c), Vector(nrm).normalized(), Vector(u).normalized()
        v = nrm.cross(u)
        bm.faces.new([bm.verts.new(c + a * w / 2 * u + b * h / 2 * v) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    return mesh_obj(bm, m)


def text(s, c, size, m):
    """Raised lettering facing -Y."""
    bpy.ops.object.text_add(location=c, rotation=(radians(90), 0, 0))
    o = bpy.context.object
    o.data.body, o.data.size, o.data.extrude = s, size, 0.0003
    o.data.align_x, o.data.align_y = "CENTER", "CENTER"
    bpy.ops.object.convert(target="MESH")
    return keep(bpy.context.object, m)


def save(name):
    """Bake every part's transform into its mesh (the model's origin is the world origin), export, report."""
    bpy.ops.object.select_all(action="DESELECT")
    for o in made:
        o.select_set(True)
    bpy.context.view_layer.objects.active = made[0]
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    os.makedirs(os.path.join(OUT, name), exist_ok=True)
    export(name, os.path.join(OUT, name, f"{name}.gltf"))
    o = bpy.context.view_layer.objects.active
    vs = [v.co for v in o.data.vertices]
    mn, mx = [min(v[i] for v in vs) for i in range(3)], [max(v[i] for v in vs) for i in range(3)]
    tris = sum(len(p.vertices) - 2 for p in o.data.polygons)
    print(f"STATS {name} size {mx[0] - mn[0]:.3f} x {mx[1] - mn[1]:.3f} x {mx[2] - mn[2]:.3f} "
          f"min {tuple(round(v, 4) for v in mn)} max {tuple(round(v, 4) for v in mx)} tris {tris} "
          f"slots {[s.name for s in o.data.materials]}")


def alu(name="Frame"):
    return mat(name, lin(0.77, 0.78, 0.8), 0.3, 0.3)


def laminate(name="Top"):
    return mat(name, lin(0.86, 0.85, 0.82), 0.45)


# ---------------------------------------------------------------- the models
def desk():
    """1.20 x 0.60 x 0.75: 25 mm top, panel ends on glides, a modesty panel set back, a 3-drawer pedestal on the right."""
    TOP, BODY = laminate(), mat("Body", lin(0.72, 0.72, 0.70), 0.5)
    HAND, PLAS = mat("Handle", lin(0.74, 0.75, 0.77), 0.32, 0.3), mat("Plastic", lin(0.1, 0.1, 0.11), 0.6)
    cube((-0.6, -0.6, 0.725), (0.6, 0.0, 0.75), TOP, 0.004)                     # top, eased edges
    for s in (-1, 1):                                                           # panel ends on glides
        x0, x1 = sorted((s * 0.588, s * 0.563))
        cube((x0, -0.585, 0.008), (x1, -0.015, 0.725), BODY, 0.003)
        for y in (-0.55, -0.05):
            rod((s * 0.5755, y, 0), (s * 0.5755, y, 0.008), 0.01, PLAS, 16)
    cube((-0.563, -0.075, 0.32), (0.563, -0.057, 0.718), BODY, 0.003)           # modesty panel, set back
    cube((0.163, -0.545, 0.04), (0.561, -0.08, 0.715), BODY, 0.003)             # pedestal carcass
    cube((0.18, -0.53, 0.0), (0.545, -0.095, 0.04), BODY, 0.002)                # its recessed plinth
    for z0, z1 in ((0.575, 0.712), (0.435, 0.572), (0.04, 0.432)):              # box, box, file; 3 mm gaps
        cube((0.1665, -0.563, z0), (0.5575, -0.545, z1), BODY, 0.0025)
        hz, hx = z1 - 0.032, 0.362
        for x in (hx - 0.064, hx + 0.064):                                      # 128 mm bar pull
            rod((x, -0.563, hz), (x, -0.5895, hz), 0.0045, HAND, 12)
        rod((hx - 0.074, -0.5895, hz), (hx + 0.074, -0.5895, hz), 0.0058, HAND, 16, 0.002)
    rod((-0.45, -0.075, 0.746), (-0.45, -0.075, 0.7505), 0.032, PLAS, 32, 0.0015)  # cable grommet, its slot
    cube((-0.475, -0.0785, 0.7505), (-0.425, -0.0715, 0.751), mat("Hole", lin(0.02, 0.02, 0.02), 0.9))


def desk_screen():
    """1.40 x 0.74 x 1.20: top at 0.72 on slim tube legs, a fabric screen along the back edge to 1.20, alu trims."""
    TOP, FR, FAB = laminate(), alu(), mat("Fabric", lin(0.34, 0.40, 0.46), 0.95)
    PLAS = mat("Plastic", lin(0.1, 0.1, 0.11), 0.6)
    cube((-0.70, -0.74, 0.695), (0.70, -0.035, 0.72), TOP, 0.003)
    for s in (-1, 1):
        x = s * 0.64
        for y in (-0.69, -0.09):
            rod((x, y, 0.012), (x, y, 0.672), 0.016, FR, 20, 0.002)               # leg
            rod((x, y, 0), (x, y, 0.012), 0.014, PLAS, 16)                       # glide
        cube((x - 0.02, -0.715, 0.665), (x + 0.02, -0.065, 0.695), FR, 0.003)    # side rail
        cube((s * 0.45 - 0.025, -0.11, 0.686), (s * 0.45 + 0.025, -0.032, 0.695), FR, 0.002)   # screen bracket
        cube((s * 0.45 - 0.025, -0.036, 0.60), (s * 0.45 + 0.025, -0.032, 0.695), FR, 0.0015)
    cube((-0.62, -0.11, 0.655), (0.62, -0.07, 0.695), FR, 0.003)                 # back beam
    cube((-0.688, -0.028, 0.425), (0.688, -0.004, 1.18), FAB, 0.004)             # fabric screen
    cube((-0.70, -0.032, 1.18), (0.70, 0.0, 1.20), FR, 0.008)                    # alu cap, rounded
    cube((-0.70, -0.032, 0.41), (0.70, 0.0, 0.425), FR, 0.003)                   # bottom rail
    for s in (-1, 1):
        x0, x1 = sorted((s * 0.70, s * 0.688))
        cube((x0, -0.032, 0.425), (x1, 0.0, 1.18), FR, 0.003)                    # end trims


def booth():
    """1.80 x 1.80 x 1.65 against a wall: two fabric side panels in alu frames, a 1.70 x 0.75 desk hung between them."""
    FAB, FR, TOP = mat("Fabric", lin(0.42, 0.45, 0.48), 0.95), alu(), laminate()
    for s in (-1, 1):
        x0, x1 = sorted((s * 0.90, s * 0.85))
        cube((x0, -1.80, 1.625), (x1, 0.0, 1.65), FR, 0.006)                     # top cap
        cube((x0, -1.80, 0.0), (x1, 0.0, 0.035), FR, 0.003)                      # base rail
        cube((x0, -1.80, 0.035), (x1, -1.78, 1.625), FR, 0.004)                  # front post
        cube((x0, -0.02, 0.035), (x1, 0.0, 1.625), FR, 0.003)                    # wall post
        cube((x0, -1.78, 0.70), (x1, -0.02, 0.72), FR, 0.002)                    # rail at desk height
        for z0, z1 in ((0.035, 0.70), (0.72, 1.625)):                            # fabric tiles, 4 mm reveals
            cube((x0 + 0.004, -1.78, z0), (x1 - 0.004, -0.02, z1), FAB, 0.004)
        cube((min(s * 0.85, s * 0.83), -0.72, 0.665), (max(s * 0.85, s * 0.83), -0.03, 0.695), FR, 0.002)   # desk bracket
    cube((-0.848, -0.75, 0.695), (0.848, 0.0, 0.72), TOP, 0.003)                 # desk
    cube((-0.83, -0.06, 0.30), (0.83, -0.042, 0.695), TOP, 0.003)                # its modesty panel


def noticeboard():
    """1.20 x 0.03 x 0.90: anodised frame with rounded corners, cork, five sheets and a sticky note on push pins."""
    FR, CORK = mat("Frame", lin(0.78, 0.79, 0.81), 0.28, 0.3), mat("Cork", lin(0.68, 0.52, 0.35), 0.95)
    PRINT, PAPER = mat("Print", lin(0.95, 0.95, 0.93), 0.8), mat("Paper", lin(0.96, 0.96, 0.94), 0.85)
    STICKY, PIN = mat("Sticky", lin(0.98, 0.90, 0.36), 0.8), mat("Pin", lin(0.80, 0.12, 0.10), 0.3)
    W, H, w = 0.60, 0.90, 0.024
    ring(rrect(-W, W, 0, H, 0.03), rrect(-W + w, W - w, w, H - w, 0.006), -0.02, 0.0, FR, "y", 0.004)
    cube((-W + 0.01, -0.012, 0.01), (W - 0.01, 0.0, H - 0.01), CORK)
    A4 = (0.21, 0.297)
    sheets = (((-0.40, 0.58), A4, -2.0, PRINT, "tc"), ((-0.13, 0.62), A4, 1.5, PRINT, "tt"),
              ((0.24, 0.65), A4[::-1], -1.0, PRINT, "tt"), ((-0.30, 0.24), A4, 2.5, PRINT, "tc"),
              ((0.03, 0.27), A4, -3.0, PAPER, "tc"), ((0.38, 0.34), (0.076, 0.076), 5.0, STICKY, ""))
    for k, ((cx, cz), (sw, sh), turn, m, pins) in enumerate(sheets):
        y = -0.0122 - 0.0003 * k
        plane((cx, y, cz), sw, sh, m, 90, turn)
        c, s = cos(radians(turn)), sin(radians(turn))
        at = {"tc": [(0, sh / 2 - 0.015)], "tt": [(-sw / 2 + 0.015, sh / 2 - 0.015), (sw / 2 - 0.015, sh / 2 - 0.015)]}.get(pins, [])
        for lx, lz in at:                                                        # push pins: flange, grip, head
            x, z = cx + c * lx + s * lz, cz - s * lx + c * lz
            rod((x, y, z), (x, y - 0.003, z), 0.0065, PIN, 16, 0.001)
            rod((x, y - 0.003, z), (x, y - 0.013, z), 0.0042, PIN, 12)
            rod((x, y - 0.013, z), (x, y - 0.0175, z), 0.0058, PIN, 16, 0.0015)


def whiteboard():
    """1.80 x 0.07 x 1.20: alu frame with grey corner caps, gloss board, the tray with two markers and an eraser."""
    FR, BOARD, MARK = alu(), mat("Board", lin(0.95, 0.95, 0.95), 0.08), mat("Marker", lin(0.12, 0.28, 0.66), 0.4)
    PLAS, FELT = mat("Plastic", lin(0.30, 0.31, 0.33), 0.5), mat("Felt", lin(0.55, 0.55, 0.53), 1.0)
    cube((-0.885, -0.016, 0.045), (0.885, -0.004, 1.185), BOARD)
    cube((-0.88, -0.022, 1.18), (0.88, 0.0, 1.20), FR, 0.003)                    # frame: top, bottom, sides
    cube((-0.88, -0.022, 0.03), (0.88, 0.0, 0.05), FR, 0.003)
    for s in (-1, 1):
        x0, x1 = sorted((s * 0.88, s * 0.90))
        cube((x0, -0.022, 0.05), (x1, 0.0, 1.18), FR, 0.003)
        for z0, z1 in ((0.03, 0.058), (1.172, 1.20)):                            # corner caps
            cube((min(s * 0.872, s * 0.90), -0.024, z0), (max(s * 0.872, s * 0.90), 0.0, z1), PLAS, 0.005)
        cube((min(s * 0.80, s * 0.815), -0.07, 0.0), (max(s * 0.80, s * 0.815), -0.002, 0.03), PLAS, 0.003)  # tray ends
    cube((-0.80, -0.068, 0.0), (0.80, -0.002, 0.004), FR, 0.001)                 # tray: floor, lip, back
    cube((-0.80, -0.07, 0.0), (0.80, -0.064, 0.026), FR, 0.002)
    cube((-0.80, -0.026, 0.0), (0.80, -0.002, 0.03), FR, 0.002)
    for p0, p1 in (((0.30, -0.045), (0.465, -0.045)), ((0.50, -0.049), (0.665, -0.041))):   # markers, caps
        a, b = Vector((*p0, 0.0135)), Vector((*p1, 0.0135))
        rod(a, a.lerp(b, 0.75), 0.009, MARK, 16, 0.002)
        rod(a.lerp(b, 0.75), b, 0.0098, PLAS, 16, 0.002)
    cube((-0.52, -0.062, 0.004), (-0.38, -0.028, 0.013), FELT, 0.001)            # eraser: felt, grip
    cube((-0.518, -0.06, 0.013), (-0.382, -0.03, 0.036), PLAS, 0.007)


def info_screen():
    """1.00 x 0.04 x 0.60: a wall-hung display, slim bezel, on its wall plate."""
    BZ, SCR = mat("Bezel", lin(0.05, 0.05, 0.055), 0.35), mat("Screen", lin(0.03, 0.035, 0.045), 0.15)
    cube((-0.497, -0.037, 0.003), (0.497, -0.012, 0.597), BZ, 0.003)
    ring(rrect(-0.5, 0.5, 0, 0.6, 0.004, 2), rrect(-0.491, 0.491, 0.016, 0.591, 0.001, 2), -0.04, -0.036, BZ, "y", 0.0012)
    cube((-0.2, -0.012, 0.15), (0.2, 0.0, 0.45), BZ, 0.002)
    plane((0, -0.0372, 0.3035), 0.982, 0.575, SCR)


def monitor():
    """0.55 x 0.22 x 0.46: a 24-inch desktop monitor, oval foot, neck, slim panel."""
    BZ, SCR = mat("Bezel", lin(0.06, 0.06, 0.065), 0.35), mat("Screen", lin(0.03, 0.035, 0.045), 0.15)
    prism(ellipse(0, -0.11, 0.135, 0.11), 0.0, 0.014, BZ, "z", 0.004)           # foot
    prism(rrect(-0.028, 0.028, -0.10, -0.075, 0.008), 0.012, 0.34, BZ, "z", 0.003)   # neck
    cube((-0.275, -0.152, 0.13), (0.275, -0.138, 0.46), BZ, 0.003)               # panel
    prism(rrect(-0.17, 0.17, 0.18, 0.40, 0.03), -0.139, -0.105, BZ, "y", 0.01)   # rear housing
    plane((0, -0.1523, 0.302), 0.534, 0.30, SCR)


def beam_seats():
    """1.77 x 0.61 x 0.85: three perforated steel seat-and-back shells (seat at 0.44) on a beam, four arms, two T-legs."""
    SEAT, FR = mat("Seat", lin(0.66, 0.68, 0.70), 0.38, 0.3), mat("Frame", lin(0.30, 0.31, 0.33), 0.4, 0.3)
    HOLE, RUB = mat("Hole", lin(0.015, 0.015, 0.015), 0.9), mat("Rubber", lin(0.05, 0.05, 0.05), 0.8)
    # the shell's midline (y, z) from the waterfall front edge to the top of the back, through a Catmull-Rom spline
    ctrl = [(-0.600, 0.40), (-0.594, 0.427), (-0.577, 0.44), (-0.54, 0.445), (-0.42, 0.44), (-0.30, 0.433),
            (-0.215, 0.432), (-0.168, 0.442), (-0.14, 0.47), (-0.124, 0.51), (-0.072, 0.672), (-0.024, 0.808),
            (-0.002, 0.8375)]
    P = [Vector(ctrl[0])] + [Vector(c) for c in ctrl] + [Vector(ctrl[-1])]
    pts = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(10):
            t = k / 10
            pts.append(0.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
    pts.append(P[-2])
    cum = [0.0]
    for a, b in zip(pts, pts[1:]):
        cum.append(cum[-1] + (b - a).length)
    L, W2, RC, T = cum[-1], 0.245, 0.05, 0.005

    def along(s):
        s = max(0.0, min(L, s))
        i = min(bisect.bisect_right(cum, s) - 1, len(pts) - 2)
        t = (s - cum[i]) / (cum[i + 1] - cum[i])
        return pts[i].lerp(pts[i + 1], t), (pts[i + 1] - pts[i]).normalized()

    def surf(x, s):   # the dished shell: its sides rise toward the sitter, more on the back
        p, d = along(s)
        n = Vector((-d.y, d.x))
        off = (0.012 + 0.012 * max(0.0, min(1.0, (p.y - 0.46) / 0.1))) * (x / W2) ** 2
        return Vector((x, p.x + n.x * off, p.y + n.y * off))

    def hw(s):        # half width, the corners rounded
        d = min(s, L - s)
        return W2 if d >= RC else W2 - RC + sqrt(max(0.0, RC * RC - (RC - d) ** 2))

    rows = [RC * (1 - cos(pi / 2 * k / 6)) for k in range(6)]
    n_mid = int((L - 2 * RC) / 0.025)
    rows += [RC + (L - 2 * RC) * k / n_mid for k in range(n_mid + 1)]
    rows += [L - r for r in reversed(rows[:6])]
    zones = []
    for lo, hi, key in ((-0.53, -0.245, 0), (0.545, 0.80, 1)):                  # perforated: the seat pan, the back
        ss = [cum[i] for i, p in enumerate(pts) if lo <= p[key] <= hi]
        zones.append((min(ss), max(ss), key))
    for cx in (-0.57, 0.0, 0.57):
        bm = bmesh.new()
        N = 12
        grid = [[bm.verts.new(surf(hw(s) * (-1 + 2 * j / N), s) + Vector((cx, 0, 0))) for j in range(N + 1)] for s in rows]
        for a, b in zip(grid, grid[1:]):
            for j in range(N):
                bm.faces.new((a[j], a[j + 1], b[j + 1], b[j]))
        o = mesh_obj(bm, SEAT)
        sm = o.modifiers.new("s", "SOLIDIFY")
        sm.thickness, sm.offset = T, 0.0
        holes, p, e = [], 0.018, 0.002
        for s0, s1, key in zones:
            for r in range(int((s1 - s0) / (p * 0.866)) + 1):
                s = s0 + r * p * 0.866
                for c in range(-11, 12):
                    x = c * p + (p / 2 if r % 2 else 0)
                    if abs(x) > 0.19:
                        continue
                    q = surf(x, s)
                    nrm = (surf(x + e, s) - surf(x - e, s)).cross(surf(x, s + e) - surf(x, s - e)).normalized()
                    for side in ((1,) if key == 0 else (1, -1)):                # the back is seen from behind too
                        holes.append((q + nrm * side * (T / 2 + 0.0006) + Vector((cx, 0, 0)), nrm * side, (1, 0, 0)))
        dots(holes, 0.0045, HOLE, 6)
        cube((cx - 0.13, -0.47, 0.38), (cx + 0.13, -0.27, 0.428), FR, 0.004)    # seat bracket on the beam
    cube((-0.87, -0.42, 0.32), (0.87, -0.30, 0.38), FR, 0.005)                  # beam, its end caps
    for s in (-1, 1):
        cube((min(s * 0.87, s * 0.876), -0.418, 0.322), (max(s * 0.87, s * 0.876), -0.302, 0.378), RUB, 0.002)
    for ax in (-0.855, -0.285, 0.285, 0.855):                                   # arms: post on the beam, pad
        cube((ax - 0.015, -0.40, 0.38), (ax + 0.015, -0.31, 0.60), FR, 0.004)
        cube((ax - 0.03, -0.56, 0.60), (ax + 0.03, -0.22, 0.628), FR, 0.01)
    for lx in (-0.57, 0.57):                                                    # T-legs on floor pads
        cube((lx - 0.03, -0.40, 0.04), (lx + 0.03, -0.32, 0.32), FR, 0.004)
        cube((lx - 0.03, -0.57, 0.012), (lx + 0.03, -0.12, 0.045), FR, 0.012)
        for y in (-0.54, -0.15):
            rod((lx, y, 0.0), (lx, y, 0.012), 0.022, RUB, 16)


def reception():
    """1.80 x 0.72 x 1.35: a standing service counter, plinth, panelled public face with its band, ledge at 1.05,
    an acrylic shield on top with a pass-through."""
    BODY, TOP = mat("Body", lin(0.80, 0.78, 0.74), 0.5), mat("Top", lin(0.93, 0.92, 0.89), 0.3)
    BAND, GLASS = mat("Band", lin(0.12, 0.40, 0.62), 0.4), mat("Glass", lin(0.9, 0.95, 0.95), 0.05, alpha=0.22)
    PLINTH, ALU = mat("Plinth", lin(0.16, 0.16, 0.17), 0.5), alu("Alu")
    cube((-0.87, -0.64, 0.0), (0.87, -0.04, 0.10), PLINTH, 0.002)
    cube((-0.89, -0.66, 0.10), (0.89, 0.0, 1.02), BODY, 0.003)
    for x0, x1 in ((-0.89, -0.3015), (-0.2985, 0.2985), (0.3015, 0.89)):        # public face in three panels
        cube((x0, -0.68, 0.10), (x1, -0.66, 1.02), BODY, 0.002)
    cube((-0.89, -0.686, 0.66), (0.89, -0.68, 0.74), BAND, 0.002)
    cube((-0.90, -0.72, 1.02), (0.90, 0.0, 1.05), TOP, 0.005)                   # worktop ledge
    shield = [(-0.86, 1.05), (-0.20, 1.05), (-0.20, 1.13), (0.20, 1.13), (0.20, 1.05), (0.86, 1.05), (0.86, 1.35), (-0.86, 1.35)]
    prism(shield, -0.455, -0.445, GLASS, "y", 0.002)
    for x in (-0.60, 0.60):                                                     # its clamp feet
        cube((x - 0.04, -0.47, 1.05), (x + 0.04, -0.43, 1.07), ALU, 0.003)


def kiosk():
    """0.50 x 0.40 x 1.50: a queue-ticket kiosk, rounded column and head, the screen tipped back at ~1.25, slot, button."""
    BODY, SCR = mat("Body", lin(0.90, 0.90, 0.89), 0.35), mat("Screen", lin(0.03, 0.035, 0.045), 0.15)
    SLOT, BLK = mat("Slot", lin(0.70, 0.72, 0.75), 0.3, 0.3), mat("Black", lin(0.02, 0.02, 0.025), 0.2)
    BTN = mat("Button", lin(0.15, 0.62, 0.30), 0.3)
    prism(rrect(-0.25, 0.25, -0.40, 0.0, 0.08), 0.0, 0.025, BODY, "z", 0.006)  # base
    prism(rrect(-0.19, 0.19, -0.33, -0.07, 0.06), 0.025, 0.95, BODY, "z", 0.004)   # column
    head = [(0.0, 0.90), (0.0, 1.50), (-0.10, 1.50), (-0.13, 1.48), (-0.39, 1.03), (-0.39, 0.93), (-0.36, 0.90)]
    prism(head, -0.25, 0.25, BODY, "x", 0.018, 4)
    a, b = Vector((-0.39, 1.03)), Vector((-0.13, 1.48))                          # the tipped face
    d = (b - a).normalized()
    nrm, rx = Vector((-d.y, d.x)), atan2(d.y, d.x) * 180 / pi
    mid = (a + b) / 2
    for off, w, h, m, up in ((0.0006, 0.44, 0.44, BLK, 0.0), (0.0012, 0.38, 0.30, SCR, 0.03)):
        c = mid + nrm * off + d * up
        plane((0, c.x, c.y), w, h, m, rx)
    cube((-0.13, -0.398, 0.963), (0.03, -0.388, 0.997), SLOT, 0.003)           # ticket slot
    cube((-0.115, -0.3985, 0.976), (0.015, -0.395, 0.984), BLK)
    rod((0.14, -0.388, 0.98), (0.14, -0.395, 0.98), 0.026, SLOT, 32, 0.002)      # button
    rod((0.14, -0.395, 0.98), (0.14, -0.40, 0.98), 0.02, BTN, 32, 0.002)


def door():
    """A flat interior door leaf 0.90 x 0.05 x 2.10, lever handles on roses both faces, a key escutcheon under each,
    hinge knuckles (no kick plate: in its handle's bright steel it read as a white slab at the foot of every flat door). The levers stand 64 mm proud of each face, so the model is 0.18 deep: the leaf is
    the middle 0.05 of it (y -0.1145 .. -0.0645)."""
    LEAF, HAND = mat("Leaf", lin(0.80, 0.78, 0.74), 0.45), mat("Handle", lin(0.74, 0.75, 0.77), 0.3, 0.3)
    HOLE = mat("Hole", lin(0.02, 0.02, 0.02), 0.9)
    y0, y1 = -0.1145, -0.0645                                                    # the leaf's faces
    cube((-0.45, y0, 0.0), (0.45, y1, 2.10), LEAF, 0.003)
    hx, hz = 0.39, 1.00                                                          # 60 mm backset, 1 m up
    for f, o in ((y0, -1), (y1, 1)):
        rod((hx, f, hz), (hx, f + o * 0.009, hz), 0.026, HAND, 32, 0.002)        # rose
        rod((hx, f + o * 0.009, hz), (hx, f + o * 0.055, hz), 0.0095, HAND, 20)  # neck
        y = f + o * 0.055
        rod((hx + 0.01, y, hz), (hx - 0.12, y, hz), 0.0095, HAND, 20, 0.003)    # lever
        ball((hx - 0.12, y, hz), 0.0095, HAND)
        rod((hx - 0.12, y, hz), (hx - 0.12, f + o * 0.03, hz), 0.0095, HAND, 20, 0.003)   # its safety return
        ez = hz - 0.072
        rod((hx, f, ez), (hx, f + o * 0.006, ez), 0.018, HAND, 24, 0.0015)      # key escutcheon
        cube((hx - 0.0025, min(f + o * 0.006, f + o * 0.0065), ez - 0.009), (hx + 0.0025, max(f + o * 0.006, f + o * 0.0065), ez + 0.004), HOLE)
    for z in (0.25, 1.05, 1.85):                                                 # hinge knuckles
        rod((-0.447, y0 + 0.004, z - 0.05), (-0.447, y0 + 0.004, z + 0.05), 0.0055, HAND, 12, 0.001)


def cleaning_cart():
    """0.90 x 0.50 x 1.00: a janitor cart, yellow deck and shelves, a grey bin bag on its hoop, a blue mop bucket with
    its wringer, four castors."""
    PL, BAG = mat("Plastic", lin(0.95, 0.76, 0.08), 0.45), mat("Bag", lin(0.40, 0.40, 0.42), 0.55)
    BUCK, RUB = mat("Bucket", lin(0.10, 0.30, 0.66), 0.4), mat("Rubber", lin(0.06, 0.06, 0.06), 0.8)
    ST, WAT = mat("Steel", lin(0.70, 0.71, 0.72), 0.35, 0.3), mat("Water", lin(0.20, 0.22, 0.20), 0.05)
    for x in (-0.38, 0.38):                                                     # castors
        for y in (-0.43, -0.07):
            rod((x, y - 0.014, 0.045), (x, y + 0.014, 0.045), 0.045, RUB, 24, 0.005)
            rod((x, y - 0.0165, 0.045), (x, y + 0.0165, 0.045), 0.016, ST, 16)
            for sy in (-1, 1):
                cube((x - 0.014, min(y + sy * 0.017, y + sy * 0.02), 0.03), (x + 0.014, max(y + sy * 0.017, y + sy * 0.02), 0.095), ST, 0.002)
            cube((x - 0.03, y - 0.025, 0.093), (x + 0.03, y + 0.025, 0.1), ST, 0.002)
            rod((x, y, 0.1), (x, y, 0.112), 0.02, ST, 16)
    prism(rrect(-0.45, 0.45, -0.50, 0.0, 0.05), 0.11, 0.15, PL, "z", 0.008)     # deck
    for x0, x1 in ((-0.12, -0.10), (0.12, 0.14)):                               # shelf unit
        cube((x0, -0.48, 0.15), (x1, -0.02, 0.925), PL, 0.006)
    for z in (0.40, 0.66):
        cube((-0.10, -0.48, z), (0.12, -0.02, z + 0.025), PL, 0.004)
    cube((-0.12, -0.48, 0.90), (0.14, -0.02, 0.925), PL, 0.004)                 # top tray and its rim
    ring(rrect(-0.12, 0.14, -0.48, -0.02, 0.02), rrect(-0.105, 0.125, -0.465, -0.035, 0.008), 0.925, 0.955, PL, "z", 0.004)
    ring(rrect(-0.44, -0.11, -0.47, -0.03, 0.03), rrect(-0.42, -0.13, -0.45, -0.05, 0.012), 0.88, 0.905, PL, "z", 0.005)  # bag hoop
    for y in (-0.44, -0.06):                                                    # push handle over the bag
        rod((-0.425, y, 0.895), (-0.425, y, 0.985), 0.013, PL, 16)
        ball((-0.425, y, 0.985), 0.013, PL)
    rod((-0.425, -0.44, 0.985), (-0.425, -0.06, 0.985), 0.015, PL, 20)
    # the bag: a subdivided box, bulging low, folds down its sides, rounded by a subsurf
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=4, use_grid_fill=True)
    lo, hi = Vector((-0.425, -0.455, 0.15)), Vector((-0.125, -0.045, 0.875))
    for v in bm.verts:
        u, t = v.co.copy(), v.co.z + 0.5
        f = 1.0 + 0.07 * sin(pi * (1 - t) ** 1.3) - 0.03 * t
        fold = 0.012 * sin(31 * u.x + 9 * t) * sin(23 * u.y + 5 * t) * (0.3 + t)
        v.co = Vector(((lo.x + hi.x) / 2 + u.x * f * (hi.x - lo.x) * (1 + fold),
                       (lo.y + hi.y) / 2 + u.y * f * (hi.y - lo.y) * (1 - fold), lo.z + t * (hi.z - lo.z)))
    o = mesh_obj(bm, BAG)
    o.modifiers.new("ss", "SUBSURF").levels = 1
    ring(rrect(-0.446, -0.104, -0.476, -0.024, 0.034), rrect(-0.43, -0.12, -0.46, -0.04, 0.02), 0.855, 0.895, BAG, "z", 0.008)  # over the hoop
    # the bucket: a tapered tub, its rim, the water, the down-press wringer at the back end
    top, bot = rrect(0.155, 0.445, -0.475, -0.025, 0.05), rrect(0.18, 0.42, -0.45, -0.05, 0.035)
    bm = bmesh.new()
    b0 = [bm.verts.new((p, q, 0.15)) for p, q in bot]
    b1 = [bm.verts.new((p, q, 0.44)) for p, q in top]
    bm.faces.new(b0[::-1])
    for i in range(len(top)):
        j = (i + 1) % len(top)
        bm.faces.new((b0[i], b0[j], b1[j], b1[i]))
    o = mesh_obj(bm, BUCK)
    sm = o.modifiers.new("s", "SOLIDIFY")
    sm.thickness, sm.offset = 0.006, -1.0
    ring(rrect(0.149, 0.451, -0.481, -0.019, 0.056), rrect(0.157, 0.443, -0.473, -0.027, 0.048), 0.425, 0.445, BUCK, "z", 0.003)
    k = 0.10 / 0.29                                                             # the water 0.1 below the rim
    prism([(p0 + (p1 - p0) * (1 - k), q0 + (q1 - q0) * (1 - k)) for (p0, q0), (p1, q1) in zip(bot, top)], 0.338, 0.34, WAT)
    ring(rrect(0.18, 0.42, -0.24, -0.04, 0.02), rrect(0.195, 0.405, -0.225, -0.055, 0.01), 0.40, 0.60, PL, "z", 0.003)
    cube((0.198, -0.222, 0.55), (0.402, -0.12, 0.56), ST, 0.002)                # press plate
    cube((0.27, -0.07, 0.60), (0.33, -0.04, 0.63), PL, 0.004)                   # pivot block
    rod((0.30, -0.055, 0.62), (0.30, -0.02, 0.955), 0.011, ST, 16, 0.002)       # handle and grip
    rod((0.30, -0.0237, 0.92), (0.30, -0.0179, 0.975), 0.016, PL, 16, 0.003)


def server_rack():
    """0.60 x 1.00 x 2.00: a 42U rack, black; hex-perforated front door with swing handle and status LEDs, split side
    panels, slotted top vents, plinth on levelling feet."""
    BODY, MESH = mat("Body", lin(0.075, 0.075, 0.08), 0.5), mat("Mesh", lin(0.17, 0.17, 0.18), 0.45, 0.2)
    HAND, LED = mat("Handle", lin(0.6, 0.61, 0.63), 0.32, 0.3), mat("Led", lin(0.2, 1.0, 0.35), 0.4, emit=4.0)
    HOLE = mat("Hole", (0.002, 0.002, 0.002), 0.9)
    for x in (-0.25, 0.25):                                                     # levelling feet, plinth
        for y in (-0.92, -0.08):
            rod((x, y, 0.0), (x, y, 0.03), 0.02, BODY, 16, 0.002)
    cube((-0.29, -0.96, 0.03), (0.29, -0.03, 0.082), BODY, 0.003)
    cube((-0.30, -0.985, 1.95), (0.30, 0.0, 2.00), BODY, 0.004)                 # top cover, its vents
    vents = [((x, y, 2.0003), (0, 0, 1), (1, 0, 0)) for x in (-0.13, 0.13) for g in (-0.84, -0.40) for y in
             (g + 0.02 * k for k in range(12))]
    slots(vents, 0.2, 0.008, HOLE)
    for s in (-1, 1):                                                           # side panels in two halves, locks
        x0, x1 = sorted((s * 0.30, s * 0.285))
        for z0, z1 in ((0.082, 1.0135), (1.0165, 1.95)):
            cube((x0, -0.968, z0), (x1, -0.015, z1), BODY, 0.003)
            rod((s * 0.30, -0.5, z1 - 0.08), (s * 0.302, -0.5, z1 - 0.08), 0.009, HAND, 16)
    cube((-0.29, -0.968, 0.082), (0.29, -0.015, 1.95), HOLE)                    # the dark inside, behind the doors
    cube((-0.29, -0.015, 0.085), (-0.0015, 0.0, 1.945), BODY, 0.003)            # split rear doors
    cube((0.0015, -0.015, 0.085), (0.29, 0.0, 1.945), BODY, 0.003)
    yf = -0.985                                                                 # front door: frame, perforated sheet
    cube((-0.29, yf, 0.085), (-0.255, -0.968, 1.945), BODY, 0.003)
    cube((0.255, yf, 0.085), (0.29, -0.968, 1.945), BODY, 0.003)
    cube((-0.255, yf, 1.91), (0.255, -0.968, 1.945), BODY, 0.003)
    cube((-0.255, yf, 0.085), (0.255, -0.968, 0.12), BODY, 0.003)
    cube((-0.256, -0.982, 0.119), (0.256, -0.971, 1.911), MESH)
    p, rp = 0.015, 0.013
    holes = [((x + (p / 2 if r % 2 else 0), -0.9824, 0.132 + r * rp), (0, -1, 0), (1, 0, 0))
             for r in range(int((1.898 - 0.132) / rp) + 1) for x in (k * p for k in range(-16, 17)) if abs(x + (p / 2 if r % 2 else 0)) <= 0.243]
    dots(holes, 0.0055, HOLE, 6)
    cube((0.262, -0.989, 0.95), (0.284, yf, 1.13), HAND, 0.002)                 # swing handle on its plate, key
    cube((0.266, -0.999, 0.97), (0.280, -0.989, 1.08), HAND, 0.004)
    rod((0.273, -0.989, 1.105), (0.273, -0.9915, 1.105), 0.006, HOLE, 12)
    cube((0.264, -0.9862, 1.24), (0.281, yf, 1.47), HOLE)                       # LED strip
    for k in range(8):
        z = 1.255 + 0.027 * k
        cube((0.2685, -0.9872, z), (0.2765, -0.9858, z + 0.005), LED, 0.0006)
    for z in (0.3, 1.0, 1.7):                                                   # hinge knuckles
        rod((-0.29, -0.977, z - 0.03), (-0.29, -0.977, z + 0.03), 0.006, BODY, 12, 0.001)


def lockers():
    """0.90 x 0.50 x 1.80: staff lockers, 3 columns x 2 tiers, pressed louvres, latch handles, numbered plates."""
    BODY, HAND = mat("Body", lin(0.62, 0.64, 0.66), 0.45, 0.1), mat("Handle", lin(0.72, 0.73, 0.75), 0.3, 0.3)
    LAB, INK = mat("Label", lin(0.93, 0.93, 0.91), 0.5), mat("Ink", lin(0.05, 0.05, 0.06), 0.5)
    HOLE = mat("Hole", lin(0.03, 0.03, 0.03), 0.9)
    F = -0.48                                                                   # door fronts
    for s in (-1, 1):
        cube((min(s * 0.45, s * 0.435), F, 0.0), (max(s * 0.45, s * 0.435), 0.0, 1.80), BODY, 0.002)
    cube((-0.435, F, 1.78), (0.435, 0.0, 1.80), BODY, 0.002)                    # top, back, recessed plinth
    cube((-0.435, -0.01, 0.0), (0.435, 0.0, 1.78), BODY)
    cube((-0.435, F + 0.02, 0.0), (0.435, -0.01, 0.10), BODY, 0.002)
    cube((-0.435, F + 0.015, 0.10), (0.435, -0.01, 1.78), HOLE)                # the dark behind the door gaps
    louvres = []
    for row, (za, zb) in enumerate(((0.9415, 1.7785), (0.1015, 0.9385))):
        for c in range(3):
            xa, xb = -0.435 + 0.29 * c + 0.0015, -0.435 + 0.29 * (c + 1) - 0.0015
            cx = (xa + xb) / 2
            cube((xa, F, za), (xb, F + 0.015, zb), BODY, 0.002)
            for z in [zb - 0.05 - 0.014 * k for k in range(5)] + [za + 0.05 + 0.014 * k for k in range(5)]:
                louvres.append(((cx, F - 0.0003, z), (0, -1, 0), (1, 0, 0)))
                cube((cx - 0.07, F - 0.004, z + 0.0015), (cx + 0.07, F, z + 0.0055), BODY, 0.0015)
            pz = zb - 0.16
            cube((cx - 0.03, F - 0.0015, pz - 0.016), (cx + 0.03, F, pz + 0.016), LAB, 0.001)
            text(str(row * 3 + c + 1), (cx, F - 0.0016, pz), 0.022, INK)
            hx, hz = xb - 0.04, (za + 0.16 if row == 0 else zb - 0.16)            # latch near the tiers' meeting line
            cube((hx - 0.014, F - 0.003, hz - 0.06), (hx + 0.014, F, hz + 0.06), HAND, 0.003)
            cube((hx - 0.009, F - 0.018, hz - 0.045), (hx + 0.009, F - 0.003, hz + 0.02), HAND, 0.004)
            cube((hx - 0.004, F - 0.012, hz + 0.03), (hx + 0.004, F - 0.003, hz + 0.05), HAND, 0.0015)
    slots(louvres, 0.14, 0.005, HOLE)


MODELS = {"desk": desk, "desk_screen": desk_screen, "booth": booth, "noticeboard": noticeboard, "whiteboard": whiteboard,
          "info_screen": info_screen, "monitor": monitor, "beam_seats": beam_seats, "reception": reception, "kiosk": kiosk,
          "door": door, "cleaning_cart": cleaning_cart, "server_rack": server_rack, "lockers": lockers}
for key, build in MODELS.items():
    name = f"lsw_{key}"
    if ONLY and key not in ONLY and name not in ONLY:
        continue
    reset()
    build()
    save(name)
