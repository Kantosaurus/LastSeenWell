# Ambient NPC Behaviour

> **Status**: Designed — pending /design-review
> **Author**: user + Claude (game-designer)
> **Last Updated**: 2026-11-08
> **Last Verified**: 2026-11-08
> **Implements Pillar**: Small Hands

## Summary

Ambient NPC Behaviour is how people and animals share a space with the POV
character without being in a conversation. In the MVP that means two performers in
the prologue evening: the man at the bus stop and the mother's cat. They sit still,
notice her, answer her attention with a look, and react when she is kind to them,
with no reward, no meter and nothing that can fail.

> **Quick reference** — Layer: `Feature` · Priority: `MVP` · Key deps: `Exploration & Interaction, Character Performance, Small-Hands Interactions (provisional), Chapter & Scene Flow`

## Overview

Some of the people and animals in a scene are not there to talk. This system
gives them a quiet life of their own while the player walks. The man on the bench
at the bus stop sits hunched and still. He looks up when she comes near, and holds
her eye when she turns to him, then looks at the food in her hand without asking
for it. When she gives it, he takes it in both hands, looks at her and nods once.
He says nothing. In the flat, the cat gets down from its chair and comes to meet
her at the door, waits by its bowl once the kettle goes on, and eats when she
feeds it. When she runs the bath it is curled up in the kitchen, and it is not
there when she falls. None of this is scored or remembered. The reactions exist
so the player feels that her kindness and her attention landed on someone. They
also keep the evening from feeling empty before it ends with the glass showing
nobody else.

## Detailed Design

### Core Rules

**Who is ambient**

1. **An ambient performer shares a Play beat without being in a conversation.**
   The MVP has two: the **man at the bus stop**, a background person (Character
   Performance Rule 1), and the **cat** in the mother's flat. Each has a row in
   the Ambient data file holding:
   - **id** and **About**: the same About string Exploration & Interaction's
     rows use (`the man at the bus stop`, `the pet`);
   - **location** and **tier** (always Background in the MVP);
   - **spots**: authored positions with a facing: a home spot, rest spots, and
     for the cat a bowl-wait spot and a bowl spot;
   - **NoGo zones**: volumes this performer never enters;
   - a **Glance row** for each state that glances (Formula 1);
   - its **clip set**, which must fit Formula 5.

   An animal loads at Background tier and counts in Character Performance
   Formula 1 as one background performer (Formula 4).
2. **Ambient performers never gate, fail or reward.** No ambient behaviour
   writes to Game State, ends a beat, starts a Choice, or changes whether an
   interactable is offered. Nothing counts how often she was noticed or thanked.
   Their reactions answer her kindness and attention, and that is all they do
   (anti-pillars: no meters, no fail state).
3. **State comes from facts when a beat starts.** When a Play beat in its
   location starts, each performer's starting state is read from Game State:
   if `scene.Prologue.FoodGiven` is true, the man starts Settled with the food on
   his lap. If `scene.Prologue.PetFed` is true, the cat starts Resting. A restart
   never replays a wait for something already done. This system reads Game
   State and never writes it.

**Moving**

4. **Short walks only.** A walk goes from where the performer is to one authored
   spot in the same location, along a path no longer than `MaxWalkLength`
   (Formula 3), at one gait. There is no chasing, following, patrolling,
   wandering loop or crossing between levels. The man never walks in the MVP.
   The level must place every spot a performer can be sent to within
   `MaxWalkLength` of every spot it can be sent from. This is checked at load.
5. **Never in her way.** Exploration & Interaction's contract: an ambient
   performer never stops inside a **keep-clear volume** (doorways, every stand
   mark, every gap the beat needs at `MinClearWidth` 66 cm). A walk whose end
   point is inside one is not started. If her capsule blocks a walk, the
   performer sits where it is (if that is outside every keep-clear volume) and
   waits up to `BlockedTimeout` (data file: default 3 s, safe 1–6). It then
   resumes if the way is clear, or walks back to the spot it left. She never
   pushes a performer, and a performer never pushes her.
6. **The bathroom is a NoGo zone for the cat for the whole prologue.** The cat
   is never in the bathroom or its doorway, in any beat.

**Noticing**

7. **Idle is still.** Performers follow Character Performance Rule 6. The man
   sits hunched on the bench, breathes and shifts his weight. The cat rests
   curled up or sits. Its only idle movement is an occasional ear flick inside
   the authored loop. Nobody looks around on a loop.
