"""The getai stage's backcloth (Ch20): a lit magenta cloth in a gold frame ringed with bulbs, a red banner across the top
with 中元节 (the Hungry Ghost Festival) in gold, and a couplet on red banners down each side: 风调雨顺 / 国泰民安.
Metres, faces -X (UE -X, the audience), 0.2 deep x 4.0 wide x 3.2 tall, base at z = 0.
Run: blender -b --factory-startup --python tools/blender/getai_backdrop.py -- <out.gltf>"""
import bpy, sys, os
from math import radians
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import reset, mat, cube, active, export

out = sys.argv[sys.argv.index("--") + 1]
reset()
lin = lambda *c: tuple(v ** 2.2 for v in c)   # picked as sRGB; glTF base colours are linear
CLOTH = mat("Cloth", lin(0.85, 0.12, 0.45), 0.8, emit=1.6)
GOLD, RED, BULB = mat("Gold", lin(0.9, 0.68, 0.22), 0.35, 0.8), mat("Banner", lin(0.7, 0.05, 0.05), 0.7), mat("Bulb", lin(1.0, 0.85, 0.6), 0.3, emit=6.0)
INK = mat("GoldInk", lin(1.0, 0.82, 0.3), 0.3, 0.6, emit=0.8)
FONT = bpy.data.fonts.load("/usr/share/fonts/noto-cjk/NotoSerifCJK-Medium.ttc")
W, H = 2.0, 3.2                                                     # half width, height

cube((0.05, -W, 0.0), (0.2, W, H), GOLD)                            # the frame (the cloth sits in it)
cube((0.03, -W + 0.12, 0.12), (0.06, W - 0.12, H - 0.12), CLOTH)    # the lit cloth
for k in range(19):                                                 # bulbs along the top and bottom rails
    y = -W + 0.15 + k * (2 * W - 0.3) / 18
    for z in (0.06, H - 0.06):
        cube((0.02, y - 0.025, z - 0.025), (0.05, y + 0.025, z + 0.025), BULB)
for k in range(15):                                                 # and up the sides
    z = 0.2 + k * (H - 0.4) / 14
    for y in (-W + 0.06, W - 0.06):
        cube((0.02, y - 0.025, z - 0.025), (0.05, y + 0.025, z + 0.025), BULB)


def words(text, at, size, vertical=False):
    """Gold characters on the cloth, facing -X. Vertical: one character under the other."""
    chars = list(text) if vertical else [text]
    for i, c in enumerate(chars):
        bpy.ops.object.text_add(location=(at[0], at[1], at[2] - i * size * 1.05), rotation=(radians(90), 0, radians(-90)))
        t = bpy.context.object
        t.data.body, t.data.font, t.data.size, t.data.extrude = c, FONT, size, 0.004
        t.data.align_x, t.data.align_y = "CENTER", "CENTER"
        active(INK)


cube((0.015, -1.2, H - 0.75), (0.03, 1.2, H - 0.2), RED)            # the top banner
words("中元节", (0.01, 0.0, H - 0.475), 0.62)
for y, text in ((-1.55, "风调雨顺"), (1.55, "国泰民安")):            # the couplet, its first line on the audience's right as couplets hang
    cube((0.015, y - 0.2, 0.45), (0.03, y + 0.2, 2.35), RED)
    words(text, (0.01, y, 2.1), 0.46, vertical=True)
export("lsw_getai_backdrop", out)
