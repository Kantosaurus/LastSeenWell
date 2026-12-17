# Menus & Settings

> **Status**: Designed — pending design review
> **Author**: user + Claude (game-designer)
> **Last Updated**: 2026-11-08
> **Last Verified**: 2026-11-08
> **Implements Pillar**: Small Hands; Meaningful Player Agency

## Summary

Menus & Settings is the title screen, the pause menu and the settings screens.
Pausing freezes the whole game, the stroke and any timed choice included, and
Resume returns to the exact moment: nothing is lost, skipped or decided while the
menu is open. It looks like black glass: a few lines of quiet text over a dimmed,
frozen frame.

> **Quick reference** — Layer: `Presentation` · Priority: `Vertical Slice` · Key deps: `Input, Save/Load, Chapter & Scene Flow`

## Overview

This is everything the player touches outside the story. The title screen sits
over a still image of Rhea's phone (canon: the title screen is her chat list).
Esc (or Start), or switching away from the window, opens the pause menu anywhere
in a chapter, even mid-stroke, and everything stops: the typing, her fall, the
bath, a choice's timer. Resume picks up from that frame. Settings cover controls,
display and graphics (three presets that fit an 8 GB card, plus brightness),
audio and subtitles; they belong to the computer, not the run. Anything that
throws work away asks once and says in words what will be lost. The menus never
show progress, choices or endings. The system arrives with the Vertical Slice.

## Detailed Design

### Core Rules

1. **Off in the MVP, on from the Vertical Slice.** The MVP has no title screen and
   no pause menu: Pause behaves as Input's edge case says (the engine's default
   Esc in development builds) and the flow is not frozen (Chapter & Scene Flow
   edge case). From the Vertical Slice the rules below apply.
2. **Three surfaces and one dialog.** The title screen, the pause menu, the
   settings pages (reached from either), and a confirm dialog; plus the
   first-launch brightness step (Rule 18). Nothing else: no save menu, chapter
   select, gallery, achievements or news. Credits are Full Vision and out of scope.
3. **Boot.** The settings store is read and every value applied before the first
   frame is shown (Rule 15). With no settings file, the brightness step shows,
   then the title; otherwise the title shows directly. No intro video, logo chain
   or "press any key" screen.
4. **The title screen.** A backdrop (Rule 5), the game's name once as plain text,
   and a short column of items, in this order:
   - **Continue**: only when at least one slot is InProgress; focused when shown.
   - **New Game**: always; focused when Continue is hidden.
   - **Load**: only when at least one slot is not Empty.
   - **Settings**, **Quit** (no confirm from the title: nothing can be lost).

   An item that does not apply is hidden, never greyed.
5. **The title backdrop is Rhea's chat list.** It is a still render of her phone's
   chat list in black glass, drawn by Phone UI from data, never interactive. Its
   state comes from the header of the most recently saved slot (highest
   `SaveSeq`): a Finished slot shows its ending's final message screen (Canon:
   Final message screens; Full Vision); anything else, or no save at all, shows
   the default list. It reads one slot's header and unlocks nothing, so slots
   still share nothing (Save/Load Rule 7). The Vertical Slice always shows the
   default list; its text is narrative's (Open Question 5).
6. **New Game** takes the lowest-numbered Empty slot without asking. If no slot
   is Empty, the slot list opens in overwrite mode and the choice is confirmed
   (Rule 14). Save/Load then resets and saves (its Rule 2), and Chapter & Scene
   Flow loads entry 0 behind its curtain.
7. **Continue and Load.** Continue resumes the InProgress slot with the highest
   `SaveSeq`, with no confirm. Load opens the slot list: one row per slot
   (`SlotCount`, 3), showing what Save/Load supplies (the resume chapter's title,
   the POV name, the date saved) or a plain state word.
   - InProgress row: Use loads it.
   - Finished, Damaged, TooNew or Unresumable row: the only action is "Start a
     new run here", which confirms an overwrite.
   - Empty row: reads "Empty" and cannot be selected (New Game claims it).
8. **Pause opens the pause menu anywhere in a run.** Pause in any mode, Watch
   included, or the window losing focus (Input), opens it over whatever is on
   screen: play, a choice, the stroke, the curtain, a card, the load notice. Items:
   **Resume** (focused), **Settings**, **Restart chapter**, **Quit to Title**,
   **Quit Game**. One line above them names the current chapter (its title from
   the chapter's data, e.g. *21:52*). An unresolved not-saved notice (Save/Load
   Rule 9) shows below them. There is no map, objective, journal or choice log.