8. **A glance is a look and nothing more.** When Formula 1 holds, the performer
   sets a **Player** look-at target on her (Character Performance priority 5)
   for `GlanceHold` and then releases it. A glance never comes with a gesture:
   no wave, no held-out hand, no begging pose, no meow.
9. **Her attention is answered.** When Exploration & Interaction publishes a new
   focus whose About is this performer, the performer looks at her after
   `FocusReactDelay` (Formula 2). For the cat, that is a focus on the bowl,
   whose About is the pet. It holds the look while the focus lasts, up to
   `FocusHoldMax` (data file: default 4 s, safe 2–8). After that the man lowers
   his eyes to the food in her hand and the cat to its bowl (point of interest,
   priority 6). On focus loss, both return to idle.

**The man at the bus stop**

10. **He waits without asking.** From the start of `pro.food` he sits on the
    bench at his home spot (Idle). He glances under Rule 8 and answers her
    focus under Rule 9. Before the food he never reaches, speaks or stands.
11. **He takes the food in both hands, and his thanks are wordless.** The give
    verb belongs to Small-Hands Interactions (provisional). On the verb's
    **contact** frame, his reach clip meets her hands (Character Performance
    edge case: the giver's grip releases on the frame the receiver's closes).
    From that frame he is **Grateful**:
    - he holds the food in both hands on his lap;
    - he looks up at her face for `ThanksHold` (data file: default 1.6 s,
      safe 1–3);
    - he gives one small nod (one clip) and looks down at the food.

    He does not eat while she is there, does not speak and does not stand. If
    the player wants words, she starts them: the optional in-Play conversation
    is Dialogue & Choices' (its MVP moment 1). He never starts one.
12. **Afterwards he is Settled.** He sits with the food, and the Glance row for
    Settled applies (a longer cooldown: he has what he needs). This lasts until
    the beat ends.

**The cat in the flat**

13. **She is met at the door.** When `pro.home` starts, the cat is on its home
    spot, a kitchen chair that can see the hall. After `GreetDelay` (Formula 2)
    it gets down and walks to a point `StopDistance` (Formula 2b) short of where
    she stood when the walk began. It sits, looks up at her for `GreetHold`
    (data file: default 2.5 s, safe 1–4) and meows once. That is the only meow
    in the chapter. It does not follow her when she walks on.
14. **The kettle means food.** On **KettleOn** the cat turns its head to the
    kettle for `GlanceHold`. KettleOn comes from Small-Hands (provisional);
    without it, this system uses `InteractionStarted` for `pro.kettle`. If
    `PetFed` is false, after `KettleReactDelay` the cat walks to the bowl-wait
    spot and sits facing the room (**BowlWait**). There, the BowlWait Glance row
    applies: it watches her. It does not meow again, paw, or move closer. Its
    wait is something she can see, never a reminder that grows.
15. **It eats when it is fed.** When `PetFed` becomes true (the feed verb's
    fact), after `FeedReactDelay` the cat walks to the bowl spot, if it is not
    already next to the bowl, and eats for `EatDuration`. It then washes for
    `WashDuration` and walks to the nearest rest spot outside every NoGo zone,
    where it rests. While eating it answers the kettle and her focus with an
    ear flick only, and does not lift its head. During the feed verb itself the
    bowl is her prop, so the cat stays at the bowl-wait spot until the fact
    lands.
16. **At the stroke, the cat does nothing.** From the start of `pro.bath`, no new
    reaction starts: no glances, no walks except finishing a current eat,
    wash and return. When `pro.stroke` starts, the cat is in no shot, plays no
    sound (its audio stops on that frame), and is not in the black glass. The
    prologue ends with her face, the bath and nobody else (vault, Act I).

**Ownership and modes**

17. **Other systems outrank this one for the body.** Highest first:
    1. **Scripted Sequences**, for a performer in the sequence's cast;
    2. **Dialogue & Choices** (speaker look-at);
    3. **Small-Hands Interactions**, from the give verb's reach to contact;
    4. **this system**.

    In Watch, a performer not in the cast keeps its current loop and starts no
    new walk or glance. The Menu overlay pauses the world, which freezes every
    timer, walk and clip here. Ambient behaviour runs only while a Play beat in
    the performer's location is active.

**Later tiers, not built:** background people, such as passengers on a bus or a
corridor at the Night Desk. They get idle loops, pass-by walks on fixed authored
paths, glances under Formula 1, the same budget (Formulas 4–5), and no focus or
interactable of their own. Petting the cat is also not in the MVP. It would be a
second verb on the same animal, and the evening has its verbs.

