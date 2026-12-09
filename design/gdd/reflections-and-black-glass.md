# Reflections & Black Glass

> **Status**: Designed — pending /design-review
> **Author**: user + Claude (technical-artist)
> **Last Updated**: 2026-11-08
> **Last Verified**: 2026-11-08
> **Implements Pillar**: Small Hands; Meaningful Player Agency (what the glass shows is a plant that pays off on Day 16)

## Summary

Reflections & Black Glass puts faces into reflective surfaces. The bathroom mirror
shows the room live. A phone's dark screen shows one still image, taken the moment
it goes black. The system decides when each surface captures, at what resolution,
and who may appear in it. It exists so the prologue's last image is "her face, the
bath, and nobody else", and so that image fits on an 8 GB RTX 3070 Ti.

> **Quick reference** — Layer: `Foundation` · Priority: `MVP` · Key deps: `None (soft: Camera, Character Performance)`

## Overview

The game's visual rule is that the truth is seen in a reflection (concept: Visual
Identity Anchor: Black Glass). This system owns every reflection that has to show a
person. A **mirror** behaves like a real mirror: it shows the room from wherever
the player is looking, left and right reversed, and it updates every frame while
it is on screen, so her cheek is seen sliding as she types. A **black glass** is a
dark phone screen. It shows one still picture, taken once when the screen goes
black, framed on purpose: her face, the bath, and nobody else. Ordinary shine
(tiles, chrome, the bath) comes from the engine's normal lighting and never shows
a face. The player never operates this system. They only see what it shows, and
whether a reflection holds someone or no one is part of the story.

## Detailed Design

### Core Rules

1. **Two kinds of surface in the MVP.**

   | Kind | What it is | Captures | Image | Physically true? | MVP instance |
   |------|-----------|----------|-------|------------------|--------------|
   | **Mirror** | A flat, in-world surface that shows the room | Every frame while visible (Rule 4) | HDR scene colour, exposed with the room | Yes: the active view reflected across its plane | Bathroom mirror over the sink |
   | **Black glass** | A dark screen that shows one authored image | Once, when its beat asks (Rule 6) | Finished (tone-mapped) image, drawn by the screen's owner | No: authored framing (Rule 7) | The phone on the floor, 21:52 |

   A third kind, **Window** (the night windscreen in the cab, the kitchen's black
   window over the sink), is a Mirror at low reflectance laid over what lies
   behind the glass. It belongs to the Vertical Slice and is designed when the
   cab is built. It is not built in the MVP.

2. **Faces appear only through capture surfaces.** The project's reflection
   method (Lumen, `r.ReflectionMethod=1` in `Config/DefaultEngine.ini`) serves
   every glossy surface that never has to show a character: tiles, chrome, the
   bath, the kettle. Any surface whose job is to show a face is a Mirror or a
   Black glass. The engine's planar reflection is not used. In this project it
   never rendered: the glass went flat grey and only the soft fallback showed
   (`Scripts/mirror_capture.py`). The concept's technical risks already state
   that mirror and glass reflections of skinned meshes depend on scene capture,
   not Lumen.

3. **A mirror is true.** The mirror captures from the active view reflected
   across its plane (formula 1). It uses the same field of view and aspect as
   the active view and is clipped at its plane, and the image is shown left and
   right reversed. Her right cheek therefore slides on the left of the glass
   (vault, Act I scene 1). The mirror follows whichever view is active: an
   authored shot (the mirror shot), the debug camera, or the Explore follow
   camera during the playable evening.
   *Retrofit deviation:* today the capture is placed once, at `ShotCamera`'s
   reflection, by `Scripts/mirror_capture.py`. It lines up only because that
   camera never moves. Per-frame placement (formula 1) is required before the
   evening lets the player walk into the bathroom.

4. **A mirror captures only while it is visible.** It is Live on every frame on
   which any part of its front face is in the active view, and it renders
   nothing otherwise. The first frame shown after it comes into view, or after a
   camera cut, is captured for that frame's view. A frame captured from an
   earlier pose is never shown. It captures every frame rather than on demand
   because her face moves while she is in it: the droop advances with each typed
   letter, and the slump is seen in the mirror.

5. **At most `LiveCaptureLimit` (1) live capture renders per frame.** Scenes are
   staged with at most one mirror per shot. If two are visible, the one that
   covers more of the screen captures. The other shows the last image it
   captured, and one warning is logged for that shot as a content error.

