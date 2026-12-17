# Exploration & Interaction

> **Status**: Designed — pending design review
> **Author**: user + Claude (game-designer)
> **Last Updated**: 2026-11-08
> **Last Verified**: 2026-11-08
> **Implements Pillar**: Small Hands; Meaningful Player Agency

## Summary

Exploration & Interaction is how the player walks as the POV character, notices
what is near her, and uses it with one key. It walks her slowly through small
rooms, turns her head to the one thing she faces and is near, shows a small
prompt, and on Use either plays a short action of her own or hands the moment to
a verb. It reports "interaction done" and remembers nothing.

> **Quick reference** — Layer: `Feature` · Priority: `MVP` · Key deps: `Input, Camera, Game State & Flags, Chapter & Scene Flow`

## Overview

In every Play beat the player walks the POV character in third person. She
walks and does nothing else: no run and no jump, at the pace of someone at the
end of a long day. Move steers her relative to the camera. As she moves, the system picks at most one thing she is facing and is near as
her **focus**: the man at the bus stop, the kettle, the pet's bowl. Her head
turns to it first, and a moment later a small prompt (the Use key and one verb)
appears beside it. Pressing Use walks her the last step to it. Then either she
plays a short action of her own (turning the bath taps, sitting on the bath
edge) or Small-Hands Interactions takes the moment (making the tea). When the
interaction ends, the system reports **interaction done** with the facts the
interaction is authored to produce. Chapter & Scene Flow writes those facts to
Game State, and that is what moves the evening on. Nothing is picked up or
carried for later: every interaction is about someone.

## Detailed Design

### Core Rules

**Walking**

1. **She walks, and that is all.** There is one gait. There is no run, jump,
   crouch, climb or stamina. Speed follows Move's magnitude (Formula 1): a key
   gives full speed, and a half-tilted stick gives half. Each playable
   character has a movement row in the Exploration data file. The prologue's
   mother walks at 110 cm/s, below a rested adult's 135 cm/s: she has just
   finished an A&E shift.
2. **Move steers her relative to the camera, and she turns before she goes.**
   Camera's ControlYaw turns Move into a world direction. Her body turns towards
   it at `TurnRate` (Formula 3). Her speed is scaled by how closely she already
   faces it (Formula 1): a direction 90° or more away holds her still while she
   turns on the spot. She never walks backwards or sideways. She gathers speed
   over `StartTime` and stops over `StopTime` (Formula 2). That is soft, yet she
   stops within about 14 cm, so she can stop at a sink.
3. **Look never turns her.** Only Move turns her. Focus (Rule 8) follows her
   facing, not the camera. This mirrors Camera rule 4.
4. **Across a view cut, she keeps going the same way** until the player changes
   Move (Formula 4), as Camera's contract asks. In the MVP no cut happens in
   Explore, so this is a guard.
5. **She never falls and never pushes.**
   - Walls, doors, large furniture and usable props block her. She slides along
     a wall she meets at an angle and stops against one she meets head-on.
   - People and animals block her. She never pushes them.
   - A step or drop higher than `MaxStepHeight` (data file: default 20 cm, safe
     10–30) is a wall to her. She steps over lower ones: the bus-stop kerb, a
     bathroom threshold. The MVP has no stairs.
   - Every path a Play beat needs is at least `MinClearWidth` wide (Formula 9).
     This is a level contract.
6. **Movement belongs to Explore.** Move drives her only in Explore, in state
   Free. When the mode leaves Explore, her speed becomes 0 on that frame, and
   her body passes to the system that owns the new moment.

**Noticing**

7. **Interactables are data, and each one is about someone.** An interactable is
   a placed point with a row in the chapter's data. The row holds:
   - **id**, and **label**: one verb phrase in sentence case, localised;
   - **About**: the person or animal it is for (she can be that person);
   - **kind**: Act or Verb;
   - **use point**, **look point** and an optional **stand mark** (a position
     and a facing);
   - **UseRadius**: optional, overrides the default;
   - **AvailableIf**: a Game State condition list, like a beat's `PlayIf`;
   - **Outcome**: a change set of `scene` or `state` writes;
   - a **clip** (Act) or a **verb id** (Verb).

   A row with no About is not loaded. There is no pick-up kind and no
   inventory. What she carries, like the food from the shift, is authored into
   the chapter. Nothing is fetched (anti-pillar).
