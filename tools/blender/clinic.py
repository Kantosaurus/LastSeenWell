"""The clinic family: a Singapore polyclinic, the A&E corridor, an ambulance, a nursing home, a lab and a control room.
Stainless dressing trolley, examination couch, blood-pressure monitor on its stand, ambulance stretcher, electric
hospital bed, lab bench, reagent shelf, control-room console, drip stand, doctor's stool, folding privacy screen,
sharps bin and a hand-rub dispenser. Metres, back on the wall at y = 0, front on -Y (UE +Y, "N"), bottom at z = 0,
centred on x (free-standing round things: their box centred on x, spanning y in [-D, 0]).
One glTF per model in OUT_DIR/lsw_<name>/.
Run: blender -b --factory-startup --python tools/blender/clinic.py -- <OUT_DIR> [name,name,...]"""
import bpy, bmesh, sys, os
from math import radians, sin, cos, tan, atan2, asin, acos, sqrt, pi
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import reset, mat, cube, active, keep, made, export

ARGS = sys.argv[sys.argv.index("--") + 1:]
OUT = ARGS[0]
ONLY = set(ARGS[1].split(",")) if len(ARGS) > 1 else None
lin = lambda *c: tuple(v ** 2.2 for v in c)   # picked as sRGB; glTF base colours are linear


# ---- parts -------------------------------------------------------------------------------------------------------
def cyl(r, p0, p1, m, verts=24, bevel=0.0, r2=None):
    """A cylinder (a cone if r2 is given, r at p0) from p0 to p1."""
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    rot = d.to_track_quat("Z", "Y").to_euler()
    if r2 is None:
        bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=d.length, location=(p0 + p1) / 2, rotation=rot)
    else:
        bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r, radius2=r2, depth=d.length, location=(p0 + p1) / 2,
                                        rotation=rot)
    return active(m, bevel)


def ball(r, p, m, segs=16):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segs, ring_count=segs // 2, radius=r, location=p)
    return active(m)


def mesh_obj(bm, m, bevel=0.0, solidify=0.0):
    me = bpy.data.meshes.new("p")
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new("p", me)
    bpy.context.collection.objects.link(o)
    if solidify:   # centred on the sheet, so a wall's thickness doesn't push the model's box out
        s = o.modifiers.new("s", "SOLIDIFY")
        s.thickness, s.offset = solidify, 0.0
    return keep(o, m, bevel)


