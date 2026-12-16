"""An HDB estate's road, bus stop and void deck at night: a street lamp, the bus stop's route pole, information board and
advertising lightbox, a block-number sign, a parked step-through scooter, a CCTV camera and an AED cabinet on the void
deck's columns, a tree grate and a drain grating, a coupon-parking sign, a pop-up canopy and a getai's line-array PA on
its scaffold tower.
Metres, front on -Y (UE +Y, "N"), bottom at z = 0, centred on x. Wall pieces have their back on the wall at y = 0;
free-standing ones fill y in [-D, 0], the side a pedestrian meets first on -Y. Each piece is built to its listed box and
then fitted to it exactly (RAW prints the size as built and the fit, which should stay within a percent).
One glTF per piece in OUT_DIR/lsw_<name>/.
Run: blender -b --factory-startup --python tools/blender/street.py -- <OUT_DIR> [street_lamp,scooter,...]"""
import bpy, bmesh, sys, os
from math import radians, pi, sin, cos
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import reset, mat, cube, active, keep, export, made

args = sys.argv[sys.argv.index("--") + 1:]
OUT = args[0]
ONLY = {n.removeprefix("lsw_") for n in args[1].split(",")} if len(args) > 1 else None
lin = lambda *c: tuple(v ** 2.2 for v in c)   # picked as sRGB; glTF base colours are linear
cl = lambda t: max(0.0, min(1.0, t))


def obj(bm, m, bevel=0.0, segs=3):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("p")
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new("p", me)
    bpy.context.collection.objects.link(o)
    return keep(o, m, bevel, segs)


def prism(pts, a0, a1, m, axis="y", bevel=0.0, segs=3):
    """Extrude a closed outline: (x, z) points across y = a0..a1, or with axis 'x', (y, z) points across x."""
    bm = bmesh.new()
    P = (lambda u, w, a: (u, a, w)) if axis == "y" else (lambda u, w, a: (a, u, w))
    A = [bm.verts.new(P(u, w, a0)) for u, w in pts]
    B = [bm.verts.new(P(u, w, a1)) for u, w in pts]
    bm.faces.new(A)
    bm.faces.new(B[::-1])
    n = len(pts)
    for i in range(n):
        bm.faces.new((A[i], A[(i + 1) % n], B[(i + 1) % n], B[i]))
    return obj(bm, m, bevel, segs)


def arc(cx, cz, r0, r1, a0, a1, n=20):
    """An annular sector (degrees, from +X towards +Z): an outline for prism()."""
    angs = [radians(a0 + (a1 - a0) * k / n) for k in range(n + 1)]
    return [(cx + r1 * cos(a), cz + r1 * sin(a)) for a in angs] + [(cx + r0 * cos(a), cz + r0 * sin(a)) for a in angs[::-1]]


def ring(r0, r1, z0, z1, m, n=64, bevel=0.0):
    """A washer round the Z axis at the origin."""
    bm = bmesh.new()
    rows = [[bm.verts.new((r * cos(2 * pi * k / n), r * sin(2 * pi * k / n), z)) for k in range(n)]
            for r, z in ((r0, z0), (r1, z0), (r1, z1), (r0, z1))]
    for j in range(4):
        a, b = rows[j], rows[(j + 1) % 4]
        for k in range(n):
            bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))
    return obj(bm, m, bevel)


def cyl(r, z0, z1, m, at=(0, 0), verts=24, r2=None, bevel=0.0):
    if r2 is None:
        bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=z1 - z0, location=(*at, (z0 + z1) / 2))
    else:
        bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r, radius2=r2, depth=z1 - z0, location=(*at, (z0 + z1) / 2))
    return active(m, bevel)


def rod(p0, p1, r, m, verts=16, bevel=0.0):
    """A round bar from p0 to p1."""
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    q = d.to_track_quat("Z", "Y" if abs(d.normalized().y) < 0.9 else "X")
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=d.length, location=(p0 + p1) / 2, rotation=q.to_euler())
    return active(m, bevel)


def bar(p0, p1, w, h, m, bevel=0.0):
    """A flat bar from p0 to p1 (never vertical), w across, h up."""
    p0, p1 = Vector(p0), Vector(p1)
    L = (p1 - p0).length
    o = cube((-L / 2, -w / 2, -h / 2), (L / 2, w / 2, h / 2), m, bevel)
    o.rotation_euler = (p1 - p0).to_track_quat("X", "Z").to_euler()
    o.location = (p0 + p1) / 2
    return o


def ball(at, size, m, segs=24):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segs, ring_count=segs // 2, radius=1, location=at, scale=size)
    return active(m)


def plane(x0, x1, z0, z1, y, m, back=False):
    """A printable face: UVs 0..1, u along +X, v up, facing -Y (back: facing +Y, u along -X, reading right from behind)."""
    rot = (radians(90), 0, radians(180)) if back else (radians(90), 0, 0)
    bpy.ops.mesh.primitive_plane_add(size=1, location=((x0 + x1) / 2, y, (z0 + z1) / 2), rotation=rot)
    o = bpy.context.object
    o.scale = (x1 - x0, z1 - z0, 1)
    return keep(o, m)