8. **Her focus is the one available thing she faces and is near.** Every frame
   in Free, an interactable is a candidate when four things hold:
   - its AvailableIf holds;
   - its use point is within UseRadius, measured horizontally;
   - it is within `FocusCone` of her facing;
   - the line from her eye height to its look point is clear. Walls, doors and
     glass block that line; people and animals do not.

   The highest FocusScore wins (Formula 5). The current focus is kept until it
   leaves a slightly larger zone, or another candidate beats it by
   `SwitchMargin` (Formula 6). Things side by side, such as the kettle and the
   bowl, never flicker.
9. **Her head is the first prompt; the key prompt comes second.** On a new focus,
   Exploration gives its look point to Character Performance as the **Focus**
   look-at target (priority 3). Her eyes reach it in about 0.17 s and her head
   in about 0.7 s. After `PromptDelay` the prompt fades in (Formula 7; UI
   Requirements). On focus loss, the target is cleared and the prompt fades out.
   Focus changes are published with About, so Ambient NPC Behaviour can have the
   man glance up.

**Using**

10. **Use *pressed* acts on the focus, or does nothing.** In Free, Use *pressed*
    starts the interaction on this frame's focus, shown or not.
    - **Approach.** If the row has a stand mark and she is more than
      `MarkTolerance` (data file: 10 cm) or `MarkFacingTolerance` (15°) from
      it, she walks to it and turns to its facing. This uses Formulas 1–3, with
      Move replaced by the direction to the mark. The prompt hides, and the
      look-at stays.
    - **Ending an approach.** If the player moves past Input's dead zone, the
      approach is cancelled. If it outlasts `ApproachTimeout` (Formula 8), or
      the interactable stops being available, it is abandoned and one warning
      is logged. In all three cases she is Free and nothing is reported.
    - **No focus.** Use does nothing: no sound, no animation, no message.
11. **An Act is her own short action, in the follow view.** On the mark, the
    interaction is **Started**, and the row's clip plays on her body under
    Character Performance's clip rules.
    - While it plays, Move and Use are ignored and Look stays live. It cannot
      be cancelled.
    - The clip is at most `MaxActLength` long (data file: default 4 s, safe 1–6).
      A longer action is a Verb or a Sequence beat.
    - When the clip ends, the interaction is **Done**.
    - A sitting Act (the bath edge) leaves her Seated. Move then plays a
      stand-up clip and returns her to Free.
12. **A Verb hands the moment to Small-Hands Interactions.** On the mark, the
    interaction is **Started** with its verb id. Small-Hands requests Hands or
    Typing, then reports back exactly once:
    - *completed*: the interaction is **Done**;
    - *cancelled* (Back, for example): it is **Cancelled**. Nothing is written,
      and the interactable stays available.

    Exploration waits in HandedOff until then. A verb may report outcomes of its
    own as well, such as how full the mug is (Game State rule 6).
13. **Three events, and no memory.**
    - `InteractionStarted` (id, About, kind), `InteractionDone` (id, About,
      kind, Outcome) and `InteractionCancelled` (id, About, kind) each fire
      exactly once for every press that gets past its approach.
    - On Done, Exploration gives the Outcome to Chapter & Scene Flow as a beat
      outcome. Chapter & Scene Flow applies it as one change set (Game State
      rule 6).
    - Exploration never writes to Game State and keeps nothing once an
      interaction is over. Whether the food was given is
      `scene.Prologue.FoodGiven`, not a field here.
    - Availability is tested again on every Game State change notification. A
      finished interaction whose AvailableIf excludes its own fact stops being
      offered.
14. **A sequence takes over through the beat, not through Use.** In the MVP an
    interaction never starts a sequence. Its Outcome completes the Play beat
    (Chapter & Scene Flow rule 5). Chapter & Scene Flow then starts the next
    Sequence beat, which requests Watch. Sitting on the bath edge ends
    `pro.bath`, and the stroke begins in the same shot.
15. **Leaving Explore puts everything down; Menu only freezes it.**
    - **Any mode but the Menu overlay.** Focus and look-at clear. The prompt
      hides at once, with no fade. Her speed becomes 0. An approach is
      abandoned, and nothing is reported. An Act cut off by Watch reports
      Cancelled, and its Outcome is not applied.
    - **The Menu overlay.** The world pauses, so every state, timer and clip
      freezes, and the prompt hides. On Resume they carry on, and the prompt
      returns at its previous alpha.

**Later tiers, not built:** Talk (opens Dialogue & Choices), Examine (a close
look with a shot), an in-beat Sequence kind, and Accessibility prompt options.

**First use: the prologue evening** (data, proposed; every key is
`scene.Prologue.<Name>`)