6. **A black glass captures once.** When its beat asks, the glass takes a single
   capture from its eye point (formula 2), aimed at the subject's head, and shows
   that still until the beat ends. It never captures again by itself. The request
   comes on a frame where a one-frame cost cannot be seen. In the prologue that is
   the moment the screen has gone fully black (the start of the Glass stage); the
   still then fades in over `FadeIn`. The subject must be at rest by then. In the
   prologue the slump ends at `SlumpDuration`, and the capture comes at
   `SlumpDuration + 0.8 + 4.4` s, so she has been still for 5.2 s. A beat may ask
   for a second capture explicitly; none in the MVP does.

7. **A black glass is authored, not physical.** A phone lying face up would
   reflect the ceiling. The glass instead looks from `GlassEyeHeight` above its
   resting point toward her head, and the still is shown mirrored. Each glass
   beat names a **must-show list**. For the prologue this is her face and the
   bath. The framing passes only if everything on the list is in the still.
   *Known nit, explained:* with the eye 1.5 cm above the glass, the still showed
   wall and ceiling. The portrait target makes the vertical field about 108°
   (formula 3), so a steep upward aim fills the frame with what is above her.
   Raising the eye to 30 cm lowered the aim and brought the bath into frame.

8. **Who may appear.**
   - **A mirror never hides anyone.** Whoever is physically in front of it
     appears in it. When a beat needs a mirror to show nobody else, the beat
     stages everyone else out of the room; the mirror is never edited. A person
     missing from a mirror would read as a supernatural tell, which this story
     must never imply about its Echoes.
   - **A black glass shows only its cast.** Each glass beat lists the
     characters allowed in its still (prologue: her). The set and props always
     appear. Any character not on the cast is left out of the still, even if
     they are in frame. This keeps "nobody else" true even when the pet from the
     evening wanders into the bathroom.
   - **Never in any reflection:** UI, camera or debug actors, and anything behind
     a mirror's plane (the wall it hangs on, the room next door).
   - **Must appear in the prologue mirror:** her, and the 3D phone in her hand
     while she types (quick spec rule 7).

9. **How bright a reflection is** follows formula 4. The mirror shows 0.9 of the
   captured light with no tint: glass loses a little. The prologue glass shows
   `GlassBrightness` (0.14 as built) with a cool tint, fading in over 0.3 s.
   Brightness carries story: the Day 2 glass must be "too dark to show where she
   is looking" (vault), which caps that beat's `GlassBrightness`. The level and
   tint values are art direction. The art-director owns them, and this GDD
   records them as built (Open Question 10).

10. **Resolution follows the surface's size on screen** (formula 5). The mirror
    scales with the active view's height, clamped to 720–1080 rows. This matches
    today's fixed 1280×720 at 720p and 1080p. The glass is 512 texels wide and
    takes the aspect of the rectangle it is drawn in. A capture's aspect must
    match the aspect of the surface it is shown on within `AspectTolerance` (3%).

11. **Image kind follows where the image is shown.**
    - The mirror is in the world. It takes HDR scene colour, which the main view
      then exposes and tone-maps with the room, so her face in the mirror matches
      the light on her.
    - The glass is drawn by the phone's UI after tone mapping, so it takes the
      finished image.

    Exposure is manual across the project (`r.DefaultFeature.AutoExposure=False`,
    plus a manual post-process volume), so a single still never catches eye
    adaptation half-way.

12. **Budgets.** These are against the project's 60 fps / 16.6 ms frame, the
    3,000 draw call placeholder and the 8 GB memory ceiling
    (`.claude/docs/technical-preferences.md`).
    - **Resident capture targets** ≤ `ReflectionTargetBudgetMiB` (formula 6).
    - **Live capture GPU time** ≤ `ReflectionGpuBudgetMs` (data file: default
      3.0 ms, safe 1.5–4.0). This is a proposed share, not yet measured (Open
      Question 12). The mirror re-renders about 44% of a 1080p view's pixels
      (`MirrorResScale²`), so it is the largest single cost in the mirror shot
      after the MetaHuman.
    - **Draw calls:** a live capture's draws count against the frame's 3,000.
    - **Stills** cost one frame once and are excluded from the per-frame
      budgets. Rule 6 hides that frame.

    When a measured shot is over budget, cut in this order:
    1. `MirrorResScale` 0.667 → 0.5. Pixels fall by 44% (720 → 540 rows) and
       memory falls from 7.03 to 3.96 MiB. The cost is a softer face.
    2. Turn off capture features the mirror cannot show, such as fog, particles
       and geometry outside the room. This cuts GPU time and draw calls with no
       visible cost.
    3. Reframe the shot so less mirror is on screen.

    Never drop a live mirror below one capture per frame while its subject
    moves: the droop would step.