### States and Transitions

**The man**

| State | Body | Look-at | Glances |
|-------|------|---------|---------|
| Idle | Seated idle loop | none, or a glance | Idle row |
| Attending | Seated idle | Player while focused (≤ FocusHoldMax), then the food | No |
| Receiving | Reach clip (Small-Hands owns from reach to contact) | Her hands | No |
| Grateful | Holds food; look up, one nod | Her face for ThanksHold, then the food | No |
| Settled | Seated, food on lap | none, or a glance | Settled row |

| From | To | Trigger |
|------|----|---------|
| (beat start) | Idle / Settled | Rule 3: FoodGiven false / true |
| Idle / Settled | Attending | Focus with About = the man |
| Attending | Idle / Settled | Focus lost |
| Attending | Receiving | Give verb starts its reach (Small-Hands, provisional) |
| Receiving | Attending | Give cancelled before contact |
| Receiving | Grateful | Contact frame (fallback: `InteractionDone` for `pro.give_food`) |
| Grateful | Settled | Nod clip ends |
| any | (owned) | Dialogue or Scripted takes him (Rule 17); he returns to his last state |

**The cat**

| State | Body | Reacts to |
|-------|------|-----------|
| Resting | Curled or sitting on a spot | Focus (look), KettleOn (head turn); walks only by Rules 13–15 |
| Greeting | Walk to her, sit, look up, one meow | Queues KettleOn and PetFed |
| BowlWait | Sits at the bowl-wait spot | Focus (look); BowlWait glances |
| Eating | Eat loop at the bowl | Ear flick only |
| Washing | Wash loop at the bowl | Ear flick only |
| Returning | Walk to the nearest rest spot | Nothing |
| Blocked | Sits on its path | Resumes or goes back after BlockedTimeout |

| From | To | Trigger |
|------|----|---------|
| (beat start) | Resting | Always; PetFed true also skips Greeting |
| Resting | Greeting | `pro.home` started ∧ ¬PetFed, after GreetDelay (once per chapter) |
| Resting / Greeting (after it ends) | BowlWait | KettleOn ∧ ¬PetFed, after KettleReactDelay |
| Resting / Greeting / BowlWait | Eating | PetFed, after FeedReactDelay and the walk |
| Eating | Washing | EatDuration elapsed |
| Washing | Returning → Resting | WashDuration elapsed |
| any walking state | Blocked | Her capsule blocks the path |
| any | (frozen loop) | `pro.bath` starts no new reaction; `pro.stroke` silences it |

### Interactions with Other Systems

| System | Reads from Ambient NPC | Gives to Ambient NPC | Interface owner |
|--------|------------------------|----------------------|-----------------|
| Exploration & Interaction | Keep-clear compliance (Rule 5) | Focus changes with About; `InteractionStarted/Done/Cancelled` (id, About, kind); her capsule position | Exploration (events, keep-clear volumes); Ambient (reactions) |
| Character Performance | Player and point-of-interest look-at targets; clip requests; Background tier per performer | Idle, blink, look-at, clip playback; LookReleaseTime | Character Performance (layers); Ambient (when) |
| Small-Hands Interactions (provisional) | — | Give verb reach / contact / cancel; KettleOn; the feed verb's end | Small-Hands |
| Game State & Flags | — (never written) | `FoodGiven`, `PetFed` at beat start and on change | Game State |
| Chapter & Scene Flow | — | Play beat start and end, with location; Sequence beat start | Chapter & Scene Flow |
| Dialogue & Choices | Who to return to after a conversation | Speaker look-at outranks this system | Dialogue |
| Scripted Sequences | Which performers are free (not cast) | Cast list; Watch | Scripted Sequences |
| Audio | Cat and man foley cues (Visual/Audio) | — | Audio (playback); Ambient (cue timing) |

## Formulas

Every value marked `data file` lives in the Ambient data file, never in code.

**1. The Glance formula is defined as:**