| Beat | Interactable | About | Kind | AvailableIf | Outcome | Label |
|------|--------------|-------|------|-------------|---------|-------|
| `pro.food` | `pro.give_food`, the man on the bench | the man at the bus stop | Verb `give` (provisional) | ¬FoodGiven | FoodGiven | Give |
| `pro.home` | `pro.kettle` | her, after the shift | Verb `make_tea` | ¬TeaMade | TeaMade | Make tea |
| `pro.home` | `pro.pet_bowl` | the pet | Verb `feed` (Small-Hands may make it an Act) | ¬PetFed | PetFed | Feed |
| `pro.bath` | `pro.bath_taps` | her | Act: both taps, about 2.5 s | TeaMade ∧ PetFed ∧ ¬BathRunning | BathRunning | Run the bath |
| `pro.bath` | `pro.bath_edge` | Rhea: she sits to text her daughter | Act: she sits, phone into her left hand (Character Performance rule 11); ends Seated | BathRunning ∧ ¬SatOnBathEdge | SatOnBathEdge | Sit |

She enters the flat under the curtain cut, placed in the hall (Open Questions
3). Tea and pet come in either order; tea *while* feeding the pet needs only a
`KettleOn` fact and a second *Pour* row (Open Questions 7). **Retrofit:** nothing
is built; the prologue level has no playable character yet.

### States and Transitions

| State | She | Move | Use | Focus and prompt |
|-------|-----|------|-----|------------------|
| Inactive | Mode is not Explore; another system has her body | — | — | none |
| Free | Walks or stands | Drives her | Starts on the focus | Evaluated every frame |
| Approaching | Walks to the stand mark | Cancels | Ignored | Focus kept; prompt hidden |
| Acting | Plays the Act clip | Ignored | Ignored | Focus kept; prompt hidden |
| Seated | Sits after a sitting Act | Stand-up clip, then Free | Ignored | None |
| HandedOff | Small-Hands has her | — | — | None |

| From | To | Trigger |
|------|----|---------|
| Inactive | Free (Seated if the last Act left her seated) | Explore begins |
| Free | Approaching | Use pressed with a focus while she is off the mark |
| Free / Approaching | Acting | On the mark, kind Act (Started) |
| Free / Approaching | HandedOff | On the mark, kind Verb (Started) |
| Approaching | Free | Move, timeout or unavailable (nothing reported) |
| Acting | Free / Seated | Clip ends (Done) |
| Seated | Free | Move, after the stand-up clip ends |
| HandedOff | Free | Small-Hands has reported, and Explore begins |
| Free / Approaching / Acting / Seated | Inactive | Mode leaves Explore for anything but Menu |
| any | (same, frozen) | Menu overlay open |

### Interactions with Other Systems

| System | Reads from Exploration | Gives to Exploration | Interface owner |
|--------|------------------------|----------------------|-----------------|
| Input | — | Move; Use *pressed*; the active mode; `ActiveDevice` for the glyph | Input (actions); Exploration (what Explore does) |
| Camera | — | ControlYaw every frame; ViewCut | Camera |
| Character Performance | Locomotion (speed, facing); the Focus look-at target; Act clips to play | Clip finished; idle and seated bodies | Exploration (locomotion, focus); Character Performance (look-at, clips) |
| Game State & Flags | — (never written by this system) | AvailableIf tests; change notifications | Game State |
| Chapter & Scene Flow | Each Done's Outcome, as a beat outcome to apply | The POV character, placed at the start marker | Chapter & Scene Flow (intake); Game State (writer rule 6) |
| Small-Hands Interactions | `InteractionStarted` for Verbs (verb id, interactable, About) | One report per verb: completed or cancelled | Exploration (the report call); Small-Hands (the verb) |
| Ambient NPC Behaviour | Focus changes and the three events, with About | Keeps people and animals out of keep-clear volumes (provisional) | Exploration (events); Ambient NPC (reactions) |
| Scripted Sequences, Audio | See Dependencies | — | Input (modes); Exploration (events) |

## Formulas

`data file` values live in the Exploration data file (a movement row per
character, global values, per-row overrides). Missing or out-of-range values are
clamped to the safe range with one error. Every formula uses `dt' = min(dt, 0.1)`.

**1. The TargetVelocity formula is defined as:**

`TargetVelocity = Dir_world × WalkSpeed × min(|Move|, 1) × clamp(cos Δ, AlignFloor, 1)`

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| Move | vec2 | magnitude 0–1 | input | Input's Move, already rescaled past its dead zone (Input Formula 3) |
| Dir_world | vec2 | unit | calculated | Move's direction turned by ControlYaw_used (Formula 4); while approaching, the direction to the mark |
| WalkSpeed | float | default 110 cm/s (mother); safe 80–150 | data file | Full walking speed, per character |
| Δ | float | −180° to 180° | calculated | Signed angle from her facing to Dir_world |
| AlignFloor | float | default 0.0; safe 0.0–0.5 | data file | Speed share kept while she faces away. At 0, she turns on the spot past 90° |