def tube(pts, r, m, radii=None, res=3):
    """A smooth bent tube through pts (cables, the lamp's arm), made a mesh at once."""
    cu = bpy.data.curves.new("t", "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.use_fill_caps, cu.resolution_u = "3D", r, res, True, 10
    sp = cu.splines.new("BEZIER")
    sp.bezier_points.add(len(pts) - 1)
    for i, (bp, p) in enumerate(zip(sp.bezier_points, pts)):
        bp.co = p
        bp.handle_left_type = bp.handle_right_type = "AUTO"
        if radii:
            bp.radius = radii[i]
    o = bpy.data.objects.new("t", cu)
    bpy.context.collection.objects.link(o)
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.convert(target="MESH")
    return keep(bpy.context.object, m)


def move(since, M):
    """Transform every part made since index `since` by M (world space)."""
    bpy.context.view_layer.update()
    for o in made[since:]:
        o.matrix_world = M @ o.matrix_world


def save(name, W, D, H):
    bpy.ops.object.select_all(action="DESELECT")
    for o in made:
        o.select_set(True)
    bpy.context.view_layer.objects.active = made[0]
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    bpy.ops.object.convert(target="MESH")          # bevels, booleans, solidify applied: the box is the real one
    vs = [v.co for o in made for v in o.data.vertices]
    mn = [min(v[i] for v in vs) for i in range(3)]
    mx = [max(v[i] for v in vs) for i in range(3)]
    lo, hi = (-W / 2, -D, 0.0), (W / 2, 0.0, H)
    s = [(hi[i] - lo[i]) / (mx[i] - mn[i]) for i in range(3)]
    print("RAW", name, " x ".join(f"{mx[i] - mn[i]:.3f}" for i in range(3)), "fit", " ".join(f"{k:.3f}" for k in s))
    for o in made:
        for v in o.data.vertices:
            v.co = [lo[i] + (v.co[i] - mn[i]) * s[i] for i in range(3)]
    os.makedirs(os.path.join(OUT, name), exist_ok=True)
    export(name, os.path.join(OUT, name, f"{name}.gltf"))
    o = bpy.context.view_layer.objects.active
    o.data.calc_loop_triangles()
    print("DONE", name, f"{W} x {D} x {H}", len(o.data.loop_triangles), "tris", [m.name for m in o.data.materials])


def street_lamp():
    """LTA's LED street lamp: a tapered galvanised pole on a bolted base plate, a swan-neck arm, a flat LED head."""
    reset()
    POLE = mat("Pole", lin(0.6, 0.61, 0.6), 0.45, 0.3)       # hot-dip galvanised, gone dull
    HEAD = mat("Head", lin(0.5, 0.52, 0.54), 0.4, 0.25)
    LAMP = mat("Lamp", lin(1.0, 0.93, 0.8), 0.3, 0.0, 8.0)
    CONC = mat("Concrete", lin(0.56, 0.55, 0.52), 0.9)
    Y = -0.30                                                  # the pole's axis
    cube((-0.30, -0.60, 0.0), (0.30, 0.0, 0.08), CONC, 0.012)           # footing, a hand high out of the verge
    cube((-0.20, Y - 0.20, 0.08), (0.20, Y + 0.20, 0.105), POLE, 0.004)  # base plate
    for sx in (-1, 1):
        for sy in (-1, 1):
            at = (0.15 * sx, Y + 0.15 * sy)
            cyl(0.03, 0.105, 0.11, POLE, at, 16)               # washer, nut, stud
            cyl(0.024, 0.11, 0.132, POLE, at, 6, bevel=0.002)
            cyl(0.012, 0.132, 0.16, POLE, at, 12)
    for k in range(4):                                         # gussets between the bolts
        o = prism([(0.09, 0.105), (0.185, 0.105), (0.185, 0.118), (0.09, 0.32)], -0.006, 0.006, POLE, bevel=0.002)
        o.rotation_euler = (0, 0, radians(90 * k))
        o.location = (0, Y, 0)
    cyl(0.115, 0.105, 0.16, POLE, (0, Y), 32, r2=0.1, bevel=0.003)      # the foot's weld collar
    cyl(0.10, 0.105, 8.40, POLE, (0, Y), 32, r2=0.046)                  # the pole: 200 mm to 92 mm
    cube((-0.042, Y - 0.105, 0.55), (0.042, Y - 0.08, 0.95), POLE, 0.005)  # cable access door, to the road
    for z in (0.58, 0.92):
        rod((0, Y - 0.104, z), (0, Y - 0.109, z), 0.006, POLE, 10)
    tube([(0, Y, 8.25), (0, Y, 8.62), (0, Y - 0.12, 8.86), (0, Y - 0.42, 8.935), (0, -1.06, 8.935)], 0.042, POLE,
         radii=[1, 1, 0.95, 0.9, 0.85], res=6)                  # the outreach arm, out over the road
    cyl(0.054, 8.30, 8.44, POLE, (0, Y), 32, bevel=0.006)               # its sleeve over the pole top
    rod((0, -0.925, 8.935), (0, -0.985, 8.935), 0.05, HEAD, 24, bevel=0.004)   # the head's spigot clamp
    o = prism([(-0.97, 8.885), (-1.585, 8.885), (-1.60, 8.905), (-1.595, 8.93), (-1.30, 8.972), (-0.99, 8.978),
               (-0.97, 8.96)], -0.21, 0.21, HEAD, axis="x", bevel=0.012)
    for v in o.data.vertices:                                  # narrower where the arm goes in
        v.co.x *= 1 - 0.35 * cl((v.co.y + 1.25) / 0.28)
    for x in (-0.12, -0.06, 0.0, 0.06, 0.12):                  # cooling fins on its back
        prism([(-1.12, 8.95), (-1.46, 8.94), (-1.44, 8.972), (-1.14, 9.0)], x - 0.005, x + 0.005, HEAD, axis="x", bevel=0.002)
    cube((-0.15, -1.54, 8.878), (0.15, -1.10, 8.886), LAMP, 0.003)     # the LED panel, lit, underneath
    save("lsw_street_lamp", 0.60, 1.60, 9.00)


def route_pole():
    """The bus stop's pole: a BUS STOP sign at the top, a stack of service-number plates below it."""
    reset()
    POLE = mat("Pole", lin(0.55, 0.57, 0.58), 0.4, 0.3)
    PRINT = mat("Print", lin(0.95, 0.95, 0.95), 0.4)
    TILE = mat("Tile", lin(0.93, 0.93, 0.9), 0.35)
    Y = -0.046                                                 # its clamps' bands touch the wall plane
    cyl(0.04, 0.0, 2.985, POLE, (0, Y), 24)
    cyl(0.041, 2.975, 2.995, POLE, (0, Y), 24, bevel=0.006)             # cap
    cyl(0.04, 0.0, 0.025, POLE, (0, Y), 24, r2=0.04)                     # where it goes into the paving (a seam)
    cube((-0.225, -0.12, 2.40), (0.225, -0.095, 3.0), POLE, 0.005)      # the sign's aluminium tray
    plane(-0.218, 0.218, 2.407, 2.993, -0.1202, PRINT)
    for z in (1.80, 2.32, 2.47, 2.93):                                  # clamps: band round the pole, block to the sign
        cyl(0.046, z - 0.02, z + 0.02, POLE, (0, Y), 24, bevel=0.003)
        cube((-0.03, -0.094, z - 0.018), (0.03, -0.075, z + 0.018), POLE, 0.003)
    cube((-0.02, -0.093, 1.74), (0.02, -0.08, 2.385), POLE, 0.003)      # the plates' backing channel
    for k in range(5):
        z1 = 2.37 - k * 0.125
        cube((-0.15, -0.105, z1 - 0.11), (0.15, -0.093, z1), TILE, 0.003)
    save("lsw_route_pole", 0.45, 0.12, 3.00)


def info_board():
    """The stop's information panel: a glazed aluminium case on two posts, the timetable sheet behind the glass."""
    reset()
    POST = mat("Post", lin(0.45, 0.47, 0.48), 0.4, 0.3)
    FRAME = mat("Frame", lin(0.62, 0.63, 0.64), 0.35, 0.3)
    GLASS = mat("Glass", lin(0.8, 0.85, 0.88), 0.05, 0.0, alpha=0.18)
    PRINT = mat("Print", lin(0.95, 0.95, 0.93), 0.6)
    for x in (-0.36, 0.36):
        cube((x - 0.03, -0.062, 0.0), (x + 0.03, -0.002, 1.88), POST, 0.004)
        cube((x - 0.05, -0.065, 0.0), (x + 0.05, 0.0, 0.008), POST, 0.002)    # flange in the paving
    cube((-0.45, -0.078, 0.90), (0.45, -0.062, 1.90), FRAME, 0.003)         # back sheet
    for lo, hi in (((-0.45, 1.86), (0.45, 1.90)), ((-0.45, 0.90), (0.45, 0.94)),
                   ((-0.45, 0.94), (-0.41, 1.86)), ((0.41, 0.94), (0.45, 1.86))):
        cube((lo[0], -0.147, lo[1]), (hi[0], -0.078, hi[1]), FRAME, 0.004)   # the frame's four rails
    cube((-0.412, -0.138, 0.938), (0.412, -0.134, 1.862), GLASS)
    plane(-0.40, 0.40, 0.95, 1.85, -0.0785, PRINT)
    rod((0.43, -0.146, 1.40), (0.43, -0.15, 1.40), 0.008, POST, 12)       # the case's lock
    save("lsw_info_board", 0.90, 0.15, 1.90)


def block_sign():
    """The block-number sign at the foot of an HDB block: a white box panel on two posts and their plinths."""
    reset()
    PANEL = mat("Panel", lin(0.92, 0.92, 0.9), 0.5)
    POST = mat("Post", lin(0.35, 0.36, 0.37), 0.5, 0.2)
    PRINT = mat("Print", lin(0.12, 0.13, 0.15), 0.5)
    for x in (-0.55, 0.55):
        cube((x - 0.10, -0.20, 0.0), (x + 0.10, 0.0, 0.06), POST, 0.008)    # plinth
        cube((x - 0.04, -0.13, 0.06), (x + 0.04, -0.05, 1.55), POST, 0.005)
    cube((-0.75, -0.19, 0.60), (0.75, -0.13, 1.60), PANEL, 0.008)
    plane(-0.71, 0.71, 0.64, 1.56, -0.1905, PRINT)
    save("lsw_block_sign", 1.50, 0.20, 1.60)


def scooter():
    """A step-through 125 on its centre stand, nose to +X: 12-inch wheels, a top box on the rack, exhaust on its right."""
    reset()
    BODY = mat("Body", lin(0.72, 0.1, 0.1), 0.3, 0.1)
    SEAT = mat("Seat", lin(0.06, 0.055, 0.05), 0.7)
    TYRE = mat("Tyre", lin(0.05, 0.05, 0.05), 0.85)
    METAL = mat("Metal", lin(0.66, 0.67, 0.68), 0.35, 0.3)
    GLASS = mat("Glass", lin(0.82, 0.85, 0.88), 0.08, 0.3)
    TRIM = mat("Trim", lin(0.09, 0.09, 0.1), 0.55)
    TAIL = mat("Tail", lin(0.6, 0.03, 0.03), 0.15)
    FX, RX, AZ = 0.645, -0.60, 0.24                           # axles
    for X, front in ((FX, True), (RX, False)):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.19, minor_radius=0.05, major_segments=40, minor_segments=12,
                                         location=(X, 0, AZ), rotation=(radians(90), 0, 0))
        active(TYRE)                                            # 100/90-12
        o = ring(0.135, 0.152, -0.042, 0.042, METAL, 40)        # rim
        o.rotation_euler, o.location = (radians(90), 0, 0), (X, 0, AZ)
        rod((X, -0.055, AZ), (X, 0.055, AZ), 0.045 if front else 0.075, METAL, 24, bevel=0.004)   # hub; a drum at the back
        rod((X, -0.09, AZ), (X, 0.09, AZ), 0.012, METAL, 10)    # axle
        for k in range(6):
            a = radians(15 + 60 * k)
            rod((X + 0.04 * cos(a), 0, AZ + 0.04 * sin(a)), (X + 0.14 * cos(a), 0, AZ + 0.14 * sin(a)), 0.013, METAL, 8)
    rod((FX, 0.058, AZ), (FX, 0.062, AZ), 0.10, METAL, 32)      # front disc and its caliper
    cube((FX - 0.07, 0.05, 0.29), (FX - 0.02, 0.078, 0.35), TRIM, 0.005)
    for y in (-0.075, 0.075):                                   # fork legs and their sliders
        rod((FX, y, AZ), (0.47, y, 0.80), 0.02, METAL, 16)
        rod((FX + 0.005, y, AZ - 0.02), (FX - 0.041, y, AZ + 0.155), 0.026, TRIM, 16, bevel=0.003)
    prism(arc(FX, AZ, 0.262, 0.276, 8, 135, 24), -0.065, 0.065, BODY, bevel=0.005)    # front mudguard
    prism(arc(RX, AZ, 0.262, 0.274, 95, 200, 16), -0.055, 0.055, TRIM, bevel=0.004)   # rear hugger
    o = prism([(0.26, 0.30), (0.40, 0.30), (0.44, 0.44), (0.52, 0.54), (0.64, 0.60), (0.72, 0.68), (0.72, 0.76),
               (0.66, 0.86), (0.58, 0.93), (0.48, 0.955), (0.42, 0.935), (0.36, 0.80), (0.30, 0.55), (0.26, 0.38)],
              -0.20, 0.20, BODY, bevel=0.03)                     # front cover and leg shield
    for v in o.data.vertices:
        v.co.y *= 1 - 0.3 * cl((v.co.z - 0.35) / 0.6) - 0.25 * cl((v.co.x - 0.5) / 0.22)
    cube((0.715, -0.06, 0.70), (0.728, 0.06, 0.745), GLASS, 0.006)      # position lamp in the nose
    cube((-0.16, -0.17, 0.27), (0.32, 0.17, 0.33), BODY, 0.015)        # floorboard, its mat, the belly under it
    cube((-0.12, -0.145, 0.33), (0.27, 0.145, 0.336), TRIM, 0.002)
    cube((-0.16, -0.14, 0.17), (0.30, 0.14, 0.27), TRIM, 0.02)
    o = prism([(-0.20, 0.27), (-0.06, 0.33), (-0.03, 0.50), (-0.07, 0.70), (-0.40, 0.715), (-0.72, 0.765), (-0.84, 0.74),
               (-0.905, 0.66), (-0.89, 0.59), (-0.70, 0.57), (-0.50, 0.52), (-0.38, 0.42), (-0.30, 0.30)], -0.18, 0.18, BODY,
              bevel=0.03)
    for v in o.data.vertices:                                  # rear body, slimming to the tail, tucked in low
        v.co.y *= (1 - 0.35 * cl((-v.co.x - 0.5) / 0.4)) * (1 - 0.15 * cl((0.6 - v.co.z) / 0.3))
    o = prism([(-0.05, 0.69), (-0.08, 0.775), (-0.33, 0.79), (-0.42, 0.825), (-0.70, 0.855), (-0.78, 0.825), (-0.76, 0.755)],
              -0.15, 0.15, SEAT, bevel=0.03)                     # the seat, a step for the pillion
    for v in o.data.vertices:
        v.co.y *= 1 - 0.3 * cl((v.co.x + 0.25) / 0.18)
    cube((-0.912, -0.09, 0.585), (-0.885, 0.09, 0.655), TAIL, 0.01)    # tail lamp
    cube((-0.87, -0.10, 0.43), (-0.862, 0.10, 0.53), TRIM, 0.003)      # number plate on its bracket
    cube((-0.865, -0.03, 0.50), (-0.80, 0.03, 0.56), TRIM, 0.005)
    for s in (-1, 1):                                          # grab rails, the rack on them, the top box
        tube([(-0.42, 0.165 * s, 0.73), (-0.52, 0.172 * s, 0.80), (-0.70, 0.165 * s, 0.83), (-0.86, 0.14 * s, 0.84)], 0.012, METAL)
    cube((-0.90, -0.15, 0.85), (-0.63, 0.15, 0.865), METAL, 0.004)
    cube((-0.915, -0.182, 0.865), (-0.61, 0.182, 1.025), TRIM, 0.02)
    cube((-0.925, -0.19, 1.02), (-0.60, 0.19, 1.10), TRIM, 0.03)          # its lid, lipped over the box
    cube((-0.918, -0.07, 0.93), (-0.912, 0.07, 0.96), TAIL, 0.002)
    o = prism([(0.38, 0.93), (0.42, 0.99), (0.50, 1.03), (0.585, 1.01), (0.615, 0.965), (0.59, 0.925), (0.48, 0.905)],
              -0.20, 0.20, BODY, bevel=0.02)                     # handlebar cover
    for v in o.data.vertices:
        v.co.y *= 1 - 0.35 * cl((v.co.x - 0.5) / 0.115)
    cube((0.595, -0.09, 0.935), (0.625, 0.09, 0.985), GLASS, 0.012)    # headlamp
    rod((0.47, -0.31, 0.985), (0.47, 0.31, 0.985), 0.011, METAL, 12)
    for s in (-1, 1):
        rod((0.47, 0.205 * s, 0.985), (0.47, 0.315 * s, 0.985), 0.018, TRIM, 16, bevel=0.004)   # grip, bar end, lever
        rod((0.47, 0.315 * s, 0.985), (0.47, 0.33 * s, 0.985), 0.02, METAL, 16, bevel=0.003)
        rod((0.50, 0.21 * s, 0.995), (0.525, 0.31 * s, 0.985), 0.006, METAL, 8)
        y0, y1 = sorted((0.17 * s, 0.205 * s))
        cube((0.45, y0, 0.965), (0.50, y1, 1.005), TRIM, 0.006)        # switch block
        rod((0.47, 0.17 * s, 1.0), (0.445, 0.27 * s, 1.10), 0.007, METAL, 8)   # mirror stalk, head, glass
        ball((0.44, 0.288 * s, 1.106), (0.022, 0.062, 0.042), TRIM)
        ball((0.42, 0.288 * s, 1.106), (0.003, 0.054, 0.035), GLASS)
        rod((-0.20, 0.11 * s, 0.20), (-0.29, 0.13 * s, 0.012), 0.012, METAL, 10)   # centre stand legs
    rod((-0.29, -0.15, 0.012), (-0.29, 0.15, 0.012), 0.012, METAL, 10)
    prism([(-0.66, 0.19), (-0.67, 0.29), (-0.56, 0.36), (-0.14, 0.36), (-0.09, 0.30), (-0.11, 0.21), (-0.30, 0.15),
           (-0.56, 0.16)], 0.06, 0.15, METAL, bevel=0.02)       # the CVT case / swingarm, left side
    cube((-0.30, -0.10, 0.15), (-0.08, 0.06, 0.34), TRIM, 0.03)        # engine
    rod((-0.63, 0.13, 0.30), (-0.54, 0.13, 0.60), 0.016, METAL, 12)    # shock and its spring
    rod((-0.62, 0.13, 0.34), (-0.56, 0.13, 0.54), 0.027, TRIM, 12)
    tube([(-0.12, -0.06, 0.18), (-0.22, -0.12, 0.20), (-0.36, -0.165, 0.27)], 0.02, METAL)   # exhaust, right side
    rod((-0.36, -0.165, 0.27), (-0.80, -0.165, 0.33), 0.055, METAL, 20, bevel=0.01)
    rod((-0.80, -0.165, 0.33), (-0.815, -0.165, 0.332), 0.05, TRIM, 20)
    rod((-0.81, -0.165, 0.33), (-0.85, -0.165, 0.335), 0.018, METAL, 12)
    bar((-0.45, -0.224, 0.29), (-0.72, -0.224, 0.325), 0.006, 0.07, TRIM, 0.002)   # its heat guard
    save("lsw_scooter", 1.85, 0.70, 1.15)


