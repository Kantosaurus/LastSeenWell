# Third-party assets

Assets the game ships that were not made for it. Each was downloaded on 2026-11-09 from
Envato Elements under the account's subscription, and Envato licensed it automatically.
The Elements licence: https://elements.envato.com/license-terms

## Fonts (Content/Fonts, loaded at runtime by `LSW::Family` in Source/LastSeenWell/ChapterUI.h)

| Family | Author | Item | Files shipped | Used for |
|---|---|---|---|---|
| Kineks Text | bykineks | https://app.envato.com/search/fonts/72c7a4d5-4730-4084-8ae6-6271fabca03f (licensed 2026-11-09) | Light, Regular, Medium, SemiBold, Bold and their Obliques (TTF) | People: the title, cards, spoken lines, choices, menus, the Tracker, prompts |
| Mesagni | hindiemaya (Hindia Studio) | https://elements.envato.com/mesagni-NA9HTAW | Text: Regular, Italic, Light, LightItalic, Medium, Semibold. Display: Regular, Italic, Light, LightItalic (OTF) | Unused since 2026-11-09 (replaced by Kineks Text for the minimal UI); files kept, licence held |
| Mesagni Mono | hindiemaya (Hindia Studio) | https://elements.envato.com/mesagni-mono-UTM4RGW | Regular, Italic, Light, Medium (OTF) | The machine: AEGIS, the batch, the Night Desk review |

The phone keeps the engine's sans. Its screen is its own operating system.

## Music (RawAudio/mus_*.wav → /Game/Audio, imported by Scripts/import_audio.py)

| Asset | Track | Author | Item | Used for | YouTube Content ID |
|---|---|---|---|---|---|
| mus_title | Felt Piano Waltz | Praded | https://elements.envato.com/felt-piano-waltz-FRVKF4J | The title, the Tracker, Ch22's endings | Claim Clear ready (HAAWK) |
| mus_julian | Sad Piano Atmosphere | LEXMUSIC | https://elements.envato.com/sad-piano-atmosphere-B6PETJD | Julian's chapters and the Night Desk | Claim Clear ready (HAAWK) |
| mus_vance | Simple Ambient Piano | Jackson_Frost | https://elements.envato.com/simple-ambient-piano-P7UKXLG | Vance's chapters and 08:14 | Claim Clear ready (HAAWK) |
| mus_rhea | Melancholic Solo Piano Background | AudioZen | https://elements.envato.com/melancholic-solo-piano-background-K5UH97C | Rhea's chapters and 07:40 | **Not** Claim Clear (FUGA / AdRev): claims on videos of the game must be cleared by hand with the licence |

Each WAV is loudness-matched to -23 LUFS before import. Each one's level under the room is
`MUSIC_LEVEL` in Scripts/import_audio.py. The design rules are in design/gdd/audio.md, Rule 3.
Before release, check each item's licence certificate in the Envato account. Register it to
the "Last Seen Well" project if the account's licence page asks.

## Trailer music (licensed 2026-12-17 for the project "Last Seen Well", licence 7a25b006-adf0-4f44-bbd2-53e0f2335d3a)

| Use | Track | Author | Item | YouTube Content ID |
|---|---|---|---|---|
| The gameplay trailer (not in the game) | Ambient to Emotional Trailer | bdProductions | https://app.envato.com/music/97475c54-9fac-4f70-9da5-a2a72c19cff6 | **Not** Claim Clear; filtered as not PRO-affiliated. If a claim appears, clear it with the licence certificate |

## Sound effects (RawAudio/amb_*, sfx_* → /Game/Audio; licensed 2026-11-09)

Trimmed, looped and levelled by Scripts/process_sfx.py (room tones -30 LUFS; one-shot peaks per design/gdd/audio.md).
Scripts/make_audio.py skips these names so it never overwrites them.

