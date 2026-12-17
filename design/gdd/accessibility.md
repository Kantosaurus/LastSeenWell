# Accessibility

> **Status**: Designed — pending design review
> **Author**: user + Claude (accessibility-specialist)
> **Last Updated**: 2026-11-08
> **Last Verified**: 2026-11-08
> **Implements Pillar**: Small Hands; Meaningful Player Agency

## Summary

Accessibility is the set of options and standing rules that let every player reach
the same scenes and the same choices: alternatives to holding and repeated
pressing, choice timers that stretch or stop, text that grows and stays legible on
a dark picture, reduced motion, a gentle content note, and one-handed keyboard
play. No option changes what a choice means or what it writes.

> **Quick reference** — Layer: `Polish` · Priority: `Alpha` · Key deps: `Input, Small-Hands Interactions, Menus & Settings, Subtitles, Dialogue & Choices`

## Overview

*Last Seen Well* asks little of the hands and a lot of the eyes and the heart:
hold a stamp for three seconds, type a message one letter per key, read grey text
over a dark room, decide before a timer runs out, and watch a mother's stroke.
This system makes each of those reachable without changing what it means. A
player can turn every hold into press-to-start and press-to-stop, let a held key
keep typing, slow or switch off choice timers, enlarge every piece of text, put a
dark box behind it, hear the game in mono, cut screen-space motion, widen the
view, and play with one hand on the keyboard. Before a new game, one quiet card
says what the story contains. Most of these options belong to other systems
(Input stores the toggle, Subtitles draws the text); Accessibility decides which
options exist, their values and defaults, the rules every system keeps (no colour
alone, no flashing, nothing that requires hearing), and how each option preserves
the design. The project-wide checklist that per-screen UX specs consult,
`design/accessibility-requirements.md`, is a later UX design artifact built
from this GDD.

## Detailed Design

### Core Rules

1. **Options include; they never grade.** No option is a difficulty, unlocks or
   locks anything, changes what any choice writes, or is recorded in a save.
   Settings belong to the install (Menus Rule 15). Every option applies live,
   except where a row below says "from the next line" or "from the next press".
   Off or Standard is the default for every option, so the authored experience is
   what a player gets unless they ask for something else.

2. **The options.** From Alpha, Menus & Settings hosts an **Accessibility** page
   that lists every row below. A row owned by another page (Text, Controls,
   Display) also appears on that page; both rows write the same stored value, so
   a player finds the option wherever they look first.

   | Option | Values | Default | Applied by | Ships |
   |--------|--------|---------|------------|-------|
   | Text size (`TextScale`) | 100 / 125 / 150 / 200 % | 100 % | every text surface (Rule 8) | VS (Subtitles), Alpha (all) |
   | Text background | Off / On; opacity 40–90 % (`BoxOpacity`) | Off; 60 % | Subtitles, Dialogue options, interaction prompts | VS (Subtitles), Alpha (all) |
   | Sound captions | Off / On | Off | Subtitles | VS |
   | Reading speed (`LineScale`) | 0.5–3.0 in steps of 0.25 | 1.0 | Dialogue, Subtitles | VS |
   | Choice timers (`TimerScale`) | Standard (1.0) / Extended (2.0) / Off (0) | Standard | Dialogue, Resonance Triggers | VS |
   | Hold to toggle | Off / On | Off | Input (Rule 12) | VS |
   | Typing | One press per letter / Hold to type | One press per letter | Input, Small-Hands | Alpha |
   | Interaction prompts | Standard / Always | Standard | Exploration & Interaction | Alpha |
   | Reduce motion | Off / On | Off | Phone UI, Symbiosis Tracker, Character Performance, Menus | Alpha |
   | Field of view (`FovOffset`) | +0 / +5 / +10° | +0 | Camera | Alpha |
   | Mono audio | Off / On | Off | Audio | Alpha |
   | Brightness | Display's steps 0–20 | 10 | renderer (Menus Formula 4) | VS |
   | Content note | "Read again" | — | Menus & Settings | Alpha |

   Volumes stay on the Audio page only: they are for everyone. Rebinding stays on
   Controls (Rule 13).

3. **Before you start.** On the first launch (no settings file), after the
   brightness step (Menus Rule 18), one more screen shows five rows: Text size
   (with a live sample line), Text background, Sound captions, Hold to toggle and
   Choice timers, the line "You can change these any time in Settings", and
   Continue. A player who needs captions or large text never meets the prologue's
   first line without them (answers Subtitles Open Question 13). It ships with
   the Vertical Slice title screen, holding the rows that exist then.

