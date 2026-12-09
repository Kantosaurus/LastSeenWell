# Scripted Sequences

> **Status**: Designed — pending /design-review
> **Author**: user + Claude (game-designer)
> **Last Updated**: 2026-11-08
> **Last Verified**: 2026-11-08
> **Implements Pillar**: Small Hands; Intertwined Fates

## Summary

Scripted Sequences plays the authored beats the player only watches: a Level
Sequence played to its end, a directed set piece such as the stroke at 21:52, or
an empty Hold under the curtain. It takes the player's control through Input's
Watch mode, moves the view only through Camera, and gives control back only in
the mode Chapter & Scene Flow names.

> **Quick reference** — Layer: `Feature` · Priority: `MVP` · Key deps: `Input, Camera, Chapter & Scene Flow, Character Performance, Reflections & Black Glass`

## Overview

Some moments are not the player's to perform: a mother texting her daughter from
the edge of a bath loses her right hand, then her balance. Scripted Sequences
plays those moments. A sequence is a plain timeline (she steps off the bus), a
directed set piece with stages and timings (the stroke), or an empty Hold that
keeps the player's hands off while the chapter changes behind the curtain. While
one plays, only Pause works. When it ends, it gives control back in the mode
Chapter & Scene Flow asked for, or keeps it so the curtain can fall over the last
shot. The first sequence is the stroke: the message types itself and slows, two
taps miss, the third sends, she slumps off the bath edge, and the phone's black
glass shows her face, the bath, and nobody else.

## Detailed Design

### Core Rules

1. **A sequence is an authored beat with data.** Each sequence has an id, a kind,
   its content, the shots and locations it may use, a declared maximum length
   (Formula 4) and its capture marks (Rule 15). There are three kinds:

   | Kind | Content | Ends when | MVP use |
   |------|---------|-----------|---------|
   | **Timeline** | One Level Sequence, played at rate 1 from its first frame | Its last frame has played; the last pose holds | `pro.bus`: off the bus after her A&E shift |
   | **Directed** | A director: ordered stages whose timings are the sequence's data. Stages may scrub or play Level Sequences, move props and request shots | Its last stage ends | `pro.stroke` |
   | **Hold** | Nothing | Chapter & Scene Flow releases it | Chapter openings, closings and cuts (Flow Rule 6) |

2. **Sequences are rare by design.** Pillar 4 prefers the interactive beat to the
   cutscene, so a sequence is used only where losing control is the meaning (the
   stroke), to stitch actions the player should not perform (off the bus), or to
   hold the curtain. The sit and the food stay interactive (Exploration Open
   Questions 2 and 4).
3. **Only Chapter & Scene Flow starts a sequence.** It starts one by id, with a
   return mode. One sequence plays at a time. An interaction never starts one;
   its Outcome ends a Play beat, and Flow starts the next Sequence beat
   (Exploration Rule 14).
4. **Start order, all on one frame:**
   1. Watch is requested, unless Watch is already the mode.
   2. The opening shot is requested with its transition (Rule 8). Hold has no
      opening shot.
   3. The content starts (the clips, the director's first stage), and the
      sequence clock is set to 0.

   Nothing on screen changes before Watch is in force, so a key pressed on the
   first frame does nothing.
5. **Watch for the whole sequence.** Only Pause is live (Input Rule 4). The
   sequence reads no input and shows no prompt, cursor or skip hint.
   *Retrofit:* `PrologueDirector` sets a UI-only input mode and focuses `SPhone`,
   and `SPhone` swallows every key except Escape. Both are removed, because
   Input's Watch does the same job for every sequence.
6. **One clock.** The sequence clock is unpaused world time since the sequence
   started. Sequencer playback, the director's stages, the phone overlay's
   animation and the phone's fall all read it. While the Menu overlay is open,
   the clock stops and every one of them freezes. On Resume they carry on from
   where they were, with no catch-up.
   *Retrofit:* `SPhone` advances on a Slate active timer with Slate's delta,
   which does not stop when the world pauses. It must be stepped by the
   sequence clock instead.
7. **Events keep their order.** A director makes at most one stage change per
   frame. An event that falls due during a hitch (a letter, a tap) fires on the
   next frame, never skipped. Late events fire one per frame until they catch
   up. A stage's overrun is not carried into the next stage. So a hitch makes a
   sequence longer, and never reorders or drops a beat of it.
8. **Shots go through Camera.** A sequence requests and releases shots by name,
   with Cut (the default) or Blend over a duration (Camera Rules 8–9). It never
   sets the view itself. A sequence may cut between the shots and locations
   listed on its beat (Flow Rule 7).
   *Retrofit:* `PrologueDirector`'s three `SetViewTarget` calls become shot
   requests. `-PrologueDebugCam` replaces the mirror shot with `DebugCamera` in
   non-shipping builds only.
9. **End order, all on one frame, when the content ends.**
   - **Return mode Explore, Hands, Typing or Choice:**
     1. Held poses are released (Character Performance: Held → Idle). The POV
        character stands at the sequence's authored end mark.
     2. The shot is released with the sequence's hand-back transition (Cut by
        default) and its re-seat yaw and pitch. If it names none, the follow
        camera re-seats behind her at `DefaultPitch`.
     3. The return mode is requested.
   - **Return mode Watch:** nothing is released and no mode is requested. The
     last shot, her last pose and the props stay exactly as they are, and the
     curtain falls over them. (No Watch → Watch request is ever made; Flow Open
     Question 8.)
   - Then `SequenceFinished(id)` is reported to Chapter & Scene Flow, exactly
     once.