| File | Item | Author | Link | Used for |
|---|---|---|---|---|
| amb_room | Apartment Room Ambience Constant Night 1 | prosoundfx | https://app.envato.com/search/sound-effects/fafa5ed5-1f17-4efb-8dcb-3048c78d0d2e | Room tone (Flat, St Anne's…): 60 s loop |
| amb_kitchen | OBJECT KITCHEN Refrigerator Hum 01 | SmartSoundFX | https://app.envato.com/search/sound-effects/1f4179b4-445b-42da-8e23-ebb3da4cc74f | Kitchens: the fridge hum, 31 s loop |
| amb_office | Office Air Conditioning Roomy Hum Hiss | prosoundfx | https://app.envato.com/search/sound-effects/22a1a9c4-a818-437f-9d19-db63615022e6 | Offices, the Floor, the Night Desk: 60 s loop |
| amb_street | Residential Street Daytime Ambience | Sound-Ideas | https://app.envato.com/search/sound-effects/546b5b16-4d54-480d-9da1-fe62a42b27e7 | Day streets: 60 s loop |
| amb_street_night | city crickets night some traffic_01 | rhumphriesDC | https://app.envato.com/search/sound-effects/50f3c9ab-711e-4d62-9cad-cd2370325fdf | Night streets (Ch02, Ch06, the prologue bus stop): 60 s loop |
| amb_bath | ATMO ROOM TONE Bathroom 01 | SmartSoundFX | https://app.envato.com/search/sound-effects/fa083e13-f295-4b69-96e9-3bfbbed0f32c | Bathroom: 60 s loop |
| sfx_bath_fill | Water Running Into Bath Tub | Sound-Ideas | https://app.envato.com/search/sound-effects/f760ac35-3517-47f7-bf5d-32d4fa2b02df | The bath taps, 12 s |
| sfx_kettle | OBJECT HOUSEHOLD Electric Kettle Full Sequence 01 | SmartSoundFX | https://app.envato.com/search/sound-effects/9a991ad1-ddf1-4953-ba52-d538691acb9a | Kettle on, boil, click off: 15 s edit |
| sfx_pour | Pour Tea From Pot Into Cup Liquid | prosoundfx | https://app.envato.com/search/sound-effects/50b5a8a4-d946-4e26-bc81-59038dc8a95c | A pour, 3.6 s |
| sfx_step | Ceramic Tile Footstep 15 | StormwaveAudio | https://app.envato.com/search/sound-effects/07ba8cd4-5980-4008-b96f-b81c1abf5c1b | Her footsteps |
| sfx_send | Message Sent | WistanSound | https://app.envato.com/search/sound-effects/88c8593a-c53b-44ad-82d5-c52b8aeeac46 | The phone's send |
| sfx_tick | Action Foley Phone Button Organic Key Single Press Tap 03 | ESMTeam | https://app.envato.com/search/sound-effects/e20af396-c88f-4253-b05c-e697f6ef5aa3 | Phone key tick |
| sfx_thud | Rubber Stamp | WistanSound | https://app.envato.com/search/sound-effects/68837ea0-08fe-48d2-b5d3-ea98c34300e0 | The stamp; Approve all |
| sfx_buzz | Cell Phone Vibrate | prosoundfx | https://app.envato.com/search/sound-effects/817071aa-a47d-4042-958b-c1a10d4f65a8 | The phone's buzz, one 1 s burst |
| sfx_use | Pick Up Glass And Plastic Foley Picking Up | Sound-Ideas | https://app.envato.com/search/sound-effects/7c83a1bd-2145-4dce-80e9-f805927f18fb | Any use without its own sound |
| sfx_phone_drop | Mobile Phone Drop On Concrete 1 | StormwaveAudio | https://app.envato.com/search/sound-effects/7d8fb7ab-e0a3-4e7f-b909-8682d14b1d8a | 21:52: the phone on the tiles |
| sfx_give_bag | OBJECT HOUSEHOLD Paper Bag Sturdy Handling 01 | SmartSoundFX | https://app.envato.com/search/sound-effects/6bc91e7d-6c27-4da9-893d-6d29a28acf82 | Prologue: giving the food bag |
| sfx_feed | Dry Cat Food Filling Metal Bowl 1 | StormwaveAudio | https://app.envato.com/search/sound-effects/24ae56bf-1df7-4818-92ff-05498b760ab4 | Prologue: feeding the cat |
| amb_ward | Hospital ward ambiance: movement, hushed voices, and equipment hum | sounddogs | https://app.envato.com/search/sound-effects/eed3fefc-af32-4772-a246-cfc954a4764b | Bed: St Anne's, the hospital corridor, the AEGIS clinic |
| amb_hawker | Marketplace Food Court Crowd Loop 01 | FxProSound | https://app.envato.com/search/sound-effects/505beaba-c817-418c-9ae8-e37e920f1373 | Bed: the hawker centre |
| amb_mall | Shopping Mall Ambience with Light Voices | Sound-Ideas | https://app.envato.com/search/sound-effects/7adee8d8-a7bc-49cc-aea6-955188962895 | Bed: the mall |
| amb_station | Subway Station | Sound-Ideas | https://app.envato.com/search/sound-effects/dfa5bd5a-8c6f-4c3e-b018-aa027b305d03 | Bed: Continuity station, the station bench |
| amb_servers | Amb Server Room 26375 | prosoundfx | https://app.envato.com/search/sound-effects/ca185342-273a-4b97-ae16-e43a64f8ea15 | Bed: the AEGIS key room and lab |
| amb_ambulance | Ambulance Interior Ambience | HollywoodEdge | https://app.envato.com/search/sound-effects/17e177a4-e641-455d-b240-e0c20b6be80c | Bed: inside the JCD ambulance |
| amb_temple | Lingyin Buddhist Temple Exterior Chanting 2 | prosoundfx | https://app.envato.com/search/sound-effects/c2df8a4b-088f-471f-84e5-1ebe8f9bed09 | Bed: the columbarium |
| amb_wake | Chinese Crowd Conversational Street Walla 1 | prosoundfx | https://app.envato.com/search/sound-effects/5298d209-2459-439c-b2ca-81f23092bd98 | Bed: the void-deck wake (Ch06) |
| amb_crowd | Chinese Crowd 1 | prosoundfx | https://app.envato.com/search/sound-effects/ef85bbd4-7862-4083-b4c5-3e53f596268a | Bed: the getai car park (Ch20) |
| amb_fan | Ceiling Fan Run High 14133 | prosoundfx | https://app.envato.com/search/sound-effects/77c2bcbd-f7be-44e5-b3f0-d7eb1eb9f5b6 | Source: every turning ceiling fan |
| amb_tube | Fluorescent Light Buzz and Hum | sounddogs | https://app.envato.com/search/sound-effects/a2615729-cc1a-4110-b8cd-9096fa33a447 | Source: tired, flickering tubes |
| amb_car | Car engine running (loop) | urbazon | https://app.envato.com/search/sound-effects/ffe5f42c-a7f6-4cf4-9f00-ea29a0ca61c5 | Source: a passing car, riding on it |
| amb_bus | City Bus Engine Idle | MountainAudio | https://app.envato.com/search/sound-effects/b557aac5-ba39-4e5d-9155-abca7c05f53b | Source: a passing bus, riding on it |
| amb_train | Train Riding Loop Outdoor | FxProSound | https://app.envato.com/search/sound-effects/209a836f-5eab-454b-8f0e-02e5e8fde7af | Source: a passing MRT train, riding on it |
| amb_fire | Burning Papers In Fire Loop | FxProSound | https://app.envato.com/search/sound-effects/d8d4ea19-ebf3-43ee-9471-131e0816dcad | Source: the joss-paper burners (Ch02, Ch20) |
| amb_tv | Hotel room ambience: A/C hum, distant TV murmur | sounddogs | https://app.envato.com/search/sound-effects/59d83467-8df9-4c0a-bbe6-eb63c5bcd3c0 | Source: a flat's TV (hdb_living); licensed 2026-12-16 |
| amb_getai | Chinese Festival (music, no Content ID, no PRO) | RiffMachine | https://app.envato.com/search/music/678183ab-471d-4da0-afe5-4830e18f80af | Source: the getai's PA (Ch21); licensed 2026-12-16 |
| sfx_door | Interior Wooden Door Open | TibaSFX | https://app.envato.com/search/sound-effects/fd43c2bc-31e9-40f4-8ff1-08b746e3989c | Every door she opens; licensed 2026-12-16 |
| sfx_paper | Picking up paper rustles | VadiSoundLibrary | https://app.envato.com/search/sound-effects/355021cc-7566-4271-8f0c-129bf4445dd8 | Letters, forms, cards she reads; licensed 2026-12-16 |
| sfx_sit | Chair Sit Down 26489 | prosoundfx | https://app.envato.com/search/sound-effects/eaf6f8e0-9e83-457b-93e9-932c1a77adb3 | Sitting down; licensed 2026-12-16 |
| sfx_keyboard | Short Computer Keyboard Entry | Sound-Ideas | https://app.envato.com/search/sound-effects/943246d0-272f-4fa0-bb73-89c2f344fb0a | Laptops, terminals, KEEL; licensed 2026-12-16 |
| sfx_mug | Ceramic Mug Lifted From Table Surface | sounddogs | https://app.envato.com/search/sound-effects/d4770225-2cdf-4379-bfce-be8f87a64ca1 | Mugs; licensed 2026-12-16 |
| sfx_card | Foley Card Reader Card Reader Set Card Swipe Dry | sounddogs | https://app.envato.com/search/sound-effects/5c90ae62-1e98-46dc-8418-f1b4a1572fe0 | Badge readers; licensed 2026-12-16 |
| sfx_bell | Hotel Reception Desk Bell | sonic-boom | https://app.envato.com/search/sound-effects/e9fc1403-2913-4116-82f2-13fe9dd047d1 | The counter bell; licensed 2026-12-16 |
| sfx_cloth | Cloth Rustle Lighter Movement | HollywoodEdge | https://app.envato.com/search/sound-effects/1c34b8ba-e8be-47e2-87e0-8ccb42d4d906 | Bags, gloves, kneeling by a patient; licensed 2026-12-16 |
| sfx_switch | On Or Off Light Switch | sonic-boom | https://app.envato.com/search/sound-effects/3b7e2d95-1153-431d-abd4-ddd3bd8a9460 | Light switches; licensed 2026-12-16 |
| sfx_keys | Picking Up Keys | applehillstudios | https://app.envato.com/search/sound-effects/b61e6f43-cd14-4e0b-a3d7-efd4037d954d | Keys, lanyards, badges; licensed 2026-12-16 |
| sfx_piano | Piano Solo (music, no Content ID, no PRO; first 13 s) | JackWinn | https://app.envato.com/search/music/2214c9ce-4580-4606-91b0-58325ef56e25 | The twelve bars at the piano (Ch01, Ch16, Ch20); licensed 2026-12-16 |
| sfx_step_tile_1..8 | Footsteps Walking on Ceramic Tile Floor | sounddogs | https://app.envato.com/search/sound-effects/144980f8-6a16-4094-98ca-75e6cae6a484 | Her steps on tile, terrazzo, marble, lino |
| sfx_step_hard_1..8 | Footsteps Shoes Walking on Concrete | AetherFX | https://app.envato.com/search/sound-effects/e608d70b-a50e-4e8b-b9a8-9a2046e4b36f | Her steps on concrete, granite, asphalt |
| sfx_step_carpet_1..5 | Footsteps Walking on Carpet | sounddogs | https://app.envato.com/search/sound-effects/b0f1fb97-0e54-4097-9d51-766c77e57674 | Her steps on carpet and rugs |
| sfx_step_wood_1..5 | Footsteps Walking on Wooden Floor | sounddogs | https://app.envato.com/search/sound-effects/b2b146d8-ef39-47a7-a568-df0d0b25f665 | Her steps on wood, parquet, laminate |
| (unused) | Crowds Groups, Crowd Foreign, Chinese - 35 | sounddogs | https://app.envato.com/search/sound-effects/9beccfee-30a7-425e-8db9-cf2e488f005e | Licensed 2026-12-15 by mistake: the file is children's walla, wrong for the wake |