13. **Every value is data.** Kind, resolution values, reflectance, tint, cast,
    must-show list, eye height and field of view are data on the surface or its
    beat, never code. `GlassEyeHeight` and `GlassBrightness` are already editable
    on `PrologueDirector` in the level (quick spec rule 9). The target sizes are
    still in code (`PrologueDirector::BeginPlay`) and script
    (`mirror_capture.py`). Where all of these live becomes an ADR (Open
    Question 9).

### States and Transitions

| Surface | From | To | Trigger | Requested by |
|---------|------|----|---------|--------------|
| Mirror | Dormant | Live | Its front face enters the active view, and it is the largest visible mirror (Rule 5) | Reflections (a view test each frame) |
| Mirror | Live | Dormant | It leaves the view, the view moves behind its plane, or its level unloads | Reflections |
| Glass | Off | Captured | The screen is fully black (prologue: the Glass stage begins); one capture | Phone UI's stage, carried out by Scripted Sequences |
| Glass | Captured | Showing | `FadeIn` completes (0.3 s) | Reflections |
| Glass | Showing | Cleared | The beat ends (prologue: the title card's black covers the phone) | Scripted Sequences |

A glass never returns from Showing to Captured on its own (Rule 6). A paused game
(Menu over Watch) changes no state.

### Interactions with Other Systems

| System | Reads from Reflections | Gives to Reflections | Interface owner |
|--------|------------------------|----------------------|-----------------|
| Camera (provisional) | — | The active view's pose, field of view and rendered aspect, every frame (the engine's final view) | Camera (the view); Reflections (formula 1) |
| Character Performance (provisional) | — | The subject's head bone (`head` on the MetaHuman body) at capture time; her pose at rest by the capture | Character Performance |
| Scripted Sequences (provisional) | Capture done | A glass capture request; each beat's cast, must-show list and resting point (`PhoneRest`) | Scripted Sequences (when and who); Reflections (how) |
| Phone UI (provisional) | The still, its reflectance, tint and fade | The drawn glass rectangle (formula 5); the moment the screen is fully black | Phone UI (clips to the rounded screen, draws it mirrored); Reflections (the image and its level) |
| Chapter & Scene Flow | — | Level unload: targets released, nothing kept across levels | Chapter & Scene Flow |
| Menus & Settings (Vertical Slice) | — | A graphics quality tier that sets `MirrorResScale` | Menus & Settings |

Input is not involved: nothing here reads an action, and the stroke runs in Watch.

## Formulas

Every value marked `data file` lives on the surface or its beat, never in code
(Rule 13). Formula 5 feeds formulas 3 and 6.

**1. The MirrorCapturePose formula is defined as:**

`P_c = P_v − 2((P_v − P_m)·n)n ; D_c = D_v − 2(D_v·n)n ; U_c = U_v − 2(U_v·n)n ; FOV_c = FOV_v`

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| P_v, D_v, U_v | vec3 | world cm; unit vectors | input | The active view's position, forward and up, this frame |
| FOV_v | float | 5–170° | input | The active view's field of view; the capture copies it |
| P_m | vec3 | world cm | data file | Any point on the mirror's front face (prologue: (236.5, 70, 135)) |
| n | vec3 | unit vector | data file | The mirror's normal, pointing into the room (prologue: (−1, 0, 0)) |
| P_c, D_c, U_c, FOV_c | vec3, float | as above | calculated | The capture's pose, clipped at the plane through P_m with normal n |

**Output Range:** P_c lies behind the mirror plane, as far behind it as the view
is in front. The mirror material samples the capture at `(1 − u, v)` of the
view's screen position, which works only while FOV and aspect match the view.
**Example:** `ShotCamera` at (32, 108, 142), yaw −10.5°. Then
(P_v − P_m)·n = (−204.5)(−1) = 204.5, so P_c = (32 + 409, 108, 142) =
(441, 108, 142), the same as `mirror_capture.py`'s 2 × 236.5 − 32. The forward
(0.983, −0.182, ·) becomes (−0.983, −0.182, ·), which is yaw 190.5°
(180° − (−10.5°)).

**2. The GlassEyePoint formula is defined as:**

`E = R + GlassEyeHeight × N_g ; Aim = normalize(H − E)`

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| R | vec3 | world cm | data file | Where the glass comes to rest (`PhoneRest`; prologue (96, 102, 0.4)) |
| N_g | vec3 | unit vector | calculated | The glass's outward normal at rest; world up (0, 0, 1) for a phone lying face up |
| GlassEyeHeight | float | default 30 cm; safe 15–60 | data file | How far off the glass it "sees" from: past her shoulder, into her face |
| H | vec3 | world cm | input | The subject's head bone at capture time (Character Performance) |