`Glance = (State ∈ GlanceStates) ∧ (d ≤ NoticeRadius) ∧ LineClear ∧ (t − t_last ≥ GlanceCooldown)`

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| State | enum | per performer | calculated | Only states with a Glance row can glance (man: Idle, Settled; cat: BowlWait) |
| d | float | 0–∞ cm | calculated | Horizontal distance from the performer's head to her capsule centre |
| NoticeRadius | float | man Idle 400, Settled 400, cat BowlWait 600 cm; safe 250–800 | data file (Glance row) | How near she must be to be noticed |
| LineClear | bool | — | calculated | Line from the performer's eyes to her head is unobstructed (walls, glass block it) |
| t, t_last | float | s | input (injected clock) | Now, and the end of the last glance or focus look |
| GlanceCooldown | float | man Idle 10 s, Settled 18 s, cat BowlWait 6 s; safe 4–30 | data file (Glance row) | Minimum quiet time between looks |
| GlanceHold | float | man 1.5 s, cat 2.0 s; safe 0.8–3 | data file (Glance row) | How long a glance holds before release |

**Output Range:** boolean. At most one glance per `GlanceCooldown + GlanceHold`
per performer; a 20 s wait with the man in Idle yields at most 2 glances.
**Example:** she steps off the bus 380 cm from the man at t = 0, with nothing
blocking. Glance is true, so he looks up from 0 to 1.5 s. At t = 6 she is 250 cm
away: 6 − 1.5 = 4.5 < 10, so there is no glance. At t = 11.5 the cooldown has
passed, so he glances again.

**2. The ReactionTime formula is defined as:**

`ReactAt = t_event + Delay(trigger)`

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| t_event | float | s | input | Time of the focus, KettleOn, PetFed or beat start |
| FocusReactDelay | float | default 0.3 s; safe 0.15–0.6 | data file | Focus → look at her |
| GreetDelay | float | default 2.0 s; safe 1–4 | data file | `pro.home` start → cat gets down |
| KettleReactDelay | float | default 1.0 s; safe 0.5–2 | data file | KettleOn → walk to the bowl-wait spot |
| FeedReactDelay | float | default 0.8 s; safe 0.3–1.5 | data file | PetFed → walk to the bowl |

**Output Range:** t_event + 0.15 s to t_event + 4 s.
**Example:** she switches the kettle on at t = 42.0, so the cat's head turns at
once and it starts its walk at 43.0. Her focus lands on the bowl at 50.0, so the
cat looks at her at 50.3.

**2b. The StopDistance formula is defined as:**

`StopDistance = HerCapsuleRadius + CatRadius + PersonalGap`

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| HerCapsuleRadius | float | default 28 cm; safe 22–35 | data file (Exploration & Interaction, per character) | Her collision radius |
| CatRadius | float | default 12 cm; safe 8–18 | data file | The cat's collision radius |
| PersonalGap | float | default 25 cm; safe 15–40 | data file | Space a cat leaves when it sits to look up |

**Output Range:** 45–93 cm; default 65 cm. This is less than `UseRadius`
(120 cm), so a greeting cat is close enough to be seen at her feet, and it is
never on her stand mark because Rule 5 forbids it.
**Example:** 28 + 12 + 25 = 65 cm. She stands in the hall. The cat stops 65 cm
from her capsule centre, which leaves a 25 cm gap between her edge and the
cat's.

**3. The WalkTime formula is defined as:**

`WalkTime = PathLength / WalkSpeed`, valid only if `PathLength ≤ MaxWalkLength`

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| PathLength | float | 0–MaxWalkLength cm | calculated | Length of the walk's path |
| WalkSpeed | float | cat default 55 cm/s; safe 40–80 | data file (per performer) | One unhurried gait |
| MaxWalkLength | float | cat default 800 cm, man 0; safe 400–1200 | data file (per performer) | The "short walk" ceiling (Rule 4) |

**Output Range:** 0 to 20 s at defaults (800 / 40 at the slowest safe speed).
**Example:** from the chair to the bowl-wait spot is 450 cm, so it takes
450 / 55 = 8.2 s. A spot at 900 cm fails the load check, because 900 > 800.

**4. The AmbientCost formula is defined as:**

`B_ambient = People_bg + Animals` (added to `B` in Character Performance Formula 1, each costing `BackgroundCost`)

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| People_bg | int | 0–6 | input (beat cast) | Ambient people loaded this beat |
| Animals | int | 0–2 | input (beat cast) | Animals loaded this beat |
| BackgroundCost | int | default 1; safe 1–2 | data file (Character Performance) | Cost per background performer |

**Output Range:** 0–8 background performers. The scene passes if Character
Performance Formula 1 is ≤ `SceneBudget` (12).
**Example:** in the flat, the mother is a hero and the cat is background:
4 + 1 = 5 ≤ 12, which passes. At the bus stop, the mother and the man score
4 + 1 = 5, which passes.