**Output Range:** 0 to WalkSpeed, in cm/s.
**Example:** W with Δ = 0 gives 110 cm/s. A stick at 0.5 with Δ = 30° gives
110 × 0.5 × 0.866 = 47.6 cm/s. S pressed while she walks forward (Δ = 180°)
gives 0: she stops and turns.

**2. The SpeedStep formula is defined as:**

`Speed' = Speed + clamp(|TargetVelocity| − Speed, −(WalkSpeed / StopTime) × dt', +(WalkSpeed / StartTime) × dt')`

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| Speed | float | 0–WalkSpeed cm/s | calculated | Her speed last frame |
| StartTime | float | default 0.4 s; safe 0.2–0.8 | data file | From rest to full speed: a tired start |
| StopTime | float | default 0.25 s; safe 0.1–0.5 | data file | From full speed to rest |

**Output Range:** 0 to WalkSpeed. Stopping distance = WalkSpeed × StopTime / 2.
**Example:** at 60 fps she gains 110 / 0.4 / 60 = 4.58 cm/s per frame and reaches
110 cm/s after 0.4 s and 22 cm. From full speed she stops in 0.25 s and 13.75 cm.

**3. The TurnStep formula is defined as:**

`Yaw' = Yaw + clamp(Δ, −TurnRate × dt', +TurnRate × dt')`

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| Yaw | float | degrees | calculated | Her body's facing |
| Δ | float | −180° to 180° | calculated | As in Formula 1; only while Move or an approach gives a direction |
| TurnRate | float | default 240 °/s; safe 120–480 | data file | How fast her body turns |

**Output Range:** a change of at most TurnRate × 0.1 degrees per frame.
**Example:** a 180° reversal takes 0.75 s, at 4° per frame at 60 fps. She turns on
the spot for about 0.375 s (Formula 1 holds her still above 90°), then walks off.

**4. The CutHold formula is defined as:**

`ControlYaw_used = HeldYaw if (|Move| > 0 and angle(Move, Move_cut) ≤ CutHoldAngle), else ControlYaw`

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| HeldYaw | float | degrees | calculated | ControlYaw on the frame before ViewCut |
| Move_cut | vec2 | unit | calculated | Move's direction on the ViewCut frame |
| ControlYaw | float | degrees | input (Camera) | The live yaw |
| CutHoldAngle | float | default 30°; safe 10–60° | data file | How far Move may drift before the hold ends |

**Output Range:** a yaw. Once the hold has ended, it stays off until the next
ViewCut.
**Example:** she walks on W, and a cut turns ControlYaw by 90°. She keeps
walking the same way in the world. When the player releases W or presses D, she
walks relative to the new camera.

**5. The FocusScore formula is defined as:**

`FocusScore = AngleWeight × (1 − θ / FocusCone) + (1 − AngleWeight) × (1 − d / UseRadius)`

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| θ | float | 0–FocusCone | calculated | Horizontal angle from her facing to the use point; 0 when d < 15 cm |
| d | float | 0–UseRadius cm | calculated | Horizontal distance from her capsule centre to the use point |
| FocusCone | float | default 50°; safe 30–75° | data file | Half-angle of "facing" |
| UseRadius | float | default 120 cm; safe 60–200 | data file (row override) | "Near" |
| AngleWeight | float | default 0.6; safe 0.3–0.8 | data file | Facing counts more than nearness |

**Output Range:** 0–1 for a candidate (Rule 8 filters the rest).
**Example:** the kettle at d = 60, θ = 10° scores 0.6 × 0.8 + 0.4 × 0.5 = 0.68.
The bowl at d = 90, θ = 35° scores 0.6 × 0.3 + 0.4 × 0.25 = 0.28. The kettle wins.

**6. The FocusKeep formula is defined as:**

`Keep = Available ∧ LineClear ∧ d ≤ UseRadius × ReleaseScale ∧ θ ≤ FocusCone + ConeRelease`; `Switch = Score(C) ≥ max(Score(F), 0) + SwitchMargin`

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| F, C | — | — | calculated | The current focus, and the best other candidate |
| ReleaseScale | float | default 1.15; safe 1.0–1.5 | data file | The focus survives slightly past UseRadius |
| ConeRelease | float | default 10°; safe 0–20° | data file | …and slightly past FocusCone |
| SwitchMargin | float | default 0.15; safe 0.0–0.3 | data file | How clearly a challenger must win |