**Output Range:** E is 15–60 cm off the glass. Aim is a unit vector. If |H − E| is
under 1 cm, see Edge Cases.
**Example:** R (96, 102, 0.4) and height 30 give E (96, 102, 30.4). With her head
at an illustrative (60, 80, 20), H − E = (−36, −22, −10.4), with length 43.45.
That gives an aim of pitch −13.8° and yaw −148.6°.

**3. The GlassVerticalField formula is defined as:**

`VFOV = 2 × atan(tan(GlassFov / 2) × H_t / W_t)`

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| GlassFov | float | default 65°; safe 40–80 | data file | The capture's field of view (`stroke_level.py` sets 65°) |
| W_t, H_t | int | from formula 5 | calculated | The glass target's size (512 × 1114 as built) |

**Output Range:** 0–180°. This formula assumes the engine measures the capture's
field of view across the width (Open Question 6). If it measures across the
height instead, VFOV = GlassFov.
**Example:** tan(32.5°) = 0.6371, × 1114/512 (2.1758) = 1.3862, and
atan(1.3862) = 54.2°, so VFOV is 108.4°. At a GlassFov of 45°, VFOV is 84.1°:
her face is larger and there is less ceiling.

**4. The ShownReflection formula is defined as:**

`Shown = Captured × Reflectance × Tint × min(t / FadeIn, 1)` (the last factor is 1 when FadeIn = 0)

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| Captured | rgb | ≥ 0 (mirror, HDR); 0–1 (glass) | input | The capture's texel |
| Reflectance | float | mirror: default 0.9, safe 0.6–1.0. Glass: `GlassBrightness`, default 0.14, safe 0.04–0.20 | data file | How much light the surface gives back |
| Tint | rgb | each 0.8–1.4 | data file | Mirror (1, 1, 1). Glass (1.00, 1.06, 1.25), as built in `SPhone` (provisional, art-director) |
| t | float | ≥ 0 s | calculated | Time since the capture |
| FadeIn | float | mirror 0; glass 0.3 s | constant | How long the still takes to appear |

**Output Range:** the mirror outputs HDR, before the main view tone-maps it. Each
glass channel is at most 0.20 × 1.25 = 0.25.
**Example:** a glass texel (0.80, 0.80, 0.80) at t = 0.15 s: × 0.14 gives 0.112,
then × tint gives (0.112, 0.119, 0.140), then × 0.5 gives
(0.056, 0.059, 0.070). From 0.3 s it shows (0.112, 0.119, 0.140). A mirror
texel of 2.0 shows 1.8.

**5. The CaptureTargetSize formula is defined as:**

Mirror: `H_t = clamp(round(H_view × MirrorResScale), MinCaptureHeight, MaxCaptureHeight) ; W_t = round(H_t × W_view / H_view)`
Glass: `W_t = GlassTargetWidth ; H_t = round(W_t × RectH / RectW)`.
Either kind passes only if `|(W_t / H_t) ÷ (W_shown / H_shown) − 1| ≤ AspectTolerance`.

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| W_view, H_view | int | ≥ 1 px | input | The active view's rendered size, excluding letterbox bars |
| MirrorResScale | float | default 0.667; safe 0.5–1.0 | data file | Capture rows per view row; also the quality-tier knob (Vertical Slice) |
| MinCaptureHeight | int | default 720; safe 540–1080 | data file | Floor, so a 720p window keeps today's 1280×720 |
| MaxCaptureHeight | int | default 1080; safe 720–1440 | data file | Cap at 1440p, 4K and ultrawide |
| GlassTargetWidth | int | default 512; safe 256–1024 | data file | The glass is dark (formula 4), so detail beyond this is not seen |
| RectW, RectH | float | > 0 | input | The glass rectangle Phone UI draws (prologue 328 × 728 phone units) |
| AspectTolerance | float | 0.03 | constant | A 3% stretch is not visible in a dark, mirrored still |

**Output Range:** the mirror is 720–1080 rows high; the glass is fixed width.
**Example:**
- 1920×1080: 1080 × 0.667 = 720.4 → 720 rows, × 16/9 → 1280 wide (as built).
- 2560×1440: 960 × 1707.
- 3840×2160: capped at 1080 rows, so 1920 wide.
- Glass: 512 × 728/328 = 1136.4 → 1136. As built it is 1114 (from an earlier
  340 × 740 estimate), an aspect error of 0.4596 / 0.4505 − 1 = 2.0%. That is
  within 3%, so it is unchanged.