def cctv():
    """A void deck's bullet camera on its round junction box, tipped down a little, lens out to -Y."""
    reset()
    BODY = mat("Body", lin(0.9, 0.9, 0.88), 0.4)
    LENS = mat("Lens", lin(0.02, 0.02, 0.03), 0.08, 0.2)
    LED = mat("Led", lin(1.0, 0.05, 0.03), 0.3, 0.0, 6.0)
    rod((0, 0, 0.10), (0, -0.045, 0.10), 0.10, BODY, 32, bevel=0.008)     # junction box on the wall
    rod((0, -0.045, 0.10), (0, -0.08, 0.10), 0.022, BODY, 16, bevel=0.003)
    ball((0, -0.09, 0.098), (0.026, 0.026, 0.026), BODY, 16)            # the bracket's ball joint
    tube([(0, -0.07, 0.07), (0, -0.05, 0.072), (0, -0.045, 0.075)], 0.005, LENS)   # cable into the box
    s = len(made)
    rod((0, -0.09, 0.098), (0, -0.11, 0.13), 0.014, BODY, 12)
    rod((0, -0.095, 0.135), (0, -0.262, 0.135), 0.04, BODY, 24, bevel=0.006)   # the camera
    prism(arc(0, 0.135, 0.046, 0.052, -10, 190, 18), -0.29, -0.09, BODY, bevel=0.002)   # sun shield
    rod((0, -0.262, 0.14), (0, -0.269, 0.14), 0.024, LENS, 24, bevel=0.002)
    rod((0, -0.262, 0.106), (0, -0.267, 0.106), 0.004, LED, 8)
    move(s, Matrix.Translation((0, -0.09, 0.098)) @ Matrix.Rotation(radians(8), 4, "X") @ Matrix.Translation((0, 0.09, -0.098)))
    save("lsw_cctv", 0.20, 0.30, 0.20)