**5. The ClipBudget formula is defined as:**

`ClipCount(performer) ≤ ClipBudget(kind)`

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| ClipCount | int | 0–∞ | calculated (clip set) | Authored body clips in the performer's set; additive ear flicks count |
| ClipBudget | int | person default 6, animal default 12; safe 4–16 | data file | Scope ceiling for a solo developer |

**Output Range:** pass or fail at load. A failure is an editor validation error.
**Example:** the man has 2 seated idles, reach-and-take, holding idle and nod,
which is 5 ≤ 6. The cat has rest-curled, sit idle, get-down, walk, sit-down,
look-up meow, eat, wash, ear-flick and jump-up, which is 10 ≤ 12.

## Edge Cases

**The man**

- **If the player never gives the food**: he stays Idle and glances under
  Formula 1 for as long as she stays. `pro.food` never ends (Chapter & Scene Flow
  rule 12), and he never asks or gestures.
- **If the give is cancelled before contact**: he goes from Receiving back to
  Attending, then to Idle on focus loss. Nothing is written.
- **If a cancel arrives after contact**: this system ignores it. He keeps the
  food and stays Grateful. Small-Hands owns whether a give can be cancelled
  after contact.
- **If Small-Hands sends no contact event**: Grateful starts on
  `InteractionDone` for `pro.give_food`, and one warning is logged.
- **If the beat ends (cut to the flat) before the nod ends**: the reaction is cut
  with the location. Nothing carries over.
- **If she starts the Dialogue conversation**: Dialogue's speaker look-at
  outranks his. When it ends, he returns to Settled.
- **If she stands behind him (past HeadMax + EyeMax)**: Character Performance
  releases the look. He never turns his body on the bench.

**The cat**

- **If the greet point is inside a keep-clear volume or a NoGo zone**: the cat
  stops at the last point on its path outside both. If that point is under
  40 cm from its start, it stays on its spot and only looks up.
- **If she keeps walking during the greeting**: the cat stops at the point it
  computed when the walk began, sits, and looks at her where she now is.
- **If KettleOn or PetFed arrives during Greeting**: the greeting finishes,
  then the most recent queued trigger runs. PetFed beats KettleOn.
- **If KettleOn fires a second time (a second pour row)**: the cat gives an ear
  flick only.
- **If PetFed is set while the cat is walking to the bowl-wait spot**: it goes
  on to the bowl spot and eats.
- **If she feeds the cat before the kettle**: Rule 15 runs from wherever it is.
  The kettle later gets an ear flick.
- **If her capsule blocks the cat for longer than BlockedTimeout**: the cat walks
  back to the spot it left. It retries the same reaction once when she moves
  more than 100 cm away.
- **If a spot fails the MaxWalkLength load check**: the level fails validation
  in the editor. At runtime a walk that is too long is never started, and one
  error is logged.
- **If PetFed is true when `pro.home` starts**: the cat starts Resting. There is
  no greeting and no bowl-wait.
- **If `pro.stroke` starts while the cat is eating or walking**: its sounds stop
  on that frame. It finishes in silence, out of shot.

**Both**

- **If a focus names an About with no loaded performer**: nothing reacts, and
  one warning is logged.
- **If the Menu overlay opens**: every timer, walk and clip freezes, and resumes
  exactly on Resume.
- **If a frame hitch gives dt over 0.1 s**: timers use 0.1, as in Exploration &
  Interaction.
- **If a performer's clip set exceeds ClipBudget**: it fails validation at load,
  and the extra clips are not removed silently.

## Dependencies

**Upstream (Ambient NPC Behaviour depends on):**

| System | Hard/Soft | Needs | Status |
|--------|-----------|-------|--------|
| Exploration & Interaction | Hard | Focus changes with About, the three interaction events, keep-clear volumes, her position | Designed |
| Character Performance | Hard | Background tier, idle, blink, look-at priorities 5–6, clip playback, prop hand-over | Designed |
| Small-Hands Interactions | Hard | Give reach, contact and cancel; KettleOn; the feed fact | **Provisional**: being designed in parallel |
| Chapter & Scene Flow | Hard | Play and Sequence beat start and end, with location | Designed |
| Game State & Flags | Soft | Reads `FoodGiven` and `PetFed` (Rule 3) | Designed |
| Dialogue & Choices | Soft | Speaker look-at precedence; conversation end | Designed |
| Scripted Sequences | Soft | Cast list (who it owns) | Not designed |