**Output Range:** booleans. F stays while Keep is true and Switch is false.
**Example:** the kettle scores 0.42 and the bowl 0.50. The bowl needs 0.57, so the
kettle stays. The kettle is kept at d = 130 cm (the limit is 138) and lost at
140 cm.

**7. The PromptAlpha formula is defined as:**

`PromptAlpha = clamp((t − t_focus − PromptDelay) / PromptFadeIn, 0, 1)`

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| t, t_focus | float | ≥ 0 s | calculated | Game time now and when this focus began. It stops under Menu |
| PromptDelay | float | default 0.5 s; safe 0–1.5 | data file | Lets the head turn read first. Accessibility may set 0 |
| PromptFadeIn | float | default 0.2 s; safe 0.05–0.5 | data file | Fade-in time |
| PromptFadeOut | float | default 0.15 s; safe 0.05–0.5 | data file | On focus loss, alpha falls linearly at 1 / PromptFadeOut per second |

**Output Range:** 0–1.
**Example:** focus begins at t = 10.0 s. The prompt starts at 10.5 and is full at
10.7. If focus is lost at 10.6 (alpha 0.5), the prompt is gone at 10.675.

**8. The ApproachTimeout formula is defined as:**

`ApproachTimeout = d_mark / WalkSpeed + 180 / TurnRate + ApproachGrace`

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| d_mark | float | 0–UseRadius × ReleaseScale cm | calculated | Distance to the stand mark at the press |
| ApproachGrace | float | default 0.5 s; safe 0.2–1.5 | data file | Slack for starting, stopping and sliding |

**Output Range:** about 1.3–3.1 s with the defaults.
**Example:** d_mark = 100 cm gives 0.91 + 0.75 + 0.5 = 2.16 s.

**9. The MinClearWidth formula is defined as:**

`MinClearWidth = 2 × CapsuleRadius + ClearanceMargin`

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| CapsuleRadius | float | default 28 cm; safe 22–35 | data file (per character) | Her collision radius |
| ClearanceMargin | float | default 10 cm; safe 5–20 | data file | So she never scrapes both sides |

**Output Range:** 49–90 cm; default 66 cm.
**Example:** the gap between the bath and the basin must be at least
2 × 28 + 10 = 66 cm. An interior door of about 80 cm passes.

## Edge Cases

**Walking**

- **If a frame hitch gives dt over 0.1 s**: Formulas 2 and 3 and the approach
  timer use 0.1.
- **If she walks into a person or the pet**: she stops head-on and slides past
  at an angle. She never pushes them.
- **If the pet or a person stands in a doorway she needs**: she cannot pass until
  they move. Ambient NPC Behaviour never parks anyone in a keep-clear volume
  (provisional contract).
- **If the POV character has no movement row**: the mother's row is used, and
  one error is logged.

**Focus**

- **If she stands within 15 cm of a use point**: θ is taken as 0, so an unstable
  angle never loses the target.
- **If two candidates tie exactly**: the current focus wins. Failing that, the
  nearer one wins, and then the lower id in ordinal order.
- **If a moving target (the pet) leaves the Keep zone**: the focus is lost, the
  look-at clears, and the prompt fades out.
- **If AvailableIf turns false while a row is focused**: the focus drops on the
  frame of the notification, and the prompt fades out.
- **If AvailableIf names an undeclared key**: Game State's rule applies (it reads
  the default and logs an error). The row still loads.
- **If the look point is behind glass**: the line is blocked, so the row is never
  offered through a window.
- **If an Act clip is longer than `MaxActLength`**: the row loads, the clip plays
  in full, and one error is logged at load.
- **If a row has no stand mark**: the interaction starts where she stands.

**Using**

- **If Use is pressed again while Approaching or Acting**: it is ignored.
- **If the stand mark is blocked** (the pet sits on it): the approach times out
  (Formula 8). She is Free, nothing is reported, and one warning is logged.
- **If Small-Hands returns to Explore without reporting**: Cancelled fires, one
  warning is logged, and she is Free. A second report is ignored, with one
  warning.
- **If Game State drops a write in the Outcome**: Done has still fired, Game
  State logs the drop, and the beat may not end (caught by Criterion 12).
- **If Watch arrives mid-Act**: the clip is cut, Cancelled fires, and the Outcome
  is not applied. **Mid-approach:** the approach is abandoned, and nothing is
  reported.
- **If Move is held as an Act ends**: she walks off on the next frame.
- **If Explore begins while she is seated**: she stays Seated.

**Prologue**

- **If the player goes to the bathroom before the tea and the pet**: the taps are
  not available. Nothing is offered there, and nothing explains why.