**6. The ReflectionTargetMemory formula is defined as:**

`Mem = Σ (W_t × H_t × BytesPerTexel) / 1,048,576`, which must stay ≤ `ReflectionTargetBudgetMiB`.

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| W_t, H_t | int | from formula 5 | calculated | Each resident capture target |
| BytesPerTexel | int | 8 (mirror, HDR RGBA16F); 4 (glass, RGBA8) | constant | Formats as built |
| ReflectionTargetBudgetMiB | float | default 32; safe 16–64 | data file | About 0.4% of the 8 GB ceiling; MetaHumans get the rest |

**Output Range:** 0 MiB to the budget. The engine's temporary render buffers for
the capture are not counted here; they are measured (Open Question 12).
**Example:** mirror 1280 × 720 × 8 = 7,372,800 B (7.03 MiB), plus glass
512 × 1114 × 4 = 2,281,472 B (2.18 MiB), is 9.21 MiB. At 4K with the cap,
1920 × 1080 × 8 is 15.82 MiB, giving 18.0 MiB in total, within 32.

## Edge Cases

**Mirror**

- **If the window's aspect differs from 16:9** (16:10, 21:9): the mirror target
  is resized by formula 5 from the rendered view, so the flipped screen sample
  still lines up. Letterbox bars are excluded.
- **If the window is resized mid-shot**: the target is recreated at the new size
  of formula 5 on the next frame. Only the resize frame shows the old image
  scaled.
- **If the camera cuts to a view that sees the mirror**: the first frame after
  the cut shows the reflection for the new view (Rule 4).
- **If the active view is behind the mirror's plane** (a camera clipping through
  the wall): the mirror goes Dormant. Its front face cannot be seen.
- **If two mirrors are visible in one frame**: the one with more screen coverage
  captures. The other holds its last image, and one warning is logged per shot
  (Rule 5).
- **If a person who is not part of the beat is in front of a mirror during a
  "nobody else" beat**: the mirror still shows them (Rule 8). One warning is
  logged, so Scripted Sequences can fix the staging.
- **If Menu opens over a live mirror**: the mirror keeps capturing every frame.
  The view and the paused world have not changed, so the image is identical.

**Black glass**

- **If a character not on the glass's cast is in its frame**: they are left out
  of the still, the room behind them is drawn, and one warning is logged.
- **If the head bone cannot be found** (the subject is missing or renamed): the
  glass captures from the level-authored pose of the capture actor without
  re-aiming (the built behaviour), and one error is logged.
- **If |H − E| is under 1 cm**: the aim falls back to the level-authored
  rotation, as above.
- **If the glass capture actor is not assigned**: there is no capture. The
  screen shows plain black glass, the handset-sized dark layer that `SPhone`
  already draws, and one error is logged. The target is cleared to black before
  first use, so a missing capture never shows the target's clear colour.
- **If the phone is still falling when the capture is requested**: the eye point
  comes from the resting point `R`, not from the phone's live position, so the
  still is the same either way. In the prologue the phone lands 0.8 s into the
  slump, well before the capture.
- **If a second capture is requested in the same beat**: it is refused unless
  the beat asked for it explicitly (Rule 6), and one warning is logged.

**Values**

- **If a data value loads outside its safe range** (`GlassBrightness`,
  `MirrorResScale`, `GlassEyeHeight`, `GlassFov`): it is clamped into range and
  one error is logged.
- **If formula 6 would exceed the budget**: the mirror's `H_t` drops to the
  largest value that fits, but never below 540, and one warning is logged. If it
  still does not fit at 540, it stays at 540 and one error is logged.
- **If a capture's aspect is off by more than 3%** (formula 5): one error is
  logged at level load. The image is still shown, stretched.

## Dependencies

**Upstream (this system depends on):** none hard. The engine's scene capture is
all it needs to work. Two soft dependencies are **provisional**, because neither
GDD exists yet:

| System | Hard / Soft | What it needs |
|--------|-------------|---------------|
| Camera | Soft | The active view's pose, field of view and rendered aspect each frame, for the mirror (formula 1). Read from the engine's final view, so it works before Camera exists. It becomes necessary once the Explore camera can see the mirror. |
| Character Performance | Soft | A head bone named `head` on the subject's body, and her pose at rest before a glass capture (Rule 6) |

**Downstream (depend on this system):** each contract is **provisional** until
that GDD confirms it.

