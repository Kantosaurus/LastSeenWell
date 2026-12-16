"""What hangs on the walls (Scripts/make_wall_art.py draws the pictures): framed holiday photos on a white mount, posters
in aluminium snap frames, a 福 diamond and a hanging scroll; and Wren's stall (Ch07): its lightbox and the boxed phones
on its shelves (lsw_phone_stock, one shelf unit of 36 cm, the stall's shelves tile it); a hawker centre's signboards.
Metres, back on the wall at y = 0, front on -Y (UE +Y, "N"), bottom at z = 0, centred on x.
One glTF per piece in OUT_DIR/lsw_<name>/.
Run: blender -b --factory-startup --python tools/blender/prints.py -- <OUT_DIR>"""
import bpy, sys, os
from math import radians
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import reset, mat, cube, made, export

OUT = sys.argv[sys.argv.index("--") + 1]
ART = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "assets", "art", "wall")
lin = lambda *c: tuple(v ** 2.2 for v in c)   # picked as sRGB; glTF base colours are linear


def picture(name, rough=0.6, glow=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(os.path.join(ART, f"{name}.png"))
    nt.links.new(t.outputs["Color"], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = rough
    if glow:   # a lit face: the picture is its own emission
        nt.links.new(t.outputs["Color"], p.inputs["Emission Color"])
        p.inputs["Emission Strength"].default_value = glow
    return m


def plane(x0, x1, z0, z1, y, material, turn=0.0, uv=(0, 0, 1, 1)):
    """An image facing -Y (its top up), y in front of the wall; turn: degrees about the wall's normal; uv: the part
    of the image (u0, v0, u1, v1, v up) it shows."""
    bpy.ops.mesh.primitive_plane_add(size=1, location=((x0 + x1) / 2, y, (z0 + z1) / 2), rotation=(radians(90), radians(turn), 0))
    o = bpy.context.object
    o.scale = (x1 - x0, z1 - z0, 1)
    o.data.materials.append(material)
    for c in o.data.uv_layers.active.data:
        c.uv = (uv[0] + c.uv[0] * (uv[2] - uv[0]), uv[1] + c.uv[1] * (uv[3] - uv[1]))
    made.append(o)
    return o


def frame(x0, x1, z0, z1, w, depth, material, bevel=0.002):
    cube((x0, -depth, z1 - w), (x1, 0, z1), material, bevel)
    cube((x0, -depth, z0), (x1, 0, z0 + w), material, bevel)
    cube((x0, -depth, z0 + w), (x0 + w, 0, z1 - w), material, bevel)
    cube((x1 - w, -depth, z0 + w), (x1, 0, z1 - w), material, bevel)


def bake():
    """Put every part's transform into its mesh, so the joined model's origin is the world origin (the wall, bottom)."""
    bpy.ops.object.select_all(action="DESELECT")
    for o in made:
        o.select_set(True)
    bpy.context.view_layer.objects.active = made[0]
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)


def save(name):
    bake()
    os.makedirs(os.path.join(OUT, name), exist_ok=True)
    export(name, os.path.join(OUT, name, f"{name}.gltf"))


WOOD = {"walnut": lin(0.30, 0.19, 0.12), "black": lin(0.06, 0.06, 0.06), "oak": lin(0.72, 0.6, 0.44)}
for name, wood in (("photo_alps", "walnut"), ("photo_bund", "black"), ("photo_bay", "oak"), ("photo_sunrise", "walnut")):
    reset()
    pw, ph, mount, w = 0.40, 0.30, 0.05, 0.025   # the photo, the white mount round it, the moulding
    X, Z = pw / 2 + mount + w, ph + 2 * (mount + w)
    frame(-X, X, 0, Z, w, 0.024, mat("Frame", WOOD[wood], 0.45 if wood != "black" else 0.35))
    cube((-X + w, -0.008, w), (X - w, 0, Z - w), mat("Mount", lin(0.94, 0.93, 0.9), 0.9))
    plane(-pw / 2, pw / 2, w + mount, w + mount + ph, -0.0084, picture(name, 0.35))
    save(f"lsw_{name}")

for name in ("poster_fast", "poster_hands", "poster_aegis", "poster_fidelity"):
    reset()
    pw, ph, w = 0.42, 0.594, 0.012               # A2 in a snap frame
    X, Z = pw / 2 + w, ph + 2 * w
    frame(-X, X, 0, Z, w, 0.011, mat("Alu", lin(0.72, 0.73, 0.75), 0.35, 1.0), 0.003)
    cube((-X + w, -0.004, w), (X - w, 0, Z - w), mat("Board", lin(0.9, 0.9, 0.9), 0.8))
    plane(-pw / 2, pw / 2, w, w + ph, -0.0046, picture(name, 0.45))
    save(f"lsw_{name}")

reset()                                           # the 福 diamond: a 30 cm card on its point, hung from a red cord
s, d = 0.30, 0.424                                # side, diagonal
cube((-0.002, -0.002, d - 0.004), (0.002, 0, d + 0.06), mat("Cord", lin(0.7, 0.08, 0.06), 0.8))
back = cube((-s / 2, -0.003, -s / 2), (s / 2, -0.0005, s / 2), mat("Card", lin(0.6, 0.06, 0.07), 0.7))
back.rotation_euler = (0, radians(45), 0)
back.location = (0, 0, d / 2)
plane(-s / 2, s / 2, d / 2 - s / 2, d / 2 + s / 2, -0.0034, picture("fu", 0.5), turn=45)
save("lsw_fu")

reset()                                           # the scroll: rice paper on silk, wooden rods, a cord to the hook
pw, ph = 0.36, 1.08
wood = mat("Rod", lin(0.22, 0.13, 0.08), 0.5)
bpy.ops.mesh.primitive_cylinder_add(radius=0.011, depth=0.46, location=(0, -0.012, 0.011), rotation=(0, radians(90), 0))
made.append(bpy.context.object); bpy.context.object.data.materials.append(wood)
for x in (-0.24, 0.24):                           # the bottom rod's knobs
    bpy.ops.mesh.primitive_cylinder_add(radius=0.016, depth=0.025, location=(x, -0.012, 0.011), rotation=(0, radians(90), 0))
    made.append(bpy.context.object); bpy.context.object.data.materials.append(wood)
bpy.ops.mesh.primitive_cylinder_add(radius=0.007, depth=0.40, location=(0, -0.008, ph + 0.022), rotation=(0, radians(90), 0))
made.append(bpy.context.object); bpy.context.object.data.materials.append(wood)
cube((-pw / 2, -0.0035, 0.018), (pw / 2, -0.0015, ph + 0.018), mat("Silk", lin(0.59, 0.47, 0.33), 0.8))
plane(-pw / 2, pw / 2, 0.018, ph + 0.018, -0.0038, picture("scroll", 0.85))
for a in (-1, 1):                                 # the cord, up to a nail
    c = cube((-0.0015, -0.0035, -0.0015), (0.0015, -0.0015, 0.2), mat("Cord", lin(0.35, 0.28, 0.2), 0.9))
    c.rotation_euler = (0, radians(-48 * a), 0)
    c.location = (a * 0.15, 0, ph + 0.028)
save("lsw_scroll")

reset()                                           # the stall's lightbox: an aluminium tray, the printed face lit from inside
X, Z, D = 1.0, 0.5, 0.10
frame(-X, X, 0, Z, 0.025, D, mat("Alu", lin(0.75, 0.76, 0.78), 0.3, 1.0), 0.004)
cube((-X + 0.025, -0.01, 0.025), (X - 0.025, 0, Z - 0.025), mat("Back", lin(0.2, 0.2, 0.22), 0.8))
plane(-X + 0.025, X - 0.025, 0.025, Z - 0.025, -D + 0.006, picture("stall_sign", 0.4, 1.4))
save("lsw_stall_sign")

reset()                                           # one shelf unit of stock: three phones in their boxes, earbuds on earbuds
stock = picture("phone_stock", 0.45)
for k, rgb in enumerate((lin(0.07, 0.07, 0.08), lin(0.95, 0.95, 0.94), lin(0.08, 0.13, 0.27))):
    x0 = -0.18 + k * 0.095
    cube((x0, -0.18, 0), (x0 + 0.085, 0, 0.165), mat(f"Box{k}", rgb, 0.45))
    plane(x0, x0 + 0.085, 0, 0.165, -0.1805, stock, uv=(k * 0.25, 0, k * 0.25 + 0.25, 1))
for z in (0, 0.08):
    cube((0.105, -0.16, z), (0.18, 0, z + 0.075), mat("Buds", lin(0.96, 0.96, 0.96), 0.4))
    plane(0.105, 0.18, z, z + 0.075, -0.1605, stock, uv=(0.75, 0.5, 1, 1))
save("lsw_phone_stock")

for k in range(5):                                # the hawker centre's signboards (Ch06): 3 m lightboxes, one row of the atlas each
    reset()
    signs = picture("hawker_signs", 0.4, 1.2)
    X, Z, D = 1.5, 0.6, 0.08
    frame(-X, X, 0, Z, 0.02, D, mat("Alu", lin(0.75, 0.76, 0.78), 0.3, 1.0), 0.004)
    cube((-X + 0.02, -0.01, 0.02), (X - 0.02, 0, Z - 0.02), mat("Back", lin(0.2, 0.2, 0.22), 0.8))
    plane(-X + 0.02, X - 0.02, 0.02, Z - 0.02, -D + 0.005, signs, uv=(0, 1 - (300 * k + 300) / 1536, 1, 1 - 300 * k / 1536))
    save(f"lsw_hawker_sign{k}")