## Fab (added 2026-11-10 through the editor's Fab plugin; all free, Fab Standard License)

| Folder | Listing | Used for |
|---|---|---|
| Content/Fab/Megascans/Surfaces/Terrazzo_Tiles_tjqledaew | https://www.fab.com/listings/3ea5b1f7-e5a1-4a20-bf5b-7f2feb8292a2 | Kit material "floor" (HDB terrazzo), via M_SurfaceTex |
| Content/Fab/Megascans/Surfaces/Dirty_Ceramic_Tiles_ukmmdegn | Megascans Dirty Ceramic Tiles (plain cream) | Kit material "tile" |
| Content/Fab/Megascans/Surfaces/Dusty_Concrete_Floor_wckscdz | https://www.fab.com/listings/52ca2331-ffac-4b12-bddc-a72dffcff548 | Kit material "concrete" |
| Content/Fab/Megascans/Surfaces/Worn_Painted_Plaster_Wall_tlomdhrqx | https://www.fab.com/listings/f4517fee-1586-43e4-ac83-cb0a7e8ed054 | Kit material "paint" (its relief only; colour painted over) |
| Content/Fab/Modular_3D_hospital_environment | https://www.fab.com/listings/7e1574fd-1d28-4c6f-a612-c889c09078ef | IV stands, wheelchairs, waiting bench (sets_b) |
| Content/ModernKitchenClutterPack | https://www.fab.com/listings/3f12749a-81d3-4b16-a74a-51a747b2b701 (UE 5.3 build) | Pot, bowl, mug in HDB kitchens (sets_a) |
| Content/BusStop_Shelter_A | https://www.fab.com/listings/bc19a34f-d66d-43d0-bfd2-2388b6fb3a79 (UE 5.7 build) | Bus shelters (prologue, sets_a bus_stop) |
| Content/NY_Subway | https://www.fab.com/listings/8e96e3cc-c578-46af-a4fe-e3e72b292bc7 | MRT water vending machine, help point (sets_a mrt_platform) |
| Content/Fab/Office_Pack_-_Modern_Office_Interior_Props__FREE_ | https://www.fab.com/listings/97ecf3ef-3223-44c4-9d95-74b63dd8605d | Not used yet: imported as one merged 25 m scene |
| Content/Fab/Drip_stand | https://www.fab.com/listings/3df8f632-6c14-49dc-b19b-b8a3d7aa56d0 | Not used: imported with broken scale (85 m bounds) |
| Content/JapaneseFurniture_Modern | https://www.fab.com/listings/203d7d9c-b883-49c2-b646-6e76f4b221fa (Nimikko) | Sofas, beds, TV stands, sideboards, tables, bookshelves (sets_a MODELS) |
| Content/FreeFurniturePack | https://www.fab.com/listings/3230e8b4-a63a-44c6-8d8d-5ea3630c5627 (mVision) | TV, toilet (sets_a MODELS) |
| Content/Fab/ApartmentKit | https://www.fab.com/listings/005dced5-67bb-43b4-85ed-c3f8a024ac82 (Vuena, CC0) | Dining chair, nightstand, side table, floor lamp, cactus (sets_a MODELS) |