10. **The return mode is Flow's to name.** Flow names it at start (Flow Rule 6).
    The valid modes are Explore, Hands, Typing, Choice and Watch. If none is
    named, Explore is used (Input's default). If Menu is named, or a mode that
    does not exist, Explore is used and one error is logged. Menu is an overlay,
    never a mode to return to.
11. **Hold is a sequence with no content.** At start, Hold does only Rule 4's
    first step. It has no clock-driven end and no declared length, so Flow puts
    no watchdog on it. It ends only when Flow releases it, and then Rule 9
    applies. Hold never touches the view, a pose or a prop, so the player never
    sees it.
12. **Abort stops a sequence where it is.** An abort comes from Flow's watchdog
    (Flow Formula 4), or from a new Start while a sequence is active. The
    content stops at its current frame, and the last frame holds. Rule 9's
    release and mode request apply. No `SequenceFinished` is reported, and one
    error is logged. If a new Start caused the abort, the new sequence then
    starts on the same frame.
13. **No skipping in the MVP.** Neither Watch nor the Menu overlay offers a skip.
    The stroke is about 35 s and plays once per run.
    *Later tier, not built (Vertical Slice):* *Skip scene* in the Menu overlay,
    only for a sequence this save has finished once. It aborts the sequence and
    jumps its props and poses to their end state. (Open Question 1.)
14. **Every timing is data.** Each sequence's timings live in its data. A value
    loaded outside its safe range is clamped into it, and one error is logged.
    *Retrofit:* the stroke's knobs are already editable properties on
    `PrologueDirector` in the level (quick spec rule 9). Other values are still
    hardcoded, and all of them move into the stroke's data (Formulas 1, 3 and 5):
    - in `PrologueDirector`: `DropDelay` 0.35 s and `FallTime` 0.45 s;
    - in `SPhone`: `DropTime` 0.4 s, the slip delete 0.5 s, the *Sent* label
      0.8 s, the slump settle 0.8 s, the dimming steps, the 7 s glass hold, and
      the jitter seed 2152.

    Where sequence data lives becomes an ADR (Open Question 3).
15. **Self-play test hooks, non-shipping builds only.**
    - A sequence declares **capture marks**: a stage and a condition, with a
      screenshot name. When the hooks are on, each mark is taken at most once,
      into `Saved/Screenshots`.
    - `-PrologueAutoPlay` turns the hooks on. A run starts at `pro.stroke`
      through Flow's development start, with Flow's test fixture for the earlier
      facts. Flow quits after the end of the running order (Flow's retrofit).
    - `Scripts/ue.sh play` runs this offscreen at 1920×1080.
    - Shipping builds ignore every switch.

    The stroke's marks are the ones built today: `01_open`, `02_halfway`,
    `03_ill`, `04_mistap`, `05_sent`, `05b_slump`, `05c_floor` and `06_glass`.
    `07_title` moves to Flow with the card. Evidence for a story is copied to
    `production/qa/evidence/`.

**The stroke (`pro.stroke`), the first Directed sequence**

The stroke starts on the frame her sit on the bath edge ends `pro.bath`. The
location and POV do not change, so there is no curtain (Flow Rule 7). Its return
mode is Watch. It ends when the Glass stage ends, and Flow's curtain and the card
*The seventh month.* follow. The opening shot is the mirror shot, reached by a
**Blend over `OpeningBlend` (2.0 s)** from the follow camera. Camera turns the
blend into a cut if the path is blocked (Open Question 2). Nobody else is in the
bathroom: the mirror never hides anyone (Reflections Rule 8), so the pet is
staged out of the bathroom during `pro.bath`.

| Stage | Starts | What happens | Ends after |
|-------|--------|--------------|------------|
| Typing | Sequence start | `StartDelay` (2.0 s) still, looking at the mirror, while the blend plays. Then one character every `KeyInterval` (Formula 1). Each "…" adds `EllipsisPause`. `SlipCount` times, a neighbouring wrong letter appears first and is deleted `SlipDeleteDelay` later. P = typed / N drives the droop (Character Performance Formula 7). The phone lies on her left palm (its Rules 10–11) | The last character is typed |
| Suggest | Last character | The bar offers *be · call · ring*. At `MissDelay` a tap lands beside *call*, at 2 × `MissDelay` beside *be*, at 3 × `MissDelay` on Send | The third tap |
| Sent | Third tap | The bubble rises. *Sent 21:52* appears `SentLabelDelay` (0.8 s) later. The time is authored, never the device clock | `SlumpDelay` (2.0 s) |
| Slump | `SlumpDelay` after the send | The overlay phone slides out of frame over `PhoneSlideOut` (0.4 s). LS_Droop frames 100–175 play over `SlumpDuration` (Character Performance Formula 8). At `PhoneDropDelay` her left hand lets go. The phone falls to `PhoneRest`, face up on the tiles beside the bath (Formula 3), and the screen light rides with it | `SlumpDuration` + `SlumpSettle` (3.3 s) |
| Dimming | Slump end | **Cut** to the floor shot. The overlay returns, showing the sent thread. The screen dims in two steps (Formula 5), on the overlay and on the 3D phone's light together | `DimTime` (4.4 s) |
| Glass | The screen is fully black | One glass capture is requested (Reflections Rules 6–8), from `PhoneRest` raised by `GlassEyeHeight` and aimed at where her head ended up. Cast: her. Must show: her face and the bath. The still fades in over 0.3 s at `GlassBrightness` (Reflections owns both) | `GlassHold` (7.0 s), and the sequence ends |

`SPhone`'s *Title* stage leaves the sequence. Its 2.5 s black and the line become
Flow's curtain and card, with the same timings (Flow, retrofit).

### States and Transitions

| State | Sequence clock | Input mode |
|-------|----------------|------------|
| Idle | — | whatever the beat set |
| Playing | runs (frozen under Menu) | Watch |
| Holding | none | Watch |
| Ending | — (one frame) | Watch, then the return mode |

| From | To | Trigger | Requested by |
|------|----|---------|--------------|
| Idle | Playing | Start of a Timeline or Directed sequence (Rule 4) | Chapter & Scene Flow |
| Idle | Holding | Start of Hold | Chapter & Scene Flow |
| Playing | Ending | The content ends (Rule 1) | this system |
| Holding | Ending | Hold released | Chapter & Scene Flow |
| Playing / Holding | Ending (aborted) | Watchdog, or a new Start (Rule 12) | Chapter & Scene Flow |
| Ending | Idle | The same frame: Rule 9 is done | this system |
| Ending (aborted by a Start) | Playing / Holding | The same frame: the new sequence starts | Chapter & Scene Flow |
| Playing / Holding | (same, frozen) | Menu overlay open | Menus & Settings (Input) |

### Interactions with Other Systems

| System | Reads from Scripted Sequences | Gives to Scripted Sequences | Interface owner |
|--------|-------------------------------|-----------------------------|-----------------|
| Chapter & Scene Flow | `SequenceFinished(id)` once; each sequence's declared maximum length | Start(id, return mode); Release (Hold); Abort (watchdog) | Flow (beat contract); Scripted Sequences (playback) |
| Input | A Watch request at start; the return-mode request at the end | The active mode; Pause opens the Menu overlay | Input |
| Camera | Shot requests and releases: shot, Cut or Blend, duration, re-seat yaw and pitch | `ViewCut`; the view pose | Camera |
| Character Performance | Clips to start; the typed fraction P for the droop; the phone's grip and its release; Held release | Clip lengths; Holding and Held states | Character Performance (clip rules); Scripted Sequences (timeline) |
| Exploration & Interaction | Nothing directly; it reacts to Watch and Explore (its Rule 15) | Nothing directly | Input (modes) |
| Reflections & Black Glass | A glass capture request: cast, must-show list, resting point, eye height | Capture done; the live mirror in the mirror shot | Scripted Sequences (when, who); Reflections (how) |
| Phone UI (downstream, provisional) | The stroke's drive: stage, clock, typed count, slip, tap index, screen light, glass still | — | Scripted Sequences (drive); Phone UI (drawing) |
| Audio (Vertical Slice) | Cue events | — | Scripted Sequences (events); Audio |

## Formulas

Every value marked `data file` lives in the sequence's data (today: properties on
`PrologueDirector`; Rule 14). All times are seconds of sequence clock. The
examples use the vault's message, *face feels funny… don't fuss… finish your
shift, love, I'll*: N = 59 characters, each "…" counting as one, E = 2.

**1. The KeyInterval formula is defined as:**

`KeyInterval(i) = TypeInterval · (1 + (TypeSlowdown − 1) · s(i)) · (1 + TypeJitter · u_i)`, where `s(i) = i / (N − 1)`, and `s(i) = 0` when N = 1

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| i | int | 0 to N − 1 | calculated | Index of the character being typed; character 0 waits `StartDelay` + `KeyInterval(0)` |
| N | int | ≥ 0 | data file (the message) | Characters in the message |
| TypeInterval | float | default 0.11 s; safe 0.05–0.25 | data file | Seconds per character at the start |
| TypeSlowdown | float | default 2.2; safe 1–3 | data file | The interval is this many times longer by the last character: her hand failing |
| TypeJitter | float | default 0.4; safe 0–0.5 | data file | Random spread per character (±40%) |
| u_i | float | −1 to 1 | calculated (fixed seed `TypeSeed`, default 2152) | The same rhythm on every run |
| EllipsisPause | float | default 0.9 s; safe 0–2 | data file | Added to the interval after each "…" |

**Output Range:** 0.033 s (0.05 · 1 · 0.5 · … at the safe minimums) to 1.125 s
(0.25 · 3 · 1.5). With the defaults: 0.066–0.339 s.
**Example:** i = 0 with u = 0 gives 0.110 s. i = 29 gives 0.11 · (1 + 1.2 · 0.5) =
0.176 s. i = 58 gives 0.242 s, and 0.339 s with u = +1.

**2. The TypingTime formula is defined as:**

`TypingTime = Σ_{i=0}^{N−1} KeyInterval(i) + E · EllipsisPause + Σ_{k=1}^{SlipCount} (SlipDeleteDelay + KeyInterval(s_k))`

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| E | int | ≥ 0 | calculated (the message) | Number of "…" in the message |
| SlipCount | int | default 2; safe 0–4, and at most N − 1 | data file | Wrong neighbouring letters, typed and then deleted |
| s_k | int | 1 to N − 1 | calculated (fixed seed) | Where slip k happens. After the delete, the right letter takes one more interval |
| SlipDeleteDelay | float | default 0.5 s; safe 0.3–1.0 | data file | How long the wrong letter stays on screen |

**Output Range:** with the defaults and N = 59: 9.16 s (all u = −1) to 18.02 s
(all u = +1, slips at the end). 0 when N = 0.
**Example:** with u = 0: Σ KeyInterval = 0.11 · (59 + 1.2 · 29.5) = 10.38 s. Two
ellipses add 1.80 s. Two mid-message slips add 2 · (0.5 + 0.176) = 1.35 s.
TypingTime = **13.54 s**.

**3. The PhoneFall formula is defined as:**

`T = clamp((t − t_slump − PhoneDropDelay) / PhoneFallTime, 0, 1)`; `Location = lerp(DropFrom, PhoneRest, T²)`; `Rotation = slerp(DropFromRotation, PhoneRestRotation, T)`

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| t − t_slump | float | ≥ 0 s | input (sequence clock) | Time since the Slump stage began |
| PhoneDropDelay | float | default 0.35 s; safe 0.2–0.8 | data file (today `constexpr DropDelay`) | Her grip fails. Shared with Character Performance Formula 8 |
| PhoneFallTime | float | default 0.45 s; safe 0.3–0.8 | data file (today `constexpr FallTime`) | Time from her hand to the tiles |
| DropFrom | transform | — | calculated | Where the phone was on the frame her hand let go |
| PhoneRest | transform | level-placed | data file | Face up on the tiles beside the bath |

**Output Range:** T runs 0–1. Location eases in (T² accelerates, like a fall), and
rotation turns evenly. Constraint: `PhoneDropDelay + PhoneFallTime ≤ SlumpDuration
+ SlumpSettle`, so the phone is at rest before the floor cut (Edge Cases).
**Example:** at 0.575 s into the slump, T = (0.575 − 0.35) / 0.45 = 0.5. The phone
is 25% of the way down and half turned. It rests at 0.80 s, 2.5 s before the cut
at 3.3 s.

**4. The SequenceMaxLength formula is defined as:**

`SequenceMaxLength = ceil(UpperBound) + DeclareMargin`, where Timeline: `UpperBound = AssetLength`; Directed (the stroke): `UpperBound = StartDelay + TypingTime_max + 3·MissDelay + SlumpDelay + SlumpDuration + SlumpSettle + DimTime + GlassHold`

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| AssetLength | float | > 0 s | calculated (the Level Sequence) | Played at rate 1 |
| TypingTime_max | float | s | calculated (Formula 2, all u = +1, slips on the last letter) | The stroke's random part at its longest |
| StartDelay | float | default 2.0 s; safe 0–6 | data file | Looking at the mirror before her thumb moves |
| MissDelay | float | default 1.0 s; safe 0.5–2 | data file | Between the taps |
| SlumpDelay | float | default 2.0 s; safe 1–4 | data file | From the send to her slump |
| SlumpDuration | float | default 2.5 s; safe 1.5–4 | data file | How long she takes to reach the floor (Character Performance Formula 8) |
| SlumpSettle | float | default 0.8 s; safe 0.3–2.0 | data file (today hardcoded in `SPhone`) | Still on the floor before the cut |
| DimTime | float | 4.4 s | calculated (Formula 5) | `DimHoldUntil + DimSecondTime` |
| GlassHold | float | default 7.0 s; safe 4–10 | data file (today hardcoded in `SPhone`) | The black glass, before the curtain |
| DeclareMargin | float | default 5 s; safe 2–15 | data file | Headroom for hitches (Rule 7) |

**Output Range:** more than DeclareMargin, unbounded above. Hold declares none
(Rule 11). Flow adds its `WatchdogGrace` on top.
**Example:** the stroke's fixed part is 2.0 + 3.0 + 2.0 + 2.5 + 0.8 + 4.4 + 7.0 =
21.7 s. Its nominal length is 21.7 + 13.54 = 35.2 s, and its longest is 21.7 +
18.02 = 39.72 s. Declared: ceil(39.72) + 5 = **45 s**, the figure in Flow's
Formula 4 example. A 6.0 s bus timeline declares 11 s.

**5. The ScreenLight formula is defined as:**

`L(t) = 1 − (1 − DimFirstLevel) · min(t / DimFirstTime, 1)` for `t < DimHoldUntil`; `L(t) = DimFirstLevel · (1 − (t − DimHoldUntil) / DimSecondTime)` for `DimHoldUntil ≤ t < DimTime`; `L = 0` from Glass on. Before Dimming, `L = 1`.

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| t | float | ≥ 0 s | input (sequence clock) | Time since the Dimming stage began |
| DimFirstLevel | float | default 0.35; safe 0.2–0.6 | data file | Light after the first step |
| DimFirstTime | float | default 1.5 s; safe 0.5–3.0 | data file | Length of the first step |
| DimHoldUntil | float | default 4.0 s; safe 2.0–6.0, and ≥ DimFirstTime | data file | When the second step starts |
| DimSecondTime | float | default 0.4 s; safe 0.2–1.0 | data file | Length of the second step to black |

**Output Range:** 0–1. The overlay's darkness is `1 − L`, and the 3D phone light is
its base intensity × L.
**Example:** t = 0.75 → 1 − 0.65 · 0.5 = 0.675. t = 2.0 → 0.35. t = 4.2 → 0.175.
t = 4.4 → 0, and Glass begins.

The droop's intensity (Character Performance Formula 7), the slump's play rate
(Formula 8) and the watchdog (Flow Formula 4) are used here, not redefined.

## Edge Cases

**Starting and ending**

- **If a Start names a sequence id that does not exist**: Watch is requested, and
  nothing else starts. On the next frame Rule 9 applies with the named return
  mode, `SequenceFinished` is reported, and one error is logged. The player is
  never stranded in Watch.
- **If a Start arrives while a sequence is active**: the active one is aborted
  (Rule 12, no report), and the new one starts on the same frame. One error is
  logged.
- **If the return mode is not Watch and the sequence never placed her at an end
  mark**: she stays where its last frame left her, Rule 9 still runs, and one
  warning is logged. Camera re-seats behind her wherever she is.
- **If a Hold is released before Flow's curtain has finished lifting**: Rule 9
  runs at once; the curtain keeps lifting.

**Clock and pause**

- **If Menu opens during Typing** (Pause or lost window focus): no letter appears
  while it is open. On Resume the next letter waits for the rest of its
  interval: no catch-up burst.
- **If Menus & Settings does not exist yet (MVP)**: Pause does what Input says
  (the engine's default Esc in development builds), and the clock is not frozen
  (as Flow's matching edge case).
- **If a hitch gives a frame of more than 1 s**: due events fire one per frame, in
  order (Rule 7). The sequence runs longer. DeclareMargin (5 s) absorbs one long
  hitch; past that, Flow's `WatchdogGrace` (10 s) does.

**The stroke**

- **If the message is empty (N = 0)**: Typing ends after `StartDelay`, and
  Suggest begins. With N = 1, `s(i)` is 0, so there is no division by zero.
- **If `SlipCount` is more than N − 1**: it is clamped to N − 1, and one error is
  logged.
- **If `DimHoldUntil` loads below `DimFirstTime`**: it is set to `DimFirstTime`,
  and one error is logged. The two steps never overlap.
- **If `PhoneDropDelay + PhoneFallTime` exceeds `SlumpDuration + SlumpSettle`**:
  the phone snaps to `PhoneRest` on the frame of the floor cut, and one warning
  is logged. The floor shot never shows it mid-air.
- **If `PhoneRest` is unset**: the phone stays where her hand let go, and one
  error is logged. The glass is still captured, from that point.
- **If LS_Droop is missing**: no droop or slump plays (Character Performance's
  edge case). The stages, the phone's fall, the cut, the glass and the end still
  run.
- **If the floor shot is missing**: the view stays on the mirror shot (Camera's
  edge case), and one error is logged. The stroke still ends normally.
- **If the glass capture point is missing**: no capture is requested. The screen
  stays plain black at `GlassBrightness`, and one error is logged.
- **If the pet is in the bathroom when the stroke starts**: the mirror shows it (a
  staging bug, caught by `01_open`). The glass still shows only her (its cast).

**Test hooks**

- **If a capture mark's stage never comes** (an abort): that screenshot is
  missing, the run still ends, and the missing name is logged.
- **If `-PrologueAutoPlay` or `-PrologueDebugCam` is passed to a shipping build**:
  they are ignored.

## Dependencies

**Upstream (this system needs them):**

| System | Hard / Soft | What it needs | Status |
|--------|-------------|---------------|--------|
| Input | Hard | Watch; return-mode requests; Pause → Menu overlay | Designed |
| Camera | Hard | Shot request and release, Cut or Blend, re-seat | Designed |
| Chapter & Scene Flow | Hard | Start, Hold release, Abort | Designed |
| Character Performance | Hard | Clip contract, droop drive, slump, Held, the phone's grip | Designed |
| Reflections & Black Glass | Hard | A glass still on request; the live mirror | Designed |
| Exploration & Interaction | Soft | Lets go of her on Watch; the sit ends `pro.bath` | Designed |

**Downstream (they need this system):**

| System | Hard / Soft | What it needs |
|--------|-------------|---------------|
| Chapter & Scene Flow | Hard | Sequences by id, Hold, `SequenceFinished`, declared lengths (the dependency runs both ways) |
| Phone UI | Hard | The stroke's drive (provisional contract in Interactions) |
| Audio (Vertical Slice) | Soft | Cue events |
| Menus & Settings (Vertical Slice) | Soft | The later *Skip scene* (Rule 13), not in the MVP |
| Accessibility (Alpha) | Soft | `OpeningBlend` = 0 (a cut) as the reduced-motion setting |

**Bidirectional check against `systems-index.md`:**

- **Present:** Camera, Chapter & Scene Flow, Character Performance and Exploration
  & Interaction upstream; Phone UI downstream.
- **Missing:** Scripted Sequences → Input (Hard) and Scripted Sequences →
  Reflections & Black Glass (Hard). Reflections already lists this system as
  its Hard dependant.
- **Over-stated:** Scripted Sequences → Exploration & Interaction is Hard in the
  index. It is Soft, because it works through Input's modes. This agrees with
  Exploration's own check.

## Visual/Audio Requirements

**Visual**

- **No cutscene grammar:** no letterbox bars, start fade, skip hint or cursor.
  The only signs are the view slipping into the mirror shot and her thumb
  moving by itself.
- **Mirror shot:** her face in the mirror, with the right-sided droop readable at
  mirror distance (Character Performance), and the 3D phone on her left palm
  (Reflections Rule 8). The phone overlay is drawn over it (Phone UI).
- **Floor shot (staging intent; the art-director confirms):** looking down at the
  phone face up on the tiles, with the side of the bath in frame. Her face is
  seen only in the glass.
- **Black glass:** Reflections' still, mirrored, inside the screen's rounded
  corners, at `GlassBrightness` with its cool tint.

**Audio** (cue events now; sounds at Vertical Slice with Audio)

- A soft tick per letter, and one for each slip's delete. The three taps. The
  phone's own send sound.
- Cloth on enamel, then her body on the tiles, over the slump. One hard knock
  when the phone lands (T = 1 in Formula 3).
- The bath water, running since `pro.bath`, never stops or ducks for the
  sequence. Under the dimming, the glass and the curtain it is the only sound.
  No music sting and no score swell.

## Game Feel

The loss of control is felt, not announced: an ignored key gives no error sound,
and the view drifts from the player's hands while her thumb types on its own. By
the fortieth letter the rhythm is plainly slower, and the slips read as a hand
failing, not a typo. The missed taps land close enough that the player wills the
third.

## UI Requirements

None of its own. Scripted Sequences shows no prompt, skip hint or subtitle. The
stroke's phone overlay belongs to Phone UI. Flow's curtain and card sit above it.

## Cross-References

| Referenced document | What this GDD uses | Status |
|---------------------|--------------------|--------|
| `design/gdd/input.md` Rules 3–5, States | Watch, return mode, mode change zeroes axes | Designed |
| `design/gdd/camera.md` Rules 1, 8–10 | Shots, Blend clamp, re-seat | Designed |
| `design/gdd/chapter-and-scene-flow.md` Rules 3, 6, 7, 13; Formula 4 | Sequence beats, Hold, return mode, watchdog, the card | Designed |
| `design/gdd/character-performance.md` Rules 10–11, 14; Formulas 7–8 | Left-hand phone, droop, slump, `PhoneDropDelay` | Designed |
| `design/gdd/exploration-and-interaction.md` Rules 14–15, Open Question 2 | The sit ends `pro.bath`; letting go on Watch | Designed |
| `design/gdd/reflections-and-black-glass.md` Rules 5–9 | Glass captured once, cast, must-show, live mirror | Designed |
| `design/quick-specs/prologue-stroke-sequence-2026-11-08.md` | Stages, knobs, acceptance list | Written |
| `Source/LastSeenWell/PrologueDirector.{h,cpp}`, `SPhone.{h,cpp}` | The built stroke, timings, capture marks | Built; retrofit in Rules 5, 6, 8, 14 |
| `docs/engine-reference/unreal/modules/animation.md` | Sequencer: Level Sequence, player `Play()` | Reference |
| Vault `narrative/Act I - The Inciting Incident.md` scene 1 | The message, *be · call · ring*, the glass | Disagrees (player types); quick spec supersedes |

## Acceptance Criteria

Automation Specs live in `Source/LastSeenWell/Private/Tests/ScriptedSequences/`,
with injected clock and events. [Manual] evidence is a retained screenshot in
`production/qa/evidence/`.

1. [Auto] **GIVEN** a Timeline sequence over a 4.0 s Level Sequence **WHEN** it
   starts **THEN** `SequenceFinished` is reported once at 4.0 s (±1 frame), and the
   last pose is still held on the next frame. (Rule 1)
2. [Manual] **GIVEN** the MVP sequence data **THEN** it holds only `pro.bus`,
   `pro.stroke` and Hold. (Rule 2)
3. [Auto] **GIVEN** an interaction's Outcome **THEN** no sequence starts until
   Flow starts the next beat. (Rule 3)
4. [Auto] **GIVEN** Explore with W held **WHEN** the stroke starts **THEN** on that
   frame the mode is Watch, the mirror-shot request is issued, the clock reads 0,
   and Move reads zero. (Rule 4)
5. [Auto] **GIVEN** two stroke runs, one with no input and one with 200 injected
   keys, clicks, mouse moves and stick moves (none of them Pause) **THEN** every
   stage change and letter time matches between them. (Rule 5)
6. [Auto] **GIVEN** the stroke at letter 20 **WHEN** Menu is open for 10 s **THEN**
   no letter appears during it, letter 21 appears its remaining interval after
   Resume, and the run is 10 s longer in wall time and unchanged in sequence
   clock. (Rule 6)
7. [Auto] **GIVEN** Suggest at 0.5 s **WHEN** one frame of 3.0 s is injected
   **THEN** the taps fire on three successive frames in the order *call*, *be*,
   Send, and none is skipped. (Rule 7)
8. [Auto] **GIVEN** the stroke **WHEN** it runs **THEN** the view target is never
   set by the sequence, and Camera receives exactly two requests: the mirror shot
   with Blend 2.0 s at 0, and the floor shot with Cut at Dimming. (Rule 8)
9. [Auto] **GIVEN** a Timeline with return mode Explore **WHEN** it ends **THEN**,
   on one frame and in this order: Held is released, the shot is released with
   Cut, Explore is requested, and `SequenceFinished` is reported once. (Rule 9)
10. [Auto] **GIVEN** the stroke (return mode Watch) **WHEN** it ends **THEN** no
    release and no mode request is made, the floor shot still shows, and
    `SequenceFinished` is reported once. (Rule 9)
11. [Auto] **GIVEN** a Start naming Menu **THEN** Explore is used at the end and
    one error is logged. **GIVEN** no mode named **THEN** Explore is used and
    nothing is logged. (Rule 10)
12. [Auto] **GIVEN** Hold started with return mode Explore **WHEN** 600 s pass
    **THEN** it has not ended and made no shot request. **WHEN** Flow releases it
    **THEN** Explore is requested and `SequenceFinished` is reported once.
    (Rule 11)
13. [Auto] **GIVEN** a stalled Directed sequence **WHEN** Flow aborts it **THEN** its
    last frame holds, the return mode applies, no `SequenceFinished` is reported,
    and one error is logged. (Rule 12)
14. [Manual] **GIVEN** the stroke **WHEN** a tester presses every key and Pause
    **THEN** no skip option or hint appears anywhere. Screenshot of the Pause
    state. (Rule 13)
15. [Auto] **GIVEN** `PhoneFallTime` 0.6 in the data **THEN** the phone rests at
    0.95 s into the slump. **GIVEN** `TypeInterval` loaded as 0.5 **THEN** 0.25 is
    used and one error is logged. (Rule 14)
16. [Manual] **GIVEN** `Scripts/ue.sh play` **WHEN** it ends **THEN**
    `Saved/Screenshots` holds `01_open` through `06_glass` (8 files) once each,
    and the process has exited. The files are copied to evidence. [Auto]
    **GIVEN** a shipping build with `-PrologueAutoPlay` **THEN** no screenshot is
    taken. (Rule 15)
17. [Auto] **F1 — GIVEN** N = 59 and the defaults with u = 0 **THEN**
    KeyInterval(0) = 0.110 s, (29) = 0.176 s and (58) = 0.242 s. N = 1 gives
    0.110 s with no division error.
18. [Auto] **F2 — GIVEN** N = 59, E = 2, slips at index 29, u = 0 **THEN**
    TypingTime = 13.54 s (±0.01). With all u = +1 and slips at 58: 18.02 s.
19. [Auto] **F3 — GIVEN** the defaults **THEN** at 0.575 s into the slump the phone
    is 25% along its path and 50% turned, and it rests at 0.80 s.
20. [Auto] **F4 — GIVEN** the defaults **THEN** the stroke declares 45 s. A 6.0 s
    Timeline declares 11 s, and Hold declares none.
21. [Auto] **F5 — GIVEN** the defaults **THEN** L = 0.675, 0.35, 0.175 and 0 at
    t = 0.75, 2.0, 4.2 and 4.4. The overlay's darkness equals 1 − L at each t.
22. [Manual] **GIVEN** the self-play screenshots **THEN**: in `01`–`05` the 3D phone
    lies on her left palm in the mirror; in `05c` it lies face up beside the
    bath; in `06` the glass shows her face and the bath and nobody else, inside
    the rounded screen; no shot has letterbox bars. (The stroke)
23. [Auto] **GIVEN** LS_Droop removed **WHEN** the stroke runs **THEN** it still
    reaches Glass, requests one capture, and reports finished. (Edge Cases)
24. [Manual] **Experiential — GIVEN** 5 first-time players who played the
    evening **WHEN** asked "what happened at the end?" **THEN** at least 4 say she
    collapsed or had a stroke, and none says they thought the game had frozen.

## Open Questions

| # | Question | Owner | Resolve by |
|---|----------|-------|------------|
| 1 | **MAJOR — confirmed 2026-11-08 (user accepted the pick):** no skip in the MVP (picked: the stroke is the loss of control, short, played once) vs a *Skip scene* Menu entry now for sequences already seen. | User | Before the Menus & Settings GDD |
| 2 | **MAJOR — confirmed 2026-11-08 (user accepted the pick):** the stroke opens with a 2.0 s Blend from the follow camera to the mirror shot (picked: the view slips away as her body does) vs Camera's default Cut, which announces a cutscene. | User + narrative-director | Before the prologue retrofit story |
| 3 | Where sequence data lives: a data asset per sequence, or director properties in the level as today. → becomes an ADR (joins Reflections Open Question 9). | technical-director | Before the retrofit story |
| 4 | How the stroke's stage machine splits between the director and the overlay (`SPhone` runs it today). → Phone UI GDD, or an ADR. | ui-programmer + game-designer | Phone UI GDD |
| 5 | NOT SOURCEABLE — whether `ULevelSequencePlayer` playback and Slate active timers stop under world pause in 5.8 is not covered by `docs/engine-reference/unreal/modules/animation.md` (it shows only `Play()`). Verify Rule 6 in the retrofit. | unreal-specialist | Before the retrofit story |
| 6 | At the stroke's first frame the droop jumps to `StartingDroop` (0.15): `ApplyDroop` does not ease the first value. Should the evening carry a faint droop, or D ease up during the opening blend? | Character Performance owner + narrative-director | Before prologue lock |
| 7 | Reduced motion: is `OpeningBlend` = 0 (a cut) enough, or do the slump and the phone's fall need an alternative? | Accessibility owner | Alpha |
| 8 | `pro.bus` (off the bus) is unauthored: its length, and its end mark on the pavement facing the shelter. | level-designer + narrative-director | Before the prologue data is authored |
| 9 | Systems index: add Scripted Sequences → Input (Hard) and → Reflections & Black Glass (Hard); make → Exploration & Interaction Soft. | producer | Next index update |
| 10 | As built, the 3D phone's light follows the phone only while held, so it hangs in the air after the drop. This GDD has it ride with the phone. | gameplay-programmer | Retrofit story |
| 11 | `GlassHold` 7 s plus Flow's 2.5 s `CurtainOut` shows the glass for about 9.5 s. Right length? | narrative-director | MVP playtest |
| 12 | The vault (Act I, scene 1) still says the player types and taps beside the words. The quick spec changed it. | User | Before prologue lock |