- **If the player never gives the food**: `pro.food` never ends, and nothing
  nudges her (Chapter & Scene Flow rule 12).
- **If the player tries to sit before the bath runs**: the edge is not
  available.

## Dependencies

**Upstream (Exploration & Interaction depends on):**

| System | Hard / Soft | What it needs |
|--------|-------------|---------------|
| Input | Hard | Move, Use *pressed*, the Explore mode and mode changes, `ActiveDevice` |
| Camera | Hard | ControlYaw every frame; ViewCut |
| Game State & Flags | Hard | AvailableIf tests and change notifications. **Missing from the index** |
| Chapter & Scene Flow | Hard | The POV character at the start marker; an intake that applies beat outcomes (Game State rule 6). **Missing from the index** |
| Character Performance | Soft | The Focus look-at target, Act clip playback, and idle and seated bodies. Without it, focus works with no head turn. **Missing from the index** (Character Performance flags this too) |

Below the game's systems, it needs a walking character with collision and
sweeps, plus level content: interactables, stand marks, keep-clear volumes,
blocking surfaces, and gaps at least `MinClearWidth` wide. Whether the
character uses the engine's character movement or the 5.8 Mover plugin goes to
an ADR (Open Questions 5).

**Downstream:** none of these has a GDD yet, so every contract below is
**provisional**.

| System | Hard / Soft | What it needs |
|--------|-------------|---------------|
| Small-Hands Interactions | Hard | `InteractionStarted` for Verbs; the report call (completed or cancelled) |
| Ambient NPC Behaviour | Hard | Focus changes and the three events, with About |
| Scripted Sequences | Soft | That Exploration lets go of her body on Watch and picks up cleanly on Explore |
| Audio | Soft | The three events and her locomotion speed |

**Bidirectional check against `systems-index.md`:**

- **Present:** Input, Camera upstream; Small-Hands, Ambient NPC, Scripted
  Sequences, Audio downstream.
- **Missing:** Exploration → Game State & Flags (Hard); Exploration → Chapter &
  Scene Flow (Hard); Exploration → Character Performance (Soft). No layer
  changes.
- **Over-stated:** Scripted Sequences → Exploration is Hard in the index. Under
  this design it is Soft, because it works through Input's modes.

## Visual/Audio Requirements

- **Locomotion per playable character** (Character Performance authors it):
  idle, start, walk, stop, and turns on the spot of 90° and 180°, matched to her
  WalkSpeed, StartTime, StopTime and TurnRate so the feet never slide. The
  mother's walk is tired, not ill; the droop belongs to 21:52.
- **Act clips:** the bath taps (about 2.5 s); the sit on the bath edge, ending
  with the phone in her left hand in the stroke's start pose; a stand-up clip
  for every sitting Act.
- **Look points** where a person would look: the man's face, the kettle's
  handle, the bowl's rim.
- **Audio:** footsteps per surface (wet pavement, vinyl, tile) and Act sounds
  (taps, running water) from notifies. The prompt and Use on nothing are silent.

## Game Feel

- **The weight of a long shift.** She takes 0.4 s to reach full pace. There is no
  run, and she turns on the spot rather than wheeling.
- **She stops where the player means**: within 14 cm, so she stops at the counter
  and does not overshoot it.
- **The head notices first.** Her eyes find the kettle in about 0.17 s. The
  prompt follows at 0.5 s, for a player who has not already seen her look.
- **Use answers on the frame of the press.** Nothing waits for the prompt.
- **Nothing is a test.** There is no failure, no timer and no nagging prompt.

## UI Requirements

The interaction prompt is this system's only UI.

- **Content:** the Use glyph for `ActiveDevice` (E, or the gamepad's bottom face
  button) and the row's label ("Make tea"). No box, icon, progress ring, or
  outline on the object.
- **Placement:** projected from the look point, a little above and right of it,
  inside a 5% safe margin; off-screen points pin to the nearest margin edge.
- **Look:** small, soft and light, with a faint shadow. Text is at least 24 px
  tall at 1080p. Palette and type come from the art bible.
- **Visibility:** shown only in Free with a focus, at PromptAlpha (Formula 7).
  Hidden at once when Explore ends, and hidden under Menu.
- **Later (Alpha):** an Accessibility option for an always-on prompt
  (PromptDelay 0) and larger text.

> **📌 UX Flag — Exploration & Interaction**: The world-anchored prompt needs a
> UX spec (placement in the Tight profile, legibility in dark scenes, localised
> length, gamepad glyphs). Run the UX design pass and add it to
> `design/ux/interaction-patterns.md` before it is built.

## Cross-References

