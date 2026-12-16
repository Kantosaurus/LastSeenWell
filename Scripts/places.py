"""Each real place's own look, so a return visit is recognisable and no two homes read alike.

A chapter names the place a room or ground is: ch.room(..., place="rhea_flat"). The builder (chapter_kit) then takes
the place's walls, floor, ceiling and light colour; every prop in it maps its materials through `mats`; the set
dressers (sets_a) swap model kinds through `models`; and sets.dress adds the place's `signature` things; `sound`
is the place's own bed over the room tone (chapter_kit, /Game/Audio/<sound>, skipped while not imported).
Pure data: chapter_kit, sets_a and sets import it, it imports nothing of theirs.
"""

# Scanned surfaces, as chapter_kit.TEXTURED: (texture path without _B/_N/_ORM, tint, cm per repeat, roughness scale,
# scan colour 0-1, relief 0-1). Walls are the plaster scan under a flat tint, so a colour costs no download; floors
# are CC0 Poly Haven scans (Scripts/fetch_polyhaven.py, import_polyhaven.py).
_PLASTER = "/Game/Fab/Megascans/Surfaces/Worn_Painted_Plaster_Wall_tlomdhrqx/Medium/tlomdhrqx_tier_2/Textures/T_tlomdhrqx_2K"
_PH = "/Game/PolyHaven/Surfaces"


def _ph(asset, tint=(1.0, 1.0, 1.0), tile=200, rough=1.0, colour=1.0, relief=1.0):
    return (f"{_PH}/{asset}/T_{asset}", tint, tile, rough, colour, relief)


def _paint(r, g, b, wear=0.08):
    return (_PLASTER, (r, g, b), 250, 1.0, wear, 0.3)


SURFACES = {
    # HDB walls are painted, and families pick the colour: pastel is the common choice
    "w_cream": _paint(0.80, 0.74, 0.60), "w_mint": _paint(0.62, 0.74, 0.64), "w_peach": _paint(0.84, 0.66, 0.54),
    "w_blue": _paint(0.58, 0.68, 0.78), "w_sage": _paint(0.60, 0.64, 0.52), "w_grey": _paint(0.60, 0.61, 0.62),
    "w_magnolia": _paint(0.82, 0.78, 0.70), "w_lilac": _paint(0.70, 0.64, 0.74), "w_teal": _paint(0.36, 0.52, 0.52),
    "w_yellowed": _paint(0.74, 0.66, 0.46, 0.4), "w_institution": _paint(0.70, 0.74, 0.66, 0.15),
    # floors
    "g_grass": _ph("leafy_grass", tile=300),   # the city lawns and parks (a flat green read as a blue wall at a low angle, Ch22)
    "f_vinyl": _ph("laminate_floor_02", tile=220), "f_parquet": _ph("herringbone_parquet", tile=160),
    "f_darkwood": _ph("dark_wooden_planks", tile=240), "f_marble": _ph("marble_01", tile=240, rough=0.6),
    "f_granite": _ph("granite_tile", tile=180), "f_homtile": _ph("interior_tiles", tile=160),
    "f_whitetile": _ph("long_white_tiles", tile=180), "f_lino": _ph("linoleum_brown", tile=200),
    "f_mosaic": _ph("old_mosaic_floor", tile=120), "f_carpet": _ph("dirty_carpet", tile=200),
    "f_worntile": _ph("worn_tile_floor", tile=160), "f_smoothcrete": _ph("smooth_concrete_floor", tile=300),
    "f_rubber": _ph("rubber_tiles", tile=120), "f_mosaicmarble": _ph("marble_mosaic_tiles", tile=120),
    # walls
    "w_wallpaper": _ph("decrepit_wallpaper", tile=220, relief=0.5), "w_tiled": _ph("rounded_square_tiled_wall", tile=100),
    "w_slab": _ph("concrete_slab_wall", tile=320), "w_woodcrete": _ph("wood_inlaid_concrete_wall", tile=300),
}
SURFACES["linen"] = _ph("rough_linen", tint=(0.62, 0.58, 0.5), tile=45, colour=0.0)  # roller blinds: the weave, in undyed linen (the scan is dyed blue)
SURFACES["w_butter"] = _paint(0.82, 0.72, 0.46, 0.15)  # Rhea's: faded butter yellow, the paint Mum chose

