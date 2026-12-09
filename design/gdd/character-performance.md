# Character Performance

> **Status**: Designed — pending /design-review
> **Author**: user + Claude (game-designer)
> **Last Updated**: 2026-11-08
> **Last Verified**: 2026-11-08
> **Implements Pillar**: Small Hands; Meaningful Player Agency

## Summary

Character Performance is how the game's MetaHumans act. It covers resting faces, blinks, where the eyes and head look, hands closed on the things they hold, and authored performance such as the prologue's right-sided droop. It also caps how many faces a scene may carry on an 8 GB card. The game has no meters, so faces have to carry what the player reads.

> **Quick reference** — Layer: `Foundation` · Priority: `MVP` · Key deps: `None`

## Overview

Every person the player meets is a performer built from five layers: the body,
the hands, the head and eyes, the face, and any condition the story puts on them
(the stroke's droop first). Most of the time a performer is in an idle state:
breathing, blinking, looking at whoever is speaking or at what she is about to
pick up. When a scene needs more, an authored performance clip takes over only
the parts of the body it names and leaves the rest alive. Props sit on palms and
fingers, not near them. The prologue is the first use: as the message to Rhea
types itself, the right side of the mother's face slides further with each
letter, her right hand drifts off the screen, and after *Sent* she slumps off the
bath edge. The system also sets the cast budget: at most eight unique MetaHuman
faces in the game, two in close-up at once. It also sets the rule for when
captured performance (MetaHuman Animator) replaces hand-keying.

## Detailed Design

### Core Rules

**Cast and budget**

1. **Only people framed in close-up are MetaHumans.** The game has at most
   `MaxUniqueMetaHumans` unique MetaHuman identities. An identity is one face and
   body asset set (data file: default 8, safe range 6–8). A character gets an
   identity only if a scene frames their face in close-up for a beat that
   carries a choice or a reveal.
   - **MVP uses four:** Rhea's mother / Maya (one identity, Rule 2), Rhea,
     Julian and Vance.
   - **The other four slots** are given out at Vertical Slice by the same test.
     The candidates are Priya, Claire Doyle, Dana Kessler, Wren and Faizal.
   - **Everyone else is a background person:** the homeless man at the bus stop,
     Irene Doyle, clerks, guards, other reviewers. A background person is never
     framed closer than a mid shot with the face lit, and has no face acting
     beyond blink and look-at. The camera stays on hands instead: the food
     changing hands at the bus stop is a hands shot (Pillar 4).
2. **Mum and Maya are one face.** Canon says an Echo "has the dead person's face"
   (vault `world/Echoes.md`). The prologue's mother and Rhea's Maya share one
   identity. They differ in costume, groom and performance (Maya's tells), never
   in a visual "machine" marker: no glow, no seam, no LED. An Echo passes as
   human at a glance. One identity never appears as two performers in one scene.
   A photo or video of the mother is a flat image.
3. **Each scene beat has a face budget.** At any beat, a scene's loaded
   performers must fit Formula 1. At most `MaxHeroInShot` of them may be at
   hero tier (data file: default 2, safe 1–3). The three tiers are:
   - **Hero:** full face rig and close-up detail.
   - **Supporting:** reduced detail, no extreme close-up.
   - **Background:** as in Rule 1.

   The scene's author sets each performer's tier per beat. Chapter & Scene Flow
   runs the check when the scene loads.

**Layers**

4. **A performer has five layers, bottom to top:**
   - **Body:** locomotion from Exploration & Interaction while walking; this
     system's idle body when standing or sitting; authored clips in Scripted
     Sequences.
   - **Hands:** grip poses (Rules 10–12).
   - **Head and eyes:** look-at (Rules 8–9).
   - **Face:** resting face, blinks (Rule 7), authored face clips.
   - **Conditions:** the droop (Rules 13–15). Later tiers add Maya's glitches
     and Julian's tremor.
5. **Authored performance takes over per channel group, never wholesale.** The
   channel groups are: body, left hand, right hand, head and neck, eyes, eyelids,
   and face (mouth, cheeks, brows).
   - A clip declares which groups it owns, and procedural layers keep the rest.
     Blends in and out take `ClipBlendTime` (data file: default 0.25 s, safe
     0.1–0.6). A camera cut replaces the blend with a snap on the cut frame.
   - A condition adds to whatever owns the face. If a clip keys the same control
     itself, the clip's value is used, so the droop is never applied twice.

**Idle and blink**

6. **Idle is still.** With nothing to do, a performer breathes and shifts her
   weight. She does not fidget, check a watch or look around on a loop.
   - Idle body loops are authored per character, 6–12 s long, and picked at
     random with no immediate repeat.
   - An idle never moves a hand off a held prop or a foot off its mark.
   - Stillness reads as attention in close-up (art-director: restraint).
7. **Blinks are procedural unless a clip owns the eyelids.**
   - The interval comes from Formula 3, and each blink lasts `BlinkDuration`
     (data file: default 0.2 s, safe 0.15–0.3).
   - A gaze shift larger than `BlinkOnGazeShift` (data file: default 25°, safe
     15–40°) starts with a blink.
   - A clip that owns the eyelids suppresses procedural blinks while it plays
     and while its last pose holds.
   - An unconscious or dead performer never blinks.

**Look-at**

8. **There is one look-at target at a time, picked by priority.** Highest first:
   1. **Scripted:** a clip or sequence names the target.
   2. **Speaker:** the person speaking or spoken to (Dialogue & Choices).
   3. **Focus:** for the POV character, the thing Use would act on. Exploration
      & Interaction supplies it. Her head turning to the kettle is the
      affordance; no outline or icon is needed.
   4. **Hands:** during a verb, the prop in her own hands (the phone screen,
      the mug, the stamp).
   5. **Player:** an ambient person looking at the POV character. Ambient NPC
      Behaviour supplies this target and its radius.
   6. **Point of interest:** authored in the level.
   7. **None:** eyes forward, resting.

   At equal priority the later request wins. A new target is acquired with
   Formulas 4–5, never snapped, except on a camera cut.
9. **The eyes lead, the head follows, and the shoulders never twist.**
   - Formula 4 splits the angle between eyes and head.
   - Past `HeadMax + EyeMax` the look-at fades out over `LookReleaseTime` (data
     file: default 0.4 s). Turning the body belongs to locomotion or the clip.
   - **Mirror targets:** a performer can look at her own reflection. The target
     is her eye point reflected in the glass (Formula 6). The mother meets her
     own eyes in the bathroom mirror, and Maya turns to the black window on
     Day 16. This serves Black Glass: the face is seen in a reflection first.

**Hands and props**

10. **A held prop sits on the hand, not near it.** Each prop has a grip:
    - **Phone:** lies on the palm.
    - **Mug:** by the handle, or wrapped in both hands.
    - **Stamp:** in a fist.

    Each grip has an authored finger pose and a per-prop, per-character offset
    from that hand's grip socket (data file). The prop is attached to exactly
    one hand and moves with it. Every frame a camera sees must keep the contact
    gap (Formula 2) within ±`ContactTolerance` (data file: default 0.3 cm, safe
    0.1–0.5). A prop is never placed by a world-space offset from bones.

    *Retrofit:* `PrologueDirector::PlacePhoneInHands` puts the phone at the
    midpoint of both middle-metacarpal bones plus `PhoneGripLift` (3 cm) straight
    up in world space. That is why the phone floats above her hands (Formula 2,
    example).
11. **One hand holds and the other acts.** In the prologue the phone lies in her
    **left** hand and the **right** hand reaches to type. This follows the quick
    spec (rule 7: "attached to her left hand bone") and Canon ("her right hand
    has stopped answering").
    - **The right hand fails with the face.** LS_Droop's body range (frames
      0–100) keys it lower and looser at frame 100 than at frame 0, so it follows
      droop intensity D. The left hand never weakens.
    - **Other verbs:** the mug and the stamp take their grip and their hand from
      the scene. Small-Hands Interactions drives the stamp's press depth from the
      *held* duration.
    - *Retrofit:* the built prologue holds the phone between both palms, and
      LS_Droop's body pose is constant over frames 0–100. Both are out of spec.
12. **Sleeves never pass through arms.** No garment intersects the body in any
    frame a camera sees. Fix it in this order:
    1. **Pose:** held-prop poses keep elbow flexion at or below `MaxElbowFlex`
       (data file: default 110°, safe 90–125°). The phone is held at chest
       height, not at the face, which also reads as weaker.
    2. **Costume:** if a pose needs more flexion, the sleeve changes. At 21:52
       she is about to run a bath, so rolled or short sleeves are in character.
    3. **Corrective:** only then a corrective, from technical-artist.

    Each clip is checked at its extreme frames.

**The droop**

13. **The droop is a right-sided central facial palsy, authored once as one
    shape on the face control board.** That board is common to every MetaHuman
    (`/Game/MetaHumans/Common/Face/Face_ControlBoard_CtrlRig`).
    - **The shape:** only the lower face moves and the forehead is spared. The
      right mouth corner depresses and drops, the right lower lip depresses, the
      right side stretches, and the right eye partly closes. The healthy left
      corner pulls slightly, which is what makes the asymmetry read.
    - **Full values** (`Scripts/droop_values.py`, `KEYS` at frame 100):
      | Control | Value |
      |---|---|
      | `CTRL_R_mouth_cornerDepress` | 1.0 |
      | `CTRL_R_mouth_lowerLipDepress` | 0.55 |
      | `CTRL_R_mouth_stretch` | 0.45 |
      | `CTRL_R_mouth_corner.Y` | −0.8 |
      | `CTRL_L_mouth_cornerPull` | 0.2 |
      | `CTRL_C_jaw.Y` | 0.06 |
      | `CTRL_R_eye_blink` | 0.25 |
    - **Always her anatomical right:** it is never mirrored to put it on a
      chosen side of the screen. In a real mirror seen over her shoulder, it
      shows on the right of the glass.
    - These values supersede the earlier ones in `Scripts/make_sequence.py`.
14. **Droop intensity follows the message, then the slump plays.**
    - **Intensity:** droop intensity D follows the typed fraction P (Formula 7).
      It starts at `StartingDroop` (0.15), because her cheek is already sliding
      before she types. `PrologueDirector` scrubs LS_Droop (30 fps) over frames
      0–`DroopEndFrame` (100) at D.
    - **Slump timing:** `SlumpDelay` after the send, frames 100–175 play over
      `SlumpDuration` (Formula 8).
    - **Slump keys:** her eyes half close (right 0.8, left 0.65) and her jaw
      opens to 0.15. Her body slides from the rim to the tiles, her head falls
      forward and to her right, and her hands land on the floor
      (`Scripts/key_sequence.py`).
    - **The phone:** it leaves her left hand `PhoneDropDelay` into the slump.
    - **The end:** the last pose holds. She does not blink again.
15. **The droop is reused, not re-authored.** It is control values, not a mesh,
    so it transfers to any MetaHuman. At Vertical Slice:
    - Maya's memory bleed plays the same shape on the same face, with a weak
      right arm and her thumb typing on an empty palm (vault `characters/Maya.md`).
    - Irene's face "drops on one side" with the same shape.

    MVP does not build the condition layer. The prologue's droop lives in
    LS_Droop.

**Authored performance and the pipeline**

16. **A performance clip does not care where it came from.** Every clip
    declares:
    - its performer identity;
    - the channel groups it owns;
    - its length;
    - its drive: played at a rate, or scrubbed by a 0–1 driver as the droop is;
    - its source: hand-keyed, captured or mixed.

    A captured take and a hand-keyed one fill the same slot. Swapping one for
    the other changes no other system.
17. **Hand-keying is the MVP source, and capture has to earn its place.**
    - **MVP:** the face acting is hand-keyed on the control rigs by script. That
      covers the droop and slump, and short beats in the 07:40 kitchen, the Night
      Desk and 08:14. The scripts are `key_sequence.py` for the body and
      `droop_values.py` for the face. They write channels directly, because the
      `ControlRigSequencerLibrary` setters store nothing on these rigs
      (`key_sequence.py` docstring).
    - **Before Vertical Slice:** MetaHuman Animator with a phone or webcam is
      measured against Formula 9.
    - **If it passes:** captured clips become the default for dialogue faces.
      Hand-keying stays for conditions (the droop, glitches) and for hands.
18. **No lip-sync before Voice.** Until recorded voice exists (Full Vision),
    lines are text. A speaker keeps her mouth at rest and her eyes alive
    (look-at and blinks), and Scripted Sequences favours the listener's face
    while a line is on screen. No generic jaw flapping.
19. **Underplay.** Outside a condition (droop, glitch), no face control goes
    past `ExpressionCeiling` of its range (data file: default 0.7, safe
    0.5–0.85). Grief here is held in. The concept names melodrama as a design
    risk.
20. **A performer reads no metric.** Echo tells, such as Maya taking her tea
    without sugar, are authored clips chosen by Dialogue & Choices or Scripted
    Sequences from story state. Character Performance never maps a hidden score
    onto a continuous face value, so no face behaves like a meter (anti-pillar).

### States and Transitions

Each performer is in exactly one state.

| From | To | Trigger | Requested by |
|------|----|---------|--------------|
| — (scene load) | Idle | The performer is loaded within the face budget (Rule 3) | Chapter & Scene Flow |
| Idle | Engaged | A look-at target is set (Rule 8) | Dialogue, Ambient NPC, Exploration, Scripted |
| Engaged | Idle | The target is cleared, released (Rule 9) or unloaded | the setter, or this system |
| Idle / Engaged | Holding | A prop is gripped (Rule 10) | Small-Hands Interactions, Scripted Sequences |
| Holding | Idle / Engaged | The prop is released or handed over | the same |
| any above | Authored | A clip starts; it owns only its channel groups (Rule 5) | Scripted Sequences, Dialogue & Choices |
| Authored | the state underneath | The clip ends and blends out | the clip's owner |
| Authored | Held | The clip ends with its last pose held (the slump) | Scripted Sequences |
| Held | Idle | The scene releases the pose | Scripted Sequences |

Conditions such as the droop sit across states: they persist through Idle,
Holding and Authored until their owner clears them.

### Interactions with Other Systems

| System | Reads from Character Performance | Gives to Character Performance | Interface owner |
|--------|----------------------------------|--------------------------------|-----------------|
| Small-Hands Interactions | Grip poses, the contact rule, hand ownership | Prop to grip and which hand; *held* duration for the stamp's press depth | Character Performance (grips); Small-Hands (verb timing) |
| Ambient NPC Behaviour | Idle, look-at, blink for ambient people; the background tier | "Look at the player" targets and the notice radius; reaction clips | Character Performance (layers); Ambient NPC (when) |
| Scripted Sequences | Clip contract (Rule 16), Held state, droop drive | Clips, scrub driver values (D), cuts, Scripted look-at targets | Scripted Sequences (timeline); Character Performance (clip rules) |
| Dialogue & Choices | Speaker look-at, resting expressions | Who is speaking or spoken to; tell clips by story state | Dialogue & Choices |
| Exploration & Interaction | Idle body when she stands; head turn to the focus target | Locomotion on the body layer; the focus target | Exploration (locomotion, focus); Character Performance (look-at) |
| Chapter & Scene Flow | Formula 1 result per beat | The beat's cast and tiers | Character Performance (budget rule) |
| Reflections & Black Glass | Head position for aiming the glass capture; the face it shows | The mirror plane for mirror targets (Formula 6) | Reflections & Black Glass |
| Phone UI | — | Typed fraction P, through Scripted Sequences, not directly | Scripted Sequences |

## Formulas

Every value marked `data file` lives in the performance data, never in code.

**1. The FaceBudget formula is defined as:**

`ScenePoints = HeroCost·H + SupportCost·S + BackgroundCost·B` (must be ≤ `SceneBudget`, with `H ≤ MaxHeroInShot`)

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| H, S, B | int | 0–8 | input | Performers loaded at hero, supporting and background tier this beat |
| HeroCost | int | default 4; safe 3–6 | data file | Relative GPU memory of a full close-up MetaHuman |
| SupportCost | int | default 2; safe 1–3 | data file | Reduced detail, no extreme close-up |
| BackgroundCost | int | default 1; safe 1–2 | data file | Background person (Rule 1) |
| SceneBudget | int | default 12; safe 8–16 | data file | Calibrated by `/perf-profile` on the 8 GB dev GPU; the weights are provisional until then |
| MaxHeroInShot | int | default 2; safe 1–3 | data file | Faces in close-up at once |

**Output Range:** 0 to unbounded. Pass if ≤ SceneBudget.
**Example:** in the 07:40 kitchen, Rhea and Maya are heroes: 4·2 = 8, which
passes. In the prologue, the mother is a hero and the homeless man is
background: 5, which passes. In the Doyle call's arrest beat (Vertical Slice),
Rhea and Maya are heroes, Irene and Priya supporting and Claire background:
8 + 4 + 1 = 13, which fails. One hero drops to supporting for that beat, or
profiling raises the budget.

**2. The ContactGap formula is defined as:**

`ContactGap = dot(PropContact − PalmPoint, PalmNormal)`, with grip offset `GripOffset = PalmDepth + PropHalfThickness` along PalmNormal from the grip bone

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| PropContact | vec3 | world cm | calculated | Point of the prop's grip face nearest the palm |
| PalmPoint, PalmNormal | vec3 | world cm; unit | calculated | Palm surface point under the prop and its outward normal, from the hand bones |
| PalmDepth | float | default 1.5 cm; safe 1.0–2.5 | data file (per character) | Grip bone to palm skin |
| PropHalfThickness | float | phone 0.4 cm; mug and stamp per asset | data file (per prop) | Half the prop's thickness at the grip |
| ContactTolerance | float | default 0.3 cm; safe 0.1–0.5 | data file | Allowed float (+) or sink (−) |

**Output Range:** in cm. Positive means floating and negative means sinking.
Pass if |gap| ≤ ContactTolerance.
**Example:** with the built offset, 3 cm of world-up lift on palms pitched 30°
gives 3 × cos 30° = 2.60 cm along the palm normal. Against the needed
1.5 + 0.4 = 1.9 cm, the gap is +0.70 cm, which fails: the phone floats.
Attached to the left grip socket with an offset of 1.9 cm, the gap is 0.0,
which passes.

**3. The BlinkInterval formula is defined as:**

`BlinkInterval = (BlinkMin + u·(BlinkMax − BlinkMin)) × (Reading ? ReadingBlinkScale : 1)`

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| u | float | 0–1 | input (seeded random, injectable) | Fresh value for each blink |
| BlinkMin, BlinkMax | float | default 2.5 s, 5.5 s; safe 1.5–4, 4–8 | data file | A calm adult's resting range |
| ReadingBlinkScale | float | default 1.6; safe 1.0–2.0 | data file | People blink less while reading a screen |
| Reading | bool | — | calculated | True while look-at priority is Hands on a phone |

**Output Range:** 2.5–8.8 s with the defaults.
**Example:** u = 0.5 gives 4.0 s, and 6.4 s while she reads the phone.

**4. The GazeSplit formula is defined as (per axis):**

`HeadAngle = sign(θ)·min(max(|θ| − EyeRest, 0), HeadMax)`; `EyeAngle = clamp(θ − HeadAngle, −EyeMax, EyeMax)`; released if `|θ| > HeadMax + EyeMax`

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| θ | float | −180°–180° | calculated | Angle from the torso's forward to the target, yaw or pitch |
| EyeRest | float | yaw 10°, pitch 8°; safe 5–15° | data file | The eyes alone cover this much before the head moves |
| EyeMax | float | yaw 25°, pitch 20°; safe 15–35° | data file | The eyes' limit within the head |
| HeadMax | float | yaw 60°, pitch 30°; safe 40–75°, 20–40° | data file | The neck's limit; no shoulder twist |

**Output Range:** the head within ±HeadMax and the eyes within ±EyeMax. Past
HeadMax + EyeMax (85° yaw by default) the look-at releases.
**Example:** θ = 40° yaw gives head 30° and eyes 10°. θ = −70° gives head −60°
and eyes −10°. θ = 90° releases.

**5. The GazeFollow formula is defined as:**

`x ← x + (x_target − x) · min(1, Rate · min(dt, 0.1))`

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| x, x_target | float | degrees | calculated | Current and target angle (Formula 4), for eyes and head separately |
| Rate | float | eyes 15 /s, head 4 /s; safe 8–25, 2–8 | data file | The eyes are fast, so they lead; the head is slow and calm |
| dt | float | ≥ 0 s | input | Frame time, capped at 0.1 s |

**Output Range:** between x and x_target, with no overshoot.
**Example:** at 60 fps the eyes reach 95% of a new target in about 0.17 s and
the head in about 0.72 s, so the eyes arrive first.

**6. The MirrorTarget formula is defined as:**

`T' = T − 2·dot(T − M, n)·n`

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| T | vec3 | world cm | calculated | The point to be seen (her eyes' midpoint) |
| M, n | vec3; unit vec3 | world cm | input (Reflections & Black Glass) | A point on the mirror plane and its normal |

**Output Range:** a point behind the mirror plane, the same distance as T in
front of it.
**Example:** with the mirror at M = (0, 0, 0) and n = (1, 0, 0), eyes at
T = (40, 5, 160) look at T' = (−40, 5, 160).

**7. The DroopIntensity formula is defined as:**

`D_target = StartingDroop + (1 − StartingDroop)·P`; `D ← D + (D_target − D)·min(1, DroopEase·dt)`; `ScrubTime = D · (DroopEndFrame / FPS) · 0.999`

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| P | float | 0–1 (clamped) | input (Phone UI, through PrologueDirector) | Typed fraction of the message |
| StartingDroop | float | default 0.15; safe 0–0.4 | data file (PrologueDirector property) | Droop before she types |
| DroopEase | float | 2.5 /s | constant (data file in retrofit) | Each letter slides her cheek a little further |
| DroopEndFrame, FPS | int | 100; 30 | data file (LS_Droop) | End of the droop range |
| 0.999 | — | — | constant | Keeps the scrub before the slump's first frame |

**Output Range:** D from 0.15 to 1; ScrubTime from 0.5 to 3.33 s. On the first
frame D snaps to D_target.
**Example:** at P = 0.5, D_target = 0.575, and the settled scrub is
0.575 × 3.333 × 0.999 = 1.915 s (frame 57.4).

**8. The SlumpRate formula is defined as:**

`SlumpRate = ((SlumpEndFrame − DroopEndFrame) / FPS) / SlumpDuration`; the phone leaves her hand at `PhoneDropDelay` seconds into the slump

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| SlumpEndFrame | int | 175 | data file (LS_Droop) | End of the slump keys |
| SlumpDuration | float | default 2.5 s; safe 1.5–4 | data file (quick spec) | How long the fall takes |
| PhoneDropDelay | float | default 0.35 s; safe 0.2–0.8 | data file (retrofit: currently `constexpr DropDelay`) | Her grip fails |

**Output Range:** 0.625–1.667 times real time.
**Example:** (75 / 30) / 2.5 = 1.0, so the phone leaves at frame 110.5. With
SlumpDuration 4.0 s the rate is 0.625.

**9. The PerformanceHours formula is defined as:**

`ProjectedHours = CloseUpMinutes × HoursPerFinishedMinute(source)` (must be ≤ `PerformanceHoursBudget` for the milestone)

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| CloseUpMinutes | float | ≥ 0 | calculated (from the milestone's scripts) | Minutes of close-up face acting |
| HoursPerFinishedMinute | float | measured | calculated | Hand-keyed: logged MVP hours ÷ finished minutes. Captured: from the MetaHuman Animator evaluation, cleanup included |
| PerformanceHoursBudget | float | default 300 h; safe 150–600 | data file | The solo developer's performance time for Vertical Slice |

**Output Range:** hours, ≥ 0.
**Example (illustrative until measured):** 25 close-up minutes in Act I × 40 h
hand-keyed = 1000 h, which fails. At 10 h captured it is 250 h, which passes,
so capture becomes the dialogue default (Rule 17).

## Edge Cases

**Budget**

- **If a beat's ScenePoints exceed SceneBudget**: an editor validation error
  blocks the scene from a shipping build. In a development build it still loads
  and one error is logged per beat. There is no fail state.
- **If a beat requests a third hero**: the third is loaded at supporting tier
  and one error is logged.
- **If a ninth unique identity is proposed**: it becomes a background person. A
  new slot is a scope change for the user, through producer.

**Look-at and blink**

- **If the target moves past HeadMax + EyeMax**: the look-at fades to forward
  over LookReleaseTime. It never twists the shoulders.
- **If the target is destroyed or unloaded**: the same release happens, and the
  next-priority target is taken.
- **If the target is closer than 20 cm to the eyes**: it is ignored, so no
  cross-eyed stare.
- **If a camera cut happens during a gaze or clip blend**: the settled pose is
  applied on the cut frame.
- **If a clip ends with the eyelids keyed closed (the slump)**: procedural
  blinks stay off while the Held pose holds.
- **If the mirror capture is off**: mirror look-at still aims at T'. She looks
  at the glass, whether or not it draws.

**Props**

- **If a prop's grip socket or offset is missing for a character**: the prop
  stays at its rest location rather than floating, and one error is logged.
- **If a prop passes between performers (food to the homeless man)**: the
  giver's grip releases on the same frame the receiver's grip closes. Both
  hands are authored to meet within ContactTolerance at that frame.
- **If a pose exceeds MaxElbowFlex**: it fails the clip check, and the fix
  order in Rule 12 applies.

**Droop**

- **If P arrives outside 0–1**: it is clamped.
- **If LS_Droop is missing**: no droop or slump plays and one error is logged.
  The phone sequence and title card still run.
- **If the slump starts before D reaches 1**: the slump jumps to frame 100. With
  the quick spec's minimum delays (3 × 0.5 s misses + 0.8 s + 1 s), D has eased
  for at least 3.3 s since P = 1. The residual is below 0.001, so the jump is
  invisible.
- **If the game is paused (Menu over Watch)**: performance runs on game time.
  It freezes mid-droop and resumes with no catch-up.
- **If a frame hitch gives dt over 0.1 s**: the gaze and droop eases use 0.1,
  with no overshoot.

## Dependencies

**Upstream (Character Performance depends on):** none. It is a Foundation system
on top of the engine: MetaHuman assets, Control Rig, Sequencer and skeletal mesh
sockets (`docs/engine-reference/unreal/modules/animation.md`).

**Downstream (depend on Character Performance):** none of these has a GDD yet,
so each contract below is **provisional** until that GDD confirms it.

| System | Hard / Soft | What it needs |
|--------|-------------|---------------|
| Small-Hands Interactions | Hard | Grips, hand ownership, the contact rule, the stamp's press pose |
| Ambient NPC Behaviour | Hard | Idle, blink and look-at for ambient people; the background tier |
| Scripted Sequences | Hard | The clip contract, scrubbed drive, Held state, the droop and slump |
| Dialogue & Choices | Hard | Speaker look-at, resting expressions, tell clips, no lip-sync before Voice |
| Exploration & Interaction | Soft | Idle body when standing; head turn to the focus target |
| Chapter & Scene Flow | Soft | The face-budget check per beat |
| Reflections & Black Glass | Soft | Head position for aiming the glass; mirror targets |

**Bidirectional check:** `systems-index.md` records the first four edges. It is
**missing** the edges from Exploration & Interaction, Chapter & Scene Flow and
Reflections & Black Glass to this system. All three are soft, so no layer
changes. Each of the seven GDDs must list Character Performance as upstream.

## Visual/Audio Requirements

- **One practical light (Black Glass).** Every performance must read under the
  scene's single practical source. In the prologue that is the phone's light on
  her face. At mirror distance in the mirror shot, the droop's asymmetry must be
  visible: the right mouth corner lower than the left, and the right eye
  narrower. There is no beauty light.
- **Close and unflattering.** Pores, a tired eye and an uneven mouth stay in.
  Hero tier exists for these close-ups.
- **Costume follows the pose.** Sleeves are chosen for the scene's deepest elbow
  bend (Rule 12). At 21:52 she wears home clothes with sleeves that clear her
  elbows.
- **No Echo marker.** Maya, Julian and every Echo look human. Their difference
  is behaviour (art-director, narrative-director).
- **Audio:** none of its own. Audio (Vertical Slice) times the body hitting the
  tiles and the phone landing from the slump start and PhoneDropDelay (Rule 14),
  and may cue breath and cloth from clip notifies.

## Game Feel

- **The head is the prompt.** When she nears something usable, her eyes reach
  it within about 0.17 s and her head within about 0.7 s (Formula 5). That is
  quick enough to read as attention and slow enough to stay calm.
- **Nothing pops.** A target change blends; only a cut snaps.
- **The loss of control lands in her body first.** In the prologue the player
  watches the right hand and the right cheek give way before the taps miss.

## UI Requirements

None. Character Performance draws no UI. Its affordance is the head turn
(Rule 8), and that replaces an interaction outline.

## Cross-References

| Referenced document | What this GDD uses from it | Status |
|---------------------|----------------------------|--------|
| `design/gdd/game-concept.md`: Visual Identity Anchor, Technical Considerations, MVP Definition | Practical light, close faces; 6–8 MetaHumans; 8 GB VRAM; no extra MetaHumans in MVP | Approved concept |
| `design/gdd/systems-index.md`: row 3, High-Risk Systems | Scope; cap per scene; evaluate MetaHuman Animator before Act I | Draft |
| `design/gdd/input.md` | Watch mode: only Pause during the stroke; game-time pause | In Design |
| `design/quick-specs/prologue-stroke-sequence-2026-11-08.md` | Phone in the left hand (rule 7); slump knobs | Written |
| `Source/LastSeenWell/PrologueDirector.{h,cpp}` | ApplyDroop, Slump, PlacePhoneInHands, `PhoneGripLift`, `DropDelay`/`FallTime` | Built; retrofit |
| `Scripts/droop_values.py`, `key_sequence.py`, `make_sequence.py` | Droop shape, slump poses, the 30 fps LS_Droop | Built |
| Vault `world/Echoes.md`, `Canon.md`, `narrative/Act I - The Inciting Incident.md`, `characters/Maya.md`, `Rhea.md`, `Julian.md`, `Leo.md` | One face for Mum and Maya; the right hand failing; the memory bleed | Owner's canon |
| `docs/engine-reference/unreal/modules/animation.md` | Control Rig, Sequencer, sockets | Verified 2026-10-17 |

## Acceptance Criteria

- **[Auto]** criteria run as UE Automation Specs in
  `Source/LastSeenWell/Private/Tests/CharacterPerformance/`, with an injected
  clock and seeded random values.
- **[Manual]** criteria need a look, and leave a retained screenshot in
  `production/qa/evidence/`.

**Cast and budget**

1. [Auto] **GIVEN** the cast data **WHEN** identities are counted **THEN** there
   are at most 8, and the MVP scenes use exactly 4: Mum/Maya, Rhea, Julian and
   Vance. (Rules 1–2)
2. [Auto] **F1 — GIVEN** the default weights **THEN**:
   - H=2 (the kitchen) scores 8 and passes;
   - H=2, S=2, B=1 scores 13, fails, and logs exactly one error;
   - a third hero request loads at supporting tier. (Rule 3)

**Layers, idle and blink**

3. [Auto] **GIVEN** a clip that owns {face, eyelids} **WHEN** it plays with a
   look-at target set **THEN** the head and eyes still follow the target and no
   procedural blink fires. Blend-out takes 0.25 s, or 0 s on a cut. (Rules 4–5)
4. [Manual] **GIVEN** each MVP hero idle for 60 s **THEN** the hands stay on
   their props, the feet stay on their marks, and no loop repeats back-to-back.
   Take one screenshot per character. (Rule 6)
5. [Auto] **F3 — GIVEN** u = 0.5 **THEN** the interval is 4.0 s, and 6.4 s while
   Reading. Over 1000 seeded draws every value lies in 2.5–5.5 s. A 30° gaze
   shift starts a blink, and a 20° shift does not. (Rule 7)

**Look-at**

6. [Auto] **GIVEN** Speaker and Focus targets set together **THEN** Speaker
   wins. Equal priority gives the later request. A target 15 cm from the eyes is
   ignored. (Rule 8)
7. [Auto] **F4 — GIVEN** the defaults **THEN**:
   - θ = 40° gives head 30° and eyes 10°;
   - −70° gives head −60° and eyes −10°;
   - 90° releases to forward over 0.4 s. (Rule 9)
8. [Auto] **F5 — GIVEN** a new target 30° away at 60 fps **THEN** the eyes pass
   95% by 0.18 s and the head by 0.75 s, neither overshoots, and dt 0.25 behaves
   as 0.1.
9. [Auto] **F6 — GIVEN** M = (0, 0, 0), n = (1, 0, 0), T = (40, 5, 160)
   **THEN** T' = (−40, 5, 160).

**Hands and props**

10. [Auto] **F2 — GIVEN** PalmDepth 1.5 and a phone half-thickness of 0.4
    **THEN** the grip offset is 1.9 cm. The built world-up 3 cm at a 30° palm
    gives +0.70 cm and fails. (Rule 10)
11. [Manual] **GIVEN** the prologue's mirror shot, screenshots 01–05 **THEN**:
    - the phone lies on her left palm with no visible gap;
    - her right hand is off the phone;
    - by 04 the right hand sits lower and looser than in 01. (Rules 10–11)
12. [Manual] **GIVEN** every MVP clip at its first, last and deepest-elbow
    frames **THEN** no sleeve intersects an arm, and elbow flexion is at or
    below 110° on held-prop poses. One screenshot per clip. (Rule 12)

**The droop**

13. [Manual] **GIVEN** the debug face camera (`-PrologueDebugCam`) at D = 1
    **THEN**:
    - the right mouth corner is lower than the left;
    - the right eye is narrower;
    - the forehead is unchanged on both sides.

    In the mirror shot the droop is on the right of the glass. (Rule 13)
14. [Auto] **F7 — GIVEN** StartingDroop 0.15 **THEN**:
    - P = 0.5 settles to D = 0.575 and a scrub of 1.915 s (± 1 frame);
    - P = 1.3 behaves as 1;
    - the first frame snaps to 0.15. (Rule 14)
15. [Auto] **F8 — GIVEN** SlumpDuration 2.5 **THEN** the rate is 1.0 and the
    phone leaves her hand at 0.35 s. At 4.0 s the rate is 0.625. (Rule 14)
16. [Manual] **GIVEN** `-PrologueAutoPlay` **THEN** screenshot 05b shows her
    sliding off the rim, and 06 shows her on the tiles with her eyes half
    closed. There is no blink between 05b and 07. (Rule 14)
17. [Auto] **GIVEN** the droop KEYS applied to a second MetaHuman's face board
    **THEN** every control resolves by name, with no missing channel. (Rule 15)

**Pipeline and restraint**

18. [Auto] **GIVEN** a hand-keyed and a captured clip with the same declared
    groups **WHEN** they are swapped **THEN** no consumer's call changes. (Rule 16)
19. [Manual] **GIVEN** the MetaHuman Animator evaluation **THEN** a report
    records the measured HoursPerFinishedMinute for both sources, and F9's
    result for Vertical Slice decides Rule 17's default. (Rule 17, F9)
20. [Manual] **GIVEN** an MVP line on screen **THEN** the speaker's mouth is at
    rest and her eyes are on the listener. (Rule 18)
21. [Auto] **GIVEN** any non-condition MVP clip **THEN** no face control exceeds
    0.7. The droop clip is exempt. (Rule 19)
22. [Auto] **GIVEN** the Character Performance module **THEN** it reads no Game
    State flag or metric. (Rule 20)

## Open Questions

| # | Question | Owner | Resolve by |
|---|----------|-------|------------|
| 1 | MAJOR — confirmed 2026-11-08 (user accepted the pick): hand-keyed for MVP, with MetaHuman Animator measured against Formula 9 before Vertical Slice (picked), vs committing to capture now. | User | Before MVP production |
| 2 | MAJOR — confirmed 2026-11-08 (user accepted the pick): 8 identities, MVP uses 4, the homeless man is a background person (picked), vs giving him one of the 8 slots. | User + art-director | Before the prologue evening build |
| 3 | MAJOR — confirmed 2026-11-08 (user accepted the pick): phone in her left hand with the right hand failing, per the quick spec and Canon (picked), vs the built two-handed grip. | User | Before the prologue retrofit |
| 4 | MAJOR — confirmed 2026-11-08 (user accepted the pick): no lip-sync before Voice, mouths at rest, listener framing (picked), vs generic jaw motion on text lines. | User + narrative-director | Before Dialogue & Choices GDD |
| 5 | NOT SOURCEABLE — MetaHuman Animator in 5.8 (phone or webcam input, Linux editor support, output) is not covered by `docs/engine-reference/unreal/` (animation.md, PLUGINS.md). | technical-artist | Before the evaluation |
| 6 | NOT SOURCEABLE — MetaHuman LODs, groom and texture memory per identity in 5.8 are not covered by `docs/engine-reference/unreal/`. Calibrate Formula 1 with `/perf-profile`. | technical-artist | Before Vertical Slice |
| 7 | How background people are built (a shared low-detail body, or not MetaHuman at all), and how runtime look-at is driven on MetaHumans (Control Rig or anim graph) → becomes an ADR. | technical-director | `/create-architecture` |
| 8 | The vault says the droop shows "on the left of the glass" (Act I scene 1). A true mirror seen over her shoulder shows her right side on the right. Change the text, or the camera? The droop itself stays on her right. | User / narrative-director | Before prologue lock |
| 9 | On Day 16 Maya touches the left side of her face (vault scene). Is that a deliberate mirror-reversal, since she rebuilt it from reflections, or an error? | narrative-director | Before the Day 16 scene |
| 10 | The clinical check of the droop shape and the failing right hand (vault Open Questions) is still pending. | User (paramedic consult) | Before prologue lock |
| 11 | `PrologueDirector.cpp` hardcodes `DropDelay` 0.35 and `FallTime` 0.45 as `constexpr`; they become editable properties (data-driven rule). | gameplay-programmer | Prologue retrofit |