**Downstream (depend on Ambient NPC Behaviour):**

| System | Hard/Soft | Needs |
|--------|-----------|-------|
| Exploration & Interaction | Hard (its keep-clear contract) | Performers never parked in keep-clear volumes |
| Scripted Sequences | Soft | The cat absent and silent at the stroke |
| Audio | Soft | Foley cue timing |

**Bidirectional check against the systems index.** The index lists Exploration
& Interaction and Character Performance, both present. It is missing three edges:
Ambient → **Small-Hands Interactions** (the give, KettleOn and the feed fact),
Ambient → **Chapter & Scene Flow** (beat lifecycle), and Ambient → **Game State &
Flags** (read-only). Audio's row should also list Ambient NPC Behaviour for the
cat's and the man's cues. Exploration & Interaction and Character Performance
already list this system as a dependent. Dialogue lists it as a provisional
starter of Ambient conversations. In the MVP this system starts none.

## Visual/Audio Requirements

**The man.** He is a background person: never closer than a mid shot, with his
face lit by the shelter's strip light (the one practical source), and no face
acting beyond blink and look-at. The food changing hands is a hands shot (Pillar
4; Character Performance Rule 1). His clothes are worn but not costume-poor, and
nothing on him invites pity: no sign and no cup. Sound: a cloth rustle on the
reach, the bag in his hands, one breath out on the nod. No voice.

**The cat.** It is an ordinary short-haired domestic cat. The colour is for the
art-director, and it must read in the flat's cold green-white light. It is never
framed in close-up, so it needs no strand groom. How the fur is built is an open
question for the technical-artist. Motion is unhurried: no zoomies, no comic
beats. Sound: soft footfalls on tile, one meow at the greeting, eating and
lapping at the bowl, a quiet thump on the jump down. All of it stops when
`pro.stroke` starts.

**Restraint (art-director).** No reaction shows a sparkle, a heart, a sound sting
or any music cue. The kindness is seen in hands and eyes only.

## Game Feel

- **Noticed, not rewarded.** The man's glance arrives a beat after she nears
  (FocusReactDelay 0.3 s) and lets go before it becomes a stare. Being seen
  should feel slightly exposing, not like a quest marker.
- **The cat has its own mind.** It comes to her once and does not follow. Its
  wait at the bowl is patient and does not escalate. Playtest question: "did the
  cat feel like it lived there?"
- **Nothing snaps.** Every look is acquired by Character Performance Formulas
  4–5, and every walk starts from a sit with a get-up clip.
- **The silence at the end lands.** A player who fed the cat minutes earlier
  should notice, in the bathroom, that no one comes.

## UI Requirements

None. This system shows no prompt, icon, outline or text. Exploration &
Interaction owns the Give and Feed prompts.

## Cross-References

| Referenced document | What this GDD uses | Status |
|---------------------|--------------------|--------|
| `design/gdd/exploration-and-interaction.md` | Rules 5, 7–9, 13; prologue table; UseRadius 120 cm; MinClearWidth 66 cm; CapsuleRadius 28 cm; keep-clear contract | Designed |
| `design/gdd/character-performance.md` | Rules 1, 3, 6, 8–9; Formula 1; prop hand-over edge case; Open Questions 2 and 7 | Designed |
| `design/gdd/chapter-and-scene-flow.md` | Prologue beats `pro.food`, `pro.home`, `pro.bath`, `pro.stroke`; rules 4, 5, 12 | Designed |
| `design/gdd/game-state-and-flags.md` | `scene.Prologue.*` keys, read-only | Designed |
| `design/gdd/dialogue-and-choices.md` | Rule 3; MVP moment 1 (the man, optional, after the food) | Designed |
| `design/gdd/small-hands-interactions.md` | `give`, `make_tea` (KettleOn), `feed` | Provisional (parallel) |
| `design/gdd/camera.md` | Acceptance 8: the pet never moves the camera | Designed |
| `design/gdd/game-concept.md` | Pillars, anti-pillars, Black Glass, MVP | Approved |
| Vault `narrative/Act I - The Inciting Incident.md` | "her face, the bath, and nobody else" | Vault canon |
| `docs/engine-reference/unreal/modules/navigation.md`, `animation.md` | Read for Open Questions 6 and 7 only | Reference |

## Acceptance Criteria

Automated tests live in `Source/LastSeenWell/Private/Tests/AmbientNPC/`. They
inject events and the clock, use no device, and use fixture data rows.

