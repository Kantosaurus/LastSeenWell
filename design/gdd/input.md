# Input

> **Status**: In Design
> **Author**: user + Claude
> **Last Updated**: 2026-11-08
> **Last Verified**: 2026-11-08
> **Implements Pillar**: Small Hands; Meaningful Player Agency

## Summary

Input turns keyboard, mouse and gamepad into eight actions and decides which are
live through one mode at a time: Explore, Hands, Typing, Choice, Watch or Menu.
It is how the game gives the player her body, and how it takes it away at 21:52.

> **Quick reference** — Layer: `Foundation` · Priority: `MVP` · Key deps: `None`

## Overview

Input turns keyboard, mouse and gamepad into eight named actions: Move, Look, Use,
Back, Advance, Erase, Choose and Pause. It also decides which of those actions are
live at any moment, through exactly one **input mode** at a time: Explore, Hands,
Typing, Choice, Watch or Menu. No other system reads keys. A system asks for a
mode, listens for the actions that mode allows, and hands the mode back when it is
done. Keyboard and mouse come first. A gamepad drives the core verbs (advance the
typing, hold the stamp, pick a line) but is not required to be complete.

For the player, the system is felt twice. Most of the time there are very few
keys to learn: walk, look, and one key that uses what she is facing. Then, when a
scripted sequence takes over (the stroke at 21:52 first), every key except Pause
stops working at once. The player loses her body as she does: she is not
listening to the player any more than to her own hand.

## Detailed Design

### Core Rules

1. **The action set is closed.** These eight actions are everything the player
   can do. A new verb uses one of them (usually Use); it does not add a key.

   | Action | Value | Keyboard & mouse | Gamepad | Live in modes |
   |--------|-------|------------------|---------|---------------|
   | Move | Axis2D | W A S D | Left stick | Explore |
   | Look | Axis2D | Mouse movement | Right stick | Explore |
   | Use | Digital: *pressed*, *held* (with duration), then *released* or *cancelled* | E, Left mouse | Face bottom (A / Cross) | Explore, Hands, Choice |
   | Back | Digital | Q, Right mouse. In Typing: Right mouse only (Q types) | Face right (B / Circle) | Hands, Typing, Menu |
   | Advance | Digital, press only | Any keyboard key not bound to Pause or Erase | Face bottom, Face top, either trigger | Typing |
   | Erase | Digital: *held* from key-down (starting at 0), then *released* or *cancelled* | Backspace | Face left (X / Square) | Typing |
   | Choose | Axis2D (direction) or pointer | W A S D, mouse hover | Left stick, D-pad | Choice |
   | Pause | Digital, press only | Esc | Start / Options | every mode |

2. **One mode at a time.** Exactly one mode is active. An action not listed for
   the active mode is consumed and does nothing. It never reaches the character,
   the camera, or any UI underneath.
3. **Modes are requested, never assumed.** The system that owns a moment requests
   its mode:
   - Exploration & Interaction requests Explore.
   - Small-Hands Interactions requests Hands or Typing.
   - Dialogue & Choices requests Choice.
   - Scripted Sequences requests Watch.
   - Menus & Settings requests Menu.

   A request replaces the current mode, with one exception: **Menu is an
   overlay**. Entering Menu remembers the mode underneath, and leaving Menu
   returns to it. A request that arrives while Menu is open (for example, a
   timed choice expiring underneath) replaces the remembered mode, and Menu
   stays on top.
4. **Watch is hands-off.** In Watch only Pause is live. Keys, mouse buttons,
   mouse movement and sticks all do nothing: no camera nudge, no skip, no
   tap-to-continue. (Skipping a sequence, if it ever exists, belongs to Scripted
   Sequences through Menu, not to Watch.)
5. **A mode change ends what was in progress.**
   - On the frame the mode changes, Move, Look and Choose read zero.
   - A Use or Erase being held reports *cancelled*, carrying the duration so
     far, and never *released*.
   - A key held across the change is ignored by Input itself until its next
     key-down. The engine's `EnhancedInput.IgnoreHeldKeysOnFlush` (true by
     default in 5.8) agrees with this, but Input does not rely on it.
