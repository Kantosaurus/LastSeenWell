# Camera

> **Status**: Designed — pending /design-review
> **Author**: user + Claude (game-designer)
> **Last Updated**: 2026-11-08
> **Last Verified**: 2026-11-08
> **Implements Pillar**: Small Hands; Meaningful Player Agency

## Summary

Camera decides what the player sees. While she walks, it is a close camera over her
right shoulder that the player turns with Look, that never shows through a wall, and
that frames tighter as the rooms get smaller. When a scripted sequence takes over,
Camera hands the view to an authored shot (the mirror at 21:52, the phone on the
floor) and later takes it back.

> **Quick reference** — Layer: `Core` · Priority: `MVP` · Key deps: `Input`

## Overview

Camera is the one system that decides where the player's eye is. Most of the time
that is the **follow camera**, close behind her right shoulder: she is on the left
of the picture, and the room she faces is on the right. The player turns it with
Look. It drifts softly after her, moves in at once when a wall gets in the way, and
frames tighter as rooms get smaller (the bus stop, then the kitchen, then the
bathroom). The rest of the time the view belongs to a **shot**, a camera placed by
hand, like the mirror shot of her on the bath edge. A scripted sequence asks for a
shot. Camera cuts to it, and later hands the view back to the follow camera, already
settled behind her. Camera adds no motion of its own: no shake, no bob, no swing
back behind her.

## Detailed Design

### Core Rules

1. **One owner of the view.** Camera alone decides what the player's view shows. It
   has two sources: the follow camera, and a **shot**, an authored camera placed in
   the level with its own lens (focal length, focus, aperture). Other systems
   request a shot and release it. They never set the view themselves.
   *Retrofit:* `PrologueDirector` switches the view directly today. It cuts to
   `ShotCamera` (the mirror shot) at start, and to `FloorCam` after the slump. Once
   the playable evening exists, both switches become shot requests to Camera, made
   through Scripted Sequences.
2. **The follow camera frames her over the right shoulder.** It orbits a **pivot**
   at her neck height, `PivotHeight` above her feet (one value per playable
   character). The camera sits `Boom` behind the pivot and `Shoulder` to its right,
   along the view direction (formula 3). With the Street profile at the default
   pitch, she is framed from about the waist up, with her neck about 30% of the
   frame's width in from the left edge. The camera stays on her right. There is no
   shoulder swap: it would need a ninth action, and Input's action set is closed.
3. **Look turns the follow camera exactly as delivered.** Camera adds every Look
   delta it receives in a frame (already in degrees and already scaled by Input),
   then clamps pitch once (formula 1). Yaw is unlimited. The turn lands on the same
   frame, with no smoothing and no acceleration. Sensitivity and invert belong to
   Input. Input delivers Look only in Explore, so in every other mode the follow
   camera keeps its yaw and pitch.
4. **The follow camera follows her body, not her animation.** The pivot follows her
   character's location (her capsule, never a bone), with a short soft lag
   (formula 2). Her walk, her breathing, the droop and the slump never shake the
   view. Her facing never turns the camera: there is no automatic recentre behind
   her.