def aed():
    """A wall AED cabinet: a green steel tray, a door with a window onto the defibrillator, the heart-and-bolt sign."""
    reset()
    BODY = mat("Body", lin(0.05, 0.5, 0.28), 0.4)
    GLASS = mat("Glass", lin(0.85, 0.9, 0.9), 0.05, 0.0, alpha=0.22)
    PRINT = mat("Print", lin(0.95, 0.95, 0.95), 0.5)
    DEV = mat("Device", lin(0.95, 0.72, 0.1), 0.45)
    METAL = mat("Metal", lin(0.7, 0.71, 0.72), 0.3, 0.3)
    tray = cube((-0.20, -0.155, 0.0), (0.20, 0.0, 0.50), BODY, 0.006)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, -0.106, 0.25), scale=(0.376, 0.188, 0.476))
    cut = bpy.context.object
    cut.display_type = "WIRE"
    cut.data.materials.append(BODY)                    # else the cut faces bring an empty slot
    b = tray.modifiers.new("hollow", "BOOLEAN")
    b.operation, b.object = "DIFFERENCE", cut
    for lo, hi in (((-0.197, 0.003), (0.197, 0.05)), ((-0.197, 0.31), (0.197, 0.497)),
                   ((-0.197, 0.05), (-0.16, 0.31)), ((0.16, 0.05), (0.197, 0.31))):
        cube((lo[0], -0.168, lo[1]), (hi[0], -0.157, hi[1]), BODY, 0.003)   # the door, 2 mm proud of the tray
    cube((-0.163, -0.165, 0.047), (0.163, -0.161, 0.313), GLASS)
    plane(-0.165, 0.165, 0.33, 0.48, -0.1685, PRINT)
    rod((0.178, -0.1735, 0.13), (0.178, -0.1735, 0.25), 0.0065, METAL, 12)   # handle on its standoffs
    for z in (0.135, 0.245):
        rod((0.178, -0.167, z), (0.178, -0.174, z), 0.005, METAL, 10)
    for z in (0.07, 0.38):
        cyl(0.006, z, z + 0.05, METAL, (-0.193, -0.169), 10)            # hinges
    cube((-0.11, -0.115, 0.012), (0.11, -0.03, 0.26), DEV, 0.02)        # the AED inside, its carry handle
    bar((-0.05, -0.072, 0.275), (0.05, -0.072, 0.275), 0.025, 0.018, DEV, 0.006)
    for x in (-0.05, 0.05):
        cube((x - 0.012, -0.084, 0.255), (x + 0.012, -0.06, 0.28), DEV, 0.004)
    save("lsw_aed", 0.40, 0.18, 0.50)