1. [Auto] **Rule 1 — GIVEN** the prologue Ambient data **WHEN** it loads **THEN**
   exactly two performers exist, with About `the man at the bus stop` and `the
   pet`, both Background tier. A row missing About fails validation.
2. [Auto] **Rule 2 — GIVEN** a full scripted run of the prologue evening
   **WHEN** every ambient reaction has fired **THEN** this system has made 0
   Game State writes and started 0 conversations. Every interactable's
   availability is the same as in a run with ambient behaviour disabled.
3. [Auto] **Rule 3 — GIVEN** `FoodGiven = true` before `pro.food` starts **WHEN**
   the beat starts **THEN** the man is Settled on frame 1. **GIVEN**
   `PetFed = true` before `pro.home` **THEN** the cat is Resting and never
   enters Greeting or BowlWait.
4. [Auto] **Rule 4 / Formula 3 — GIVEN** a spot at path length 900 cm from the
   cat's home spot **WHEN** the level validates **THEN** it fails with one
   error. **GIVEN** a 450 cm walk at 55 cm/s **THEN** it takes 8.2 s ± 0.1.
   The man makes 0 walks in any run.
5. [Auto] **Rule 5 — GIVEN** a greet point inside a keep-clear volume **WHEN**
   the cat greets **THEN** it stops outside the volume, and in 1,000 randomised
   prologue runs (seeded) no performer is ever stationary inside a keep-clear
   volume for more than 0 frames.
6. [Auto] **Rule 5 — GIVEN** her capsule blocking the cat's path **WHEN** 3 s pass
   with no change **THEN** the cat walks back to the spot it left. It never
   overlaps her capsule.
7. [Auto] **Rule 6 — GIVEN** any prologue run **WHEN** the cat's position is
   sampled every frame **THEN** it is never inside the bathroom NoGo zone.
8. [Manual] **Rule 7 — GIVEN** both performers idle for 60 s **WHEN** watched in
   the follow view **THEN** neither looks around on a loop or fidgets. Retain a
   screenshot of each in `production/qa/evidence/`.
9. [Auto] **Rule 8 / Formula 1 — GIVEN** the man Idle and she at 380 cm with a
   clear line at t = 0 **WHEN** time advances **THEN** a Player look-at target
   is set over 0–1.5 s, there is none at t = 6, and the next is set at t = 11.5.
   At d = 410 cm no glance fires. No glance plays a gesture clip.
10. [Auto] **Rule 9 / Formula 2 — GIVEN** focus on `pro.give_food` at t = 0
    **WHEN** it holds for 6 s **THEN** the man's Player target is set at 0.3 s and
    replaced by the food point of interest at 4.3 s. **GIVEN** focus on
    `pro.pet_bowl` **THEN** the cat looks at her at 0.3 s.
11. [Auto] **Rules 10–11 — GIVEN** the give verb's contact at t = 0 **WHEN** it
    fires **THEN** the man's state is Grateful on that frame, his look-at is on
    her face from 0 to 1.6 s, the nod clip plays exactly once, and no line is
    sent to Dialogue.
12. [Manual] **Rule 11 — GIVEN** the bus stop **WHEN** the food changes hands
    **THEN** the giver's grip releases on the frame his closes. Retain a
    screenshot of the hands shot in `production/qa/evidence/`.
13. [Auto] **Rule 12 — GIVEN** the man Settled **WHEN** she stays within 400 cm
    for 35 s **THEN** at most 2 glances fire (hold 1.5 s plus cooldown 18 s,
    so they start at 0 and 19.5 s).
14. [Auto] **Rule 13 / Formula 2b — GIVEN** `pro.home` starts with
    `PetFed = false` **WHEN** 2.0 s pass **THEN** the cat leaves its chair, stops
    65 cm ± 5 from where she stood when the walk began, and meows exactly once
    in the chapter.
15. [Auto] **Rule 14 — GIVEN** KettleOn at t = 0 with `PetFed = false` **WHEN**
    time advances **THEN** the cat's head targets the kettle at once, its walk
    starts at 1.0 s, and it reaches BowlWait. **GIVEN** no KettleOn event
    **THEN** `InteractionStarted(pro.kettle)` triggers the same. No meow plays
    in BowlWait.
16. [Auto] **Rule 15 — GIVEN** `PetFed` set at t = 0 with the cat in BowlWait
    **WHEN** time advances **THEN** it eats from 0.8 s for EatDuration, washes
    for WashDuration, then walks to a rest spot outside every NoGo zone. A
    KettleOn while it is eating produces an ear flick and no head lift.