## 3D models from Envato Elements (licensed for the project "Last Seen Well")

| Content | Item | Author | Licence | Used for |
|---|---|---|---|---|
| Content/Envato/KB3D_Sedan | Kitbash: City Cars - Sedan, https://app.envato.com/3d/99af82bd-f145-405f-a714-1359c09e2544 | KitBash3D | 3fed4187-c1f3-46a7-87e0-0f545a3b4c15, 2026-12-17 | Leo's car and the street's parked and passing cars (its OBJ joined into one GLB by Blender, Scripts/import_kb3d_sedan.py) |
| (not imported) | Emergency Response Ambulance Vehicle, https://app.envato.com/3d/b614bd02-4671-4845-909b-0605d6a1e12b | TurboSquid | 0a00e1af-68b9-4295-b0a9-486026dbf3d0, 2026-12-16 | Unused: a US-style left-hand-drive shell with no cab, so the Ch03 cab stays tools/blender/cab.py |

## Poly Haven (CC0, added 2026-12-09; Scripts/fetch_polyhaven.py → Scripts/import_polyhaven.py)

All from https://polyhaven.com, CC0 (no attribution required; credited anyway).

| Folder | Assets | Used for |
|---|---|---|
| Content/PolyHaven/Models/<id> | 50 models: armchairs, rocking chair, sofas, Chinese cabinet/console/stools, CRT TV, boombox, ceiling fan, frames, wall clock, mirror, office desk, steel shelves, wheelchair, wet-floor sign, plants, crates, kettle and others | Per-place furniture and signature things (Scripts/places.py, sets_a MODELS "ph_*" and named kinds) |
| Content/PolyHaven/Surfaces/<id> | 18 surfaces: herringbone parquet, laminate, dark wood, marble, granite, interior/white/worn/mosaic tiles, linoleum, carpet, rubber tiles, smooth concrete, wallpaper, tiled wall, concrete slab | Per-place floors and walls (Scripts/places.py SURFACES) |
| assets/art/wall/photo_*.png (cut by Scripts/make_wall_art.py) | 4 HDRI panoramas, tonemapped JPGs (added 2026-12-16): alps_field, shanghai_bund, spiaggia_di_mondello, umhlanga_sunrise | The framed holiday photos on the homes' walls, and the wallpapers on the boxed phones in Wren's stall (tools/blender/prints.py) |

## Voices (temporary AI voices, 2026-11-10; design/gdd/voice.md)

398 lines generated with Higgsfield preset voices on the ElevenLabs engine (about 79 credits), cast in
Scripts/voice_cast.json, made by Scripts/voice_lines.py into RawAudio/Voice → /Game/Voice. Check the provider's
terms for commercial use before release; voice.md plans to replace them with actors.