def ad_panel():
    """The shelter's double-sided advertising lightbox on two legs: poster lit on the road side, plain light behind."""
    reset()
    FRAME = mat("Frame", lin(0.7, 0.71, 0.73), 0.35, 0.3)
    POSTER = mat("Poster", lin(0.92, 0.92, 0.92), 0.4, 0.0, 2.0)
    LIGHT = mat("Light", lin(0.95, 0.95, 0.9), 0.4, 0.0, 2.0)
    cube((-0.645, -0.187, 0.255), (0.645, -0.063, 2.095), FRAME, 0.004)   # the box
    for y0, y1 in ((-0.205, -0.19), (-0.06, -0.045)):                     # front and back doors' bezels
        for lo, hi in (((-0.65, 2.04), (0.65, 2.10)), ((-0.65, 0.25), (0.65, 0.31)),
                       ((-0.65, 0.31), (-0.59, 2.04)), ((0.59, 0.31), (0.65, 2.04))):
            cube((lo[0], y0, lo[1]), (hi[0], y1, hi[1]), FRAME, 0.004)
    plane(-0.59, 0.59, 0.31, 2.04, -0.195, POSTER)
    plane(-0.59, 0.59, 0.31, 2.04, -0.055, LIGHT, back=True)
    for x in (-0.50, 0.50):
        cube((x - 0.05, -0.165, 0.0), (x + 0.05, -0.085, 0.26), FRAME, 0.004)   # leg, foot plate, its bolts
        cube((x - 0.08, -0.25, 0.0), (x + 0.08, 0.0, 0.012), FRAME, 0.003)
        for dx in (-0.055, 0.055):
            for y in (-0.225, -0.025):
                cyl(0.009, 0.012, 0.022, FRAME, (x + dx, y), 6)
    save("lsw_ad_panel", 1.30, 0.25, 2.10)