17. [Auto] **Rule 16 — GIVEN** `pro.stroke` starts with the cat eating **WHEN**
    the sequence plays **THEN** the cat's audio is silent from that frame, it
    starts no glance or walk, and it is not in the sequence's cast.
18. [Manual] **Rule 16 — GIVEN** the stroke's floor shot **WHEN** the phone lands
    face up **THEN** the black glass shows her face, the bath and nobody else.
    No part of the cat is in any frame. Retain the screenshot.
19. [Auto] **Rule 17 — GIVEN** the man Settled **WHEN** Dialogue's conversation
    sets a Speaker target **THEN** his Player target is suppressed, and Settled
    resumes when it ends. **GIVEN** the Menu overlay for 10 s **THEN** every
    ambient timer is unchanged on Resume.
20. [Auto] **Formula 4 — GIVEN** the flat beat cast (mother hero, cat) **WHEN**
    Character Performance runs its check **THEN** ScenePoints = 5 and passes.
21. [Auto] **Formula 5 — GIVEN** a cat clip set of 13 **WHEN** it loads **THEN**
    validation fails. The shipped sets (man 5, cat 10) pass.
22. [Manual] **Experiential — GIVEN** five first-time playtesters **WHEN** asked
    after the prologue "who was in the flat with her?" **THEN** at least 3
    mention the cat unprompted, and none describes the man's reaction as a
    reward or a score.

## Open Questions

| # | Question | Owner | Resolve by |
|---|----------|-------|------------|
| 1 | MAJOR — confirmed 2026-11-08 (user accepted the pick): the pet is a **cat** (picked). It fits a nurse on shifts who lives alone, and it waits rather than needing walks. The alternative is a small dog, which would greet harder and need walks that suggest a second routine. Answers Exploration & Interaction Open Question 8 (CatRadius 12 cm sets the bowl's look point and keep-clear volumes). | User / narrative-director | Before the Flat blockout |
| 2 | MAJOR — confirmed 2026-11-08 (user accepted the pick): at the stroke **the cat does nothing**: out of every shot, silent, absent from the glass (picked), so "nobody else" stays literal. The alternative is that the cat appears in the bathroom doorway in the floor shot as the one witness. That is memorable, but it softens "nobody else" and risks sentiment. | User + art-director | Before the stroke sequence is cut |
| 3 | MAJOR — confirmed 2026-11-08 (user accepted the pick): the man's thanks are **wordless** (picked). Words are left to the optional conversation the player starts (Dialogue moment 1). The alternative is an Ambient thank-you line through Dialogue, which needs a voice or a subtitle before Voice exists. | User / narrative-director | Before the prologue evening build |
| 4 | Conflict: Chapter & Scene Flow ends `pro.food` and cuts on FoodGiven. That leaves no window for Dialogue's optional after-food conversation, and may cut the man's nod. Options: a per-beat exit dwell, or an exit on "food given ∧ she leaves the stop". | Chapter & Scene Flow designer | Before the prologue evening build |
| 5 | Conflict: Chapter & Scene Flow names the facts `pro.food_given` / `pro.pet_fed`. Exploration & Interaction and Game State name them `scene.Prologue.FoodGiven` / `PetFed`. This GDD uses the Game State form. | systems-designer | `/review-all-gdds` |
| 6 | How short walks are driven: nav mesh moves through an AI controller (navigation.md documents `MoveToLocation` and the move-completed event), or authored splines with root motion → becomes an ADR. | ai-programmer / technical-director | `/create-architecture` |
| 7 | NOT SOURCEABLE — quadruped rigs, retargeting a cat, and fur cost on an 8 GB GPU in 5.8 are not covered by `docs/engine-reference/unreal/modules/animation.md` (IK Rig is described for bipeds only). Source a cat asset and calibrate with `/perf-profile`. | technical-artist | Before the Flat blockout |
| 8 | Character Performance Formula 1 has no animal tier. This GDD counts animals as Background (Formula 4). Confirm, or add an AnimalCost. | Character Performance owner | `/review-all-gdds` |
| 9 | Small-Hands contract (provisional): the give verb's reach, contact and cancel events, KettleOn, and whether the feed verb's end is the PetFed write. | Small-Hands designer | Small-Hands Interactions GDD |
| 10 | Does the cat outlive the mother into Rhea's chapters? The vault has no pet. This is not designed and is not in the MVP. | narrative-director | Vertical Slice planning |