FLATS = {  # flat colours for chapter_kit.MATERIALS, as (rgb, roughness, metallic, emissive)
    "cab_cream": ((0.74, 0.68, 0.54), 0.5, 0, None), "cab_mint": ((0.46, 0.6, 0.52), 0.45, 0, None),
    "cab_walnut": ((0.2, 0.12, 0.07), 0.45, 0, None), "fab_slate": ((0.2, 0.23, 0.27), 1.0, 0, None),
    "fab_rust": ((0.36, 0.16, 0.09), 1.0, 0, None), "fab_olive": ((0.24, 0.26, 0.14), 1.0, 0, None),
    "fab_navy": ((0.06, 0.09, 0.2), 1.0, 0, None), "fab_plum": ((0.24, 0.1, 0.16), 1.0, 0, None),
    "steel_white": ((0.82, 0.83, 0.84), 0.35, 0.2, None),
}

# Places (location bible, 2026-12-09). Keys: walls, floor, ceiling (materials); kelvin (the room light's colour);
# mats (material swaps for every prop in it); models (sets_a.MODELS kind swaps); shrine ("altar", "catholic" or
# None, for the HDB living dresser); signature: (kind, at, t, z, size) things, see sets_a.signature.
_HOME = ("ceiling_fan", "ceiling", 0.3)
PLACES = {
    # ---- Leo and Julian's three-room flat: a music teacher's home, cream and porcelain, warm bulbs, music everywhere
    "leo_living": dict(walls="w_cream", floor="f_homtile", kelvin=3200, shrine=None,
                       mats={"fabric": "fab_slate", "wood": "cab_walnut"}, models={"sofa": "sofa_modern", "armchair": "modern_armchair"},
                       signature=[_HOME, ("frame_wide", "back", 0.3, 150),
                                  ("bookshelf", "right", 0.92), ("wall_clock", "left", 0.5, 195), ("plant_pot", "back", 0.96)]),
    "leo_hall": dict(walls="w_cream", floor="f_homtile", kelvin=3200,
                     signature=[("frame_oval", "left", 0.5, 150), ("frame_tall", "right", 0.4, 140)]),
    "leo_kitchen": dict(sound="amb_kitchen", walls="w_cream", floor="f_homtile", kelvin=3000, mats={"wood": "cab_walnut"},
                        signature=[("stool", "right", 0.85, 0, (32, 32, 45)), ("plant_small", "back", 0.1, 125),
                                   ("wall_clock", "entry", 0.25, 195)]),
    # ---- Rhea and Maya's older Board flat, rented, kept Mum's way: butter-yellow, mosaic and terrazzo, Catholic
    "rhea_kitchen": dict(sound="amb_kitchen", walls="w_butter", floor="f_mosaic", kelvin=3400, mats={"white": "cab_cream", "wood": "cab_cream"},
                         signature=[("cross", "entry", 0.5, 214), ("frame_oval", "back", 0.15, 150), ("wall_clock", "left", 0.5, 195),
                                   ("paper", "right", 0.25, 125, (28, 2, 42)), ("noticeboard", "right", 0.65, 120, (70, 3, 55)),
                                   ("frame_wide", "back", 0.7, 150), ("calendar", "left", 0.85, 130),   # the walls read bare from the table
                                   ("ceiling_fan", "ceiling", 0.72)]),                                   # over the dining table, turning
    "rhea_living": dict(walls="w_butter", floor="floor", kelvin=3400, shrine="catholic",
                        mats={"fabric": "fab_rust"}, models={"armchair": "rocking_chair", "sofa": "ph_sofa"},
                        signature=[_HOME, ("cross", "entry", 0.5, 214), ("frame_tall", "left", 0.4, 140),
                                   ("rocking_chair", "right", 0.85), ("plant_small", "back", 0.92, 0, 2.0)]),
    "rhea_corridor": dict(floor="f_worntile", walls="w_institution"),
    # ---- Irene Doyle's maisonette: older, lino and peach, one warm bulb, old cupboards and photographs
    "doyle_kitchen": dict(sound="amb_kitchen", walls="w_magnolia", floor="floor", kelvin=4000, mats={"white": "cab_mint", "wood": "wood"},
                          signature=[("painted_cabinet", "left", 0.85), ("wall_clock", "back", 0.5, 195), ("frame_wide", "right", 0.5, 150),
                                     ("frame_oval", "right", 0.2, 155), ("plant_pot", "entry", 0.92)]),
    # ---- Vance's B11 condo: white, herringbone timber, half unpacked, one designer chair
    "vance_condo": dict(walls="white", floor="f_parquet", kelvin=3000, mats={"fabric": "fab_navy"},
                        signature=[("lounge_chair", "left", 0.88), ("carton", "back", 0.92, 0, 1.15),
                                   ("carton", "back", 0.8, 0, 1.0), ("frame_wide", "right", 0.3, 0, 1.4)]),
    # ---- Aegis: corporate white and marble upstairs, concrete and racks below
    "aegis_front": dict(sound="amb_office", walls="white", floor="f_marble", kelvin=4000, signature=[("plant_tall", "back", 0.03), ("plant_tall", "back", 0.97),
                        ("info_screen", "back", 0.35, 170, (160, 4, 90)), ("info_screen", "back", 0.65, 170, (160, 4, 90)),
                        ("noticeboard", "left", 0.5, 125, (120, 3, 85)), ("frame_wide", "right", 0.5, 150),
                        ("poster_fidelity", "entry", 0.1, 120), ("poster_hands", "entry", 0.44, 120)]),   # the queue end of the wall read blank
    "aegis_floor": dict(sound="amb_office", walls="w_grey", floor="carpet", kelvin=4300, mats={"fabric": "fab_navy"},
                        signature=[("plant_pot", "back", 0.02), ("wall_clock", "entry", 0.5, 200), ("plant_tall", "back", 0.97),
                                   ("noticeboard", "left", 0.25, 125, (110, 3, 80)), ("info_screen", "right", 0.7, 170, (120, 4, 70))]),
    "aegis_pantry": dict(sound="amb_kitchen", walls="white", floor="f_whitetile", kelvin=4300, signature=[("wall_clock", "back", 0.5, 200),
                         ("info_screen", "right", 0.5, 150, (110, 4, 65)),     # the staff announcements, cycling
                         ("noticeboard", "left", 0.5, 125, (90, 3, 70))]),
    "aegis_keyroom": dict(sound="amb_servers", walls="w_slab", floor="f_smoothcrete", kelvin=5200, signature=[("steel_shelves", "left", 0.5, 0, 0.95)]),
    "aegis_lab": dict(sound="amb_servers", walls="white", floor="f_smoothcrete", kelvin=5000, mats={"wood": "steel_white"},
                      signature=[("wall_clock", "entry", 0.3, 210), ("plant_small", "back", 0.04, 0, 3.0),
                                 ("noticeboard", "left", 0.3, 125, (110, 3, 80)), ("info_screen", "back", 0.78, 165, (120, 4, 70)),
                                 ("steel_shelves", "right", 0.3), ("plant_tall", "entry", 0.9)]),
    # Vance's office: plain grey paint (w_woodcrete read as a log-cabin cellar)
    "aegis_office": dict(sound="amb_office", walls="w_grey", floor="carpet", kelvin=4000, mats={"fabric": "fab_navy", "wood": "cab_walnut"},
                         signature=[("bookshelf", "right", 0.5), ("modern_armchair", "left", 0.3),
                                    ("frame_wide", "left", 0.35, 150), ("plant_pot", "back", 0.97),
                                    ("info_screen", "left", 0.8, 130, (120, 4, 70))]),   # the market feed he leaves on
    "aegis_meeting": dict(sound="amb_office", walls="w_blue", floor="carpet", kelvin=4000, signature=[("plant_tall", "entry", 0.95),
                          ("info_screen", "back", 0.5, 110, (180, 4, 100))]),   # the conference display, its deck left up
    "aegis_clinic": dict(sound="amb_ward", walls="white", floor="f_whitetile", kelvin=4500,
                         signature=[("wheelchair", "entry", 0.9), ("plant_pot", "back", 0.03), ("wall_clock", "back", 0.5, 205),
                                    ("noticeboard", "left", 0.4, 125, (110, 3, 80)), ("info_screen", "right", 0.5, 165, (110, 4, 65))]),
    "aegis_b1": dict(sound="amb_servers", walls="w_slab", floor="f_rubber", kelvin=4200,
                     signature=[("rack", "back", 0.1, 0, (60, 100, 205)), ("rack", "back", 0.25, 0, (60, 100, 205)),
                                ("rack", "back", 0.75, 0, (60, 100, 205)), ("rack", "back", 0.9, 0, (60, 100, 205)),
                                ("steel_shelves", "left", 0.5), ("tube_light", "ceiling"), ("wall_clock", "entry", 0.2, 205)]),
    "aegis_returns": dict(sound="amb_office", walls="white", floor="f_smoothcrete", kelvin=5000,
                          signature=[("steel_shelves", "left", 0.2), ("steel_shelves", "left", 0.5), ("steel_shelves", "left", 0.8),
                                     ("steel_shelves", "right", 0.2), ("steel_shelves", "right", 0.5), ("steel_shelves", "right", 0.8),
                                     ("tube_light", "ceiling"), ("info_screen", "back", 0.5, 170, (140, 4, 80))]),
    "aegis_farewell": dict(sound="amb_office", walls="w_magnolia", floor="f_vinyl", kelvin=3100, mats={"fabric": "fab_olive"},
                           signature=[("plant_pot", "back", 0.04), ("frame_wide", "left", 0.5, 150), ("ceiling_fan", "ceiling", 0.5)]),
    "aegis_lane": dict(),
    "continuity_station": dict(sound="amb_station", floor="f_granite", kelvin=5200),
    "station_bench": dict(sound="amb_station", walls="concrete", floor="f_granite", kelvin=5600, signature=[("tube_light", "ceiling")]),
    # ---- JCD, the ambulance service: worn tile, institution green-grey, cool tubes
    "jcd_ambulance": dict(sound="amb_ambulance"),
    "jcd_crew": dict(sound="amb_office", walls="w_institution", floor="f_worntile", kelvin=4300,
                     signature=[("tube_light", "ceiling"), ("wall_clock", "back", 0.5, 200), ("monobloc", "left", 0.9), ("monobloc", "left", 0.75),
                                ("noticeboard", "back", 0.2, 125, (130, 3, 90)), ("noticeboard", "right", 0.5, 125, (90, 3, 70))]),
    "jcd_office": dict(sound="amb_office", walls="w_institution", floor="f_lino", kelvin=4000,
                       signature=[("office_desk", "back", 0.5), ("drawer_cabinet", "right", 0.85), ("frame_wide", "left", 0.5, 150),
                                  ("wall_clock", "entry", 0.2, 200), ("plant_pot", "back", 0.03), ("tube_light", "ceiling"),
                                  ("noticeboard", "right", 0.4, 125, (100, 3, 75)), ("ceiling_fan", "ceiling", 0.6)]),
    "jcd_hq_corridor": dict(sound="amb_office", walls="w_grey", floor="f_carpet", kelvin=4000,
                            signature=[("frame_wide", "back", 0.3, 150), ("frame_wide", "back", 0.7, 150), ("plant_tall", "back", 0.97)]),
    "jcd_hq_room": dict(sound="amb_office", walls="w_blue", floor="f_carpet", kelvin=3800, signature=[("plant_pot", "back", 0.04), ("frame_wide", "left", 0.5, 150),
                                                                                          ("frame_wide", "back", 0.5, 150)]),   # behind Claire: the close-up was a bare wall
    "hospital_corridor": dict(sound="amb_ward", walls="w_institution", floor="f_rubber", kelvin=4800,
                              signature=[("wheelchair", "back", 0.85), ("wet_floor", "back", 0.4), ("frame_wide", "back", 0.15, 150)]),
    # ---- St Anne's: a church-run home, peach and wood-look vinyl, crucifix, rocking chair
    "st_annes": dict(sound="amb_ward", walls="w_magnolia", floor="f_vinyl", kelvin=4000, mats={"fabric": "fab_plum"},
                     signature=[("cross", "entry", 0.5, 214), ("rocking_chair", "left", 0.15), ("wall_clock", "back", 0.5, 205),
                                ("plant_tall", "back", 0.03), ("frame_tall", "right", 0.3, 140), ("frame_oval", "right", 0.55, 150),
                                ("wheelchair", "entry", 0.1)]),
    "st_annes_dropoff": dict(),
    # ---- Wren's stall at the electronics mall
    "wren_stall": dict(sound="amb_mall", floor="f_granite", kelvin=5500),
    "wren_backroom": dict(walls="w_slab", floor="f_smoothcrete", kelvin=3300,
                          signature=[("steel_shelves", "back", 0.15), ("crate", "back", 0.4, 0, 1.4), ("crate", "back", 0.5, 0, 1.4),
                                     ("folding_stool", "right", 0.8), ("boombox", "left", 0.2, 0, 0.6), ("tube_light", "ceiling")]),
    "mall": dict(sound="amb_mall", floor="f_granite", signature=[("wet_floor", "back", 0.3), ("plant_tall", "back", 0.9)]),
    # ---- estates and public places
    "leo_voiddeck": dict(floor="f_granite"), "doyle_wake": dict(sound="amb_wake", floor="f_worntile"), "leo_path": dict(),
    "leo_carpark": dict(sound="amb_crowd"), "myna_carpark": dict(), "hawker": dict(sound="amb_hawker", floor="f_worntile"), "return_road": dict(),
    "columbarium": dict(sound="amb_temple", floor="f_mosaicmarble"),
}


def look_at(ch, lo, hi):
    """The PLACES entry of the room (else the ground) holding the middle of lo..hi; {} when none."""
    x, y = (lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2
    for r in (*ch.rooms.values(), *ch.grounds.values()):
        if r["x0"] <= x <= r["x1"] and r["y0"] <= y <= r["y1"]:
            return PLACES.get(r.get("place"), {})
    return {}