def tree_guard():
    """A cast-iron tree grate: rings and spokes round the trunk hole, in an angle-iron frame."""
    reset()
    IRON = mat("Iron", lin(0.22, 0.21, 0.2), 0.6, 0.3)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0.05), scale=(1.02, 1.02, 0.3))
    clip = bpy.context.object
    clip.display_type = "WIRE"
    clip.data.materials.append(IRON)
    for lo, hi in (((-0.55, -0.55), (0.55, -0.51)), ((-0.55, 0.51), (0.55, 0.55)),
                   ((-0.55, -0.51), (-0.51, 0.51)), ((0.51, -0.51), (0.55, 0.51))):
        cube((lo[0], lo[1], 0.0), (hi[0], hi[1], 0.10), IRON, 0.003)
    ring(0.20, 0.235, 0.05, 0.10, IRON, 64, bevel=0.003)                 # the lip round the trunk
    for k in range(7):
        r0 = 0.275 + 0.065 * k
        o = ring(r0, r0 + 0.025, 0.07, 0.098, IRON, 64 if r0 < 0.45 else 96)
        if r0 + 0.025 > 0.51:                                          # clipped square by the frame
            b = o.modifiers.new("clip", "BOOLEAN")
            b.operation, b.object = "INTERSECT", clip
    for k in range(24):                                                # spokes, a hair lower than the rings
        a = 2 * pi * (k + 0.5) / 24
        re = 0.53 / max(abs(cos(a)), abs(sin(a)))
        bar((0.23 * cos(a), 0.23 * sin(a), 0.0785), (re * cos(a), re * sin(a), 0.0785), 0.02, 0.037, IRON)
    save("lsw_tree_guard", 1.10, 1.10, 0.10)


def drain():
    """A roadside drain grating: bars across the channel in a frame, two ribs under them."""
    reset()
    IRON = mat("Iron", lin(0.22, 0.21, 0.2), 0.6, 0.3)
    for lo, hi in (((-0.30, -0.20), (0.30, -0.17)), ((-0.30, 0.17), (0.30, 0.20)),
                   ((-0.30, -0.17), (-0.27, 0.17)), ((0.27, -0.17), (0.30, 0.17))):
        cube((lo[0], lo[1], 0.0), (hi[0], hi[1], 0.03), IRON, 0.003)
    for k in range(15):
        x = -0.252 + k * 0.036
        cube((x - 0.007, -0.17, 0.004), (x + 0.007, 0.17, 0.029), IRON, 0.002)
    for y in (-0.06, 0.06):
        cube((-0.27, y - 0.008, 0.0), (0.27, y + 0.008, 0.016), IRON)
    save("lsw_drain", 0.60, 0.40, 0.03)


def coupon_sign():
    """A car park's coupon-parking sign: a white aluminium plate on its channels, clamped to a round post."""
    reset()
    POST = mat("Post", lin(0.55, 0.56, 0.57), 0.4, 0.3)
    PANEL = mat("Panel", lin(0.93, 0.93, 0.92), 0.45)
    PRINT = mat("Print", lin(0.95, 0.95, 0.95), 0.45)
    Y = -0.035
    cyl(0.035, 0.0, 1.76, POST, (0, Y), 24)
    cyl(0.035, 1.755, 1.772, POST, (0, Y), 24, bevel=0.005)
    for z in (1.32, 1.68):
        cube((-0.30, -0.094, z - 0.02), (0.30, -0.08, z + 0.02), POST, 0.003)    # channel behind the plate
        cube((-0.045, -0.08, z - 0.025), (0.045, -0.06, z + 0.025), POST, 0.004) # clamp block on the post
    cube((-0.35, -0.10, 1.20), (0.35, -0.094, 1.80), PANEL, 0.002)
    plane(-0.345, 0.345, 1.205, 1.795, -0.1003, PRINT)
    save("lsw_coupon_sign", 0.70, 0.10, 1.80)


