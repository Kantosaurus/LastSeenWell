"""The ambulance cab for Ch03 (Rhea at the dash, Maya driving), right-hand drive (the wheel on UE +Y): a moulded dash
(its top a soft-edged shelf under the windscreen, the fascia curving down to the floor), a centre stack with vents, radio
and climate knobs, glovebox and outer vents, the instrument binnacle with two lit gauges, a steering wheel on its column
with stalks, the MDT on its stalk; door cards both sides (map pocket, armrest, pull, speaker, night-black glass above
the beltline), A- and B-pillars, the bulkhead lip to the back, a grey headliner with the overhead console, visors and
mirror, a rubber floor. No seats: they would block the walk from the back to the dash.
Parts are in Ch03's room coordinates (UE cm); the model's bounds are x 380-500, y 0-210, z 0-210, so a prop box of that
size places it 1:1. The lower dash stands at x 452 so Ch03's hidden Dash box (x 452-500, z 0-86) fits inside it as
the collider (the model itself has none). Blender Y = -UE Y.
Run: blender -b --factory-startup --python tools/blender/cab.py -- <out.gltf>"""
import bpy, bmesh, sys, os
from math import radians, sin, cos, pi
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import reset, mat, cube, active, keep, export

out = sys.argv[sys.argv.index("--") + 1]
reset()
TRIM, FASCIA, PLASTIC = mat("Trim", (0.045, 0.045, 0.05), 0.75), mat("Fascia", (0.07, 0.07, 0.075), 0.6), mat("Plastic", (0.11, 0.11, 0.12), 0.55)
BLACK, CARD = mat("Black", (0.015, 0.015, 0.017), 0.45), mat("DoorCard", (0.15, 0.15, 0.16), 0.7)
CLOTH, RUBBER = mat("Headliner", (0.32, 0.32, 0.3), 0.95), mat("Rubber", (0.025, 0.025, 0.025), 0.9)
GLASS = mat("NightGlass", (0.008, 0.009, 0.012), 0.05)                     # a side window at night: black, holding reflections
GAUGE, MDT = mat("Gauge", (0.9, 0.55, 0.2), 0.4, 0, 2.0), mat("MDT", (0.35, 0.55, 0.9), 0.2, 0, 1.5)
GREEN, NEEDLE = mat("Readout", (0.2, 1, 0.4), 0.3, 0, 1.5), mat("Needle", (1, 0.15, 0.05), 0.3, 0, 3.0)
RED, BLUE = mat("Red", (1, 0.05, 0.03), 0.3, 0, 5.0), mat("Blue", (0.05, 0.2, 1), 0.3, 0, 5.0)


def B(p):
    """UE cm point → Blender metres."""
    return Vector((p[0] / 100, -p[1] / 100, p[2] / 100))


def box(lo, hi, m, bevel=0.0):
    """UE cm box (either corner order) → Blender."""
    a, b = B(lo), B(hi)
    return cube(tuple(map(min, a, b)), tuple(map(max, a, b)), m, bevel / 100)


def rod(p0, p1, r, m, verts=24):
    """A cylinder from p0 to p1 (UE cm)."""
    a, b = B(p0), B(p1)
    d = b - a
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r / 100, depth=d.length, location=(a + b) / 2,
                                        rotation=d.to_track_quat("Z", "Y").to_euler())
    return active(m)


