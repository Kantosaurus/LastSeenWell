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

## Voices (temporary AI voices, 2026-11-10; design/gdd/voice.md)

398 lines generated with Higgsfield preset voices on the ElevenLabs engine (about 79 credits), cast in
Scripts/voice_cast.json, made by Scripts/voice_lines.py into RawAudio/Voice → /Game/Voice. Check the provider's
terms for commercial use before release; voice.md plans to replace them with actors.