def gazebo():
    """A 3 m pop-up canopy: four telescopic legs, scissor trusses round the eaves and to the centre, a peaked blue roof."""
    reset()
    CANVAS = mat("Canvas", lin(0.12, 0.3, 0.62), 0.8)
    FRAME = mat("Frame", lin(0.78, 0.79, 0.8), 0.35, 0.3)
    L, ZE, ZP = 1.45, 2.02, 2.38                       # legs at the corners; the canvas's eave and peak
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * L, sy * L
            for h, z0, z1, bv in ((0.05, 0.0, 0.01, 0.002), (0.025, 0.01, 0.06, 0.004), (0.02, 0.01, 1.25, 0.003),
                                  (0.016, 1.2, 1.98, 0.003), (0.024, 1.18, 1.25, 0.004), (0.032, 1.76, 1.82, 0.005),
                                  (0.035, 1.95, 2.02, 0.006)):
                cube((x - h, y - h, z0), (x + h, y + h, z1), FRAME, bv)   # foot, cup, legs, lock collar, slider, top
            rod((x + 0.024 * sx, y, 1.215), (x + 0.034 * sx, y, 1.215), 0.006, FRAME, 8)   # the height pin

    def scissor(A, B, top, bot, n, nrm):
        A, B, nrm = Vector(A), Vector(B), Vector((*nrm, 0)) * 0.007
        P = lambda t, z: (A + (B - A) * t).to_3d() + Vector((0, 0, z))
        for i in range(n):
            t0, t1 = i / n, (i + 1) / n
            bar(P(t0, top(t0)) + nrm, P(t1, bot(t1)) + nrm, 0.012, 0.024, FRAME, 0.002)
            bar(P(t0, bot(t0)) - nrm, P(t1, top(t1)) - nrm, 0.012, 0.024, FRAME, 0.002)
            m = P((t0 + t1) / 2, (top((t0 + t1) / 2) + bot((t0 + t1) / 2)) / 2)
            rod(m - nrm * 3, m + nrm * 3, 0.006, FRAME, 8)                # the pivot bolt
    for A, B, nrm in ((((-L, -L)), (L, -L), (0, -1)), ((-L, L), (L, L), (0, 1)), ((-L, -L), (-L, L), (-1, 0)), ((L, -L), (L, L), (1, 0))):
        scissor(A, B, lambda t: 1.99, lambda t: 1.79, 3, nrm)
    for sx in (-1, 1):
        for sy in (-1, 1):
            scissor((sx * L, sy * L), (0, 0), lambda t: 1.99 + 0.31 * t, lambda t: 1.79 + 0.33 * t, 2, (-sy * 0.7071, sx * 0.7071))
    cyl(0.028, 2.10, 2.34, FRAME, (0, 0), 16, bevel=0.003)             # centre pole and its cap
    cyl(0.06, 2.33, 2.35, FRAME, (0, 0), 24, bevel=0.004)
    nu, nv = 16, 12
    for k in range(4):                                                 # the roof: four faces, a little slack between rafters
        R = Matrix.Rotation(radians(90 * k), 3, "Z")
        bm = bmesh.new()
        rows = [[bm.verts.new(R @ Vector((1.5 * u * (1 - v), -1.5 * (1 - v),
                                          ZE + (ZP - ZE) * v - 0.035 * cos(pi * u / 2) * sin(pi * v) * (1 - v) * 2)))
                 for u in (-1 + 2 * i / nu for i in range(nu + 1))] for v in (j / nv for j in range(nv))]
        peak = bm.verts.new((0, 0, ZP))
        for j in range(nv - 1):
            for i in range(nu):
                bm.faces.new((rows[j][i], rows[j][i + 1], rows[j + 1][i + 1], rows[j + 1][i]))
        for i in range(nu):
            bm.faces.new((rows[-1][i], rows[-1][i + 1], peak))
        o = obj(bm, CANVAS)
        o.modifiers.new("s", "SOLIDIFY").thickness = 0.003
    for lo, hi in (((-1.5, -1.5), (1.5, -1.497)), ((-1.5, 1.497), (1.5, 1.5)),
                   ((-1.5, -1.497), (-1.497, 1.497)), ((1.497, -1.497), (1.5, 1.497))):
        cube((lo[0], lo[1], 1.80), (hi[0], hi[1], ZE), CANVAS)          # the valance
    ball((0, 0, ZP), (0.07, 0.07, 0.02), CANVAS, 16)                    # the peak's sewn cap
    save("lsw_gazebo", 3.00, 3.00, 2.40)