| System | Hard / Soft | What it needs from Reflections |
|--------|-------------|-------------------------------|
| Phone UI | Hard | The still, its reflectance, tint and fade (formula 4). Phone UI draws it mirrored and clipped to the rounded screen (quick spec rule 8). |
| Scripted Sequences | Hard | The glass capture on request; per-beat cast and must-show lists; the live mirror in the mirror shot |
| Menus & Settings (Vertical Slice) | Soft | `MirrorResScale` as a quality-tier setting |

**Bidirectional check against `systems-index.md`:**
- The index records Reflections with no upstream. It is missing the soft edges
  from Camera and Character Performance.
- The index records Phone UI → Reflections. It is missing
  Scripted Sequences → Reflections: `PrologueDirector` aims and fires the glass
  capture.
- It is missing Menus & Settings → Reflections, a Vertical Slice edge.
- Each of these GDDs must list Reflections when it is written.

## Visual/Audio Requirements

This system plays no audio. It has these visual requirements (art-director
intent; the art bible has not been written yet):

- In the mirror shot, her face is the brightest thing in the mirror, lit by the
  strip over it. Her right cheek droops on the left of the glass.
- The mirror is sharp at the glass. Depth of field focuses on the mirror
  surface, not on the reflected depth (`tune_shot.py`).
- The glass is dark and cool, and recognisable only on a second look: her face,
  the bath's side panel, nothing else. Nothing is drawn outside the rounded
  screen.
- A reflection never shows saturated colour except a lit screen. This follows
  the concept's colour philosophy.

## Game Feel

- **The mirror never lags her.** It shows the same frame's pose, with no delay,
  so the droop reads as hers and not as the mirror's.
- **The glass arrives as a fade, never a pop.** It fades from black over 0.3 s on
  a screen that is already black.

## UI Requirements

This system has no screen of its own. Phone UI draws the glass still (see
Interactions).

## Cross-References

| Referenced document | What this GDD uses from it | Status |
|---------------------|----------------------------|--------|
| `design/gdd/game-concept.md`: Visual Identity Anchor, Technical Risks | The "truth in a reflection" rule; skinned-mesh reflections need captures | Draft concept |
| `design/gdd/systems-index.md`: #4, High-Risk Systems | Layer, tier, and "capture on demand"; missing edges (Dependencies) | Draft |
| `design/quick-specs/prologue-stroke-sequence-2026-11-08.md` | Rules 5, 7, 8 and 9; `GlassBrightness` range 0.04–0.2 | Written |
| `Source/LastSeenWell/PrologueDirector.{h,cpp}` | Glass target 512×1114 RGBA8, one capture on `OnGlass`, `GlassEyeHeight` 30 cm, head-bone aim | Built |
| `Source/LastSeenWell/SPhone.{h,cpp}` | Stage timings (Dimming 4.4 s, Glass 7 s); glass mirrored, inset, tint (1, 1.06, 1.25), 0.3 s fade | Built |
| `Scripts/mirror_capture.py`, `stroke_level.py`, `relight.py`, `tune_shot.py` | Mirror 1280×720 HDR, every frame, clip plane, 0.9 gain; glass FOV 65°, level `GlassBrightness` 0.14 | Built |
| `Config/DefaultEngine.ini` | Lumen GI and reflections, `r.AllowGlobalClipPlane`, auto-exposure off | Built |
| `docs/engine-reference/unreal/modules/rendering.md`, `breaking-changes.md` | Render target creation; Lumen, MegaLights (off by default) and Substrate status. Neither covers scene capture. | Verified 2026-10-17/18 |
| Vault `Canon.md`, `narrative/Act I - The Inciting Incident.md`, `characters/Maya.md` | "Her face, the bath, and nobody else"; right cheek on the left of the glass; Day 2 "too dark to show where she is looking"; windscreen and black window (Vertical Slice) | Owner's canon |
| `design/gdd/input.md` | Watch during the stroke (no interaction with this system) | Designed |

## Acceptance Criteria

- **[Auto]** criteria run as UE Automation Specs in
  `Source/LastSeenWell/Private/Tests/Reflections/`. Formulas 1–6, the cast
  filter, the live-capture arbiter and the glass state machine must be plain C++
  that takes injected poses, sizes and time, with no rendering.
- **[Manual]** criteria leave a retained screenshot, or a `/perf-profile`
  capture, in `production/qa/evidence/`.

**Rules**

1. [Auto] **GIVEN** the Prologue level **WHEN** its capture surfaces are listed
   **THEN** there are exactly two: one Mirror (Live) and one Black glass
   (Still), and no PlanarReflection actor (Rules 1 and 2).