def solid(poly, vec, m, bevel=0.0):
    """The polygon poly (3D points, in order) swept along vec: a prism."""
    bm = bmesh.new()
    f = bm.faces.new([bm.verts.new(p) for p in poly])
    r = bmesh.ops.extrude_face_region(bm, geom=[f])
    bmesh.ops.translate(bm, vec=Vector(vec), verts=[e for e in r["geom"] if isinstance(e, bmesh.types.BMVert)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return mesh_obj(bm, m, bevel)


def ribbon(pts, wvec, m, thick=0.002, closed=False, bevel=0.0):
    """A sheet swept from the polyline pts along wvec (a strap, a sheet of paper, a pleated curtain, a tray's wall)."""
    bm = bmesh.new()
    a = [bm.verts.new(p) for p in pts]
    b = [bm.verts.new(Vector(p) + Vector(wvec)) for p in pts]
    n = len(pts)
    for i in range(n if closed else n - 1):
        j = (i + 1) % n
        bm.faces.new((a[i], a[j], b[j], b[i]))
    return mesh_obj(bm, m, bevel, thick)


def pipe(pts, r, m, fillet=0.0, closed=False, sides=12):
    """A round tube along the polyline pts, its corners bent to radius ~fillet, its open ends capped."""
    pts = [Vector(p) for p in pts]
    n, path = len(pts), []
    for i, p in enumerate(pts):
        if fillet and (closed or 0 < i < n - 1):
            a, b = pts[i - 1], pts[(i + 1) % n]
            u, v = a - p, b - p
            ang = u.angle(v)
            if ang < pi - 1e-3:
                t = min(fillet / tan(ang / 2), u.length / 2, v.length / 2)
                t1, t2 = p + u.normalized() * t, p + v.normalized() * t
                path += [(1 - s) ** 2 * t1 + 2 * s * (1 - s) * p + s * s * t2 for s in (k / 6 for k in range(7))]
                continue
        path.append(p)
    cu = bpy.data.curves.new("pipe", "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.use_fill_caps = "3D", r, max(0, sides // 2 - 2), True
    sp = cu.splines.new("POLY")
    sp.points.add(len(path) - 1)
    for q, c in zip(sp.points, path):
        q.co = (*c, 1)
    sp.use_cyclic_u = closed
    co = bpy.data.objects.new("pipe", cu)
    bpy.context.collection.objects.link(co)
    me = bpy.data.meshes.new_from_object(co.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(co)
    o = bpy.data.objects.new("p", me)
    bpy.context.collection.objects.link(o)
    return keep(o, m)


def rrect(x0, x1, y0, y1, rad, seg=4):
    """A rounded rectangle's outline (2D, counter-clockwise)."""
    pts = []
    for cx, cy, a0 in ((x1 - rad, y1 - rad, 0), (x0 + rad, y1 - rad, 90), (x0 + rad, y0 + rad, 180), (x1 - rad, y0 + rad, 270)):
        pts += [(cx + rad * cos(radians(a0 + 90 * k / seg)), cy + rad * sin(radians(a0 + 90 * k / seg))) for k in range(seg + 1)]
    return pts


def screen(x0, x1, y0, y1, m):
    """A flat plane in the XY plane (UV 0..1, u along +X, v along +Y), facing +Z; place() tilts it into position."""
    bpy.ops.mesh.primitive_plane_add(size=1, location=((x0 + x1) / 2, (y0 + y1) / 2, 0))
    o = bpy.context.object
    o.scale = (x1 - x0, y1 - y0, 1)
    o.data.materials.append(m)
    made.append(o)
    return o


def screen_front(x0, x1, z0, z1, y, m):
    """A plane facing -Y at y, UV 0..1 over it, u along +X, v up (the game lights a UI image on it)."""
    bpy.ops.mesh.primitive_plane_add(size=1, location=((x0 + x1) / 2, y, (z0 + z1) / 2), rotation=(radians(90), 0, 0))
    o = bpy.context.object
    o.scale = (x1 - x0, z1 - z0, 1)
    o.data.materials.append(m)
    made.append(o)
    return o


def place(objs, loc=(0, 0, 0), rz=0.0, rx=0.0, ry=0.0):
    """Turn a group of parts built about the origin (about X, then Y, then Z) and move it to loc."""
    M = Matrix.Translation(loc) @ Matrix.Rotation(rz, 4, "Z") @ Matrix.Rotation(ry, 4, "Y") @ Matrix.Rotation(rx, 4, "X")
    bpy.context.view_layer.update()   # so matrix_world holds any location/scale set since the part was made
    for o in objs:
        o.matrix_world = M @ o.matrix_world
    return objs


def since(k):
    return made[k:]


def castor(r, w, top, wheel, fork):
    """A swivel castor at the origin rolling along X: tyre, hub, fork cheeks, swivel plate, a stem up to z = top."""
    k = len(made)
    cyl(r, (0, -w / 2, r), (0, w / 2, r), wheel, 20, min(0.004, w / 5))
    cyl(r * 0.45, (0, -w / 2 - 0.003, r), (0, w / 2 + 0.003, r), fork, 12)
    for s in (-1, 1):
        y0, y1 = sorted((s * (w / 2 + 0.004), s * (w / 2 + 0.008)))
        cube((-r * 0.35, y0, r * 0.85), (r * 0.35, y1, 2 * r + 0.012), fork, 0.0015)
    cube((-r * 0.5, -w / 2 - 0.008, 2 * r + 0.008), (r * 0.5, w / 2 + 0.008, 2 * r + 0.018), fork, 0.002)
    if top > 2 * r + 0.02:
        cyl(0.008, (0, 0, 2 * r + 0.018), (0, 0, top), fork, 12)
    return since(k)


def star(R, legw, z0, z1, hub_r, hub_z1, cr, cw, leg, wheel, fork, n=5, rot=9.0, drop=0.008):
    """A five-castor base about the origin. Its legs turned 9 degrees off the axes, so its box is square."""
    for k in range(n):
        t = radians(rot + 360 * k / n)
        o = cube((0, -legw / 2, z0), (R + legw * 0.45, legw / 2, z1), leg, 0.003)
        for v in o.data.vertices:          # the leg thins and drops toward its tip
            if v.co.x > R * 0.5:
                v.co.y *= 0.75
                if v.co.z > z0 + 1e-4:
                    v.co.z -= drop
        o.rotation_euler.z = t
        place(castor(cr, cw, z0, wheel, fork), (R * cos(t), R * sin(t), 0), t)
    cyl(hub_r, (0, 0, z0 - 0.004), (0, 0, hub_z1), leg, 24, 0.004)


def bake():
    """Put every part's transform into its mesh."""
    bpy.ops.object.select_all(action="DESELECT")
    for o in made:
        o.select_set(True)
    bpy.context.view_layer.objects.active = made[0]
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)


def save(name):
    """Seat the model in its box (centred on x, back at y = 0, bottom at z = 0), export, print its size and triangles."""
    bake()
    dg = bpy.context.evaluated_depsgraph_get()
    pts = [Vector(c) for o in made for c in o.evaluated_get(dg).bound_box]
    mn = [min(p[i] for p in pts) for i in range(3)]
    mx = [max(p[i] for p in pts) for i in range(3)]
    off = Vector((-(mn[0] + mx[0]) / 2, -mx[1], -mn[2]))
    for o in made:
        o.location += off
    bake()
    os.makedirs(os.path.join(OUT, name), exist_ok=True)
    export(name, os.path.join(OUT, name, f"{name}.gltf"))
    me = bpy.context.view_layer.objects.active.data
    vs = [v.co for v in me.vertices]
    size = [max(v[i] for v in vs) - min(v[i] for v in vs) for i in range(3)]
    print("CLINIC %s  %.3f x %.3f x %.3f  tris %d  slots %s  (seated by %.4f %.4f %.4f)" % (
        name, *size, sum(len(p.vertices) - 2 for p in me.polygons), [m.name for m in me.materials], *off))


# ---- shared looks ------------------------------------------------------------------------------------------------
def steel(name="Frame", rgb=(0.74, 0.75, 0.77), rough=0.3):
    return mat(name, lin(*rgb), rough, 0.3)   # mostly dielectric: fully metallic reads black at night


def rubber():
    return mat("Rubber", lin(0.09, 0.09, 0.095), 0.7)


# ---- the models --------------------------------------------------------------------------------------------------
def trolley():
    """Stainless two-tier dressing trolley: pressed trays with lips and rolled rims, four round posts with bumpers,
    a push handle on the +X end, 75 mm castors."""
    FRAME, TRAY, RUB = steel(), steel("Tray", (0.68, 0.69, 0.7), 0.38), rubber()
    X0, X1, Y0, Y1 = -0.297, 0.235, -0.447, -0.003
    ins, cr = 0.035, 0.0375
    for z0, z1 in ((0.30, 0.329), (0.80, 0.832)):
        out = rrect(X0, X1, Y0, Y1, 0.025)
        solid([(x, y, z0) for x, y in out], (0, 0, 0.005), TRAY, 0.0015)          # the tray's floor
        ribbon([(x, y, z0) for x, y in out], (0, 0, z1 - z0), TRAY, 0.0025, closed=True)   # its lip
        pipe([(x, y, z1) for x, y in out], 0.003, TRAY, closed=True, sides=8)    # the rolled rim
    posts = [(x, y) for x in (X0 + ins, X1 - ins) for y in (Y0 + ins, Y1 - ins)]
    for x, y in posts:
        cyl(0.0125, (x, y, 2 * cr + 0.018), (x, y, 0.80), FRAME, 20)
        cyl(0.0135, (x, y, 0.329), (x, y, 0.345), FRAME, 20, 0.002)                 # the bottom tray's collar
        place(castor(cr, 0.026, 2 * cr + 0.018, RUB, FRAME), (x, y, 0))
        bpy.ops.mesh.primitive_torus_add(major_radius=0.022, minor_radius=0.008, major_segments=24, minor_segments=8,
                                         location=(x, y, 0.13))
        active(RUB)                                                                  # the bumper ring
    xh = 0.289                        # the push handle, bent out from the +X posts under the top tray
    pipe([(X1 - ins, Y0 + ins, 0.70), (xh, Y0 + ins, 0.76), (xh, Y0 + ins, 0.889), (xh, Y1 - ins, 0.889),
          (xh, Y1 - ins, 0.76), (X1 - ins, Y1 - ins, 0.70)], 0.011, FRAME, 0.035, sides=16)
    save("lsw_trolley")


def couch():
    """Examination couch: teal vinyl seat and raised head cushion on a painted steel frame, a paper roll at the head
    end with its sheet pulled over the head and seat."""
    VINYL, FRAME = mat("Vinyl", lin(0.16, 0.45, 0.47), 0.45), mat("Frame", lin(0.84, 0.85, 0.86), 0.4, 0.15)
    PAPER, RUB = mat("Paper", lin(0.94, 0.94, 0.91), 0.85), rubber()
    yc = -0.325
    for x in (-0.78, 0.86):                                   # legs on glides, two rails round them low down
        for y in (yc - 0.245, yc + 0.245):
            cube((x - 0.02, y - 0.02, 0.022), (x + 0.02, y + 0.02, 0.51), FRAME, 0.004)
            cyl(0.019, (x, y, 0), (x, y, 0.024), RUB, 16, 0.003)
    for y in (yc - 0.245, yc + 0.245):
        cube((-0.76, y - 0.013, 0.12), (0.84, y + 0.013, 0.15), FRAME, 0.003)
        cube((-0.80, y - 0.015, 0.51), (0.88, y + 0.015, 0.55), FRAME, 0.003)       # the top frame's sides
    for x in (-0.78, 0.86):
        cube((x - 0.013, yc - 0.23, 0.12), (x + 0.013, yc + 0.23, 0.15), FRAME, 0.003)
        cube((x - 0.02, yc - 0.23, 0.51), (x + 0.02, yc + 0.23, 0.55), FRAME, 0.003)
    cube((-0.30, -0.65, 0.55), (0.925, 0.0, 0.62), VINYL, 0.02)                     # the seat
    hx, hz, L, t = -0.31, 0.55, 0.62, 0.07                    # the head cushion, hinged at its seat end
    th = asin(0.15 / sqrt(L * L + t * t)) - atan2(t, L)       # raised until its top end stands at 0.70
    k = len(made)
    cube((-L, -0.65, 0), (0, 0.0, t), VINYL, 0.02)
    cube((-L + 0.03, -0.62, -0.012), (-0.03, -0.03, 0.0), FRAME, 0.003)               # its board
    place(since(k), (hx, 0, hz), ry=th)
    cyl(0.008, (-0.42, yc, 0.53), (-0.66, yc, hz + 0.35 * tan(th) - 0.012), FRAME, 12)   # the ratchet stay under it
    rx, rz, rr = -0.875, 0.555, 0.05                          # the paper roll on its holder below the head end
    for y in (yc - 0.27, yc + 0.27):
        cube((-0.80, y - 0.006, 0.52), (-0.78, y + 0.006, 0.545), FRAME, 0.002)
        cyl(0.007, (-0.79, y, 0.53), (rx, y, rz), FRAME, 12)
    cyl(0.006, (rx, yc - 0.275, rz), (rx, yc + 0.275, rz), FRAME, 12)
    cyl(rr, (rx, yc - 0.25, rz), (rx, yc + 0.25, rz), PAPER, 32, 0.004)
    c, s = cos(th), sin(th)
    end_lo = (hx - L * c, hz + L * s)                         # the head cushion's end, low and top corners
    end_hi = (hx - L * c + t * s, hz + L * s + t * c)
    hinge_top = (hx + t * s, hz + t * c)
    e = 0.0015
    sheet = [(rx - rr * 0.72, rz + rr * 0.72), (end_lo[0] - e, end_lo[1]), (end_hi[0] - e * c, end_hi[1] + e),
             (hinge_top[0], hinge_top[1] + e), (-0.30, 0.62 + e), (0.45, 0.62 + e)]
    ribbon([(x, yc - 0.25, z) for x, z in sheet], (0, 0.5, 0), PAPER, 0.0008)
    save("lsw_couch")


def bp_monitor():
    """Vital-signs monitor on a five-castor rolling stand: the monitor head with its screen, keys and carry handle,
    a wire basket on the pole with the folded cuff in it, the coiled tube between them."""
    BODY, FRAME = mat("Body", lin(0.88, 0.89, 0.88), 0.45), steel()
    SCREEN, CUFF, RUB = mat("Screen", lin(0.04, 0.06, 0.07), 0.15), mat("Cuff", lin(0.12, 0.18, 0.36), 0.8), rubber()
    star(0.2395, 0.034, 0.068, 0.092, 0.042, 0.125, 0.025, 0.018, FRAME, RUB, FRAME)
    cyl(0.016, (0, 0, 0.12), (0, 0, 1.08), FRAME, 20)                               # the pole
    cyl(0.02, (0, 0, 0.60), (0, 0, 0.64), FRAME, 20, 0.003)                        # its height collar
    cube((-0.04, -0.03, 1.07), (0.04, 0.03, 1.105), FRAME, 0.004)                  # the head's mount
    y0, y1, z0, z1 = -0.10, 0.06, 1.10, 1.30                                       # the monitor head
    cube((-0.13, y0, z0), (0.13, y1, z1), BODY, 0.015)
    cube((-0.122, y0 - 0.003, z0 + 0.012), (0.122, y0 + 0.01, z1 - 0.012), BODY, 0.006)   # its front bezel
    screen_front(-0.112, 0.045, 1.155, 1.27, y0 - 0.0035, SCREEN)
    for i in range(3):                                                             # the keys beside the screen
        cyl(0.009, (0.08, y0 - 0.002, 1.25 - 0.04 * i), (0.08, y0 - 0.006, 1.25 - 0.04 * i), RUB, 16)
    cyl(0.013, (0.08, y0 - 0.002, 1.135), (0.08, y0 - 0.007, 1.135), RUB, 16)
    pipe([(-0.09, -0.02, 1.29), (-0.07, -0.02, 1.338), (0.07, -0.02, 1.338), (0.09, -0.02, 1.29)], 0.012, BODY, 0.02)
    cyl(0.008, (0.13, -0.04, 1.16), (0.145, -0.04, 1.16), RUB, 12)                  # the cuff port
    # the wire basket in front of the pole
    bx0, bx1, by0, by1, bz0, bz1 = -0.10, 0.10, -0.20, -0.04, 0.80, 0.91
    out = rrect(bx0, bx1, by0, by1, 0.02, 3)
    solid([(x, y, bz0) for x, y in out], (0, 0, 0.004), FRAME, 0.0015)
    for z in (bz0 + 0.004, (bz0 + bz1) / 2, bz1):
        pipe([(x, y, z) for x, y in out], 0.003, FRAME, closed=True, sides=8)
    for i, (x, y) in enumerate(out):
        if i % 2 == 0:
            cyl(0.002, (x, y, bz0), (x, y, bz1), FRAME, 6)
    cube((-0.03, -0.04, 0.84), (0.03, -0.012, 0.88), FRAME, 0.004)                 # its clamp on the pole
    cube((-0.085, -0.19, 0.804), (0.085, -0.075, 0.844), CUFF, 0.015)              # the cuff, folded twice
    o = cube((-0.08, -0.15, 0.0), (0.08, -0.05, 0.035), CUFF, 0.012)
    place([o], (0, 0, 0.84), rx=radians(-8))
    pipe([(0.07, -0.12, 0.85), (0.12, -0.12, 0.88), (0.15, -0.05, 0.93), (0.15, -0.04, 0.96)], 0.0035, RUB, 0.03, sides=8)
    coil = [(0.15 + 0.012 * cos(k * pi / 6), -0.04 + 0.012 * sin(k * pi / 6), 0.96 + 0.0011 * k) for k in range(168)]
    pipe(coil + [(0.15, -0.04, 1.16), (0.145, -0.04, 1.16)], 0.0028, RUB, sides=8)  # the coiled tube up to the port
    save("lsw_bp_monitor")


def stretcher():
    """Ambulance stretcher: aluminium deck frame with end grips, X-frame folding legs on a base frame, 150 mm castors,
    loading wheels at the head end, orange mattress, folding side rails, a strap with its buckle."""
    FABRIC, FRAME, RUB = mat("Fabric", lin(0.92, 0.42, 0.1), 0.6), steel("Frame", (0.76, 0.77, 0.79), 0.33), rubber()
    yc, hw = -0.31, 0.25
    pipe([(x, yc + y, 0.70) for x, y in rrect(-0.981, 0.981, -hw, hw, 0.06)], 0.015, FRAME, closed=True, sides=16)
    for x in (-0.6, 0.0, 0.6):
        cyl(0.012, (x, yc - hw, 0.70), (x, yc + hw, 0.70), FRAME, 12)
    for x in (-0.981, 0.981):                                                      # the end grips
        cyl(0.019, (x, yc - 0.15, 0.70), (x, yc + 0.15, 0.70), RUB, 16, 0.004)
    cube((-0.93, yc - 0.245, 0.705), (0.93, yc + 0.245, 0.716), FRAME, 0.003)        # the deck pan
    cube((-0.92, yc - 0.25, 0.716), (0.92, yc + 0.25, 0.80), FABRIC, 0.035)          # the mattress
    for s in (-1, 1):                                                               # side rails, up
        y = yc + s * 0.298
        pipe([(-0.5, y, 0.70), (-0.5, y, 0.888), (0.5, y, 0.888), (0.5, y, 0.70)], 0.012, FRAME, 0.05, sides=12)
        cyl(0.01, (0.0, y, 0.70), (0.0, y, 0.888), FRAME, 12)
        cyl(0.009, (-0.5, y, 0.80), (0.5, y, 0.80), FRAME, 12)
        for x in (-0.5, 0.5):
            cube((x - 0.015, min(yc + s * hw, y), 0.69), (x + 0.015, max(yc + s * hw, y), 0.712), FRAME, 0.003)
        yl = yc + s * 0.19                                                          # the X-frame legs on this side
        cube((-0.72, yl - 0.012, 0.665), (0.72, yl + 0.012, 0.688), FRAME, 0.003)     # their track under the deck
        for x0, x1 in ((-0.56, 0.62), (0.56, -0.62)):
            cyl(0.016, (x0, yl, 0.205), (x1, yl, 0.672), FRAME, 16)
    cyl(0.012, (0.03, yc - 0.21, 0.44), (0.03, yc + 0.21, 0.44), FRAME, 16)          # the pivot through both
    for x in (-0.62, 0.62, -0.56, 0.56):
        z = 0.672 if abs(x) > 0.6 else 0.205
        cyl(0.012, (x, yc - 0.19, z), (x, yc + 0.19, z), FRAME, 12)
    pipe([(x, yc + y, 0.20) for x, y in rrect(-0.80, 0.80, -0.21, 0.21, 0.05)], 0.016, FRAME, closed=True, sides=16)
    for x in (-0.76, 0.76):
        for y in (yc - 0.19, yc + 0.19):
            place(castor(0.075, 0.042, 0.186, RUB, FRAME), (x, y, 0))
    for y in (yc - 0.17, yc + 0.17):                                               # loading wheels, head end
        cube((0.90, y - 0.012, 0.62), (0.93, y + 0.012, 0.69), FRAME, 0.003)
        cyl(0.04, (0.915, y - 0.032, 0.62), (0.915, y - 0.012, 0.62), RUB, 20, 0.003)
        cyl(0.04, (0.915, y + 0.012, 0.62), (0.915, y + 0.032, 0.62), RUB, 20, 0.003)
    e, sx = 0.003, 0.12                                                             # the strap over the mattress
    yw, zt = hw + e, 0.80 + e
    ribbon([(sx, yc - yw, 0.72), (sx, yc - yw, 0.77), (sx, yc - yw + 0.012, zt - 0.006), (sx, yc - yw + 0.035, zt),
            (sx, yc + yw - 0.035, zt), (sx, yc + yw - 0.012, zt - 0.006), (sx, yc + yw, 0.77), (sx, yc + yw, 0.72)],
           (0.05, 0, 0), RUB, 0.003)
    cube((sx - 0.006, yc + 0.02, zt), (sx + 0.056, yc + 0.08, zt + 0.009), FRAME, 0.003)   # its buckle
    save("lsw_stretcher")


def hospital_bed():
    """Electric hospital bed, head on the wall: castor base and lift columns, sectioned deck, head and foot boards,
    split side rails, mattress and pillow in linen, a blanket folded over the foot half."""
    FRAME, BOARD = mat("Frame", lin(0.8, 0.81, 0.82), 0.4, 0.2), mat("Board", lin(0.66, 0.5, 0.35), 0.5)
    LINEN, BLANKET, RUB = mat("Linen", lin(0.92, 0.93, 0.92), 0.9), mat("Blanket", lin(0.55, 0.68, 0.8), 0.95), rubber()
    for x in (-0.36, 0.36):
        for y in (-0.22, -1.98):
            place(castor(0.0625, 0.035, 0.143, RUB, FRAME), (x, y, 0), radians(90))
        xs = 0.33 if x > 0 else -0.33                                               # the base's side members
        cube((xs - 0.03, -2.0, 0.143), (xs + 0.03, -0.2, 0.21), FRAME, 0.004)
    for y in (-0.22, -1.98):
        cube((-0.39, y - 0.035, 0.143), (0.39, y + 0.035, 0.21), FRAME, 0.004)
    for y in (-0.55, -1.70):                                                       # lift columns
        cube((-0.08, y - 0.07, 0.21), (0.08, y + 0.07, 0.44), FRAME, 0.006)
    cyl(0.025, (0, -0.75, 0.24), (0, -1.45, 0.40), FRAME, 16, 0.003)              # the actuator
    for x in (-0.43, 0.43):                                                        # the deck frame
        cube((x - 0.02, -2.13, 0.44), (x + 0.02, -0.07, 0.50), FRAME, 0.004)
    for y in (-0.09, -2.11):
        cube((-0.41, y - 0.02, 0.44), (0.41, y + 0.02, 0.50), FRAME, 0.004)
    for y0, y1 in ((-0.80, -0.07), (-1.15, -0.82), (-1.55, -1.17), (-2.12, -1.57)):
        cube((-0.43, y0, 0.50), (0.43, y1, 0.515), FRAME, 0.003)                     # its sections
    for x in (-0.43, 0.43):
        for y in (-0.08, -2.12):
            cyl(0.028, (x, y, 0.43), (x, y, 0.51), RUB, 20, 0.004)                  # corner bumpers
    cube((-0.44, -2.10, 0.515), (0.44, -0.08, 0.665), LINEN, 0.04)                 # the mattress
    cube((-0.30, -0.48, 0.665), (0.30, -0.10, 0.775), LINEN, 0.05)                 # the pillow
    # the blanket, folded in three over the foot half: a slab draped over the mattress, its fold, its foot flap
    sw, top, t = 0.452, 0.678, 0.025
    prof = [(-sw, 0.56), (-sw, 0.63), (-sw + 0.022, top - 0.004), (-sw + 0.05, top), (sw - 0.05, top), (sw - 0.022, top - 0.004),
            (sw, 0.63), (sw, 0.56)]
    ribbon([(x, -2.085, z) for x, z in prof], (0, 0.965, 0), BLANKET, t, bevel=0.004)
    cyl(0.021, (-sw, -1.12, top + 0.008), (sw, -1.12, top + 0.008), BLANKET, 24, 0.004)
    ribbon([(-sw + 0.03, y, z) for y, z in ((-2.07, top), (-2.10, top - 0.01), (-2.118, 0.63), (-2.122, 0.57))],
           (2 * sw - 0.06, 0, 0), BLANKET, t * 0.8)
    for y0, y1, z0, z1 in ((0.0, -0.045, 0.42, 1.0), (-2.155, -2.20, 0.40, 0.86)):  # head and foot boards
        solid([(x, y0, z) for x, z in rrect(-0.5 if y0 == 0 else -0.49, 0.5 if y0 == 0 else 0.49, z0, z1, 0.07)],
              (0, y1 - y0, 0), BOARD, 0.012)
        yb = (y0 + y1) / 2
        for x in (-0.38, 0.38):
            ym, yn = sorted((yb, -0.09 if y0 == 0 else -2.11))
            cube((x - 0.025, ym, 0.45), (x + 0.025, yn, 0.49), FRAME, 0.004)           # its brackets on the deck
    for s in (-1, 1):                                                               # split side rails, up
        x = s * 0.488
        for ya, yb, zt in ((-0.20, -0.95, 0.935), (-1.12, -1.85, 0.90)):
            pipe([(x, ya, 0.58), (x, ya, zt), (x, yb, zt), (x, yb, 0.58)], 0.012, FRAME, 0.06)
            cyl(0.009, (x, ya, 0.76), (x, yb, 0.76), FRAME, 12)
            for y in (ya, yb):
                xs = sorted((s * 0.45, x))
                cube((xs[0], y - 0.018, 0.47), (xs[1], y + 0.018, 0.59), FRAME, 0.004)
    save("lsw_hospital_bed")


def lab_bench():
    """Lab bench: black epoxy top with a marine-edge lip, three grey steel base cabinets (a stack of four drawers;
    a drawer over a door twice), wire pulls, hinges, a black plinth."""
    TOP, BODY, HANDLE, RUB = mat("Top", lin(0.07, 0.07, 0.075), 0.3), mat("Body", lin(0.66, 0.68, 0.68), 0.45, 0.1), \
        steel("Handle", (0.75, 0.76, 0.78)), rubber()
    cube((-0.745, -0.66, 0.0), (0.745, -0.02, 0.10), RUB, 0.003)
    yf, g = -0.698, 0.003                                    # carcass front, shadow gap
    fz0, fz1 = 0.103, 0.866

    def pull_h(xc, z):
        pipe([(xc - 0.064, yf - 0.018, z), (xc - 0.064, yf - 0.044, z), (xc + 0.064, yf - 0.044, z),
              (xc + 0.064, yf - 0.018, z)], 0.005, HANDLE, 0.01, sides=8)

    def pull_v(x, za, zb):
        pipe([(x, yf - 0.018, za), (x, yf - 0.044, za), (x, yf - 0.044, zb), (x, yf - 0.018, zb)], 0.005, HANDLE, 0.01, sides=8)

    for i, (x0, x1) in enumerate(((-0.75, -0.25), (-0.25, 0.25), (0.25, 0.75))):
        cube((x0 + 0.001, -0.70, 0.10), (x1 - 0.001, -0.005, 0.869), BODY, 0.003)    # carcass
        a, b = x0 + g, x1 - g
        if i == 0:
            hs = [0.14, 0.18, 0.21, 0.23]
            hs = [h * (fz1 - fz0 - g * 3) / sum(hs) for h in hs]
            z = fz1
            for h in hs:
                cube((a, yf - 0.018, z - h), (b, yf, z), BODY, 0.003)
                pull_h((a + b) / 2, z - 0.045)
                z -= h + g
        else:
            cube((a, yf - 0.018, fz1 - 0.14), (b, yf, fz1), BODY, 0.003)               # the top drawer
            pull_h((a + b) / 2, fz1 - 0.045)
            cyl(0.007, ((a + b) / 2 + 0.11, yf - 0.018, fz1 - 0.045), ((a + b) / 2 + 0.11, yf - 0.022, fz1 - 0.045), HANDLE, 12)
            cube((a, yf - 0.018, fz0), (b, yf, fz1 - 0.14 - g), BODY, 0.003)            # the door
            hinge_x, pull_x = (a, b - 0.04) if i == 1 else (b, a + 0.04)
            pull_v(pull_x, fz1 - 0.30, fz1 - 0.172)
            for z in (fz0 + 0.06, fz1 - 0.21):
                cyl(0.005, (hinge_x, yf - 0.02, z), (hinge_x, yf - 0.02, z + 0.05), HANDLE, 12)
    cube((-0.75, -0.75, 0.869), (0.75, 0.0, 0.894), TOP, 0.003)                     # the epoxy top
    w = 0.012
    cube((-0.75, -0.75, 0.894), (0.75, -0.75 + w, 0.90), TOP, 0.002)                 # its marine-edge lip
    cube((-0.75, -w, 0.894), (0.75, 0.0, 0.90), TOP, 0.002)
    for x0 in (-0.75, 0.75 - w):
        cube((x0, -0.75 + w, 0.894), (x0 + w, -w, 0.90), TOP, 0.002)
    save("lsw_lab_bench")


def reagent_shelf():
    """A reagent shelf standing on a lab bench: two steel uprights, a back rail, one shelf with a bottle guard rod,
    amber and clear reagent bottles with black caps and paper labels."""
    FRAME, BOT, BOT2 = mat("Frame", lin(0.85, 0.86, 0.86), 0.4, 0.1), mat("Bottle", lin(0.45, 0.2, 0.04), 0.15), \
        mat("Bottle2", lin(0.82, 0.88, 0.88), 0.08, alpha=0.5)
    CAP, LABEL = rubber(), mat("Label", lin(0.93, 0.92, 0.88), 0.8)
    for x0 in (-0.70, 0.685):
        solid([(x0, y, z) for y, z in rrect(-0.25, 0.0, 0.0, 0.40, 0.02)], (0.015, 0, 0), FRAME, 0.003)
    cube((-0.685, -0.022, 0.35), (0.685, -0.006, 0.395), FRAME, 0.003)               # the back rail
    cube((-0.685, -0.235, 0.20), (0.685, -0.01, 0.218), FRAME, 0.003)                # the shelf
    cube((-0.685, -0.238, 0.19), (0.685, -0.228, 0.232), FRAME, 0.002)              # its turned-up front edge
    cyl(0.004, (-0.685, -0.226, 0.27), (0.685, -0.226, 0.27), FRAME, 12)            # the guard rod
    z0 = 0.218
    for x, y, amber, r, h in ((-0.58, -0.12, 1, 0.043, 0.17), (-0.485, -0.10, 1, 0.043, 0.17), (-0.40, -0.14, 0, 0.035, 0.14),
                              (-0.25, -0.11, 0, 0.05, 0.175), (-0.13, -0.13, 1, 0.035, 0.14), (0.06, -0.11, 1, 0.05, 0.175),
                              (0.17, -0.12, 0, 0.043, 0.16), (0.36, -0.13, 1, 0.035, 0.14), (0.445, -0.10, 1, 0.035, 0.14),
                              (0.58, -0.12, 0, 0.043, 0.17)):
        m = BOT if amber else BOT2
        zb = z0 + 0.64 * h
        cyl(r, (x, y, z0), (x, y, zb), m, 24, 0.004)                                  # body
        cyl(r, (x, y, zb), (x, y, zb + 0.13 * h), m, 24, r2=r * 0.42)                 # shoulder
        cyl(r * 0.42, (x, y, zb + 0.13 * h), (x, y, zb + 0.2 * h), m, 16)             # neck
        cyl(r * 0.5, (x, y, zb + 0.2 * h), (x, y, z0 + h), CAP, 16, 0.002)            # cap
        if amber:
            cyl(r + 0.0008, (x, y, z0 + 0.18 * h), (x, y, z0 + 0.5 * h), LABEL, 24)
    save("lsw_reagent_shelf")


def console():
    """Control-room console: black plinth, steel-grey body with service doors and vents, dark end trims, a dark top
    sloping 5 degrees down to the operator with a bullnose front and a touch screen let into it."""
    BODY, TOP, SCREEN, RUB = mat("Body", lin(0.42, 0.44, 0.47), 0.45, 0.1), mat("Top", lin(0.08, 0.085, 0.09), 0.35), \
        mat("Screen", lin(0.03, 0.04, 0.05), 0.12), rubber()
    a, H, T, nr = radians(5), 0.90, 0.03, 0.015
    Ly = (0.80 - nr) / cos(a)
    zb = lambda y: H + y * tan(a) - T / cos(a) - 0.001      # the underside of the top above y
    cube((-0.67, -0.68, 0.0), (0.67, -0.03, 0.08), RUB, 0.003)                      # plinth
    yb, yf = -0.01, -0.72
    solid([(-0.69, y, z) for y, z in ((yf, 0.08), (yb, 0.08), (yb, zb(yb)), (yf, zb(yf)))], (1.38, 0, 0), BODY, 0.003)
    for x0 in (-0.70, 0.69):                                                       # end trims
        solid([(x0, y, z) for y, z in ((yf - 0.005, 0.0), (yb, 0.0), (yb, zb(yb)), (yf - 0.005, zb(yf - 0.005)))],
              (0.01, 0, 0), TOP, 0.003)
    for x0, x1 in ((-0.68, -0.0015), (0.0015, 0.68)):                               # service doors, a lock, vents
        cube((x0, yf - 0.004, 0.09), (x1, yf + 0.001, zb(yf) - 0.012), BODY, 0.003)
        xm = (x0 + x1) / 2
        cyl(0.009, (x1 - 0.05 if x0 < 0 else x0 + 0.05, yf - 0.004, 0.70), (x1 - 0.05 if x0 < 0 else x0 + 0.05, yf - 0.008, 0.70), TOP, 16)
        for i in range(8):
            cube((xm - 0.14, yf - 0.0045, 0.14 + 0.014 * i), (xm + 0.14, yf - 0.0035, 0.146 + 0.014 * i), RUB)
    # the top, built flat (surface at z = 0, back edge at y = 0), then tilted down toward -Y
    k = len(made)
    sx0, sx1, sy0, sy1 = -0.32, 0.32, -0.62, -0.24        # the screen's opening
    for lo, hi in (((-0.70, -Ly, -T), (sx0, 0, 0)), ((sx1, -Ly, -T), (0.70, 0, 0)),
                   ((sx0, -Ly, -T), (sx1, sy0, 0)), ((sx0, sy1, -T), (sx1, 0, 0))):
        cube(lo, hi, TOP, 0.003)
    cyl(nr, (-0.70, -Ly, -nr), (0.70, -Ly, -nr), TOP, 24, 0.003)                    # bullnose
    cube((sx0, sy0, -T), (sx1, sy1, -0.008), RUB, 0.002)                             # the screen's black bezel
    o = screen(sx0 + 0.01, sx1 - 0.01, sy0 + 0.01, sy1 - 0.01, SCREEN)
    o.location.z = -0.0075
    for i in range(2):                                    # a hard-key panel right of the screen
        for j in range(4):
            x, y = 0.43 + 0.05 * i, -0.56 + 0.07 * j
            cube((x - 0.016, y - 0.016, -0.001), (x + 0.016, y + 0.016, 0.004), RUB, 0.003)
    cube((0.39, -0.60, -0.0005), (0.52, -0.31, 0.0005), RUB)                          # its inset plate
    place(since(k), (0, 0, H), rx=a)
    save("lsw_console")


def iv_pole():
    """Drip stand: five-castor chrome base, telescoping pole with its lock collar, four ram's-horn hooks, one IV bag
    with its drip chamber and line, clipped back to the pole."""
    FRAME, BAG, RUB = steel(), mat("Bag", lin(0.88, 0.92, 0.95), 0.2, alpha=0.6), rubber()
    star(0.2608, 0.03, 0.078, 0.098, 0.034, 0.13, 0.03, 0.022, FRAME, RUB, FRAME)
    cyl(0.0125, (0, 0, 0.12), (0, 0, 1.25), FRAME, 20)
    cyl(0.017, (0, 0, 1.23), (0, 0, 1.28), FRAME, 20, 0.003)                        # lock collar and knob
    cyl(0.005, (0.017, 0, 1.255), (0.04, 0, 1.255), FRAME, 12)
    cyl(0.011, (0.04, 0, 1.255), (0.052, 0, 1.255), RUB, 16, 0.003)
    cyl(0.0095, (0, 0, 1.28), (0, 0, 1.87), FRAME, 16)
    cyl(0.018, (0, 0, 1.80), (0, 0, 1.83), FRAME, 20, 0.003)                        # the hooks' crown
    ball(0.015, (0, 0, 1.885), FRAME)
    for k in range(4):
        t = radians(45 + 90 * k)
        d = Vector((cos(t), sin(t), 0))
        pts = [d * 0.015 + Vector((0, 0, 1.815)), d * 0.085 + Vector((0, 0, 1.815)), d * 0.105 + Vector((0, 0, 1.835)),
               d * 0.105 + Vector((0, 0, 1.872))]
        pipe(pts, 0.0035, FRAME, 0.012, sides=8)
        ball(0.005, d * 0.105 + Vector((0, 0, 1.874)), FRAME, 10)
    k = len(made)                     # the bag, built at the origin with its hanger hole on the hook's arm
    cube((-0.012, -0.002, -0.035), (0.012, 0.002, 0.004), BAG, 0.0015)              # hanger tab
    o = cube((-0.065, -0.017, -0.245), (0.065, 0.017, -0.03), BAG, 0.012)            # the bag, a soft pouch
    for v in o.data.vertices:                                                        # narrowing to its ports
        v.co.y *= 0.6
        if v.co.z < -0.1:
            v.co.x *= 0.72
    cube((-0.066, -0.004, -0.25), (0.066, 0.004, -0.025), BAG, 0.002)                # its welded seam
    cyl(0.005, (-0.015, 0, -0.25), (-0.015, 0, -0.275), BAG, 12)                     # ports
    cyl(0.004, (0.018, 0, -0.25), (0.018, 0, -0.27), RUB, 12)
    cyl(0.009, (-0.015, 0, -0.275), (-0.015, 0, -0.34), BAG, 16, 0.002)               # drip chamber
    k2 = len(made)
    place(since(k), (0.097 * cos(radians(-45)), 0.097 * sin(radians(-45)), 1.815), radians(-45) - pi / 2)
    p = Matrix.Translation((0.097 * cos(radians(-45)), 0.097 * sin(radians(-45)), 1.815)) @ Matrix.Rotation(radians(-135), 4, "Z")
    top = p @ Vector((-0.015, 0, -0.34))
    pipe([top, top + Vector((0, 0, -0.32)), Vector((0.03, -0.03, 1.10)), Vector((0.012, -0.004, 1.15)),
          Vector((0.012, -0.004, 1.40))], 0.0018, BAG, 0.05, sides=8)
    cube((0.005, -0.01, 1.39), (0.02, 0.005, 1.42), RUB, 0.002)                      # the line's clip on the pole
    save("lsw_iv_pole")


def wheel_stool():
    """Doctor's stool: five-castor chrome base, telescoping gas-lift column, black seat pan with its lever,
    round padded vinyl seat with a welt."""
    VINYL, FRAME, RUB = mat("Vinyl", lin(0.12, 0.16, 0.26), 0.45), steel(), rubber()
    star(0.2395 - 0.026, 0.036, 0.068, 0.094, 0.036, 0.125, 0.025, 0.02, FRAME, RUB, FRAME)
    cyl(0.03, (0, 0, 0.12), (0, 0, 0.24), FRAME, 24, 0.003)                         # telescoping column
    cyl(0.027, (0, 0, 0.24), (0, 0, 0.35), FRAME, 24, 0.003)
    cyl(0.014, (0, 0, 0.35), (0, 0, 0.445), FRAME, 16)
    cube((-0.08, -0.08, 0.44), (0.08, 0.08, 0.458), RUB, 0.004)                      # the seat mechanism and lever
    cube((0.08, -0.012, 0.446), (0.165, 0.012, 0.452), RUB, 0.002)
    cyl(0.176, (0, 0, 0.455), (0, 0, 0.476), RUB, 32, 0.005)                         # seat pan
    cyl(0.18, (0, 0, 0.47), (0, 0, 0.55), VINYL, 32, 0.03)                           # the cushion
    bpy.ops.mesh.primitive_torus_add(major_radius=0.1805, minor_radius=0.0035, major_segments=48, minor_segments=6,
                                     location=(0, 0, 0.51))
    active(VINYL)                                                                    # the welt round its side
    save("lsw_wheel_stool")


def screen_divider():
    """Three-panel folding privacy screen: pleated pale fabric in round steel frames with a bottom rail, hinged in
    pairs at the folds, on rubber glides; opened in a zigzag."""
    FABRIC, FRAME, RUB = mat("Fabric", lin(0.8, 0.87, 0.85), 0.9), steel(), rubber()
    s, re, pr = 0.022, 0.016, 0.0125
    W, D = 1.80 - 2 * re, 0.50 - 2 * re
    lo, hi = 0.62, 1.4                       # the fold spacing p so that the opened zigzag fills W x D
    for _ in range(60):
        p = (lo + hi) / 2
        if (W / (3 * p - 2 * s)) ** 2 + (D / (p - 2 * s)) ** 2 > 1:
            lo = p
        else:
            hi = p
    th = acos(W / (3 * p - 2 * s))
    V = [Vector(((i - 1.5) * p * cos(th), (-0.5 if i % 2 == 0 else 0.5) * p * sin(th), 0)) for i in range(4)]
    posts = []
    for i in range(3):
        u = (V[i + 1] - V[i]).normalized()
        P, Q = V[i] + u * s, V[i + 1] - u * s
        posts += [P, Q]
        z = Vector((0, 0, 1))
        pipe([P + z * 0.02, P + z * (1.70 - pr), Q + z * (1.70 - pr), Q + z * 0.02], pr, FRAME, 0.06, sides=12)
        cyl(0.01, P + z * 0.20, Q + z * 0.20, FRAME, 12)
        nrm = Vector((-u.y, u.x, 0))
        a, b = P + u * (pr + 0.004), Q - u * (pr + 0.004)
        n = int((b - a).length / 0.012)
        pleats = [a + (b - a) * (j / n) + nrm * 0.006 * sin(2 * pi * j * 0.012 / 0.06) + z * 0.215 for j in range(n + 1)]
        ribbon(pleats, (0, 0, 1.445), FABRIC, 0.002)
    for P in posts:
        cyl(re, (P.x, P.y, 0), (P.x, P.y, 0.024), RUB, 16, 0.003)
    for i in (1, 3):                         # hinges between the paired posts at the folds
        A, B = posts[i], posts[i + 1]
        for z in (0.35, 0.95, 1.50):
            cyl(0.006, A + Vector((0, 0, z)), B + Vector((0, 0, z)), FRAME, 12)
            cyl(0.0145, (A + B) / 2 + Vector((0, 0, z - 0.025)), (A + B) / 2 + Vector((0, 0, z + 0.025)), FRAME, 12)
    save("lsw_screen_divider")


def sharps_bin():
    """Yellow sharps bin: tapered body with its snap rim, red lid with the aperture, a closing tab and carry handle."""
    BODY, LID, RUB = mat("Body", lin(0.98, 0.8, 0.08), 0.45), mat("Lid", lin(0.8, 0.1, 0.08), 0.4), rubber()
    o = cube((-0.095, -0.145, 0.0), (0.095, -0.005, 0.19), BODY, 0.008)
    for v in o.data.vertices:                                                       # tapered to the foot
        if v.co.z < 0.1:
            v.co.x *= 0.87
            v.co.y = -0.075 + (v.co.y + 0.075) * 0.83
    cube((-0.097, -0.147, 0.172), (0.097, -0.003, 0.19), BODY, 0.003)               # snap rim
    cube((-0.10, -0.15, 0.19), (0.10, 0.0, 0.214), LID, 0.006)                      # lid
    cube((-0.085, -0.135, 0.214), (0.085, -0.015, 0.228), LID, 0.006)               # its raised top
    cube((-0.055, -0.115, 0.2275), (0.035, -0.065, 0.2285), RUB)                     # the aperture
    cube((0.0, -0.118, 0.228), (0.045, -0.062, 0.2315), LID, 0.0015)                 # the closing tab, half over it
    pipe([(-0.07, -0.035, 0.226), (-0.055, -0.035, 0.245), (0.055, -0.035, 0.245), (0.07, -0.035, 0.226)], 0.005, LID, 0.012, sides=8)
    save("lsw_sharps_bin")


def hand_rub():
    """Wall-mounted hand-rub dispenser: back plate, rounded front cover (a shadow gap between), push paddle and the
    nozzle under it."""
    BODY, NOZZLE = mat("Body", lin(0.93, 0.93, 0.92), 0.35), mat("Nozzle", lin(0.62, 0.64, 0.68), 0.4)
    cube((-0.05, -0.012, 0.035), (0.05, 0.0, 0.30), BODY, 0.004)                     # back plate
    cube((-0.05, -0.115, 0.035), (0.05, -0.0125, 0.30), BODY, 0.016)                 # cover, a seam behind it
    cube((-0.038, -0.12, 0.06), (0.038, -0.11, 0.15), NOZZLE, 0.004)                 # push paddle
    cube((-0.03, -0.117, 0.24), (0.03, -0.112, 0.265), BODY, 0.002)                  # a moulded badge
    cube((-0.015, -0.10, 0.024), (0.015, -0.068, 0.036), NOZZLE, 0.003)              # the nozzle's housing and tip
    cyl(0.005, (0, -0.088, 0.0), (0, -0.088, 0.025), NOZZLE, 12, 0.001)
    save("lsw_hand_rub")


for fn in (trolley, couch, bp_monitor, stretcher, hospital_bed, lab_bench, reagent_shelf, console, iv_pole,
           wheel_stool, screen_divider, sharps_bin, hand_rub):
    if ONLY is None or fn.__name__ in ONLY or f"lsw_{fn.__name__}" in ONLY:
        reset()
        fn()