def speaker_stack():
    """A getai's PA: a scaffold tower, two subs on its boarded deck, a four-box line array hung under its top."""
    reset()
    FRAME = mat("Frame", lin(0.6, 0.61, 0.62), 0.4, 0.3)      # galvanised tube
    CAB = mat("Cabinet", lin(0.05, 0.05, 0.055), 0.8)
    GRILLE = mat("Grille", lin(0.09, 0.09, 0.1), 0.6, 0.2)
    BOARD = mat("Board", lin(0.55, 0.42, 0.26), 0.8)
    CABLE = mat("Cable", lin(0.02, 0.02, 0.02), 0.5)
    SX, SY, R = 0.525, 0.325, 0.024                             # standards at the corners, 48 mm tube
    tb = lambda p0, p1: rod(p0, p1, R, FRAME, 16)
    cp = lambda x, y, z: cube((x - 0.03, y - 0.03, z - 0.035), (x + 0.03, y + 0.03, z + 0.035), FRAME, 0.008)   # coupler
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * SX, sy * SY
            cube((x - 0.075, y - 0.075, 0.0), (x + 0.075, y + 0.075, 0.008), FRAME, 0.002)   # base jack
            cyl(0.016, 0.008, 0.12, FRAME, (x, y), 12)
            cyl(0.045, 0.06, 0.08, FRAME, (x, y), 6, bevel=0.003)
            cyl(R, 0.10, 2.49, FRAME, (x, y), 16)
            cyl(R + 0.002, 2.48, 2.50, FRAME, (x, y), 16, bevel=0.004)
    for sy, zs in ((-1, (0.18, 0.68, 2.33)), (1, (0.18, 0.68, 1.55, 2.33))):   # ledgers on the front and back faces
        for z in zs:
            tb((-SX - 0.04, sy * (SY + 0.05), z), (SX + 0.04, sy * (SY + 0.05), z))
            for sx in (-1, 1):
                cp(sx * SX, sy * (SY + 0.025), z)
    for sx in (-1, 1):
        for z in (0.23, 1.55):                                   # side ledgers, outside
            tb((sx * (SX + 0.05), -SY - 0.04, z), (sx * (SX + 0.05), SY + 0.04, z))
            for sy in (-1, 1):
                cp(sx * (SX + 0.025), sy * SY, z)
        for z in (0.73, 2.38):                                   # transoms under the deck and at the top, inside
            tb((sx * (SX - 0.05), -SY - 0.04, z), (sx * (SX - 0.05), SY + 0.04, z))
            for sy in (-1, 1):
                cp(sx * (SX - 0.025), sy * SY, z)
        for (y0, z0), (y1, z1) in (((-SY, 0.30), (SY, 1.48)), ((SY, 1.62), (-SY, 2.28))):   # side braces
            tb((sx * (SX + 0.05), y0, z0), (sx * (SX + 0.05), y1, z1))
            cp(sx * (SX + 0.025), y0, z0)
            cp(sx * (SX + 0.025), y1, z1)
        cp(sx * (SX - 0.05), -0.02, 2.405)
    tb((-0.53, -0.02, 2.43), (0.53, -0.02, 2.43))               # the tube the array hangs from
    for k in range(4):                                          # scaffold boards, a gap at the back for the cables
        y0 = -0.35 + k * 0.155
        cube((-0.50, y0, 0.754), (0.50, y0 + 0.145, 0.79), BOARD, 0.004)
    for x0, x1 in ((-0.47, -0.01), (0.01, 0.47)):              # two 18-inch subs
        cube((x0, -0.29, 0.79), (x1, 0.25, 1.29), CAB, 0.008)
        for lo, hi in (((x0, 0.79), (x1, 0.815)), ((x0, 1.265), (x1, 1.29)), ((x0, 0.815), (x0 + 0.025, 1.265)),
                       ((x1 - 0.025, 0.815), (x1, 1.265))):
            cube((lo[0], -0.30, lo[1]), (hi[0], -0.29, hi[1]), CAB, 0.003)
        cube((x0 + 0.025, -0.297, 0.815), (x1 - 0.025, -0.29, 1.265), GRILLE, 0.002)
        rod((x0 + 0.23, 0.25, 1.10), (x0 + 0.23, 0.265, 1.10), 0.02, CABLE, 12)   # speakON plug at the back
    for sx in (-1, 1):                                          # the fly frame and its two chains
        cube((sx * 0.44 - 0.015, -0.25, 2.26), (sx * 0.44 + 0.015, 0.20, 2.30), FRAME, 0.004)
        rod((sx * 0.30, -0.02, 2.30), (sx * 0.30, -0.02, 2.41), 0.008, FRAME, 8)
    for y in (-0.22, 0.17):
        cube((-0.455, y - 0.015, 2.26), (0.455, y + 0.015, 2.30), FRAME, 0.004)
    p = Vector((0, -0.24, 2.25))
    for a in (1, 3, 6, 10):                                     # the array: wedge boxes hinged at the front, splaying
        M = Matrix.Translation(p) @ Matrix.Rotation(radians(a), 4, "X")
        s = len(made)
        prism([(0, 0), (0.40, 0), (0.40, -0.165), (0, -0.215)], -0.45, 0.45, CAB, axis="x", bevel=0.006)
        cube((-0.43, -0.004, -0.2), (0.43, 0.006, -0.015), GRILLE, 0.002)
        for sx in (-1, 1):
            x0, x1 = sorted((sx * 0.45, sx * 0.458))
            cube((x0, 0.03, -0.19), (x1, 0.32, -0.03), FRAME, 0.002)   # rigging plates
        move(s, M)
        p = M @ Vector((0, 0, -0.218))
    tube([(0.22, 0.12, 2.03), (0.22, 0.25, 1.98), (0.25, 0.31, 1.75), (0.27, 0.31, 1.0), (0.28, 0.31, 0.3),
          (0.27, 0.31, 0.10), (0.25, 0.305, 0.02), (0.18, 0.30, 0.0095), (-0.1, 0.25, 0.0095)], 0.009, CABLE, res=2)
    tube([(-0.24, 0.26, 1.10), (-0.25, 0.30, 1.06), (-0.28, 0.31, 0.95), (-0.29, 0.31, 0.4), (-0.30, 0.31, 0.10),
          (-0.28, 0.305, 0.02), (-0.21, 0.30, 0.0095), (0.0, 0.27, 0.0095)], 0.009, CABLE, res=2)
    save("lsw_speaker_stack", 1.20, 0.80, 2.50)


for f in (street_lamp, route_pole, info_board, block_sign, scooter, cctv, aed, ad_panel, tree_guard, drain,
          coupon_sign, gazebo, speaker_stack):
    if ONLY is None or f.__name__ in ONLY:
        f()