4. **A content note before the story.** Choosing New Game shows one card before
   anything is written or loaded: one or two plain sentences naming what the
   story contains (a parent's stroke and death, grief, medical emergencies),
   authored by narrative, with Continue (focused) and Back to the title. No
   warning icon, no colour, no music, no "viewer discretion" register: the
   concept's audience is turned away by melodrama, and so is a grieving player.
   It shows on every New Game (one press) and can be read again from the
   Accessibility page. It names subjects, never events: it does not say when the
   stroke happens.

5. **The stroke stays whole.** No option changes the stroke at 21:52: the message
   typing itself, the misses, the droop, the slump, the phone's fall, the black
   glass or the title card. They are the game's spine and its meaning is that she
   loses control (Input Rule 4). What protects a player is the content note, Pause
   in every mode, and Watch asking for no input at all, so nothing in the stroke
   can be failed or must be pressed through. Camera already adds no motion to it
   (Camera Rule 11). Whether a sequence can be skipped is Menus Open Question 1;
   Accessibility adds no skip of its own.

6. **Every hold has a press alternative, and keeps its length.** With Hold to
   toggle on, every press-and-hold in the game becomes press to start, press again
   to stop: Use in Hands (stamp, give, pour, count a pulse), Erase in Typing, and
   Dialogue's Hold confirm (Approve all, *The Door*). Durations are unchanged: the
   stamp still takes `HoldConfirmTime`, the pulse still takes fifteen seconds. The
   wait is the meaning; the physical strain is not. Holds are not shortened by any
   option (answers Small-Hands Open Question 7). The toggle obeys Input's rules:
   a mode change or Menu cancels it and a fresh press is needed, and a paused hold
   never counts. An authored interruption that cancels a hold (vault *Clean
   Hands*: the radio's call) cancels a toggle the same way, so holding on past it
   takes a second, deliberate press. `HoldScale` stays at 1.0 and is not exposed
   at Alpha.

7. **Typing never needs one press per letter.** With *Hold to type*, a held key
   in Typing keeps typing the authored line at `AutoTypeInterval` (Formula 3)
   until it is released or the line is complete. The player still decides how
   much of the line she writes before she erases it (Small-Hands Rule 11), which
   is the choice that matters. With Hold to toggle also on, one press starts the
   typing and the next stops it. With the default, Input Rule 7 is unchanged: one
   press, one letter, key-repeat ignored.

8. **Choice timers stretch or stop; silence keeps its meaning.** Choice timers
   map to `TimerScale`: Standard 1.0, Extended 2.0, Off 0 (Resonance Triggers'
   names; Dialogue allows 0 or 1.0–3.0). Under Off a timed choice waits like any
   other. Silence is not lost, because every timed spoken choice already shows
   *Say nothing* as a visible option (Dialogue Rule 12): with timers off, saying
   nothing is still an answer, chosen rather than run out. On a Resonance Trigger
   under Off, *Calibrate* stays on screen, so Aegis's suppression is still one
   press away and still the firmware's answer; it just never takes the choice
   for her. The setting lives on the Text page from the Vertical Slice, beside
   Reading speed (answers Menus Open Question 10), and is mirrored here at Alpha.

9. **One text size, everywhere it fits.** `TextScale` scales every text the
   player reads drawn over the picture: lines, labels, captions, choice options,
   interaction prompts, menus, chapter cards and the Symbiosis Tracker's labels,
   plus the phone's text up to a cap (Formula 1). Text wraps and never truncates.
   No player-facing text is shorter than `MinTextHeight` at 1080p and 100 %
   (Formula 1). Diegetic text inside the 3D world (a sign, a label on a stamp)
   is not scaled; anything in it that a player needs is repeated as overlay text
   or a caption (answers Subtitles Open Question 12).

10. **Legible on a dark picture.** The Black Glass look is dark, cold and lit by
    one practical source, so text contrast is checked against the worst frame,
    not the average.
    - Overlay text meets 4.5:1 against what is behind it (WCAG 2.1 SC 1.4.3
      Contrast (Minimum)); focus outlines, sliders and the hold fill meet 3:1
      (SC 1.4.11 Non-text Contrast).
    - With Text background Off, the check is made on each shot's brightest frame
      (Subtitles' rule). Where it fails, the box is what fixes it for the player
      who needs it, and the shot's caption zone is re-authored if it fails often.
    - With Text background On at the default opacity, every Vertical Slice shot
      passes (Formula 2). Text background applies to subtitles, captions, choice
      options and prompts alike, from one setting.
    - The first-launch brightness step (Menus Rule 18) stays: a display that
      crushes near-black loses the face in the glass.

11. **Colour never carries information alone.** Every state that matters has a
    shape, a glyph or a word as well (WCAG 2.1 SC 1.4.1 Use of Color). The
    Night Desk's CONSISTENT and INCONSISTENT carry a shape and a label; the
    Tracker's lane states and lamp have line styles, shapes and text (vault).
    Because colour carries nothing alone, the game ships **no colour-blind filter**;
    the rule is checked by a greyscale screenshot of every screen with a state.

12. **Nothing flashes.** No content flashes more than three times in any one
    second, and no full-screen change goes from dark to bright in under
    `CurtainMinHold` (WCAG 2.1 SC 2.3.1 Three Flashes or Below Threshold).
    *FIRMWARE OVERRIDE* (Resonance Triggers) is text shown for `OverrideFlashTime`,
    never a luminance strobe. An Echo's glitch is a performance (a freeze, a
    repeat), never a strobing screen effect. Every shipped sequence passes a
    photosensitive-epilepsy analysis of its capture before release.

13. **Motion: little by default, less on request.** Camera already adds no shake,
    bob, sway, automatic recentre or zoom (Camera Rule 11). *Reduce motion* covers
    what remains:
    - UI that slides or drifts fades instead, in the same time (the on-screen
      phone leaving the frame at the slump fades over its 0.4 s).
    - Anything that pulses holds still (the Tracker's next node).
    - The Tracker's resolve beat becomes a static before and after of each object
      with its summary line (vault).
    - Screen-space distortion on an Echo glitch is removed; the performance,
      sound and caption stay, so the glitch still reads.
    - Character performance, authored shots and the stroke are unchanged
      (Rule 5).

    *Field of view* widens the follow camera only (Formula 4); authored shots
    keep their framing. Accessibility does not request the gamepad recentre
    (Camera Open Question 11): it would move the picture without the player, and
    gamepad is partial.

14. **Nothing requires hearing.** Every story sound has a caption key (Audio
    Rule 17) and captions are offered before the prologue (Rule 3). Mono audio
    sums every channel equally to both ears; since no direction carries required
    information, nothing is lost.

15. **One hand, one device, few keys.**
    - The whole game is playable with the keyboard alone, and with one hand on
      it after rebinding Use, Back, Erase and Move near each other (Vertical
      Slice rebinding, Menus Rule 16). This needs Look on keys (Open Questions 5).
    - No action needs two inputs at once: the action set has no chords (Input
      Rule 1) and nothing asks for rapid presses.
    - A first-time player needs W A S D, the mouse, E and Esc; every other verb is
      taught in the scene that needs it (Input Game Feel). *Interaction prompts:
      Always* shows the prompt at once (`PromptDelay` 0) whenever there is a
      focus, for players who need the cue.
    - Pause works everywhere, freezes every timer and hold (Menus Rule 12), and
      never chooses for the player.

16. **Narration scope: text-first, no screen reader before Full Vision.** Every
    menu and the Tracker are fully keyboard-navigable with a visible focus, and
    the Tracker's list view (vault) ships as a plain text table. Spoken menu
    narration and screen-reader output are not built through Alpha; most of the
    game is MetaHuman performance and reflected images that narration cannot
    carry, and the engine reference does not cover the API (Open Questions 8).

### States and Transitions

Accessibility has one small flow of its own, the screens before the story. Every
option is a stored value with no state.

| From | To | Trigger | Owner |
|------|----|---------|-------|
| Boot, no settings file | Brightness step | First launch | Menus & Settings |
| Brightness step | Before you start | Continue | Menus & Settings |
| Before you start | Title | Continue (values already applied live) | Menus & Settings |
| Boot, settings file present | Title | — | Menus & Settings |
| Title | Content note | New Game | Menus & Settings |
| Content note | Prologue loading (Watch) | Continue | Chapter & Scene Flow |
| Content note | Title | Back or Pause; nothing written | Menus & Settings |
| Accessibility page | Content note (read only) | "Read again"; Back returns to the page | Menus & Settings |

### Interactions with Other Systems

| System | Reads from Accessibility | Gives to Accessibility | Interface owner |
|--------|--------------------------|------------------------|-----------------|
| Input | Hold to toggle; Hold to type (a held form of Advance); key-bound Look | Mode changes that cancel a toggle; `ActiveDevice` | Input (stored values) |
| Small-Hands Interactions | Toggle and Hold to type behaviour | Verb hold times (unchanged), typing completion | Small-Hands |
| Dialogue & Choices | `TimerScale`, `LineScale`, toggle on Hold confirm | TimeoutOption always visible | Dialogue (meaning) |
| Resonance Triggers | `TimerScale` (Standard / Extended / Off) | *Calibrate* visible under Off | Resonance Triggers |
| Subtitles | `TextScale`, Text background, `BoxOpacity`, Sound captions | Contrast check per shot | Subtitles (drawing) |
| Exploration & Interaction | Prompts Always (`PromptDelay` 0); `TextScale` | — | Exploration |
| Camera | `FovOffset` | Profile FOVs and the FOV ceiling | Camera |
| Audio | Mono audio | Caption keys on story sounds | Audio |
| Menus & Settings | The Accessibility page, Before you start, content note card, mirrored rows | The settings store, page navigation | Menus (UI); Accessibility (rows, defaults) |
| Phone UI (provisional) | `TextScale` up to `ScaleCap_Phone`; Reduce motion | — | Phone UI |
| Symbiosis Tracker (provisional) | `TextScale`; Reduce motion; list view | — | Symbiosis Tracker |
| Character Performance | Reduce motion (glitch screen effects only) | — | Character Performance |
| Scripted Sequences (provisional) | Nothing: the stroke is not changed (Rule 5) | Sequences pass the flash analysis | Scripted Sequences |
| Chapter & Scene Flow | `TextScale` on cards | `CurtainMinHold` (no black flash) | Chapter & Scene Flow |

## Formulas

Every value marked `data file` lives in the Accessibility settings data, never in
code. Player settings are in the settings store (Menus Rule 15).

**1. The EffectiveTextHeight formula is defined as:**

`EffectiveTextHeight = max(BaseTextHeight_s, MinTextHeight) × min(TextScale, ScaleCap_s) × ViewportHeight / 1080`

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| BaseTextHeight_s | float | per surface, px at 1080p | data file (owning system) | Subtitles 36 px; prompts 24 px (Exploration); others set by their UX spec |
| MinTextHeight | float | default 24 px; safe 18–28 | data file | The floor for any player-facing text at 1080p and 100 % |
| TextScale | float | 1.0, 1.25, 1.5, 2.0 | input (player setting) | Text size |
| ScaleCap_s | float | default 2.0; Phone 1.5; safe 1.25–2.0 | data file | Largest scale a surface takes; the phone is a drawn object and must still read as a phone |
| ViewportHeight | int | ≥ 720 px | input | Render height |

**Output Range:** 24 px (1080p, 100 %) up to 176 px (2160p, 200 %, Subtitles'
44 px safe maximum).
**Example:** a prompt at 1440p and 150 %: max(24, 24) × 1.5 × 1440 / 1080 = 48 px.
Phone text at 200 % with a 28 px base (Phone UI's value, to be set by its spec) at
1080p: 28 × min(2.0, 1.5) = 42 px.

**2. The TextContrast formula is defined as:**

`TextContrast = (L_text + 0.05) / ((1 − α) × L_bg + 0.05)`, required `≥ ContrastTarget`

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| L_text | float | 0–1 | calculated | WCAG relative luminance of the text colour. Subtitles' `TextLuminance` 0.85 read as an sRGB grey gives 0.692 |
| α | float | 0 (box Off) or 0.4–0.9 | input (`BoxOpacity`) | Opacity of the black box behind the text |
| L_bg | float | 0–1 | calculated (screenshot) | Relative luminance of the 95th-percentile pixel behind the text area on the shot's brightest frame |
| ContrastTarget | float | 4.5 | constant | WCAG 2.1 SC 1.4.3 for text; 3.0 for non-text UI (SC 1.4.11) |

**Output Range:** 1–21. The text's shadow is ignored, so the result is
conservative.
**Example:** a fluorescent-lit wall behind the text, L_bg 0.5. Box Off:
0.742 / 0.55 = 1.35, fail. Box at the default 60 %: 0.742 / (0.4 × 0.5 + 0.05) =
2.97, fail. At 80 %: 0.742 / 0.15 = 4.95, pass. At 90 % the box passes even over
pure white (0.742 / 0.15 = 4.95). At 60 % it passes whenever L_bg ≤ 0.287. So the
default opacity is safe only if no Vertical Slice caption zone is brighter than
that (Open Questions 7).

**3. The TypedCount formula is defined as:**

`TypedCount = 1 + floor(max(0, D − AutoTypeDelay) / AutoTypeInterval)`, capped at the graphemes left in the line

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| D | float | ≥ 0 s | input | Advance held time from key-down; under Hold to toggle, from the starting press |
| AutoTypeDelay | float | default 0.35 s; safe 0.2–1.0 | data file | A tap still types exactly one letter. Equals Input's `HoldThreshold` |
| AutoTypeInterval | float | default 0.11 s; safe 0.06–0.30 | data file | Matches the stroke's `TypeInterval`, so held typing has her rhythm |

**Output Range:** 1 to the letters remaining. Only with *Hold to type* on; with it
off, each key-down types one (Input Rule 7).
**Example:** held 1.0 s: 1 + floor(0.65 / 0.11) = 6 letters. Tapped for 0.2 s:
1 letter.

**4. The FollowFov formula is defined as:**

`FollowFov = min(ProfileFov + FovOffset, FovCeiling)`

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| ProfileFov | float | 45–75° | data file (Camera) | The follow profile's horizontal FOV at 16:9 |
| FovOffset | float | 0, 5 or 10° | input (player setting) | Field of view option |
| FovCeiling | float | 75° | constant (Camera's safe maximum) | No profile is pushed past Camera's range |

**Output Range:** 45–75°. Authored shots ignore it.
**Example:** a 60° profile at +10: 70°. A 70° profile at +10: 80, clamped to 75°.

## Edge Cases

- **If Hold to toggle changes while a hold is in progress**: it cannot; the
  setting is changed in Menu, and opening Menu already cancelled the hold (Input
  Rule 5). The new setting applies from the next press.
- **If a toggled hold is running and Back is pressed**: Back wins, the hold
  reports *cancelled*, and the toggle resets to off (Input edge cases).
- **If Hold to type and Hold to toggle are both on and the line completes**:
  typing stops at the line's end and the toggle resets to off; a further press
  does nothing until an Erase.
- **If Erase is pressed while Advance is held under Hold to type**: the newest
  key-down wins; typing stops, Erase runs, and typing resumes only on a fresh
  Advance key-down.
- **If Choice timers is Off and the player never chooses**: the choice waits
  indefinitely. No idle nudge, hint or default; the scene's ambient life goes on.
- **If Choice timers changes during a timed choice**: Dialogue's edge case applies
  on Menu close: the remaining fraction is kept, and at Off the timer and its rule
  disappear.
- **If Text size is 200 % and a choice's options do not fit**: each option wraps
  and the option block grows upward; an authored choice whose options at 200 %
  exceed the area is an authoring warning naming the choice, as Subtitles warns
  for a line that pages at 100 %.
- **If a surface's text at its cap still does not fit** (phone text at 1.5): it
  wraps onto more lines inside the surface; it never truncates or overflows the
  surface, and the screenshot check at 200 % catches it.
- **If Back or Pause is pressed on the content note**: the title returns and
  nothing is written. On Before you start, Back and Pause do nothing; only
  Continue leaves, so the screen is not skipped by a stray key.
- **If the window loses focus on the content note or Before you start**: nothing
  happens; the screen waits.
- **If Reduce motion is on during the stroke**: the phone's slide out of frame
  becomes a 0.4 s fade; everything else plays as authored.
- **If Reduce motion is on during a glitch under a hazard marker**: the freeze or
  repeat, its sound and its caption play; only screen-space distortion is
  dropped.
- **If `FovOffset` loads outside 0–10°**: it is clamped into range and one error
  is logged.
- **If Mono audio is on**: every sound is summed equally to both channels; story
  captions are unaffected.
- **If authored content fails the flash analysis**: it is a release-blocking
  content bug, fixed in the content; no option hides it.
- **If no mouse is connected**: menus run on keys (Menus Rule 19); Look runs on
  its key binding once Input provides one (Open Questions 5).
- **If a data value here loads outside its safe range** (`MinTextHeight`,
  `ScaleCap_s`, `AutoTypeDelay`, `AutoTypeInterval`): it is clamped into range
  and one error is logged.

## Dependencies

**Upstream (Accessibility depends on):**

| System | Hard / Soft | What it needs | Status |
|--------|-------------|---------------|--------|
| Input | Hard | Hold to toggle (Rule 12) extended to Dialogue's Hold confirm; a held form of Advance; key-bound Look | Designed; changes requested (Open Questions 5) |
| Small-Hands Interactions | Hard | Holds that honour the toggle; typing that honours Hold to type | Designed |
| Menus & Settings | Hard | The Accessibility page, mirrored rows, Before you start, the content note card | Designed; requests are **provisional** |
| Subtitles | Hard | `TextScale`, Text background, `BoxOpacity`, Sound captions; the per-shot contrast check | Designed |
| Dialogue & Choices | Hard | `TimerScale`, `LineScale`, a visible TimeoutOption, toggle on Hold confirm | Designed |
| Resonance Triggers | Soft | `TimerScale` presets; *Calibrate* visible under Off | Designed |
| Camera | Soft | `FovOffset` on follow profiles; no camera motion of its own | Designed |
| Audio | Soft | Mono downmix; caption keys on every story sound | Designed |
| Exploration & Interaction | Soft | Prompts Always (`PromptDelay` 0); prompt text scaled | Designed |
| Character Performance | Soft | Glitch screen effects separable from the performance | Designed |
| Chapter & Scene Flow | Soft | Card text scaled; `CurtainMinHold` | Designed |
| Phone UI | Soft | Text to `ScaleCap_Phone`; slide becomes fade | **Provisional** (no GDD) |
| Symbiosis Tracker | Soft | Text scaling to 200 %, list view, static resolve beat, shape-plus-colour states | **Provisional** (no GDD) |
| Scripted Sequences | Soft | The stroke unchanged; sequences pass the flash analysis | **Provisional** (no GDD) |

**Downstream:** none. Accessibility is a leaf. The future
`design/accessibility-requirements.md` (the UX design pass) is derived from it.

**Bidirectional check:** the systems index lists Input, Small-Hands Interactions,
Menus & Settings and Subtitles. **Missing edges:** Dialogue & Choices →
Accessibility (Hard; Dialogue Open Question 12 also asks for it), and Soft edges
from Resonance Triggers, Camera, Audio, Exploration & Interaction, Character
Performance, Chapter & Scene Flow, Phone UI, Symbiosis Tracker and Scripted
Sequences. Input, Small-Hands, Menus, Subtitles, Dialogue, Camera, Audio and
Exploration already name Accessibility.

## Visual/Audio Requirements

Accessibility draws through other systems. Its own requirements:

- **Content note and Before you start:** the menus' style (Menus
  Visual/Audio), uncoloured, plain text on black, no icon, no sound. The note is
  the quietest screen in the game.
- **Live sample:** Before you start and the Accessibility page show a sample
  subtitle line over a still from the bathroom at the current text size and
  background, so the player sees the effect before the story.
- **Focus:** every focused item has an outline meeting 3:1 against its
  surroundings (SC 1.4.11), never colour alone.
- **Audio:** none of its own.

## Game Feel

- A toggled hold feels like a hold: the stamp comes down at the same rate and the
  fill fills the same way; only the hand is free.
- Held typing keeps her rhythm (`AutoTypeInterval` = the stroke's `TypeInterval`),
  so it reads as her typing, not a macro.
- Under timers Off, a dangerous scene still feels dangerous through performance
  and sound; only the clock is gone.

## UI Requirements

- **The Accessibility page** (Alpha): the rows of Rule 2 in that order, grouped
  Text, Timing, Controls, Motion, Audio; each with a one-line description; a
  "Reset this page" with Menus' confirm.
- **Before you start** (first launch, from the Vertical Slice): five rows, the
  sample line and Continue (Rule 3).
- **The content note card** (New Game, from the Vertical Slice) and its read-only
  copy (Rule 4).
- Every screen reachable and operable by keyboard alone, with a visible focus
  (WCAG 2.1 SC 2.1.1 Keyboard, SC 2.4.7 Focus Visible).
- Every screen readable at 200 % without truncation, checked by screenshot.

> **📌 UX Flag — Accessibility**: this system has UI requirements. In
> Pre-Production, run the UX design pass for the Accessibility page, Before you start
> and the content note card, and author `design/accessibility-requirements.md`
> (contrast targets, `MinTextHeight`, the greyscale and flash checks) so every
> per-screen spec consults it.

## Cross-References

| Referenced document | What this GDD uses from it | Status |
|---------------------|----------------------------|--------|
| `design/gdd/game-concept.md`: Anti-Pillars, Target Player Profile, Visual Identity Anchor | No skill challenge or meters; "melodrama" turns players away; dark practical lighting | Approved concept |
| `design/gdd/input.md`: Rules 1, 4, 5, 7, 12; Formula 4 | Closed action set, Watch, toggle and its cancels, `HoldThreshold`, `HoldScale` | Designed |
| `design/gdd/small-hands-interactions.md`: Rules 9–11; Formula 1; Open Question 7 | Hold verbs and lengths (stamp 3.0 s, pulse 15 s); erase decision | Designed |
| `design/gdd/dialogue-and-choices.md`: Rule 12; Formulas 1–2; Open Questions 5, 12 | `TimerScale`, `LineScale`, *Say nothing* as TimeoutOption, Hold confirm | Designed |
| `design/gdd/subtitles.md`: Rules 9–13; Formulas 1, 6; Open Questions 2, 12, 13 | Text sizes, box, captions, `TextLuminance` | Designed |
| `design/gdd/menus-and-settings.md`: Rules 12, 13, 15, 16, 18, 19; Open Questions 1, 10 | Pages, store, brightness step, no Skip | Designed |
| `design/gdd/resonance-triggers.md`: Rule 7; `OverrideFlashTime` | Standard / Extended / Off; the override text | Designed |
| `design/gdd/camera.md`: Rule 11; Open Question 11 | No camera motion; FOV range; recentre declined | Designed |
| `design/gdd/audio.md`: Rule 17; later tiers | Captioned story sounds; mono at Alpha | Designed |
| `design/gdd/exploration-and-interaction.md`: prompt spec | `PromptDelay`, 24 px prompts, Always option | Designed |
| `design/gdd/chapter-and-scene-flow.md` | `CurtainMinHold`, cards | Designed |
| `design/quick-specs/prologue-stroke-sequence-2026-11-08.md`; `Source/LastSeenWell/SPhone.cpp` | Stroke stages; 0.4 s phone slide; `TypeInterval` 0.11 s; a 0.15 s key highlight (small, not a flash) | Written / Built |
| Vault `design/Julian Hacking Puzzles.md` and `mechanics/Symbiosis Tracker.md`: Accessibility | Toggle holds, timer off, shape plus colour, list view, reduce motion, 200 % text, screen-reader lists | Owner's vault |
| Game Accessibility Guidelines; Xbox Accessibility Guidelines; WCAG 2.1 AA | Named as the standards these rules follow | External |
| `design/accessibility-requirements.md` | Project-wide checklist derived from this GDD | Future (the UX design pass) |

## Acceptance Criteria

- **[Auto]** criteria are UE Automation Specs in
  `Source/LastSeenWell/Private/Tests/Accessibility/`, with injected events, clock
  and settings, no device.
- **[Manual]** criteria need a look and leave a retained screenshot in
  `production/qa/evidence/`.

1. [Auto] **GIVEN** the same scene played with every option at default and with
   every option changed **WHEN** the same options are confirmed **THEN** the Game
   State writes are identical and no save contains a setting. (Rule 1)
2. [Manual] **GIVEN** the Alpha build **WHEN** the Accessibility page opens
   **THEN** all thirteen rows of Rule 2 appear, and changing Hold to toggle there
   changes the Controls row too. (Rule 2)
3. [Auto] **GIVEN** no settings file **WHEN** the game boots **THEN** the
   brightness step, then Before you start, then the title appear; **GIVEN** a
   settings file **THEN** the title appears directly. (Rule 3)
4. [Manual] **GIVEN** the title **WHEN** New Game is chosen **THEN** the content
   note shows with Continue focused, no icon or colour; Back returns to the title
   and no slot changed. Screenshot. (Rule 4)
5. [Auto] **GIVEN** every option changed, Reduce motion included **WHEN** the
   stroke runs **THEN** every stage starts at the same time as at defaults
   (± one frame) and only the phone's exit is a fade. (Rules 5, 13)
6. [Auto] **GIVEN** Hold to toggle on, `HoldConfirmTime` 3.0 s **WHEN** Use is
   pressed at 0 s on the stamp and not pressed again **THEN** the stamp completes
   at 3.0 s; the same on Dialogue's Approve all; Erase starts on one press and
   stops on the next. Menu at 1.0 s cancels it and the toggle resets. (Rule 6)
7. [Auto] **GIVEN** Hold to type on **WHEN** a key is held 1.0 s in Typing
   **THEN** 6 letters are typed; a 0.2 s tap types 1; with it off, a 2 s hold
   types 1. (Rule 7, Formula 3)
8. [Auto] **GIVEN** a timed spoken choice of `ChoiceTime` 5.08 s **WHEN** Choice
   timers is Extended **THEN** it times out at 10.16 s; **WHEN** Off **THEN** it
   never times out after 600 s injected, and *Say nothing* is shown and
   selectable. (Rule 8)
9. [Manual] **GIVEN** 200 % text **WHEN** every Vertical Slice screen, a
   four-option choice, a prompt, a card and the phone are screenshotted at 1080p
   **THEN** no text is truncated or outside title-safe, and the phone's text is
   at 1.5×. (Rule 9)
10. [Auto] **F1 — GIVEN** a prompt base of 24 px **THEN** 1440p at 150 % gives
    48 px; a surface base of 18 px at 1080p and 100 % gives 24 px; a phone base
    of 28 px at 200 % gives 42 px. (Formula 1)
11. [Manual] **GIVEN** Text background On at the default opacity **WHEN** each
    Vertical Slice shot's brightest frame is measured in the caption zone **THEN**
    TextContrast ≥ 4.5 in every shot, and focus outlines ≥ 3.0. (Rule 10)
12. [Auto] **F2 — GIVEN** L_text 0.692 **THEN** L_bg 0.5 gives 2.97 at α 0.6 and
    4.95 at α 0.8; L_bg 1.0 at α 0.9 gives 4.95. (Formula 2)
13. [Manual] **GIVEN** every screen with a state (Night Desk stamps, Tracker,
    options with a hazard marker) **WHEN** screenshotted in greyscale **THEN**
    every state is still distinguishable. (Rule 11)
14. [Manual] **GIVEN** captures of the stroke, every sequence and a Resonance
    timeout **WHEN** run through a photosensitive-epilepsy analysis **THEN** all
    pass, with no more than three flashes in any second. (Rule 12)
15. [Manual] **GIVEN** Reduce motion on **WHEN** the Tracker's resolve beat and a
    hazard glitch play **THEN** the beat is a static before and after with its
    summary line and the glitch has no screen distortion but keeps its caption.
    (Rule 13)
16. [Auto] **F4 — GIVEN** a 60° profile **THEN** +10 gives 70°; a 70° profile at
    +10 gives 75°; an authored shot is unchanged. (Formula 4)
17. [Manual] **GIVEN** Mono audio on and Sound captions on **WHEN** the prologue
    plays with one ear covered **THEN** every story sound is heard and every one
    in Audio Rule 17's list is captioned. (Rule 14)
18. [Manual] **GIVEN** a keyboard only, with Use, Back and Erase rebound within
    reach of W A S D **WHEN** the prologue evening and a Choice are played with
    one hand **THEN** they complete with no chord and no mouse. Needs key Look.
    (Rule 15)
19. [Manual] **GIVEN** *Interaction prompts: Always* **WHEN** she faces the kettle
    **THEN** the prompt shows on the focus frame with no delay. (Rule 15)
20. [Manual] **GIVEN** keyboard only **WHEN** every menu, Before you start, the
    content note and the Tracker list view are navigated **THEN** every item is
    reachable and the focus is always visible. (Rule 16)

## Open Questions

| # | Question | Owner | Resolve by |
|---|----------|-------|------------|
| 1 | MAJOR — confirmed 2026-11-08 (user accepted the pick): the stroke stays whole for every player; protection is a gentle content note on every New Game, Pause, and Watch needing no input (picked). Alternative: an Accessibility toggle that skips or softens distressing sequences (the stroke, the Doyle call). Menus Open Question 1 (no Skip in VS) stands either way. | User (creative-director) + narrative-director | Before VS sprint planning |
| 2 | MAJOR — confirmed 2026-11-08 (user accepted the pick): holds keep their length and Hold to toggle is the only hold alternative; the 15 s pulse stays 15 s (picked). Alternative: a hold-length scale (for example 0.5×) on `VerbHoldTime`. Answers Small-Hands Open Question 7. | User + game-designer | Alpha |
| 3 | MAJOR — confirmed 2026-11-08 (user accepted the pick): one Text size scales every overlay text surface, with the phone capped at 1.5× (picked). Alternative: a subtitle size and a separate interface size. Answers Subtitles Open Question 12. | User + ux-designer | Before the UX design pass |
| 4 | MAJOR — confirmed 2026-11-08 (user accepted the pick): no screen reader or spoken menu narration through Alpha; text-first views and full keyboard navigation instead (picked). Alternative: menu and Tracker narration at Alpha, as the vault proposes for the Night Desk queue and the Tracker. | User + ux-designer | Alpha |
| 5 | Input changes requested: Rule 12's toggle must also cover Dialogue's Hold confirm in Choice (Dialogue Open Question 5); Rule 7 needs a held form of Advance for Hold to type; Look needs a key binding (arrow keys) for keyboard-only and one-handed play. | Input owner | Next Input revision |
| 6 | Menus requests: Rule 16's Text page lacks Subtitles Rule 13's rows (Text size, Background, opacity, Sound captions, Reading speed) and Choice timers; Before you start and the content note card are new screens. | Menus designer | Before VS UI build |
| 7 | Contrast: is Subtitles' `TextLuminance` an sRGB grey or linear? At the default 60 % box, text fails 4.5:1 over caption zones brighter than L ≈ 0.29; raise the default `BoxOpacity` to 0.8 if any VS shot is that bright. | Subtitles owner + ux-designer | VS screenshot pass |
| 8 | NOT SOURCEABLE — a mono downmix is not covered by `docs/engine-reference/unreal/modules/audio.md`; screen-reader or OS text-to-speech output is not covered by `docs/engine-reference/unreal/modules/ui.md` → becomes an ADR before either is built. | lead-programmer | Alpha |
| 9 | The vault's Night Desk timing offers ×1.5, ×2 or off; Resonance Triggers ships Standard 1.0, Extended 2.0, Off. This GDD follows Resonance (×1.5 dropped). Confirm. | User | Alpha |
| 10 | The content note's wording needs a sensitivity read by someone with lived experience of a parent's stroke. | narrative-director | Before VS |
| 11 | Should the pause menu let a player reread the last few lines (missed text, cognitive load)? Not built; it would not break Menus Rule 20, since lines are not progress. | ux-designer | Full Vision |
| 12 | Which photosensitive-epilepsy analysis tool runs on sequence captures, and in which pipeline? | qa-lead | Before Alpha |
| 13 | Add the missing systems-index edges (Dependencies). | Producer | Next systems-index update |