2. [Manual] **GIVEN** the mirror shot at screenshot `02_halfway` **THEN** her
   face in the mirror is sharp, not a soft grey fallback, and her drooping right
   cheek is on the left of the glass (Rules 2 and 3).
3. [Manual] **GIVEN** the bathroom with the Explore camera (after the retrofit)
   **WHEN** the camera stands at three positions 1 m apart **THEN** the
   reflection meets the mirror frame's edges with no gap or doubled edge at each
   position (Rule 3).
4. [Manual] **GIVEN** a GPU profile of 120 frames in which the mirror leaves the
   view at frame 60 **THEN** the mirror capture pass is present on frames 1–60
   and absent on frames 61–120. Frame-stepping a camera cut shows the new view's
   reflection on the first frame after the cut (Rule 4).
5. [Auto] **GIVEN** two visible mirrors covering 30% and 10% of the screen
   **WHEN** a frame is arbitrated **THEN** only the 30% mirror captures, and
   exactly one warning is logged for the shot (Rule 5).
6. [Auto] **GIVEN** the glass state machine driven through the prologue stages
   with an injected clock **THEN** exactly one capture is requested: at the
   first frame of Glass, ≥ 5.2 s after the slump pose ends. None is requested
   during the 7 s of Glass or under Title (Rule 6).
7. [Manual] **GIVEN** the self-playing run (`-PrologueAutoPlay`), screenshot
   `06_glass` **THEN** the glass shows her face and the bath, mirrored, with
   nothing outside the rounded screen. The frame time spike of the capture falls
   on a frame where the screen is fully black (Rules 6 and 7).
8. [Auto] **GIVEN** actors {her, pet, NPC} in the glass's frame and a cast of
   {her} **WHEN** the hidden set is computed **THEN** it is {pet, NPC}. For a
   mirror, the hidden set is empty (Rule 8).
9. [Manual] **GIVEN** the pet placed in the glass's frame **WHEN** the prologue
   runs to `06_glass` **THEN** the still shows no pet, and one warning is logged
   (Rule 8).
10. [Manual] **GIVEN** a mid-grey card in the room, seen directly and in the
    mirror in one frame **THEN** its reflected brightness is 0.9 × its direct
    brightness, ±10% (Rules 9 and 11).
11. [Manual] **GIVEN** a packaged build on the RTX 3070 Ti at 1920×1080
    **WHEN** the mirror shot and the evening's bathroom are profiled with
    `/perf-profile` **THEN** all of these hold (Rule 12):
    - the frame is ≤ 16.6 ms;
    - the live capture is ≤ `ReflectionGpuBudgetMs`;
    - draw calls for the main view plus the capture are ≤ 3,000.
12. [Auto] **GIVEN** `GlassEyeHeight` changed from 30 to 40 in data **WHEN** the
    eye point is computed **THEN** it is (96, 102, 40.4), with no code change
    (Rule 13).

**Formulas**

13. [Auto] **F1 — GIVEN** a view at (32, 108, 142) with yaw −10.5° and the mirror
    plane x = 236.5, n (−1, 0, 0) **THEN** the capture is at (441, 108, 142)
    with yaw 190.5° and the same FOV. A view at (236.5, y, z) returns its own
    position.
14. [Auto] **F2 — GIVEN** R (96, 102, 0.4), a height of 30 and H (60, 80, 20)
    **THEN** E = (96, 102, 30.4) and the aim is pitch −13.8° ± 0.1, yaw −148.6°
    ± 0.1. With H within 1 cm of E, the authored rotation is used and one error
    is logged.
15. [Auto] **F3 — GIVEN** GlassFov 65° and a 512×1114 target **THEN** VFOV is
    108.4° ± 0.1. At 45°, it is 84.1° ± 0.1.
16. [Auto] **F4 — GIVEN** a glass texel of 0.80 grey, brightness 0.14 and tint
    (1, 1.06, 1.25) **THEN** at t = 0.15 s it shows (0.056, 0.059, 0.070), and
    at t = 0.3 s it shows (0.112, 0.119, 0.140), each ± 0.001. A mirror texel of
    2.0 shows 1.8. A brightness loaded as 0.5 is used as 0.20, with one error.
17. [Auto] **F5 — GIVEN** views of 1280×720, 1920×1080, 2560×1440 and 3840×2160
    **THEN** the mirror targets are 1280×720, 1280×720, 1707×960 and 1920×1080.
    The glass for a 328×728 rectangle is 512×1136. The built 512×1114 has an
    aspect error of 2.0% and passes; 512×1000 (12.4%) fails and logs one error.