def prism(prof, axis, a0, a1, m, bevel=0.0):
    """A closed 2D profile run straight from a0 to a1 along UE axis "x" (profile is (y, z)) or "y" (profile is (x, z))."""
    put = (lambda u, v, a: (a, u, v)) if axis == "x" else (lambda u, v, a: (u, a, v))
    bm = bmesh.new()
    ends = [[bm.verts.new(B(put(u, v, a))) for u, v in prof] for a in (a0, a1)]
    n = len(prof)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((ends[0][i], ends[0][j], ends[1][j], ends[1][i]))
    bm.faces.new(ends[0][::-1])
    bm.faces.new(ends[1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new("p")
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new("p", me)
    bpy.context.collection.objects.link(o)
    return keep(o, m, bevel / 100)


def ring(c, R, r, axis, m):
    """A torus of radius R (UE cm) round axis (a UE direction)."""
    ax = B(axis) - B((0, 0, 0))
    bpy.ops.mesh.primitive_torus_add(major_radius=R / 100, minor_radius=r / 100, major_segments=48, minor_segments=10,
                                     location=B(c), rotation=ax.to_track_quat("Z", "Y").to_euler())
    return active(m)


# ---- the dash: a soft shelf under the windscreen, the fascia rolling down to a lower panel at x 452 ----
DASH = [(500, 0), (500, 95), (490, 94.2), (475, 93), (460, 92), (450, 91.6), (445, 90.6), (442, 88.3), (440.3, 84.5),
        (439.6, 79), (440, 72), (441.8, 65), (445, 58.5), (449, 53), (452, 49), (452, 0)]
prism(DASH, "y", 0, 210, FASCIA, 0.8)
prism([(500, 95), (490, 94.4), (475, 93.2), (460, 92.2), (450, 91.8), (446, 91.2), (446, 89.8), (500, 89.8)], "y", 0.5, 209.5, TRIM, 0.6)  # the top skin
# centre stack: proud of the fascia, vents over the radio over the climate knobs
prism([(447, 88.5), (438, 87), (436, 83), (435.5, 58), (437, 50), (442, 46.5), (452, 46.5), (452, 88.5)], "y", 88, 122, PLASTIC, 0.6)
box((434.9, 94, 64), (435.6, 116, 73.5), GREEN)                           # radio display
box((435.2, 92.5, 62.8), (436, 117.5, 74.7), BLACK, 0.2)                  # its bezel
for y in (97, 105, 113):
    rod((433.6, y, 56), (435.8, y, 56), 2.1, BLACK)                         # climate knobs
    rod((433.4, y, 56), (433.6, y, 56), 1.4, PLASTIC)


def vent(x, y0, y1, z0, z1):
    """An air vent: a dark recess, four slats across."""
    box((x - 0.6, y0, z0), (x + 2.5, y1, z1), BLACK, 0.3)
    for k in range(1, 5):
        z = z0 + (z1 - z0) * k / 5
        box((x - 0.8, y0 + 0.8, z - 0.25), (x + 1.5, y1 - 0.8, z + 0.25), PLASTIC)


vent(435.8, 91, 104, 76, 84)
vent(435.8, 106, 119, 76, 84)
vent(439.4, 5, 19, 70, 78)                                                  # outer vents, both ends
vent(439.4, 191, 205, 70, 78)
box((439.2, 24, 60), (446, 84, 80.5), FASCIA, 0.8)                          # glovebox lid
box((438.7, 46, 75), (439.6, 62, 77.2), BLACK, 0.3)                         # its pull

# ---- the binnacle over two gauges, driver's side ----
arch = lambda R, H: [(168 - R * cos(t), 92 + H * sin(t)) for t in [pi * k / 16 for k in range(17)]]
prism(arch(28, 18) + arch(26, 16)[::-1], "x", 447.5, 466, TRIM, 0.4)
prism(arch(26.5, 16.5), "x", 452, 466, BLACK)                               # the dark back behind the dials
for y, a in ((155, 200), (181, 150)):
    rod((451.3, y, 100.5), (452, y, 100.5), 6, BLACK, 32)                   # dial
    ring((451.2, y, 100.5), 6, 0.35, (1, 0, 0), GAUGE)                      # its lit ring
    rod((451, y, 100.5), (451, y + 4.4 * cos(radians(a)), 100.5 + 4.4 * sin(radians(a))), 0.25, NEEDLE, 8)
box((451.1, 164, 95.5), (451.4, 172, 103), GREEN)                           # trip readout between them

# ---- steering wheel, tipped 40 degrees, on its column into the binnacle ----
C, A, V = Vector((435.5, 168, 113.5)), Vector((cos(radians(40)), 0, -sin(radians(40)))), Vector((sin(radians(40)), 0, cos(radians(40))))
ring(C, 19, 1.7, A, BLACK)                                                  # rim
rod(C - A * 1.5, C + A * 3.5, 6, PLASTIC, 32)                               # hub (the airbag cover)
for d in (Vector((0, -1, 0)), Vector((0, 1, 0)), -V):                       # spokes at 9, 3 and 6
    rod(C + A * 1 + d * 5.5, C + A * 1 + d * 18, 1.2, BLACK, 12)
rod(C + A * 3.5, C + A * 24, 3, BLACK)                                      # column
rod(C + A * 8, C + A * 24, 4.6, PLASTIC)                                    # its shroud
for s in (-1, 1):
    rod(C + A * 9 + Vector((0, s * 4, 1)), C + A * 9 + Vector((0, s * 15, 3)), 0.8, BLACK, 10)   # wiper and indicator stalks

# ---- MDT on its stalk ----
box((456, 112, 98), (459, 138, 116), BLACK, 0.5)
box((455.5, 114, 100), (456, 136, 114), MDT)
box((458, 123, 90), (466, 127, 99), PLASTIC, 0.3)


# ---- door cards, B-pillars, night glass: passenger at y 0, driver's at y 210 ----
def side(y):
    """UE y measured in from this side's wall."""
    return lambda d: d if y == 0 else 210 - d


for wall in (0, 210):
    Y = side(wall)
    box((392, Y(0), 0), (488, Y(3.5), 96), CARD, 0.6)                       # door card
    box((400, Y(0), 12), (470, Y(7.5), 28), PLASTIC, 0.8)                   # map pocket
    box((412, Y(0), 60), (466, Y(9), 66), PLASTIC, 1.2)                     # armrest
    box((440, Y(3.4), 72), (452, Y(4.2), 78), BLACK, 0.3)                   # pull
    rod((420, Y(3.3), 36), (420, Y(4), 36), 7, BLACK, 32)                   # speaker grille
    box((390, Y(0), 95), (488, Y(5), 99), PLASTIC, 0.6)                     # beltline
    box((390, Y(0), 99), (488, Y(1.2), 186), GLASS)                         # side glass, black at night
    box((388, Y(0), 186), (488, Y(4), 196), TRIM, 0.5)                      # door top rail
    box((486, Y(0), 96), (490, Y(4), 196), TRIM, 0.5)                       # front rail to the A-pillar
    box((488, Y(0), 90), (500, Y(30), 210), TRIM, 1.0)                      # A-pillar beside the windscreen
    box((380, Y(0), 0), (392, Y(6), 203), TRIM, 0.8)                        # B-pillar
    box((380, Y(0), 0), (386, Y(20), 203), TRIM, 0.6)                       # bulkhead post
box((380, 0, 190), (386, 210, 203), TRIM, 0.6)                              # bulkhead lip over the way through
box((494, 0, 196), (500, 210, 203), TRIM, 0.6)                              # windscreen header
box((380, 0, 203), (500, 210, 210), CLOTH)                                  # headliner
box((380, 0, 0), (452, 210, 0.6), RUBBER)                                   # rubber floor
box((380, 8, 184), (420, 12, 188), BLACK, 0.4)                              # grab handle, passenger side

# ---- overhead: console with the beacon and siren switches, visors, mirror ----
box((400, 75, 196), (500, 135, 203), PLASTIC, 0.8)
for i, y in enumerate(range(80, 131, 10)):
    box((440, y, 195.5), (446, y + 4, 196), RED if i % 2 else BLUE)
for y0, y1 in ((32, 98), (112, 178)):
    box((462, y0, 199), (495, y1, 202.5), CLOTH, 0.8)                       # sun visors
box((476, 92, 180), (479, 118, 188), BLACK, 0.8)                            # rear-view mirror
rod((477.5, 105, 188), (478, 105, 196), 0.7, BLACK, 10)
export("lsw_cab", out)