6. **Use reports *pressed*, *held*, and then either *released* or
   *cancelled*.**
   - *Pressed* fires on key-down.
   - *Held* starts once the key has been down for `HoldThreshold`, then reports
     the held duration every frame.
   - *Released* fires on key-up and carries the total duration.
   - *Cancelled* replaces *released* when something else ends the press: a mode
     change, Back, or loss of window focus. It carries the duration so far.

   Consumers choose which events they listen to:
   - Explore acts on *pressed* (she uses the thing at once).
   - Hands verbs act on *held* and *released* (the stamp, the pour).
7. **Advance is one press, one step.** Each key-down in Typing fires Advance once,
   and OS key-repeat is ignored. Which letter appears is authored, never the key
   pressed (decision 2026-11-08: players never compose text). Erase is the one
   held action in Typing (the nightly draft's "hold backspace"). It has no
   threshold: *held* reports from key-down starting at 0, and *released* carries
   `t_up − t_down`.
8. **Choose highlights; Use confirms.**
   - Direction input (keys, stick, D-pad) moves the highlight one option per
     press.
   - Mouse hover highlights the option under the pointer. A left click confirms
     only the option under the pointer; a click anywhere else does nothing.
   - What happens when no choice is made (timed choices) belongs to Dialogue &
     Choices.
9. **The cursor appears only where a pointer helps.** It is hidden and held at
   screen centre in Explore, Hands, Typing and Watch. It is visible in Choice and
   Menu.
10. **The last device used sets the prompt style.** Input publishes
    `ActiveDevice` (KeyboardMouse or Gamepad), which starts as KeyboardMouse.
    It switches on the first meaningful input from the other device:
    - a key or a button;
    - a stick past its own dead zone;
    - a trigger past `TriggerWakeThreshold` (data file: default 0.30, safe
      range 0.10–0.60);
    - mouse movement of at least `MouseWakeDistance` (formula 6).

    UI systems read `ActiveDevice` to choose glyphs.
11. **Bindings are player-mappable except Pause and Advance.** The MVP ships the
    defaults above. Rebinding UI belongs to Menus & Settings (Vertical Slice).
    Input stores bindings per action, so a rebind never needs a code change.
12. **Hold-to-toggle is an Input option (for Accessibility).** When it is on,
    Use in Hands and Erase in Typing become press-to-start and
    press-again-to-stop. Consumers still receive *held* durations as if the key
    were down. Everywhere else, Use stays press-only.

### States and Transitions

| From | To | Trigger | Requested by |
|------|----|---------|--------------|
| — (chapter loading) | Watch | Chapter starts; nothing is the player's until the first beat hands control | Chapter & Scene Flow |
| Watch | Explore / Hands / Typing / Choice | The sequence ends; it names the mode to return to (default Explore) | Scripted Sequences |
| Explore | Hands | Use pressed on an object that starts a verb (kettle, stamp, a wrist to count) | Small-Hands Interactions |
| Explore | Typing | Use pressed on a typing object (the phone, a draft) | Small-Hands Interactions |
| Hands / Typing | Explore | The verb completes, or Back is pressed | Small-Hands Interactions |
| Explore / Hands | Choice | A line or a decision is offered | Dialogue & Choices |
| Choice | Explore / Hands | An option is confirmed or the choice times out | Dialogue & Choices |
| Explore / Hands / Typing / Choice | Watch | A scripted sequence starts (the stroke) | Scripted Sequences |
| any | Menu (overlay) | Pause pressed, or the game window loses focus | Menus & Settings |
| Menu | the mode underneath | Resume | Menus & Settings |

Watch to Menu is allowed: Pause works everywhere. A Timed Choice keeps running
under Menu only if Dialogue & Choices says so; Input just stops delivering Choose.

### Interactions with Other Systems

| System | Reads from Input | Gives to Input | Interface owner |
|--------|------------------|----------------|-----------------|
| Camera | Look (Explore) | — | Input |
| Exploration & Interaction | Move; Use *pressed* | requests Explore | Input (actions); Exploration (focus target) |
| Small-Hands Interactions | Use *held* and *released*; Back; Advance; Erase | requests Hands or Typing, returns to Explore | Input (actions); Small-Hands (verb meaning, durations) |
| Dialogue & Choices | Choose; Use *pressed* | requests Choice | Input (actions); Dialogue (timer, outcome) |
| Scripted Sequences | — | requests Watch; names the return mode | Scripted Sequences |
| Chapter & Scene Flow | — | sets Watch at chapter load | Chapter & Scene Flow |
| Menus & Settings | Pause; Back; Use; `ActiveDevice` | requests the Menu overlay; writes bindings, sensitivity, invert, hold-to-toggle | Menus & Settings (UI); Input (stored values) |
| Accessibility | — | turns on hold-to-toggle; may scale `HoldThreshold` | Accessibility |
| Phone UI, prompts, subtitles | `ActiveDevice` | — | Input |

## Formulas

Proposed by `systems-designer` (2026-11-08). Every value marked `data file` lives
in the Input settings data, never in code. Formula 3 feeds formulas 2 and 5.

**1. The MouseLook formula is defined as:**

`MouseLook = Counts × MouseSensitivity × InvertSign`

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| Counts | int | any | input | Raw mouse counts this frame, per axis. Not scaled by frame time. |
| MouseSensitivity | float | default 0.05; safe 0.01–0.20 | data file | Degrees per count: slow and deliberate |
| InvertSign | int | ±1 | calculated | −1 on pitch only when InvertY is on; yaw is always +1 |

**Output Range:** degrees per frame, unbounded. Camera clamps pitch once, after
all Look sources are summed.
**Example:** the mouse moves up 8 counts with sensitivity 0.05 and invert off:
+0.40° pitch. With invert on: −0.40°.

**2. The StickLook formula is defined as:**

`StickLook = Dir × Mag^CurveExp × StickLookRate × min(dt, 0.1) × InvertSign`

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| Dir, Mag | vec2, float | unit vector; 0–1 | calculated | Direction and rescaled magnitude from formula 3, with LookDeadZone |
| CurveExp | float | default 2.0; safe 1.0–3.0 | data file | Fine control near centre, so the view drifts rather than whips |
| StickLookRate | float | default 100 °/s; safe 45–240 | data file | A full turn takes 3.6 s at the game's slow pace |
| dt | float | ≥ 0 s | input | Frame time, capped at 0.1 s |
| InvertSign | int | ±1 | calculated | As in formula 1 |

**Output Range:** at most StickLookRate × 0.1 degrees per frame.
**Example:** magnitude 0.5 and dt 0.016 give 0.25 × 100 × 0.016 = 0.40° that
frame, which is 25 °/s.

**3. The StickRescaled formula is defined as:**

`StickRescaled = Dir × clamp((min(Mag, 1) − DeadZone) / (1 − DeadZone), 0, 1)`

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| Mag | float | 0–1.41 | input | Raw radial deflection. Square gates can exceed 1, so it is clamped first. |
| Dir | vec2 | unit vector | calculated | Raw direction |
| MoveDeadZone | float | default 0.15; safe 0.05–0.40 | data file | Dead zone for Move and Choose. Tired hands tremble a little. |
| LookDeadZone | float | default 0.20; safe 0.05–0.40 | data file | Dead zone for Look. Larger, so the camera never creeps. |

**Output Range:** 0–1. It is continuous at the dead-zone edge, so there is no
jump.
**Example:** magnitude 0.6 with a dead zone of 0.2: 0.4 / 0.8 = 0.5.

**4. The HeldDuration formula is defined as:**

`HeldDuration = t_now − t_down`. *Held* is reported only while
`HeldDuration ≥ HoldThreshold × HoldScale`.

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| t_now, t_down | float | ≥ 0 s | input | Event timestamps in real time, not game-dilated time |
| HoldThreshold | float | default 0.35 s; safe 0.15–1.0 | data file | Long enough to be deliberate, short enough not to nag |
| HoldScale | float | default 1.0; safe 1.0–3.0 | data file | Accessibility multiplier |

**Output Range:** *Held* reports values at or above the threshold, with no upper
bound. *Released* carries `t_up − t_down`, which can be below the threshold.
Duration counts from key-down, so the first *Held* frame already reads about
0.35. Erase has no threshold: it reports from key-down.
**Example:** a threshold of 0.35 × scale 1.5 gives 0.525 s. At 0.60 s, *Held*
reports 0.60.

**5. The ChooseStep formula is defined as:**

`ChooseStep = sign(v_dom) if (Armed ∧ |v_dom| ≥ ChooseFire) else 0`

`Armed' = (|v| ≤ ChooseRelease) ∨ (Armed ∧ ChooseStep = 0)`

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| v | vec2 | −1–1 | calculated | Output of formula 3, with MoveDeadZone |
| v_dom | float | −1–1 | calculated | The larger-magnitude axis; vertical wins ties |
| ChooseFire | float | default 0.60; safe 0.40–0.90 | data file | Needs a clear flick |
| ChooseRelease | float | default 0.25; safe 0.10 to (ChooseFire − 0.15) | data file | Re-arms the stick: the hysteresis |
| Armed | bool | — | calculated | False on entering Choice |

**Output Range:** −1, 0 or +1 per frame, on one axis only. **There is no
auto-repeat.** Choices are 2–4 lines she is reading; a racing highlight would be
haste, and one more flick costs nothing. On keys and the D-pad, each key-down is
one step, and OS key-repeat is ignored, as for Advance.
**Example:** x goes 0 → 0.7: one step, then disarmed. It holds at 0.9: no step.
It falls to 0.2: re-armed. It flicks to 0.65: one step.

**6. The WakeAccum formula is defined as:**

`WakeAccum = (t − t_last > WakeWindow) ? |Δ| : WakeAccum + |Δ|`.
`ActiveDevice` switches to KeyboardMouse when `WakeAccum ≥ MouseWakeDistance`.

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| \|Δ\| | float | ≥ 0 | input | Mouse counts this frame |
| WakeWindow | float | 0.25 s | constant | A gap in motion this long resets the accumulator |
| MouseWakeDistance | float | default 60 counts; safe 20–200 | data file | About 2 mm at 800 DPI: ignores a knocked desk, passes a deliberate nudge |

**Output Range:** ≥ 0. It resets to 0 on a switch.
**Example:** 10 + 15 + 20 = 45: no switch. Then +18 = 63: switch.

## Edge Cases

**Modes**

- **If two systems request a mode in the same frame**: the request with the
  higher priority wins: Menu > Watch > Choice > Typing = Hands > Explore. On a
  tie, the later request wins.
- **If any system other than Scripted Sequences requests a mode during Watch**:
  the request is ignored and a warning is logged. Only Scripted Sequences ends
  Watch, and it names the mode to return to. Menu still opens over Watch.
- **If no mode has been requested** (a chapter loaded without Chapter & Scene
  Flow): Input starts in Watch and logs an error. Nothing moves, so no state is
  changed by accident.
- **If the game window loses focus**: the result is the same as pressing Pause.
  Held actions report *cancelled* (Rule 5).
- **If Pause is pressed before Menus & Settings exists** (MVP): no Menu opens.
  Pause is still delivered, so development builds keep the engine's default
  Esc behaviour.

**Actions**

- **If Back is pressed while Use is held in Hands**: Back wins and Use reports
  *cancelled*. Small-Hands Interactions decides whether partial progress
  counts.
- **If Esc is pressed in Typing**: it is Pause, never Advance.
- **If Backspace is tapped quickly in Typing**: Erase reports a short duration,
  and Small-Hands decides what a short erase does (for example, one letter).
- **If a mouse button is pressed in Typing**: left does nothing and right is
  Back. Advance comes from the keyboard and gamepad only, so a click cannot
  type by accident.
- **If keyboard/mouse and gamepad are used together**: both drive the actions.
  Axes are summed and clamped to length 1, and `ActiveDevice` follows the last
  meaningful input (Rule 10). Mouse and right-stick Look deltas are summed and
  pitch is clamped once. Mouse motion under `MouseWakeDistance` still turns the
  camera; it just does not switch the glyphs.
- **If a gamepad disconnects**: its axes read zero from that frame, and
  `ActiveDevice` switches on the next keyboard or mouse input. The MVP does not
  pause automatically.
- **If a rebind would give one key two actions in the same mode**: the rebind
  is rejected, and the old binding stays. Advance's "any key" always excludes
  whatever keys are currently bound to Pause and Erase.

**Formula space** (from `systems-designer`)

- **If a dead zone loads outside 0.05–0.40**: it is clamped into that range and
  an error is logged, so formula 3 never divides by zero.
- **If Use is released at 0.349 s with a threshold of 0.35**: *pressed* and
  *released* (0.349) fire, and *held* never fires. Exactly 0.35 counts as held.
- **If hold-to-toggle is on and the mode changes mid-toggle (Menu included)**:
  the toggle reports *cancelled* and resets to off. Coming back needs a fresh
  press.
- **If Choice begins with the stick already at or past `ChooseFire`**: no step
  happens until the stick falls to `ChooseRelease` or below. A spring-back
  overshoot that stays under `ChooseFire` never steps.
- **If a frame hitch gives dt over 0.1 s**: stick look uses 0.1. Mouse counts
  are unaffected.

## Dependencies

**Upstream (Input depends on):** none. Input is a Foundation system and
works with only the engine underneath it: Enhanced Input, the default in UE 5.8.

**Downstream (depend on Input):** none of these has a GDD yet, so each contract
below is **provisional** until that GDD confirms it.

| System | Hard / Soft | What it needs from Input |
|--------|-------------|--------------------------|
| Camera | Hard | Look in Explore, already sensitivity-scaled (Formulas) |
| Exploration & Interaction | Hard | Move, Use *pressed*, the Explore mode |
| Small-Hands Interactions | Hard | Use *held* and *released* with duration, Back, Advance, Erase, the Hands and Typing modes |
| Dialogue & Choices | Hard | Choose, Use *pressed*, the Choice mode |
| Scripted Sequences | Hard | The Watch mode (all input but Pause swallowed) and a return to a named mode |
| Chapter & Scene Flow | Hard | Setting Watch at chapter load |
| Menus & Settings | Hard | Pause in every mode, the Menu overlay, stored bindings and settings, `ActiveDevice` |
| Accessibility | Soft | Hold-to-toggle and a scalable `HoldThreshold` |
| Phone UI, interaction prompts, Subtitles | Soft | `ActiveDevice` for glyphs (they fall back to keyboard glyphs without it) |

**Bidirectional check:** each GDD above must list Input as an upstream
dependency when it is written. `systems-index.md` already records these edges.

## Visual/Audio Requirements

None of its own. Input draws nothing and plays nothing. What the player sees and
hears when an action lands belongs to the system that receives it (Exploration &
Interaction's prompt, the stamp's thud in Small-Hands Interactions).

## Game Feel

- **Latency:** an action reaches its consumer on the same frame as the key-down
  or button-down. Input adds no frame of its own.
- **Mouse look is raw:** there is no acceleration and no smoothing. The camera's
  own lag, if any, belongs to Camera.
- **The loss of control is instant:** on the frame Watch begins, Move, Look and
  Choose read zero (Rule 5). She does not drift a step further after the
  sequence takes over.
- **Few keys:** a first-time player needs W A S D, the mouse, E and Esc. Every
  other action is taught in the scene that first needs it (concept: Flow State
  Design).

## UI Requirements

Input has no screen of its own. It requires these from other systems:

- **Two glyph sets, keyboard/mouse and gamepad**, chosen by `ActiveDevice`, for
  every prompt that names an action. Owners: Exploration & Interaction for
  prompts, Phone UI, and Subtitles.
- **A controls screen** (Menus & Settings, Vertical Slice) with:
  - rebinding for every action except Pause and Advance;
  - mouse sensitivity, stick sensitivity and invert-Y;
  - hold-to-toggle (Accessibility).

> **📌 UX Flag — Input**: this system has UI requirements. In Pre-Production, run
> `/ux-design` for the controls screen and the prompt glyph set before writing
> epics.

## Cross-References

| Referenced document | What this GDD uses from it | Status |
|---------------------|----------------------------|--------|
| `design/gdd/game-concept.md`: Flow State Design, Core Mechanics 5 | Verbs taught in the scene that needs them; the small-hands verb list | Approved concept |
| `design/quick-specs/prologue-stroke-sequence-2026-11-08.md` | Input swallowed during the stroke except Esc (becomes Watch) | Written |
| `design/gdd/systems-index.md` | Dependency edges to the nine downstream systems | Draft |
| `.claude/docs/technical-preferences.md`: Input & Platform | Keyboard and mouse first; partial gamepad for the core verbs | Configured |
| `docs/engine-reference/unreal/modules/input.md` | Enhanced Input actions, contexts, triggers; `IgnoreHeldKeysOnFlush` | Verified 2026-10-17 |
| Camera, Exploration & Interaction, Small-Hands Interactions, Dialogue & Choices, Scripted Sequences, Chapter & Scene Flow, Menus & Settings, Accessibility | Provisional contracts (Dependencies) | GDDs not written yet |

## Acceptance Criteria

Drafted with `qa-lead` (2026-11-08).
- **[Auto]** criteria run as UE Automation Specs in
  `Source/LastSeenWell/Private/Tests/Input/`. They inject events and a clock and
  need no real device, so the mode router, the Use and Erase timing, and
  formulas 1–6 must be plain C++ that accepts injected events and time.
- **[Manual]** criteria need a real device or a look, and leave a retained
  screenshot in `production/qa/evidence/`.
- Criteria 1–23 back Logic stories, so they block. Criteria 24–25 are UI
  evidence, and also block.

**Actions**

1. [Auto] **GIVEN** the default bindings **WHEN** the action set is enumerated
   **THEN** exactly these eight exist: Move, Look, Use, Back, Advance, Erase,
   Choose and Pause.
2. [Auto] **GIVEN** Hands mode and a hold threshold of 0.35 s **WHEN** Use is
   held from 0 s to 0.60 s **THEN**:
   - *pressed* fires on the key-down frame;
   - *held* fires every frame from the first frame at 0.35 s or later and
     reports the elapsed time;
   - *released* fires once and carries 0.60.
3. [Auto] **GIVEN** Typing **WHEN** Backspace is tapped for 0.05 s **THEN**
   Erase *held* reports from the key-down frame starting at 0, and *released*
   carries 0.05 (± one frame).
4. [Auto] **GIVEN** Typing **WHEN** K is held for 2 s with OS key-repeat
   **THEN** Advance fires exactly once. Q fires Advance, not Back. Esc fires only
   Pause, Backspace only Erase, a right click only Back, and a left click
   nothing.
5. [Auto] **GIVEN** Choice **WHEN** S is held for 2 s with OS key-repeat
   **THEN** the highlight moves one option. Three D-pad presses move it three.
6. [Manual] **GIVEN** Choice with three options **WHEN** the pointer rests on
   option 2 and the player left-clicks **THEN** option 2 highlights and is
   confirmed. A click away from every option does nothing.
7. [Auto] **GIVEN** the default bindings **WHEN** Use is rebound from E to F
   **THEN** F fires Use and E does not, with no rebuild. Each of these is
   rejected and keeps the old binding:
   - rebinding Pause;
   - rebinding Advance;
   - binding Q to Use (Q is Back in Hands).
8. [Auto] **GIVEN** hold-to-toggle is on, in Hands **WHEN** Use is tapped at
   0 s and tapped again at 2.0 s **THEN** *held* reports from 0.35 s to 2.0 s
   and *released* carries 2.0. Other cases:
   - If Menu opens at 1.0 s instead, Use reports *cancelled* and the toggle
     resets. *held* stays silent until a fresh press.
   - In Explore, Use stays press-only.

**Modes**

9. [Auto] **GIVEN** Hands, or Menu open over Explore **WHEN** W is held and the
   mouse moves 100 counts **THEN** the character's position and the camera
   rotation do not change.
10. [Auto] **GIVEN** Watch **WHEN** every key, both mouse buttons, mouse motion
    and both sticks are injected **THEN** nothing fires and the camera does not
    move. Esc or Start still fires Pause.
11. [Auto] **GIVEN** Watch **WHEN** Dialogue & Choices requests Choice **THEN**
    the mode stays Watch and exactly one warning is logged. When the sequence
    ends:
    - if it names Hands, the mode becomes Hands;
    - if it names no mode, the mode becomes Explore.
12. [Auto] **GIVEN** Typing, and separately Watch **WHEN** Pause is pressed and
    then Resume **THEN** the mode is Menu while it is open, and the original mode
    returns afterwards. A request made while Menu is open replaces the
    remembered mode.
13. [Auto] **GIVEN** Hands with the stick fully deflected, the mouse moving and
    Use held for 0.5 s **WHEN** Choice is requested (and separately, when Back
    is pressed instead) **THEN**, on that frame:
    - Move, Look and Choose read (0, 0);
    - Use reports *cancelled* (0.5) and never *released*;
    - E, still physically held, does nothing in the new mode until it is
      released and pressed again.
14. [Auto] **GIVEN** Explore **WHEN** Choice and Watch are requested in the same
    frame, in either order **THEN** the mode becomes Watch. Also:
    - Hands then Typing in one frame gives Typing.
    - A level that starts with no request starts in Watch and logs exactly one
      error.
15. [Auto] **GIVEN** Hands with Use held **WHEN** a loss of window focus is
    injected **THEN** Pause fires and Use reports *cancelled*.

**Formulas**

16. [Auto] **F1 — GIVEN** a mouse sensitivity of 0.05 **WHEN** the mouse moves
    8 counts up **THEN** pitch changes by +0.40°, or by −0.40° with invert-Y on.
    Also:
    - 8 counts right with invert-Y on gives +0.40° yaw.
    - 16 counts gives 0.80° (no acceleration).
    - The results are identical at dt 0.033 and dt 0.007.
17. [Auto] **F2 — GIVEN** a look dead zone of 0.20, curve 2.0 and rate
    100 °/s **WHEN** the stick reads 0.6 raw for dt 0.016 **THEN** Look turns
    0.40°. Full deflection with dt 0.25 gives 10.0°, because dt is capped at
    0.1.
18. [Auto] **F3 — GIVEN** a dead zone of 0.20 **THEN**:
    - raw 0.6 gives 0.5, raw 0.20 gives 0, and raw 1.3 gives 1.0;
    - raw 0 gives (0, 0), with no NaN;
    - a dead zone loaded as 0 is used as 0.05 and one loaded as 0.6 is used as
      0.40, each logging one error.
19. [Auto] **F4 — GIVEN** a hold threshold of 0.35 s **WHEN** Use is released at
    0.349 s **THEN** *pressed* and *released* (0.349) fire, and *held* never
    does. Also:
    - Held to 0.350 s, *held* fires.
    - With a hold scale of 1.5 and game time dilation of 0.5, the first *held*
      comes at 0.525 s of real time.
20. [Auto] **F5 — GIVEN** Choice was just entered, with a fire threshold of
    0.60 and a release threshold of 0.25 **WHEN** x runs 0, 0.7, 0.9, 0.2, 0.65
    **THEN** exactly two steps happen. Also:
    - If Choice is entered with x already at 0.9, there is no step until x
      falls to 0.25 or below.
    - With x = y = 0.7, the step is vertical.
21. [Auto] **F6 — GIVEN** Gamepad as the active device and a mouse wake
    distance of 60 **WHEN** mouse deltas of 10, 15 and 20 arrive within 0.25 s
    **THEN** the device stays Gamepad, though the camera still turns. Also:
    - A further 18 switches the device to KeyboardMouse and resets the
      accumulator to 0.
    - 50, then a gap of 0.3 s, then 20 stays on Gamepad.

**Devices & Settings**

22. [Auto] **GIVEN** a fresh start **THEN** `ActiveDevice` is KeyboardMouse.
    **WHEN** the left stick reaches 0.10, with a move dead zone of 0.15 **THEN**
    nothing changes. Also:
    - At 0.30, the device switches to Gamepad.
    - A trigger at 0.2 does not switch it; at 0.4 it does.
    - Any key press switches back to KeyboardMouse on that frame.
23. [Auto] **GIVEN** Explore **WHEN** W and a left stick at (1, 0) act together
    **THEN** Move reads (0.707, 0.707). Mouse and right-stick Look together give
    the sum of the two.
24. [Manual] **GIVEN** a packaged build **WHEN** in Explore, Hands, Typing and
    Watch **THEN** no cursor is visible and clicks never leave the window. In
    Choice and Menu the cursor is visible. Take one screenshot per mode.
25. [Manual] **GIVEN** keyboard and mouse, an Xbox pad and a PlayStation pad
    **WHEN** the player switches device at a prompt **THEN** the prompt glyphs
    follow the device. Also:
    - The pad bindings are A/Cross Use, B/Circle Back, X/Square Erase and
      Start/Options Pause.
    - Unplugging the pad mid-walk stops her at once and does not pause.

    Take one screenshot per glyph set. This needs an interaction prompt to
    exist first.

## Open Questions

| # | Question | Owner | Resolve by |
|---|----------|-------|------------|
| 1 | The concept's Expression aesthetic promises "typed drafts … in the player's own phrasing", but the decision of 2026-11-08 is that players never compose text (Rule 7). Is Expression carried by choosing between drafts instead? | User (creative) | Before the Small-Hands Interactions GDD |
| 2 | In 5.8, Enhanced Input and Common UI are unified, but the engine reference only summarises it. Does the Menu and Choice routing need any separate UI input assets? | ue-umg-specialist | Before Menus & Settings (Vertical Slice) |
| 3 | The runtime rebinding API is placeholder code in the engine reference. What are the actual 5.8 calls for player-mappable keys? | gameplay-programmer | Before Menus & Settings (Vertical Slice) |
| 4 | Should Typing's "any key" go through Enhanced Input, or through Slate key events as the prologue phone does now? | gameplay-programmer → ADR in `/create-architecture` | Before the Small-Hands Interactions build |