18. [Auto] **F6 — GIVEN** a 1280×720 mirror and a 512×1114 glass **THEN** Mem
    is 9.21 MiB ± 0.01. With a budget of 8 MiB, the mirror drops to the largest
    height that fits, but not below 540 rows, and one warning is logged.

**Edge cases**

19. [Manual] **GIVEN** the glass capture actor unassigned **WHEN** the prologue
    reaches Glass **THEN** the screen is plain black glass, with no green or
    other clear colour, and one error is logged.
20. [Manual] **GIVEN** 16:10 and 21:9 windows **WHEN** the mirror shot plays
    **THEN** the reflection lines up with the mirror frame as in criterion 3.
    Take one screenshot per aspect.

## Open Questions

| # | Question | Owner | Resolve by |
|---|----------|-------|------------|
| 1 | **MAJOR — confirmed 2026-11-08 (user accepted the pick):** the mirror follows whichever view is active, so it is true in Explore during the playable evening (Rule 3). The alternative keeps today's mirror, which is correct only from fixed authored shots and blank or steamed over in Explore: cheaper, but the bathroom stays off-limits to the follow camera. | User + art-director | Before the evening's bathroom is built |
| 2 | **MAJOR — confirmed 2026-11-08 (user accepted the pick):** a black glass is a still captured once at the black moment (Rule 6). The alternative is a live glass that captures every frame while dark: motion in the glass, at a full extra scene render per frame. | User + technical-director | Before the Phone UI GDD |
| 3 | **MAJOR — confirmed 2026-11-08 (user accepted the pick):** mirrors never hide anyone, and "nobody else" is guaranteed by staging. A glass shows only an opt-in character cast (Rule 8). The alternative is one hide-list for both kinds: simpler, but it fails open when a new character (the pet) is added, and it lets a mirror lie. | User + narrative-director | Before the Scripted Sequences GDD |
| 4 | Does the Day 2 cab glass need a second capture as Maya shifts (Rule 6 allows an explicit one), and what `GlassBrightness` ceiling makes "too dark to show where she is looking" true? | narrative-director + art-director | Before the cab chapter (Vertical Slice) |
| 5 | NOT SOURCEABLE — whether Lumen GI and reflections are evaluated inside a scene capture in 5.8, and at what cost, is not covered by `docs/engine-reference/unreal/modules/rendering.md`. Criterion 10 checks the result by eye. Whether MegaLights or Substrate would change capture output is also not covered. | unreal-specialist | Before `/perf-profile` of the mirror shot |
| 6 | NOT SOURCEABLE — whether a scene capture's field of view is measured across the width (formula 3's assumption) is not covered by `rendering.md`. The installed 5.8.3 header says only "Camera field of view (in degrees)". | unreal-specialist | Before tuning `GlassFov` |
| 7 | `r.AllowGlobalClipPlane=True` is commented "planar reflection for the bathroom mirror", but the planar reflection is gone. The installed 5.8.3 `SceneCaptureComponent2D.h` (`bEnableClipPlane`) says the capture's clip plane needs it, so it stays. Fix the comment, and add the fact to `rendering.md`. The ini also has `r.ReflectionMethod=1` (Lumen), while the script's history says the planar failed "with Lumen reflections off": record which was true. | technical-artist | Next config pass |
| 8 | Quality tiers: should Menus & Settings expose `MirrorResScale` as Low 0.5 / Medium 0.667 / High 1.0? | technical-artist + ux-designer | Menus & Settings (Vertical Slice) |
| 9 | Where surface and beat settings live: a data asset per surface, or properties on the director as today, with target sizes moved out of `BeginPlay` and `mirror_capture.py`. → becomes an ADR. | lead-programmer → `/create-architecture` | Before the evening's bathroom is built |
| 10 | The glass tint (1, 1.06, 1.25) is hardcoded in `SPhone`. `GlassBrightness` is 0.14 in the level, while the quick spec and the class default say 0.08. Which value is art-directed? | art-director | `/art-bible` |
| 11 | The anchor's design test is to show the face in a reflection before showing it directly. Should the playable evening first show her face in a reflection, such as the night bus window? That would pull the Window kind into the MVP. | art-director + narrative-director | Before the evening is blocked out |
| 12 | `ReflectionGpuBudgetMs` 3.0 and `ReflectionTargetBudgetMiB` 32 are proposed, not measured, and the capture's temporary buffers are uncounted. Measure them on the RTX 3070 Ti. | performance-analyst | `/perf-profile` before the MVP build closes |