5. **The camera never sees through a wall.** Each frame a small sphere probe runs
   from the pivot to where the camera wants to be. If it is blocked, the camera
   moves in along that line to the clear point on the same frame. When the way
   clears, it eases back out (formula 4). The level sets per surface what blocks:
   - **Block:** walls, doors, floors, ceilings and large furniture (the bath, the
     kitchen counter, the bus shelter's frame and roof).
   - **Never block:** people, animals, props she can use, and glass.

   Someone walking between her and the camera may hide her for a moment, as in a
   film. The camera does not jump to avoid them.
6. **Pressed close, she is hidden from the player's view only.** When the camera is
   closer to the pivot than `HideDistance` (she stands with her back in a corner),
   she is not drawn in the player's view, so the view never shows the inside of her
   head (formula 5). Mirrors and the phone's black glass still show her; they are
   not the player's view.
7. **Each space has a framing profile.** The level marks spaces with profile
   volumes. The volume that contains her pivot sets the profile, and a space with no
   volume uses the level's default profile. A change of profile eases over
   `ProfileBlendTime` (formula 6). Profiles are rows in the Camera data file:

   | Profile | Used for | Boom | Shoulder | FOV | PitchMin / PitchMax | Frames her |
   |---------|----------|------|----------|-----|---------------------|------------|
   | Street | the bus stop | 170 cm | 35 cm | 55° | −60° / +35° | waist up |
   | Room | the flat's kitchen and hall | 140 cm | 30 cm | 58° | −50° / +30° | about waist up |
   | Tight | the bathroom | 105 cm | 25 cm | 62° | −50° / +25° | chest up |

   FOV is horizontal, measured at 16:9. Safe ranges: Boom 80–250 cm, Shoulder
   0–60 cm, FOV 45–75°, PitchMin −75° to −30°, PitchMax +10° to +45°. Where volumes
   overlap, the higher priority wins; on a tie, the volume her pivot entered last
   wins. Tight rooms bring the camera closer and widen the lens a little, so her
   shoulders stay in frame. Her face gets closer and less flattering, as the Visual
   Identity Anchor asks ("frame tighter rather than wider").
8. **Shot hand-over.** A requester (Scripted Sequences in the MVP) names a shot and
   a transition:
   - **Cut**, the default, lands on the frame of the request.
   - **Blend** eases from the current view to the shot over a named duration,
     clamped to 0.3–3.0 s (formula 6). A blend whose straight path from start to
     end would cross blocking geometry becomes a cut.

   Camera never moves a shot or changes its lens. If the shot is animated, Camera
   shows it animated. While a shot is showing, the follow camera keeps working
   unseen (following her and probing, Look not live), so it is ready to take the
   view back.
9. **Hand-back.** The requester releases the shot, naming a transition (Cut by
   default) and, optionally, a yaw and pitch for the follow camera. Without them,
   the follow camera re-seats behind her facing at `DefaultPitch`. On re-seat the
   pivot snaps to her, and the boom starts at its clear distance, so the first
   follow frame is already settled: no swoop, and no easing out from inside her.
   A blend back follows the same path rule as in rule 8.
10. **The view is published, and cuts are announced.** Each frame Camera publishes:
    - the **view pose**: position, rotation and FOV of what the player sees;
    - **ControlYaw**: the follow camera's yaw, which her movement is relative to.

    On every cut it publishes **ViewCut** once, with the new ControlYaw. A cut is a
    cut to or from a shot, a cut between shots, or a teleport of her pivot (see
    Edge Cases). Exploration & Interaction can then keep her walking the same way
    across a cut (provisional contract).
11. **Nothing moves the picture that the scene does not cause.** Camera has no
    shake, head bob, idle sway, automatic recentre or zoom on Use. The picture moves
    only when the player turns it, she moves, the space changes, or an authored shot
    cuts or moves.

**Later tiers, stated but not built:** a field-of-view offset setting
(Accessibility, Alpha) and an optional gentle recentre for gamepad (Open
Questions 11).

### States and Transitions

| State | The player sees | Look | Follow camera |
|-------|-----------------|------|---------------|
| Follow | the follow camera | live in Explore only (rule 3) | runs |
| ToShot | a blend from the current view to a shot | not live (Watch) | runs unseen |
| Shot | the shot | not live | runs unseen |
| ToFollow | a blend from the shot to the follow camera | live if the mode is Explore | runs; the blend aims at its live pose |

| From | To | Trigger | Requested by |
|------|----|---------|--------------|
| — (level start) | Follow | The level has a playable character and no opening shot; re-seat per rule 9 | Camera |
| — (level start) | Shot | An opening shot is requested before the first frame | Scripted Sequences |
| Follow / ToFollow | Shot | Shot requested with Cut, or with Blend over a blocked path | Scripted Sequences |
| Follow / ToFollow | ToShot | Shot requested with Blend, path clear | Scripted Sequences |
| ToShot | Shot | The blend time has elapsed | Camera |
| Shot / ToShot | Shot / ToShot | Another shot: a cut, or a new blend from the current view | Scripted Sequences |
| Shot / ToShot | Follow | Released with Cut, or with Blend over a blocked path | Scripted Sequences |
| Shot | ToFollow | Released with Blend, path clear | Scripted Sequences |
| ToFollow | Follow | The blend time has elapsed | Camera |
| Shot / ToShot | Follow | Explore begins while a shot is still showing (Edge Cases) | Camera |

The Menu overlay changes no state. If the world pauses under it, Camera pauses with
it.

### Interactions with Other Systems

| System | Reads from Camera | Gives to Camera | Interface owner |
|--------|-------------------|-----------------|-----------------|
| Input | — | Look deltas in degrees per frame (Explore only); the active mode | Input |
| Exploration & Interaction | ControlYaw each frame; ViewCut | — (the follow target is the character the player controls, not a call into Exploration) | Camera |
| Scripted Sequences | ViewCut; the view pose when it requests a shot | shot requests and releases: shot, transition, duration, optional re-seat yaw and pitch; an opening shot | Camera (contract); Scripted Sequences (which shot, when) |
| Reflections & Black Glass | the view pose each frame, for any mirror the follow camera can see | — | Camera (publishes); Reflections (the capture) |
| Level content | — | profile volumes and their priorities, the level's default profile, which surfaces block, the shots | level-designer |
| Small-Hands Interactions; Dialogue & Choices | ViewCut | optional shot requests, under the same contract as Scripted Sequences (provisional) | Camera |
| Audio | the view pose | — | Audio (where the listener sits) |

## Formulas

Every value marked `data file` lives in the Camera settings data, never in code.
Profile values (Boom, Shoulder, FOV, PitchMin, PitchMax) are rows in the same file
(rule 7) and are blended by formula 6 before formulas 1, 3 and 4 use them.

**1. The LookAccumulate formula is defined as:**

`LookAccumulate = (wrap180(Yaw + ΣΔyaw), clamp(Pitch + ΣΔpitch, PitchMin, PitchMax))`

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| Yaw, Pitch | float | (−180°, 180°]; PitchMin–PitchMax | calculated | The follow camera's rotation last frame. Pitch is positive upwards. |
| ΣΔyaw, ΣΔpitch | float | unbounded, degrees | input | Every Look delta received this frame, summed (Input's `mouse_look` plus `stick_look`) |
| PitchMin, PitchMax | float | −75° to −30°; +10° to +45° | data file (profile) | The current profile's limits, blended by formula 6 |
| wrap180 | function | — | constant | Maps any angle into (−180°, 180°] |

**Output Range:** yaw in (−180°, 180°]; pitch in [PitchMin, PitchMax].
**Example:** yaw 170° and pitch −55° in the Street profile. Mouse and stick deltas
of (+10°, −5°) and (+5°, −3°) arrive in one frame. Yaw is 185°, which wraps to
−175°. Pitch is −63°, which clamps to −60°.

**2. The FollowPivot formula is defined as:**

`FollowPivot = Target − ClampLength((Target − P) × e^(−FollowLagSpeed × min(dt, 0.1)), MaxFollowLag)`

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| Target | vec3 | world space | calculated | Her character's location plus `PivotHeight` straight up |
| P | vec3 | world space | calculated | The pivot last frame |
| PivotHeight | float | default 150 cm (Rhea's mother); safe 120–180 cm | data file (per character) | Neck height: she sits low enough in frame to read her shoulders |
| FollowLagSpeed | float | default 8 /s; safe 4–20 | data file | The remaining gap shrinks by e^(−8) each second. Soft enough to swallow her steps, quick enough never to lose her. |
| MaxFollowLag | float | default 25 cm; safe 10–60 cm | data file | The pivot is never further than this behind her |
| dt | float | ≥ 0 s | input | Frame time in game time, capped at 0.1 s as Input caps it |

**Output Range:** a point within `MaxFollowLag` of Target.
**Example:** a gap of 20 cm at dt 0.016 becomes 20 × e^(−0.128) = 17.6 cm. At a
steady walk of 120 cm/s (Exploration's speed, provisional), the gap settles near
120 / 8 = 15 cm, under the 25 cm cap. A hitch of dt 0.5 s is used as 0.1 s:
20 cm becomes 9.0 cm.

**3. The DesiredCamera formula is defined as:**

`DesiredCamera = Pivot + Rot(Yaw, Pitch) · (−Boom, Shoulder, 0)`

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| Pivot | vec3 | world space | calculated | Output of formula 2 |
| Rot(Yaw, Pitch) | rotation | — | calculated | From formula 1. Axes: X forward, Y right, Z up. Roll is always 0. |
| Boom | float | 80–250 cm | data file (profile) | Distance behind the pivot |
| Shoulder | float | 0–60 cm | data file (profile) | Distance to the pivot's right |

**Output Range:** a point at D = √(Boom² + Shoulder²) from the pivot: 80–257 cm
across the safe ranges.
**Example:** pivot (0, 0, 150), yaw 0°, pitch −10°, Street profile. The desired
camera is (−167.4, 35.0, 179.5), and D = 173.6 cm. Her neck sits 11.6° left of
the view's centre, about 30% of the frame's width in from the left edge at 55°.

**4. The BoomDistance formula is defined as:**

`BoomDistance = d_clear if d_clear < d_prev, else d_prev + (d_clear − d_prev) × (1 − e^(−BoomReturnSpeed × min(dt, 0.1)))`

The camera is placed at `Pivot + unit(DesiredCamera − Pivot) × BoomDistance`.

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| d_clear | float | 0–D cm | calculated | How far a sphere of `ProbeRadius` travels from the pivot towards DesiredCamera before it is blocked; D if nothing blocks it |
| d_prev | float | 0–D cm | calculated | Last frame's BoomDistance. Set to d_clear on a re-seat or a ViewCut, so there is no ease. |
| BoomReturnSpeed | float | default 3 /s; safe 1–8 | data file | Out to 95% in about 1 s: the room opens up gently, never in a pump |
| ProbeRadius | float | default 12 cm; safe 8–25 cm | data file | Keeps the lens off the wall. Must be larger than the view's near-clip distance (Open Questions 7). |
| dt | float | ≥ 0 s | input | As in formula 2 |

**Output Range:** 0 to D. It is never more than d_clear: moving in is instant,
moving out is eased.
**Example:** D is 173.6 cm and the probe clears 92 cm, so BoomDistance is 92 cm on
that frame. The next frame the way is clear at dt 0.016: 92 + 81.6 × 0.0469 =
95.8 cm. After 1.0 s it reaches 169.5 cm, which is 95% of the way.

**5. The BodyHidden formula is defined as:**

`BodyHidden = (BoomDistance < HideDistance) ∨ (BodyHidden_prev ∧ BoomDistance < HideDistance + HideHysteresis)`

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| BoomDistance | float | 0–D cm | calculated | Output of formula 4 |
| HideDistance | float | default 40 cm; safe 25–70 cm | data file | Closer than this, the lens would be inside her head or hair |
| HideHysteresis | float | default 10 cm; safe 5–20 cm | data file | Stops her flickering at the threshold |
| BodyHidden_prev | bool | — | calculated | Last frame's value. False at level start. |

**Output Range:** true or false. When true, she is hidden from the player's view
only.
**Example:** BoomDistance runs 60, 38, 45, 51, 45 cm. BodyHidden is false, true,
true (still under 50), false, false.

**6. The Ease formula is defined as:**

`Ease = 3x² − 2x³, where x = clamp(t / T, 0, 1)`

Each blended value is `A + (B − A) × Ease`. Lengths and FOV blend linearly,
rotations along the shorter arc, and positions in a straight line.

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| t | float | ≥ 0 s | input | Game time since the blend began, so a pause pauses it |
| T | float | `ProfileBlendTime` default 0.8 s, safe 0.3–2.0 s (data file); or a hand-over's duration, 0.3–3.0 s (input, named by the requester) | data file / input | How long the blend lasts. A doorway feels like the room closing in, not a jump. |
| A | any | — | calculated | The current values when the blend began, including a blend in progress |
| B | any | — | calculated | The target: a profile's row, a shot's pose, or the follow camera's live pose this frame |

**Output Range:** 0–1, with zero slope at both ends, so there is no jolt at the start
or the end.
**Example:** Room to Tight with T = 0.8 s. At t = 0.2 s, x = 0.25 and Ease =
0.1875 − 0.03125 = 0.156, so Boom is 140 − 35 × 0.156 = 134.5 cm. At 0.4 s, Ease
is 0.5 and Boom 122.5 cm. At 0.8 s, Boom is 105 cm.

## Edge Cases

**Follow camera**

- **If she backs into a corner and the probe clears less than `HideDistance`**: the
  camera sits at the clear distance and she is hidden from the view (rule 6). The
  view looks out over where her shoulder was. Turning away from the wall brings her
  back once BoomDistance passes 50 cm.
- **If her pivot itself starts inside blocking geometry** (a low cupboard over her
  head): the probe ignores that surface for that frame, and one warning per surface
  is logged. Level art fixes the surface.
- **If the probe meets a person, an animal, a usable prop or glass**: it passes
  through, and the camera does not move.
- **If her pivot moves more than `TeleportCutDistance` in one frame** (data file:
  default 150 cm, safe 100–300 cm; a sequence moved her): this is a cut. The pivot
  snaps, BoomDistance starts at d_clear, and ViewCut fires. A smaller jump is
  caught up by formula 2, never more than 25 cm behind.
- **If a frame hitch gives dt over 0.1 s**: formulas 2 and 4 use 0.1. Look deltas
  are unaffected (Input's mouse counts do not use dt).
- **If Look arrives on the same frame as a hand-back**: the re-seat happens first,
  then the Look delta is added.
- **If `DefaultPitch` or a named re-seat pitch lies outside the profile's limits**:
  it is clamped to them.

**Profiles**

- **If her pivot is in two volumes of equal priority**: the one it entered last
  wins. Crossing a doorway back and forth starts each new blend from the current
  values, so there is never a jump.
- **If the current pitch lies outside a new profile's limits** (looking up at +30°
  on entering Tight): formula 1 clamps to the blended limits each frame, so the
  pitch is pushed down gently over the blend, never snapped.
- **If a profile row is missing, or a value lies outside its safe range**: a missing
  row is replaced by the level's default profile, and then by Street. An
  out-of-range value is clamped into range. Either way one error is logged.
- **If the window is not 16:9**: the vertical FOV that the profile's FOV gives at
  16:9 is kept, and the horizontal widens or narrows (Hor+). She is the same height
  in frame on every screen.

**Shots**

- **If a shot request names a camera that does not exist**: the request is rejected,
  the view does not change, and one error is logged. `PrologueDirector` already
  behaves this way when `FloorCamera` is unset: the view stays on the mirror shot.
- **If two shot requests arrive in the same frame**: the later one wins.
- **If a new request arrives during a blend**: a cut lands at once. A blend starts
  from the current blended view.
- **If a release arrives while no shot is showing**: it is ignored, and one warning
  is logged.
- **If Explore begins while a shot is still showing** (a sequence handed control
  back without releasing it): Camera cuts to the re-seated follow camera, fires
  ViewCut, and logs one warning. Explore always shows the follow camera.
- **If the world pauses under Menu**: Camera stops with the world. Blends carry on
  from where they stopped on Resume.

**Levels**

- **If the level has no playable character** (the prologue level as built today):
  there is no follow camera, and only shots are shown. If no shot is requested
  either, one error is logged and the view stays where the engine put it.
- **If a mirror can be seen from the follow camera** (the playable bathroom before
  the stroke): Reflections & Black Glass must place its capture from Camera's view
  pose every frame. Today's mirror capture is fixed to `ShotCamera`'s reflection
  and is correct only while the view is that shot (`Scripts/mirror_capture.py`).
- **If the game is launched with `-PrologueDebugCam`**: development only.
  `PrologueDirector`'s `DebugCam` replaces the mirror shot, as it does today. This
  is never shipped behaviour.

## Dependencies

**Upstream (Camera depends on):**

| System | Hard / Soft | What Camera needs |
|--------|-------------|-------------------|
| Input | Hard | Look in degrees per frame in Explore, scaled and inverted (`mouse_look`, `stick_look`); the active mode, so that Explore always shows the follow camera. The second read is **not yet listed in `input.md`** (Open Questions 9). |

Below the game's systems, Camera needs: the character the player controls (its
location and facing); collision queries, a sphere sweep against the level's
blocking surfaces (`docs/engine-reference/unreal/modules/physics.md`, "Sweep");
and the level's profile volumes, blocking flags and shots.

**Downstream (depend on Camera):** none of these has a GDD yet, so each contract is
**provisional** until that GDD confirms it.

| System | Hard / Soft | What it needs from Camera |
|--------|-------------|---------------------------|
| Exploration & Interaction | Hard | ControlYaw for camera-relative movement; ViewCut to hold her direction across a cut |
| Scripted Sequences | Hard | The shot hand-over (rules 8–9): request, release, Cut or Blend, re-seat, opening shot |
| Reflections & Black Glass | Hard wherever a mirror is visible in Explore | The view pose every frame |
| Small-Hands Interactions | Soft | Optional shots for a verb (the pour, the stamp), if its GDD wants them |
| Dialogue & Choices | Soft | Optional shots for a conversation, if its GDD wants them |
| Audio | Soft | The view pose, if the listener sits at the view |

**Bidirectional check against `systems-index.md`:**

- Present and correct: Camera → Input; Exploration & Interaction → Camera; Scripted
  Sequences → Camera. `input.md` lists Camera downstream.
- **Missing:** Reflections & Black Glass → Camera. This also moves Reflections out
  of the Foundation layer, to after Camera.
- **Missing if used:** Small-Hands Interactions → Camera, Dialogue & Choices →
  Camera and Audio → Camera (all Soft).

## Visual/Audio Requirements

None of its own. Camera draws nothing and plays nothing. It needs:

- **Shots authored as cinema cameras**, each with its own lens, placed by Scripted
  Sequences or level art. Examples are `ShotCamera` (85 mm, on her reflection) and
  `FloorCam` (28 mm, looking down at the phone).
- **The follow camera's look beyond FOV** (depth of field, exposure, grain) from the
  art bible and post-process. Camera supplies only the FOV.
- **Audio** decides whether the listener sits at the view or at her head. Camera
  publishes the view pose either way.

## Game Feel

- **Look is direct.** A turn lands on the same frame as the mouse moves, with no
  lag. The quiet comes from Input's low sensitivity and the soft positional follow,
  never from a camera swimming behind the hand.
- **Her steps do not reach the picture.** The pivot trails her by about 15 cm while
  she walks and settles in about half a second when she stops.
- **Walls push in hard and let go slowly.** The camera moves in on the frame a wall
  appears, and opens back out over about a second.
- **Rooms close in.** Walking from the hall into the bathroom tightens the frame
  over 0.8 s, like a camera operator stepping in.
- **The cut is the language of control.** At 21:52 the view cuts to the mirror on
  the same frame that Watch starts. The player does not watch control drift away;
  it is simply gone.

## UI Requirements

None. Camera has no screen and no prompt. The later field-of-view offset setting
would sit in Menus & Settings (Alpha), and is not built for the MVP.

## Cross-References

| Referenced document | What this GDD uses from it | Status |
|---------------------|----------------------------|--------|
| `design/gdd/input.md`: Rules 2–5, formulas 1–2, Game Feel | Look in Explore only; Watch is hands-off; raw mouse look; pitch clamped once by Camera | Designed |
| `design/registry/entities.yaml`: `mouse_look`, `stick_look` | The units of the Look deltas (degrees per frame) | Active |
| `design/gdd/game-concept.md`: Visual Identity Anchor, Pillars 3–4, Comparable Titles | Frame tighter rather than wider; let the player look at the objects that changed; *Detroit*-style pacing | Draft |
| `design/gdd/systems-index.md`: Camera row, Dependency Map | Upstream Input; downstream Exploration and Scripted Sequences | Draft |
| `design/quick-specs/prologue-stroke-sequence-2026-11-08.md`: Rules 4–5 | A hard cut to the floor camera after the slump | Written |
| `Source/LastSeenWell/PrologueDirector.{h,cpp}` | Mirror shot at start, `FloorCam` on the floor, `DebugCam` override; direct view switches (rule 1 retrofit) | Built |
| `Scripts/set_cameras.py`, `Scripts/stroke_level.py`, `Scripts/mirror_capture.py`, `Scripts/tune_shot.py` | The shots' lenses; the mirror capture fixed to `ShotCamera` | Built |
| `docs/engine-reference/unreal/modules/physics.md`: Collision Channels, Sweep | The probe is a sphere sweep against a camera channel | Verified 2026-10-17 (5.8 block) |
| `docs/engine-reference/unreal/plugins/gameplay-camera-system.md` | Experimental in 5.8 with a reworked activation API (Open Questions 4) | Verified 2026-10-17 (5.8 block) |
| Vault `Canon.md` (Prologue, D44); `narrative/Act I - The Inciting Incident.md` | The black glass shows her face, the bath and nobody else (a shot, not the follow camera) | Owner's vault |

## Acceptance Criteria

- **[Auto]** criteria run as UE Automation Specs in
  `Source/LastSeenWell/Private/Tests/Camera/`. They inject Look deltas, dt, her
  location and probe results, with no device and no level. Formulas 1–6, the state
  machine and the shot contract must therefore be plain C++ that accepts injected
  inputs.
- **[Manual]** criteria need a look, and leave a retained screenshot in
  `production/qa/evidence/`.

**Follow camera**

1. [Auto] **F1, rule 3 — GIVEN** the Street profile, yaw 170° and pitch −55°
   **WHEN** Look deltas (+10°, −5°) and (+5°, −3°) arrive in one frame **THEN** yaw
   is −175° and pitch is −60° on that frame. The same deltas give the same result at
   dt 0.033 and at dt 0.007.
2. [Auto] **Rule 3 — GIVEN** the follow camera in Hands, Watch or Menu **WHEN** mouse
   and stick motion are injected into Input for 1 s **THEN** yaw and pitch are
   unchanged (shared with Input criteria 9–10).
3. [Auto] **Rule 4 — GIVEN** her capsule still and her head bone animated ±5 cm for
   2 s **THEN** the pivot does not move. **GIVEN** she turns 180° in place with no
   Look **THEN** yaw is unchanged after 5 s.
4. [Auto] **F2 — GIVEN** a lag speed of 8 /s and a cap of 25 cm **WHEN** the gap is
   20 cm at dt 0.016 **THEN** it becomes 17.6 ± 0.1 cm. Also:
   - A 60 cm gap becomes 25 cm on that frame.
   - dt 0.5 s is used as 0.1 s: 20 cm becomes 9.0 ± 0.1 cm.
5. [Auto] **F3 — GIVEN** pivot (0, 0, 150), yaw 0°, pitch −10°, Boom 170 and
   Shoulder 35 **THEN** the desired camera is (−167.4, 35.0, 179.5) ± 0.1, at
   173.6 cm from the pivot.
6. [Manual] **Rules 2 and 7 — GIVEN** the prologue evening at the default pitch with
   no input **WHEN** she stands at the bus stop, in the kitchen and in the bathroom
   **THEN**:
   - Street frames her from about the waist up, her neck 25–35% in from the left.
   - Room frames her from about the waist up.
   - Tight frames her from the chest up, with her head and both shoulders whole.

   Take one screenshot per space.
7. [Auto] **F4, rule 5 — GIVEN** D = 173.6 cm **WHEN** the probe clears 92 cm
   **THEN** BoomDistance is 92 on that frame. Also:
   - The next frame clears fully at dt 0.016: 95.8 ± 0.1 cm.
   - After 1.0 s at 60 fps it is at least 169.4 cm.
   - After a re-seat or a ViewCut, the first frame is at d_clear with no ease.
8. [Manual] **Rule 5 — GIVEN** the playable bathroom **WHEN** she walks along every
   wall and into every corner, and the player turns a full circle in each corner
   **THEN**:
   - no frame shows through or into a wall;
   - the pet walking between her and the camera never moves the camera.

   Keep a screenshot of the tightest corner.
9. [Auto] **F5 — GIVEN** a hide distance of 40 cm and a hysteresis of 10 cm **WHEN**
   BoomDistance runs 60, 38, 45, 51, 45 **THEN** BodyHidden is false, true, true,
   false, false.
10. [Manual] **Rule 6 — GIVEN** she stands with her back in the bathroom corner
    facing the mirror **WHEN** the player turns the camera into the corner **THEN**
    the view never shows the inside of her head or hair, and the mirror still shows
    her. Take a screenshot. This needs Open Questions 6 resolved first.
11. [Auto] **Rule 11 — GIVEN** the follow camera, her still and no Look **WHEN** 600
    frames run **THEN** the view pose moves less than 0.01 cm and 0.01° in total.

**Profiles**

12. [Auto] **F6 — GIVEN** T = 0.8 s **THEN** Ease is 0, 0.156, 0.5 and 1 at t = 0,
    0.2, 0.4 and 0.8 s, and stays 1 after that.
13. [Auto] **Rule 7 — GIVEN** the Room profile **WHEN** her pivot enters a Tight
    volume **THEN** Boom reads 122.5 ± 0.1 cm at 0.4 s and 105 cm at 0.8 s. Also:
    - Re-entering Room at 0.4 s starts a new blend from 122.5 cm with no jump.
    - With two overlapping volumes of equal priority, the one entered last wins.
    - Entering Tight at pitch +30°, the pitch is never above the blended PitchMax
      on any frame, and ends at +25°.

**Shots and hand-back**

14. [Auto] **Rules 1, 8 and 10 — GIVEN** the follow camera **WHEN** shot S is
    requested with Cut **THEN** the view equals S on that frame and ViewCut fires
    once. Also:
    - Requested with Blend 1.0 s instead, the view position at 0.5 s is the
      midpoint of the start and S, and no ViewCut fires.
    - While S shows, the follow pivot keeps tracking her moving capsule.
    - A request naming a missing camera is rejected: the view is unchanged and
      exactly one error is logged.
15. [Auto] **Rule 8 — GIVEN** a Blend whose straight path crosses an injected
    blocking surface **THEN** it becomes a cut, and ViewCut fires.
16. [Auto] **Rule 9 — GIVEN** a shot showing and her facing yaw 70° **WHEN** the
    shot is released with no transition and no re-seat **THEN**, on that frame:
    - the view is the follow camera at yaw 70° and pitch −10°;
    - the pivot equals her Target, and BoomDistance equals d_clear.

    Released in Tight with a re-seat of yaw 0° and pitch −80°, it gives yaw 0° and
    pitch −50°.
17. [Auto] **Rule 10, Edge Cases — GIVEN** the follow camera **WHEN** her pivot
    jumps 200 cm in one frame **THEN** ViewCut fires once and the pivot snaps. Also:
    - A 100 cm jump fires nothing, and the pivot is at most 25 cm behind.
    - ControlYaw equals the follow yaw on every frame, including while a shot shows.
    - If Explore begins with a shot still showing, the view cuts to the re-seated
      follow camera and exactly one warning is logged.
18. [Manual] **Prologue retrofit — GIVEN** the prologue run with `-PrologueAutoPlay`
    **WHEN** the stroke plays **THEN** screenshots 01 to 05b show the mirror shot,
    and 05c onwards show the floor shot. The change between them is a hard cut,
    with no in-between frame. Retain the screenshots.
19. [Manual] **Experiential — GIVEN** at least three first-time players in the
    prologue evening **WHEN** asked afterwards **THEN** none says the camera fought
    them, drifted or made them queasy. At least two can name something they looked
    at closely (the man's hands, the pet, the mug). Retain the playtest notes.

## Open Questions

| # | Question | Owner | Resolve by |
|---|----------|-------|------------|
| 1 | MAJOR — confirmed 2026-11-08 (user accepted the pick): the follow camera orbits freely through 360° (pick: the player can look at the man, the pet and the mug, and no extra animation is needed). The alternative keeps the camera in an arc behind her and turns her in place, so the follow camera never shows her face directly and the face is first seen in a mirror or black glass (the anchor's design test). It needs turn-in-place from Character Performance. | User (creative) + art-director | Before the prologue evening build |
| 2 | MAJOR — confirmed 2026-11-08 (user accepted the pick): walls push the camera in, and she is hidden from the view when it is pressed close (pick). The alternative fades or cuts away the walls between camera and her: every wall must be built to fade, and rooms read as a dollhouse. | User | Before the bathroom is rebuilt for the evening |
| 3 | MAJOR — confirmed 2026-11-08 (user accepted the pick): hand-overs cut by default, and blend only when asked (pick: film editing, and 21:52 lands as a cut on the frame control is lost). The alternative blends by default: smoother, but the loss of control smears across the blend. | User | Before the Scripted Sequences GDD |
| 4 | Build on the Gameplay Camera System plugin (Experimental in 5.8, activation API reworked in 5.8) or on a classic camera on the player's character with a probe? → becomes an ADR. NOT SOURCEABLE — the 5.8 status of the spring-arm component is not covered by `docs/engine-reference/unreal/plugins/gameplay-camera-system.md`, which lists it only as the legacy setup. | gameplay-programmer → ADR in `/create-architecture` | Before the Camera build |
| 5 | Sequencer's camera-cut track takes the view itself. How does it pass through Camera as the one owner (rule 1)? → becomes an ADR, with Scripted Sequences. | gameplay-programmer; Scripted Sequences GDD | Before the Scripted Sequences build |
| 6 | The bathroom mirror's capture is fixed to `ShotCamera`. For the playable bathroom it must follow the view pose every frame (GPU cost on the 8 GB card). Add the edge Reflections & Black Glass → Camera to the systems index. | Reflections & Black Glass GDD; technical-artist | Before the prologue evening's bathroom |
| 7 | NOT SOURCEABLE — keeping the vertical FOV across aspect ratios (Hor+), and the near-clip distance that `ProbeRadius` must exceed, are not covered by `docs/engine-reference/unreal/modules/rendering.md`. | gameplay-programmer | Before the Camera build |
| 8 | NOT SOURCEABLE — hiding a MetaHuman's body, face and groom from the player's view only, while scene captures still see them, is not covered by `modules/rendering.md` or `modules/animation.md`. | technical-artist | Before the Camera build |
| 9 | Camera reads Input's active mode (Edge Cases: Explore always shows the follow camera). `input.md` does not list this read; add it to its Interactions table. | game-designer (Input) | At `/design-review` of `input.md` |
| 10 | `PivotHeight` for Rhea, Julian and Vance, once their MetaHumans exist. 150 cm is for Rhea's mother. | game-designer + technical-artist | With each MVP scene |
| 11 | Should a gamepad get an optional gentle recentre behind her while she walks? It is not in the MVP (rule 4). | ux-designer; Accessibility | Alpha |