| Referenced document | What this GDD uses | Status |
|---------------------|-------------------|--------|
| `design/gdd/input.md` | Move, Use *pressed*, modes, rule 5, Formula 3 dead zone, `ActiveDevice` | In Design |
| `design/gdd/camera.md` | ControlYaw, ViewCut (rule 10), rule 4, Tight profile | Designed — pending review |
| `design/gdd/character-performance.md` | Look-at priority 3, head and eye timing (Formula 5), clip rules, rule 11 | Designed — pending review |
| `design/gdd/chapter-and-scene-flow.md` | Play beats, rules 5 and 12, the prologue beat table, the cut into the flat | Designed — pending review |
| `design/gdd/game-state-and-flags.md` | Writer rule 6, change sets, `scene` keys, condition tests | Designed — pending review |
| `design/gdd/game-concept.md`; vault `characters/Rhea.md` | Pillars, anti-pillars; the mother is an A&E nurse | Approved; Canon |
| `docs/engine-reference/unreal/modules/physics.md` | Character movement, sweeps; Mover/ChaosMover Experimental in 5.8 | Verified 2026-10-17 |

## Acceptance Criteria

Automated tests live in `Source/LastSeenWell/Private/Tests/Exploration/`. They
inject Move, Use and ViewCut, and use an injected clock.

1. [Auto] **GIVEN** Explore, Free, the mother's row **WHEN** Move = (0, 1) is
   injected at 60 fps with Δ = 0 **THEN** speed is 110 ± 0.5 cm/s after 0.4 s.
   It is 0 at 0.25 s after Move returns to zero, having covered 13.75 ± 1 cm.
   (Rules 1–2; Formulas 1–2)
2. [Auto] **GIVEN** full speed forward **WHEN** Move reverses **THEN** speed stays
   0 until |Δ| < 90°, and yaw changes by at most 4° per frame at 60 fps. (Rule 2;
   Formulas 1, 3)
3. [Auto] **GIVEN** Free, standing **WHEN** Look adds 90° of yaw **THEN** her
   facing and her focus are unchanged. (Rule 3)
4. [Auto] **GIVEN** Move held at (0, 1) **WHEN** ViewCut fires with ControlYaw
   turned 90° **THEN** her world direction holds until Move turns more than 30°
   or is released. After that it follows ControlYaw. (Rule 4; Formula 4)
5. [Auto] **GIVEN** a test level with a 25 cm drop, a 15 cm kerb and a capsule
   NPC **WHEN** she walks into each **THEN** she stops at the drop, steps up the
   kerb, and never moves the NPC. (Rule 5)
6. [Manual] **GIVEN** the prologue's BusStop and Flat **WHEN** a tester walks
   every path the beats need **THEN** she never snags, and every gap is at least
   66 cm. Screenshots go to `production/qa/evidence/`. (Rule 5; Formula 9)
7. [Auto] **GIVEN** Explore while walking **WHEN** the mode becomes Watch **THEN**
   on that frame speed is 0, focus and look-at are clear, and prompt alpha is 0.
   (Rules 6, 15)
8. [Auto] **GIVEN** a row with no About **WHEN** the data loads **THEN** the row is
   absent, and exactly one error names it. (Rule 7)
9. [Auto] **GIVEN** the kettle (d 60, θ 10°) and the bowl (d 90, θ 35°) **WHEN**
   focus is evaluated **THEN** the kettle wins with 0.68 ± 0.01. A row whose
   AvailableIf is false, or one behind a glass test wall, is never focused.
   (Rule 8; Formula 5)
10. [Auto] **GIVEN** the kettle focused at 0.42 **WHEN** the bowl scores 0.50,
    then 0.58 **THEN** the kettle stays at 0.50 and loses focus at 0.58. At d =
    130 cm it is kept; at 140 cm it is lost. (Formula 6)
11. [Auto] **GIVEN** a new focus at t = 10.0 s **THEN** PromptAlpha is 0 at 10.49,
    0.5 at 10.6 and 1 at 10.7. The Focus look-at target is set on the frame of
    acquisition. (Rule 9; Formula 7)
12. [Auto] **GIVEN** each prologue row and a Game State fixture **WHEN** its
    interaction completes **THEN** Chapter & Scene Flow receives its Outcome,
    and Game State holds the fact. Exploration made no direct write, and the row
    is no longer offered. (Rules 13–14)
13. [Auto] **GIVEN** Free with no focus **WHEN** Use is pressed **THEN** no event
    fires, no clip plays, and no sound is requested. (Rule 10)