9. **The Menu freezes the game.** On the frame Pause or focus loss arrives, the
   **game clock** stops. Stopped: characters, animation, physics, Sequencer,
   every scripted-sequence clock (the phone's typing, its slips and misses), the
   curtain, the card and cuts, beat timing, the watchdog (Chapter & Scene Flow
   Formula 4), timed-choice timers, and world audio (paused at its position, not
   ducked). Still running: chapter loading and save writes (Chapter & Scene Flow
   Rule 13; Save/Load), the menu's own fades, and the display revert countdown.
   The frozen frame stays visible under a black dim (Formula 1). Any system that
   keeps a gameplay clock must run it on this game clock; a clock on real time is
   a defect. The built `SPhone` types on a real-time Slate timer and must be
   retrofitted (Open Question 2).
10. **Resume returns to the exact moment.** Nothing rewinds, skips or gets a grace
    period. The game clock restarts when the menu's fade-out ends (Formula 1), so
    no game time passes while the menu is still visible. Input returns to the mode
    underneath, or to the mode that replaced it while the menu was open (Input
    Rule 3). A key held through the menu needs a fresh press (Input Rule 5).
11. **The stroke can be paused, never skipped.** Pause during the stroke freezes it
    mid-letter or mid-fall; Resume continues it. The Vertical Slice has no Skip
    item for any sequence (Input Rule 4 reserves skipping for Scripted Sequences
    through Menu; Open Question 1). Restart and Quit work during it, and the
    confirm says the prologue starts again from the bus (Save/Load Rule 11).
12. **A paused choice never expires.** A timed choice's timer stops with the game
    clock and resumes with the same time left. Its options stay visible, dimmed,
    under the menu: pausing to think is allowed and costs nothing (anti-pillar:
    not a skill challenge; Resonance Triggers: reading speed is never punished).
    Opening the menu never chooses an option.
13. **Back and Pause go up one level.** Either one closes the topmost screen. At
    the pause menu's root both mean Resume; at the title's root they do nothing;
    in a confirm they pick the safe option; during key capture Pause cancels the
    capture.
14. **Destructive actions confirm once, and the safe option has focus.** The
    wording below is placeholder for the UX design pass; what each confirm must say is
    not.

    | Action | The confirm says | Options (safe one first, focused) |
    |--------|------------------|-----------------------------------|
    | Overwrite a slot | The chapter that run reached, or its plain state (Finished, Damaged…) | Keep it · Overwrite |
    | Restart chapter | The chapter starts again from its beginning; what was done in it is undone | Keep playing · Restart |
    | Quit to Title / Quit Game (in a run) | Save/Load's resume description: "You'll return to the start of *21:52*." | Keep playing · Quit |
    | Reset a settings page | That page returns to its defaults | Cancel · Reset |
    | A display change (Rule 17) | Keep these display settings? It reverts at the end of the countdown | Revert · Keep |

    Nothing else confirms: not Resume, Continue, loading an InProgress slot, or
    changing a setting.
15. **Settings belong to the install.** One settings store, owned by this system
    (Save/Load Rule 12), separate from the slots and never inside a save. A change
    applies live as the value moves and is written to disk when the player leaves
    the page. Each owning system applies its own values, at boot and on change:
    Input owns bindings, sensitivity, invert and hold-to-toggle (it validates;
    this system writes through it), Audio the volumes, Subtitles its switch, the
    renderer (graphics ADR) the display values.
16. **The settings pages.** Four pages. Accessibility adds its own page at Alpha.

    | Page | Setting | Values | Default | Applied by |
    |------|---------|--------|---------|------------|
    | Controls | Key for Use, Back, Erase, Move forward / left / back / right | One keyboard key each | E, Q, Backspace, W, A, S, D | Input |
    | Controls | Pause, Advance, mouse buttons, gamepad | Shown, not editable | — | Input |
    | Controls | Mouse sensitivity, Stick sensitivity | Steps 0–20 | 10 (Formula 2) | Input |
    | Controls | Invert Y (mouse and stick) | Off / On | Off | Input |
    | Controls | Hold to toggle | Off / On | Off | Input (Rule 12) |
    | Display | Window mode | Fullscreen, Borderless, Windowed | Borderless | renderer |
    | Display | Resolution (not in Borderless) | The monitor's modes | Desktop | renderer |
    | Display | VSync; Frame limit | Off / On; 30, 60, 120, None | On; 60 | renderer |
    | Display | Graphics quality | Low, Medium, High | Formula 3 | renderer |
    | Display | Render resolution | 50–100 % in steps of 5 | Set with the preset: 100 / 85 / 70 | renderer |
    | Display | Brightness | Steps 0–20 | 10 (Formula 4) | renderer |
    | Audio | Master, Music, Effects | Steps 0–10 | 10 (Formula 5) | Audio |
    | Audio | Voice | Steps 0–10; row hidden until voiced lines exist (Full Vision) | 10 | Audio |
    | Text | Subtitles | Off / On | On | Subtitles |
    | Text | Language | The languages shipped; row hidden while only one ships | The OS language if shipped, else English | text system (ADR) |

    **Rebinding** is keyboard keys only in the Vertical Slice. The player selects a
    row ("Press a key") and the next key-down is taken. Choose's direction keys
    follow the Move keys. Input rejects a key that would give one key two actions
    in the same mode (Input edge case); the old binding stays and one line names
    the action holding that key. Mouse buttons and gamepad keep their defaults
    (Open Question 3).
17. **Display changes that can blank the screen are kept only on confirm.** A new
    window mode or resolution applies at once, then the display confirm opens with
    a countdown (Formula 6). With no answer, the previous values return.
18. **The first-launch brightness step.** One screen: the brightness control over
    a reference image of black glass with a barely visible reflection (art), one
    line of instruction, and Continue. The same control sits on the Display page.
    It exists because the prologue's last image is a face in a black phone screen;
    a display that crushes near-black loses it.
19. **Every device drives the menus.** The pointer is visible (Input Rule 9):
    hover highlights, a left click confirms the item under it. Keys, D-pad and
    stick move focus one item per press; Use confirms; Back returns. When a key or
    button drives, something is always focused. Left and right step a slider by
    one; the mouse can click or drag it. A legend at the bottom right shows the
    confirm and Back glyphs for `ActiveDevice` (Input Rule 10).
20. **Menus show no progress.** No percentage, play time, chapter count, choice,
    flag or ending name, anywhere (Save/Load UI Requirements; anti-pillars: not a
    flowchart, not a meter game, not a ranked ending). Sliders are settings, not
    game state, and are drawn as step marks.

### States and Transitions

| From | To | Trigger | Requested by |
|------|----|---------|--------------|
| Boot | Brightness step | No settings file | this system |
| Boot / Brightness step | Title | Settings applied / Continue | this system / player |
| Title | Slot list | Load; New Game with no Empty slot | player |
| Title / Slot list / Pause menu | Confirm | A destructive action (Rule 14) | player |
| Title / Pause menu | Settings | Settings | player |
| Settings | the screen it came from | Back (the page is written) | player |
| Title / Slot list | Chapter loading | Continue; an InProgress row; New Game claimed or confirmed | player → Save/Load, Chapter & Scene Flow |
| Running (any mode) | Pause menu (game clock stopped) | Pause, or window focus lost | Input |
| Pause menu | Running | Resume, Back or Pause; clock restarts at fade-out end | player |
| Pause menu | Chapter loading | Restart confirmed | player → Save/Load |
| Pause menu | Quitting | Quit to Title or Quit Game confirmed | player |
| Quitting | Title / process exit | Quit hold elapsed (Save/Load Formula 2) | Save/Load |
| Chapter handing off | Title | The entry's After is Title | Chapter & Scene Flow |

### Interactions with Other Systems

| System | Reads from Menus & Settings | Gives to Menus & Settings | Interface owner |
|--------|-----------------------------|---------------------------|-----------------|
| Input | Menu overlay request; bindings, sensitivity (Formula 2), invert, hold-to-toggle | Pause, Back, Use, focus loss, `ActiveDevice`; key-capture events; rebind accept or reject | Input (values, validation); Menus (screens) |
| Save/Load | New Game, Continue, Load (slot), Restart, quit requests | Slot headers and states, resume description, notices, quit hold | Save/Load (data); Menus (screens) |
| Chapter & Scene Flow | Menu open / closed (freeze); new run or resume start | The Title hand-off; current chapter title; whether Restart is possible | Chapter & Scene Flow (flow); Menus (freeze signal) |
| Scripted Sequences, Dialogue & Choices | Game clock stopped / restarted | — | Menus (signal); each owner honours it |
| Audio | Volumes (Formula 5); menu open / closed (pause world audio) | — | Audio (the mix) |
| Subtitles | Subtitles on / off | — | Subtitles |
| Phone UI | Which chat-list state to draw | The chat-list render for the backdrop | Phone UI (render); narrative (text) |
| Renderer (graphics ADR) | Window mode, resolution, VSync, frame limit, preset, render scale, brightness | Detected video memory; the monitor's modes | ADR |
| Accessibility (Alpha) | A settings page to host its options | — | Accessibility |

## Formulas

Every value marked `data file` lives in the Menus & Settings data file, never in
code. A value loaded outside its safe range is clamped into it and one error is
logged. Menu timings are real time; everything they freeze is game time.

**1. The FrozenSpan formula is defined as:**

`FrozenSpan = (t_close + MenuFadeOut) − t_open`, and game time advances by `RealElapsed − FrozenSpan`

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| t_open | float | ≥ 0 s | input | Real time of the frame Pause or focus loss arrived; the clock stops on this frame |
| t_close | float | ≥ t_open | input | Real time Resume (or Back or Pause at the root) was pressed |
| MenuFadeIn | float | default 0.20 s; safe 0–0.5 | data file | Dim and menu fade in. Cosmetic: the freeze is already instant |
| MenuFadeOut | float | default 0.20 s; safe 0–0.5 | data file | Fade out; the clock restarts at its end |
| MenuDim | float | default 0.65; safe 0.40–0.85 | data file | Opacity of the black over the frozen frame: dark enough to read text, light enough to see where she is |

**Output Range:** at least MenuFadeOut; unbounded above. No game time passes
while any part of the menu is visible.
**Example:** a timed choice has 2.5 s left when Esc is pressed at 100.0 s; Resume
at 130.0 s. FrozenSpan = 130.0 + 0.2 − 100.0 = **30.2 s**, and the choice still
has 2.5 s.

**2. The SensitivityStep formula is defined as:**

`Value = clamp(Default × 2^((Step − StepMid) / StepsPerDoubling), SafeMin, SafeMax)`

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| Step | int | 0–20 | input (settings store) | Slider position |
| StepMid | int | 10 | constant | The default lands on the middle step |
| Default | float | mouse 0.05 °/count; stick 100 °/s | data file (Input) | Input's `MouseSensitivity` and `StickLookRate` defaults |
| StepsPerDoubling | float | mouse default 5, stick default 9; safe 4–12 | data file | Each step feels like the same change, since sensitivity is felt as a ratio |
| SafeMin, SafeMax | float | mouse 0.01–0.20; stick 45–240 | data file (Input) | Input's safe ranges |

**Output Range:** mouse 0.0125–0.20 °/count; stick 46.3–216 °/s. The clamp only
acts if a doubling value is tuned below its default.
**Example:** mouse step 13: 0.05 × 2^(3/5) = **0.0758 °/count**. Stick step 0:
100 × 2^(−10/9) = **46.3 °/s**.

**3. The DefaultPreset formula is defined as:**

`DefaultPreset = the highest p in (High, Medium, Low) with VramBudget(p) ≤ DetectedVram × VramHeadroom; Low if none; Medium if DetectedVram is unknown`

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| DetectedVram | int | MB, ≥ 0 or unknown | input (renderer) | Dedicated video memory |
| VramHeadroom | float | default 0.875; safe 0.75–0.95 | data file | Share left after the desktop and other programs |
| VramBudget(High / Medium / Low) | int | defaults 7,000 / 5,000 / 3,500 MB; safe 5,000–7,500 / 3,500–6,000 / 2,000–4,500 | data file | Peak video memory each preset may use in the heaviest Vertical Slice scene (provisional, Open Question 8) |

**Output Range:** one of three presets. Used once, at first launch; afterwards the
player's choice stands.
**Example:** the 8 GB dev GPU: 8,192 × 0.875 = 7,168 ≥ 7,000: **High**. A 6 GB card:
5,376 is under 7,000 but at least 5,000: **Medium**. A 4 GB card: 3,584: **Low**.

**4. The Brightness formula is defined as:**

`Out = In ^ (2 ^ (−(Step − StepMid) / BrightnessStepsPerDoubling))`, for each display value In in 0–1

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| In, Out | float | 0–1 | input / calculated | Display value before and after |
| Step | int | 0–20 | input (settings store) | Slider position |
| StepMid | int | 10 | constant | No change at the default |
| BrightnessStepsPerDoubling | float | default 20; safe 10–40 | data file | 20 gives exponents 1.414 (darkest) to 0.707 (brightest) |

**Output Range:** 0–1. Pure black stays 0 and white stays 1 at every step: only
the shadows and mid-tones move, so the black glass stays black.
**Example:** a deep shadow In = 0.05: step 10 gives 0.050; step 15, exponent
2^−0.25 = 0.841, gives **0.081**; step 5, exponent 1.189, gives **0.028**.

**5. The ChannelGain formula is defined as:**

`ChannelGain = (MasterStep / 10)^VolumeExp × (ChannelStep / 10)^VolumeExp`

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| MasterStep, ChannelStep | int | 0–10 | input (settings store) | Master and one of Music, Effects, Voice |
| VolumeExp | float | default 2.0; safe 1.0–3.0 | data file | Makes each step sound like an even change |

**Output Range:** 0–1 linear amplitude, applied on top of Audio's mix. Step 0 is
true silence.
**Example:** Master 8, Music 5: 0.64 × 0.25 = **0.16**, about −15.9 dB. Master 10,
Effects 10: 1.0 (0 dB).

**6. The DisplayRevertAt formula is defined as:**

`DisplayRevertAt = t_applied + DisplayRevertTime`

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| t_applied | float | ≥ 0 s | input | Real time the new window mode or resolution took effect |
| DisplayRevertTime | float | default 15 s; safe 10–30 | data file | Time to answer before the previous values return |

**Output Range:** t_applied + 10 to t_applied + 30 s. Real time: it runs even
under focus loss, which is when a broken mode most needs undoing.
**Example:** applied at 42.0 s with no answer: reverts at **57.0 s**.

## Edge Cases

**Pausing**

- **If Pause and a timed choice's last frame arrive together**: the clock stops
  first, that frame's timer tick does not run, and the choice resumes with more
  than 0 s left.
- **If Pause is pressed during the menu's fade-out**: the menu returns to its root
  at full opacity and the clock stays stopped.
- **If the window loses focus while a menu, confirm or settings page is open**:
  nothing changes. On the title screen, focus loss does nothing.
- **If Pause is pressed while the curtain is down or a chapter is loading**: the
  menu opens over the curtain; loading continues; the curtain, card and any cut
  hold where they are (Chapter & Scene Flow edge case).
- **If Quit is confirmed while a save write is in flight**: the menu stays, input
  is ignored, and the quit waits up to `SaveWriteTimeout` (Save/Load Formula 2).
  If the wait passes `QuitNoticeAfter` (data file: default 0.5 s, safe 0.2–2.0),
  one static line shows: "Finishing the save."
- **If the player quits around the end of a chapter**: the resume description is
  read when the confirm opens. Before `ChapterCompleted` it names this chapter's
  start; after it, the next entry (Save/Load Rule 11).
- **If Restart is chosen during the stroke**: allowed; the prologue reloads from
  beat 1 with the boundary snapshot (Save/Load Rule 5).
- **If Restart is not possible** (Chapter & Scene Flow says so, or a development
  run without Save/Load): the item is hidden.
- **If the window is closed by the OS (Alt+F4, the close button) during a run**: it
  is Quit Game without the confirm; the quit hold still applies.
- **If the game is paused on the Symbiosis Tracker**: the pause menu opens without
  Restart chapter (no chapter is running).

**Title and slots**

- **If no slot is InProgress**: Continue is hidden and New Game is focused.
- **If every slot is InProgress, Finished, Damaged, TooNew or Unresumable**: New
  Game opens the slot list in overwrite mode.
- **If Continue's primary save fails and the backup loads**: Save/Load's notice
  shows on the curtain; the menu does nothing more.

**Settings and rebinding**

- **If a captured key is already bound to another action live in the same mode**
  (Move forward to E while Use is E): rejected; the old binding stays; one line
  reads "E is already Use."
- **If a key is bound to two actions never live in the same mode** (Erase and Use
  both on Backspace): accepted (Input rejects same-mode clashes only).
- **If Erase is rebound to a letter**: that letter stops advancing the typing
  (Input: Advance excludes Pause and Erase keys). Allowed.
- **If Esc, a mouse button or a gamepad button is pressed during key capture**:
  Esc (Pause) cancels the capture; mouse and gamepad buttons are ignored, except
  pad B (Back), which cancels.
- **If the settings file is missing**: defaults, then the brightness step (Rule 3).
- **If the settings file is unreadable or damaged**: it is set aside, defaults
  load, one error is logged, and the brightness step shows again.
- **If a stored value is out of its safe range**: it is clamped and one error is
  logged.
- **If the settings file cannot be written**: values still apply this session, and
  one line on the page reads "Settings could not be saved."

**Display**

- **If the monitor shows nothing after a display change**: the countdown runs in
  real time and reverts at `DisplayRevertAt`; Esc or pad B also reverts.
- **If the stored resolution or monitor is not available at boot**: Borderless at
  the desktop resolution, one error logged, nothing asked.
- **If video memory cannot be detected**: Medium (Formula 3).
- **If the graphics preset is changed while paused**: it applies at once and the
  frozen frame redraws; any hitch happens behind the menu, not in play.

## Dependencies

**Upstream (this system depends on):**

| System | Hard / Soft | What it needs | Status |
|--------|-------------|---------------|--------|
| Input | Hard | Pause in every mode; focus loss as Pause; the Menu overlay; stored bindings, sensitivity, invert and hold-to-toggle with validation; key capture; `ActiveDevice`; navigation and confirm in Menu (Open Question 4) | Designed |
| Save/Load | Hard | Slot headers and states; New Game, Continue, Load, Restart; the resume description; notices; the quit hold | Designed |
| Chapter & Scene Flow | Hard | The Title hand-off; freeze on Menu (its Rule 13); the current chapter's title; whether Restart is possible | Designed |
| Phone UI | Soft | A still chat-list render for the title backdrop (without it: plain black) | **Provisional**: no GDD yet |

**Downstream (depend on this system):**

| System | Hard / Soft | What it needs | Status |
|--------|-------------|---------------|--------|
| Accessibility | Hard | A settings page; hold-to-toggle already on Controls | **Provisional** (Alpha) |
| Scripted Sequences | Hard | The game clock stops under the Menu; every sequence clock follows it | **Provisional** |
| Dialogue & Choices | Hard | Timed-choice timers follow the game clock (Rule 12) | **Provisional** |
| Audio | Soft | Volumes; pause world audio under the Menu | **Provisional** |
| Subtitles | Soft | The Subtitles switch (default On) | **Provisional** |

**Bidirectional check against `systems-index.md`:** row 18 lists Input, Chapter &
Scene Flow and Save/Load, and all three GDDs list Menus & Settings as a Hard
dependent; row 22 (Accessibility) lists Menus & Settings. **Missing edges:**
row 18 lacks Phone UI (Soft); rows for Scripted Sequences and Dialogue & Choices
lack Menus & Settings (the freeze); rows 19 (Audio) and 20 (Subtitles) lack Menus
& Settings (volumes, the switch). Minor: the effort table numbers this system 17.

## Visual/Audio Requirements

- **Black glass, not chrome.** Text over the frozen frame under a black dim
  (`MenuDim`). No panels with borders, no icons except device glyphs, no logo
  animation, no particles. The title backdrop is the only image.
- **Colour:** light grey text (the card's 0.85) on black; the focused item rises
  to white. Phone and terminal screens are the only saturated colour in the game
  (Visual Identity Anchor), so the menus have none.
- **Focus is shown by brightness**, never by colour, motion or scale.
- **Motion:** fades only (`MenuFadeIn`, `MenuFadeOut`); nothing bounces, slides
  or loops.
- **Typography** matches the chapter card and Save/Load's notices, so every
  between-moments surface reads as one voice (art-director, with the UX design pass).
- **Audio:** world audio pauses under the menu and resumes from the same point,
  because the bath and her breathing must not carry on under a menu during the
  stroke. Menus make one quiet sound, on confirm; none on hover or focus move.
  What the title screen plays is Audio's call; it must not be a theme sting.

## Game Feel

- **Pause is instant.** The clock stops on the key-down frame; the 0.2 s fade is
  only for the eye.
- **Resume has no lurch.** The first game frame after the menu is the frame that
  was frozen, one tick later.
- **Menus act on key-down,** on the same frame (Input's latency rule), with no
  input-repeat racing: one press, one step (as for Choose).
- **Few steps to play.** Launch to the first frame of a chapter is two inputs from
  the title (Continue) on every launch after the first.

## UI Requirements

Screens this system draws: the title screen, the slot list, the pause menu, four
settings pages, the confirm dialog, the key-capture prompt, and the first-launch
brightness step. Each needs keyboard, mouse and gamepad paths (Rule 19), the
Save/Load texts (slot rows, resume description, notices) and Rule 14's confirms.
The pause menu must stay legible over the brightest and darkest frames of the
prologue (the fluorescent bus stop and the dark bathroom floor).

> **📌 UX Flag — Menus & Settings**: this system has UI requirements. In
> Pre-Production, run the UX design pass for the title screen, slot list, pause menu,
> settings pages, confirms and brightness step, together with the chapter card
> and Save/Load's notices, before writing epics.

## Cross-References

| Referenced document | What this GDD uses from it | Status |
|---------------------|----------------------------|--------|
| `design/gdd/input.md` | Rules 3–5 and 9–12, Formulas 1–2 safe ranges, rebind clash edge case | Designed |
| `design/gdd/save-load.md` | Rules 2, 5, 7, 9, 11, 12; Formula 2; UI Requirements | Designed |
| `design/gdd/chapter-and-scene-flow.md` | Rule 13 (freeze), Title hand-off, Formula 4, MVP edge cases | Designed |
| `design/gdd/game-concept.md` | Pillars, anti-pillars, Visual Identity Anchor: Black Glass, 8 GB dev GPU | Approved concept |
| Vault `Canon.md` (Final message screens), `mechanics/Symbiosis Tracker.md` | Title screen is Rhea's chat list; Tracker from the pause menu (proposed) | User's vault |
| Vault `mechanics/Resonance Triggers.md` (Timer) | Reading speed never punished; timer setting is an accessibility option | User's vault |
| `docs/engine-reference/unreal/modules/ui.md` | UMG, CommonUI activatable widgets; 5.8 Enhanced Input and Common UI unified | Verified 2026-10-17 |
| `Source/LastSeenWell/SPhone.{h,cpp}`, `PrologueDirector.cpp` | Typing on a Slate active timer (real time); Escape passes through; UI-only input mode | Built prologue |

## Acceptance Criteria

**[Auto]** criteria run as UE Automation Specs in
`Source/LastSeenWell/Private/Tests/MenusAndSettings/`, with injected input events,
an injected real-time clock, and stub slot headers; no device. **[Manual]** criteria
need a look and a retained screenshot in `production/qa/evidence/`.

1. **[Auto]** GIVEN an MVP build (system off) WHEN Pause is pressed in Explore THEN
   no menu opens and the game clock keeps advancing. (Rule 1)
2. **[Manual]** GIVEN a Vertical Slice build WHEN every reachable screen is listed
   THEN it holds only Rule 2's surfaces. (Rule 2)
3. **[Auto]** GIVEN no settings file WHEN the game boots THEN the brightness step
   is the first screen; GIVEN a valid file THEN the title is, and every stored
   value is applied before its first frame. (Rules 3, 18)
4. **[Auto]** GIVEN slots (Empty, Empty, Empty) THEN the title shows New Game,
   Settings, Quit with New Game focused; GIVEN one InProgress slot THEN it shows
   Continue (focused), New Game, Load, Settings, Quit. (Rule 4)
5. **[Auto]** GIVEN slot 2 Finished with the highest `SaveSeq` and an ending id in
   its header THEN the backdrop request names that ending's state; GIVEN no saves
   THEN it names the default list. (Rule 5)
6. **[Auto]** GIVEN slots (InProgress, Empty, Empty) WHEN New Game is chosen THEN
   slot 2 is claimed with no prompt; GIVEN no Empty slot THEN the slot list opens
   in overwrite mode and nothing is written before the confirm. (Rule 6)
7. **[Auto]** GIVEN InProgress slots with `SaveSeq` 4 and 9 WHEN Continue is chosen
   THEN the `SaveSeq` 9 slot loads with no confirm; an Empty row in Load cannot be
   selected; a Damaged row offers only the overwrite. (Rule 7)
8. **[Auto]** GIVEN each of the six Input modes WHEN Pause, or a focus-loss event,
   arrives THEN the pause menu opens with Resume focused and the five items in
   Rule 8's order. (Rule 8)
9. **[Auto]** GIVEN the stroke running WHEN the menu is open for 30 s of real time
   THEN the sequence's clock, the typed character count, the watchdog deadline
   and world audio position are unchanged when it closes. (Rule 9)
10. **[Auto]** GIVEN a save write in flight WHEN the menu opens THEN the write
    completes while the menu is open. (Rule 9)
11. **[Auto]** GIVEN Explore with W held WHEN the menu opens and closes THEN Input
    returns to Explore and Move reads zero until W is pressed again. (Rule 10)
12. **[Auto]** GIVEN the stroke WHEN the pause menu is listed THEN it has no Skip
    item; WHEN Quit to Title is chosen THEN the confirm's resume description names
    the prologue's start. (Rule 11)
13. **[Auto]** GIVEN a timed choice with 2.5 s left WHEN the menu is open for 30 s
    THEN on Resume the choice has 2.5 s left and no option was chosen. (Rule 12,
    Formula 1)
14. **[Auto]** GIVEN a settings page opened from the pause menu WHEN Back is
    pressed twice THEN the game resumes; GIVEN the title root WHEN Back is pressed
    THEN nothing happens; GIVEN a confirm WHEN Pause is pressed THEN the safe
    option is taken. (Rule 13)
15. **[Auto]** GIVEN each Rule 14 action WHEN it is chosen THEN a confirm opens with
    the safe option focused; WHEN Resume, Continue or a setting change is chosen
    THEN no confirm opens. (Rule 14)
16. **[Auto]** GIVEN a mouse sensitivity change WHEN the slider moves THEN Input
    receives the new value that frame, the store is written on leaving the page,
    and loading another slot leaves it unchanged. (Rule 15)
17. **[Auto]** GIVEN Controls WHEN Use is rebound to F THEN Use fires on F in
    Explore; WHEN Move forward is then set to F THEN it is rejected with one line
    and W stays bound; Pause and Advance rows cannot be edited. (Rule 16)
18. **[Auto]** GIVEN a resolution change WHEN no answer comes THEN the previous
    resolution returns 15 s after it applied, in real time, focus lost or not.
    (Rule 17, Formula 6)
19. **[Manual]** GIVEN gamepad only, then mouse only, then keyboard only WHEN a
    tester goes from the title to a chapter and changes one setting THEN each is
    possible, and the legend's glyphs follow the last device. (Rule 19)
20. **[Manual]** GIVEN every menu screen WHEN screenshotted THEN none shows a
    percentage, play time, count, choice, flag or ending name. (Rule 20)
21. **[Auto]** GIVEN steps 0, 10, 13, 20 THEN mouse sensitivity is 0.0125, 0.05,
    0.0758, 0.20 (± 0.0001) and stick step 0 is 46.3 °/s (± 0.1). (Formula 2)
22. **[Auto]** GIVEN detected memory of 8,192, 6,144, 4,096 MB and unknown THEN the
    default preset is High, Medium, Low and Medium. (Formula 3)
23. **[Manual]** GIVEN each preset at 1440p in the heaviest Vertical Slice scene on
    the 8 GB dev GPU WHEN peak video memory is profiled THEN it is at or under
    that preset's `VramBudget`. (Formula 3)
24. **[Auto]** GIVEN In = 0, 0.05, 1 THEN step 15 gives 0, 0.081 (± 0.001), 1, and
    step 10 leaves all three unchanged. (Formula 4)
25. **[Manual]** GIVEN the brightness step at default on a calibrated display WHEN a
    tester follows the instruction THEN the reflection in the reference image is
    just visible and pure black still reads black. (Rule 18, Formula 4)
26. **[Auto]** GIVEN Master 8 and Music 5 THEN Music's gain is 0.16 (± 0.001);
    GIVEN any channel at 0 THEN its gain is exactly 0. (Formula 5)
27. **[Manual]** GIVEN the pause menu over the bus stop and over the bathroom floor
    WHEN screenshotted THEN every item is readable and the frame beneath can be
    recognised; nothing in the menu is coloured. (Visual/Audio Requirements)

## Open Questions

| # | Question | Owner | Resolve by |
|---|----------|-------|------------|
| 1 | **MAJOR — confirmed 2026-11-08 (user accepted the pick):** no Skip item for any sequence in the Vertical Slice, the stroke included, even on a second run (slots share nothing, so "already seen" cannot be known). Alternative: a Skip item in the pause menu for sequences, which would let a player skip the stroke on a first run. | user (creative-director) | Before VS sprint planning |
| 2 | Pause mechanism → becomes an ADR: one game clock that stops under the Menu (global pause or time dilation), and retrofitting `SPhone`'s real-time Slate active timer and `PrologueDirector`'s Sequencer player to follow it. Menu on UMG or CommonUI → becomes an ADR. **NOT SOURCEABLE** — how 5.8's unified Enhanced Input and Common UI routes Menu input is not covered by `docs/engine-reference/unreal/modules/ui.md` or `modules/input.md` beyond the one-line note. | lead-programmer, ui-programmer | Before Menus epics |
| 3 | **MAJOR — confirmed 2026-11-08 (user accepted the pick):** Vertical Slice rebinding covers keyboard keys only (one key for each of Use, Back, Erase and the four Move directions); mouse buttons and gamepad keep their defaults. Alternative: full rebinding of keys, mouse buttons and gamepad now, as Input Rule 11 allows. | user | Before VS sprint planning |
| 4 | **Conflict with Input:** Input Rule 1's table lists neither Use nor Choose as live in Menu, yet its Interactions table says Menus reads Use, and Menus needs direction and confirm (plus Enter, Space and the arrow keys). Proposed: Input adds Use and Choose to Menu. | game-designer (Input owner) | Before Menus epics |
| 5 | **MAJOR — confirmed 2026-11-08 (user accepted the pick):** the title backdrop is Rhea's chat list from the Vertical Slice on (canon), with the default list's text written by narrative (proposed from canon: her mother's thread). Alternative: a plain title until an ending exists, the chat list only after one. | user, narrative-director | Before the UX design pass |
| 6 | **MAJOR — confirmed 2026-11-08 (user accepted the pick):** the Menu freezes timed-choice timers and leaves the options visible, so pausing to think is free. Alternative: hide the options under the Menu (no pause-to-read). | user | Before Dialogue & Choices GDD |
| 7 | The backdrop for a Finished slot needs an ending id in the slot header (Full Vision); Save/Load's header has none today. | Save/Load owner | Full Vision |
| 8 | `VramBudget` per preset, the frame limit default and what each preset changes are provisional. **NOT SOURCEABLE** — video-memory detection, scalability groups and a display-brightness hook are not covered by `docs/engine-reference/unreal/modules/ui.md` or `modules/input.md`; check the rendering reference → becomes the graphics-settings ADR. | technical-director, performance-analyst | Before VS performance pass |
| 9 | Is the Symbiosis Tracker reachable read-only from the pause menu (vault, proposed)? If so it is one more pause item, supplied by the Tracker. | Symbiosis Tracker GDD | When that GDD is written |
| 10 | Where Resonance Triggers' timer setting (Standard / Extended / Off) lives: on Accessibility's page (Alpha) or Text before then. | Accessibility GDD | Alpha |
| 11 | Add the missing systems-index edges (Dependencies). | producer | Next index update |