14. [Auto] **GIVEN** a focus whose mark is 100 cm away **WHEN** Use is pressed
    **THEN** she reaches the mark, and Started fires. If Move is injected during
    the approach, she is Free and no event fires. If the mark is blocked, she is
    Free after 2.16 ± 0.05 s, with one warning. (Rule 10; Formula 8)
15. [Auto] **GIVEN** a 2.5 s Act **WHEN** it plays **THEN** Move and Use are
    ignored, Look still turns the camera, and Done fires once at 2.5 s. A sitting
    Act leaves her Seated. Move returns her to Free after the stand-up clip.
    (Rule 11)
16. [Auto] **GIVEN** a Verb row **WHEN** Use is pressed on the mark **THEN**
    Started carries the verb id. *Completed* gives one Done. *Cancelled* gives
    one Cancelled and no Outcome, and the row is still offered. A second report
    is ignored. (Rules 12–13)
17. [Auto] **GIVEN** an Act playing **WHEN** Watch is requested **THEN** Cancelled
    fires once, and no Outcome is applied. **WHEN** Menu opens instead **THEN**
    the clip and timers freeze, and resume on close. (Rule 15)
18. [Auto] **GIVEN** `pro.bath` with the bath running **WHEN** the bath-edge Act
    completes **THEN** `scene.Prologue.SatOnBathEdge` is true, `pro.bath` ends,
    and the mode is Watch on the frame the Outcome is applied. (Rule 14)
19. [Manual] **GIVEN** the playable evening, on keyboard and then on gamepad
    **WHEN** a tester plays it through **THEN** every interaction is found by
    walking towards it, the head turns before the prompt, the glyph matches the
    device, and the stroke starts as she sits. A screenshot of each prompt goes
    to `production/qa/evidence/`. (Rules 8–9; UI Requirements)
20. [Manual] **GIVEN** five first-time players **WHEN** they play the evening
    **THEN** at least four call her "tired" or "slow" unprompted, and none tries
    to run. (Game Feel)

## Open Questions

| # | Question | Owner | Resolve by |
|---|----------|-------|------------|
| 1 | **MAJOR — confirmed 2026-11-08 (user accepted the pick):** the prompt is a small glyph and verb anchored to the object, 0.5 s after the head turn. The alternative is no key prompt, with the head turn as the only cue: purer Small Hands, but players may miss the bowl. | user / ux-designer | The UX design pass for the prompt |
| 2 | **MAJOR — confirmed 2026-11-08 (user accepted the pick):** sitting on the bath edge is the player's last act. It is an Act whose Outcome ends `pro.bath`, and the stroke starts as she sits. The alternative: turning the taps ends the beat, and the sit is authored into the stroke. The pick follows Pillar 4's test (an interactive beat over a cutscene). It needs Chapter & Scene Flow's `pro.bath` exit to become `scene.Prologue.SatOnBathEdge`. | user / game-designer | Before the prologue data is authored |
| 3 | **MAJOR — confirmed 2026-11-08 (user accepted the pick):** she enters the flat under the curtain cut, placed in the hall with the door shut behind her. The alternative is a door interaction, which needs a corridor set (an exterior the concept defers) and a door that remembers being open. | user / level-designer | Before the Flat blockout |
| 4 | **MAJOR — confirmed 2026-11-08 (user accepted the pick):** giving the food is a Small-Hands verb, `give`: she holds out the bag in Hands mode, in the hands shot Character Performance rule 1 asks for. The alternative is a scripted sequence inside the beat, in Watch, which spends the loss of control that 21:52 depends on. | user / Small-Hands designer | Small-Hands Interactions GDD |
| 5 | Character movement: the engine's character movement or the 5.8 Mover/ChaosMover plugins (Experimental) → becomes an ADR. | technical-director | The architecture pass |
| 6 | How interactables are authored (a placed marker with a data row, or a component) and how AvailableIf is stored → becomes an ADR. | lead-programmer | The architecture pass |
| 7 | Can the tea verb let her leave the kettle while it boils, using `KettleOn` and a second *Pour* row? | Small-Hands designer | Small-Hands Interactions GDD |
| 8 | What is the pet? The vault does not say. Its size sets the bowl's look point and the keep-clear volumes. | user / narrative-director | Before the Flat blockout |
| 9 | NOT SOURCEABLE — locomotion animation matched to WalkSpeed is not covered by `modules/physics.md`; settle it in Character Performance's ADR. | technical-director | The architecture pass |
| 10 | Chapter & Scene Flow's placeholder keys (`pro.food_given`…) should become `scene.Prologue.FoodGiven`…. Its rule 5 has Exploration write facts; Game State rule 6 (followed here) has Chapter & Scene Flow apply them. | game-designer | Design review of chapter-and-scene-flow |
