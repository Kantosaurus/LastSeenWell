# Symbiosis Tracker

> **Status**: Designed — pending design review
> **Author**: user + Claude (game-designer)
> **Last Updated**: 2026-11-08
> **Last Verified**: 2026-11-08
> **Implements Pillar**: Meaningful Player Agency (primary); Intertwined Fates

## Summary

The Symbiosis Tracker is the quiet screen between chapters. It shows what the
player's choices did to someone else's home: one place per POV, and each tracked
crossing drawn as an object in the place it lands, with a thread back to the
chapter that caused it. It never shows a number, a bar, a branch or an outcome
that did not happen, and it shows an object's new state only after the player has
met that object in the world. The MVP draws one thread and one object: the second
mug in Rhea's kitchen.

> **Quick reference** — Layer: `Presentation` · Priority: `MVP` · Key deps: `Synergy Mechanic, Chapter & Scene Flow, Input`

## Overview

The metrics in *Last Seen Well* are hidden, so the player needs some other way to
know that their choices matter. The Tracker is that way. When a chapter ends, the
screen stays black for a moment and then shows three small rooms: Leo's flat,
Vance's desk and Rhea's kitchen. A thin thread draws from the room of the
character the player just was to an object in someone else's room: "Vance ·
08:14" runs to the outline of the second mug in Rhea's kitchen. The Tracker does
not say what happened to the mug. The player finds out with their own hands in the
next chapter. When they come back to the Tracker, the mug is drawn as it now is,
and focusing it gives one plain line naming the cause. The player never chooses a
chapter here. *Play* continues the story in its fixed order. The Tracker exists
for Pillar 3, *by the end, the player knows which choices brought them there*,
and does it with objects rather than meters.

## Detailed Design

### Core Rules

1. **The Tracker opens only on a hand-off, and it only continues.** It opens when
   Chapter & Scene Flow hands off with After = Tracker, over the curtain, after
   every `ChapterCompleted` listener has run (Synergy has resolved choice-driven
   crossings by then). It never opens inside a chapter, and the title screen does
   not lead to it. Its one action, *Play*, continues the fixed running order (Flow
   Rule 1 and its Open Question 4). The player never picks, skips or replays a
   chapter. The GDD's "chapter select screens" means the screen between chapters,
   not a way to choose one (vault *Open Questions* #18).

2. **It shows places, not a diagram.** Each POV has one **place** (data): Julian,
   Leo's flat; Rhea, her kitchen; Vance, his desk in the research wing. Each place
   is a small still room on black, lit by one practical source (Black Glass). A
   place is **unlit**, meaning its name and a dark outline only, until its POV has
   a completed chapter at or before the current index. After that it is **lit**.
   The prologue's POV, Rhea's mother, has no place. Three more things are on
   screen:
   - the tear-off calendar's page, in Leo's flat, showing the Day of the next
     entry, or of the last chapter on the final visit;
   - the **Next line**: "Next · Rhea · Day 11 · 07:40";
   - the confirm control.

   These never appear: lanes, chapter nodes or chapter numbers, the titles of
   future chapters, endings, choices the player did not make, and any metric as a
   number, a bar or a word (anti-pillars *Not a flowchart* and *Not a meter
   game*).

3. **Only tracked crossings appear, and only through Synergy.** Each non-Dormant
   tracked crossing (Synergy Rule 7: a crossing with one effect object) is drawn
   in two parts:
   - its object, in its target POV's place, at a slot set in the Tracker's data;
   - a thread from the source POV's place, labelled with the source chapter's
     display name ("Vance · 08:14").

   Quiet crossings and Dormant crossings never appear. The Tracker reads from two
   systems only:
   - from Synergy: crossing rows, `GetOutcome`, state labels, EdgeState and
     Look-closer lines;
   - from the hand-off: the running order with each entry's POV, Day, display name
     and time, plus the chapter just completed.

   It reads no Game State key, which answers Game State Open Question 10: the
   index's edges are right.

4. **Each crossing has one display state**, computed when the Tracker opens from
   running-order indices (see States and Transitions): Hidden, Waiting, Arrived or
   Landed.

5. **World first: a new state is shown only after its target chapter is played.**
   An **Arrived** crossing (source completed, target not yet) draws its thread to
   the object's usual place. The object appears as an outline with its name only
   ("The second mug"). Focusing it shows the arrival template: "Something from
   08:14 is waiting in Rhea's kitchen." Every outcome draws the same thread, so an
   Arrived crossing tells the player that a chapter reached that home, never what
   it did there. The reason: the effect is met by the hands in the target
   chapter's first scene (Synergy Rule 8a) and earns its "wait —" there (Synergy
   *Game Feel*). The Tracker then confirms what the world already showed. This is
   a MAJOR decision (Open Question 1).

6. **A Landed object shows what happened, and only that.** It is drawn in its
   current state with Synergy's state label (five words or fewer). EdgeState sets
   the thread's style:
   - **Opened**: a solid thread.
   - **Closed**: a broken thread with a small cross, and the prior state struck
     through. The prior state is the row's Default label: "~~poured away~~ one
     mug".

   The struck prior state is the only non-current state the Tracker ever shows.
   It is what was there before, not a branch the player missed. A Deferred mug is
   Opened ("Second mug: poured away"). There is no fourth "unchanged" style, which
   answers Synergy Open Question 11. Focusing a Landed object shows Synergy's
   Look-closer line for its outcome.

7. **The resolve beat.** When the Tracker opens, the screen fades in. Then each
   change since the previous Tracker visit (Formula 1) plays one at a time:
   - **Landings first.** An outline becomes its state; on a Closed edge, the
     prior state is struck through.
   - **Then arrivals.** A thread draws from the source place to the outline.

   Then the summary line appears, from data templates: "One thing changed." for
   landings, "One thing went on to someone else." for arrivals, both when there
   are both, and no line when ChangeCount is 0. Changes beyond `MaxAnimated`
   appear together with the summary. Any Use press or Choose direction press
   during the beat ends it at once, in its final state. The summary line always
   shows, even when the beat is skipped.

8. **Input uses Choice mode.** On opening, the Tracker requests Choice (an
   amendment to Input Rule 3; Open Question 3).
   - **What takes focus:** every shown object (Arrived or Landed) and the confirm
     control.
   - **Moving focus:** Choose moves it to the nearest focusable in the pressed
     direction. Mouse hover focuses what is under the pointer.
   - **Focus starts on the confirm control.** A Look-closer line is one deliberate
     move away, so the screen alone never explains the cause.
   - **Focusing an object** opens its focus panel beneath it, holding the
     Look-closer line or the arrival template. Moving focus away closes the panel.
     Back is not needed, and it is not live in Choice.
   - **Use pressed** confirms only when the confirm control has focus. On an
     object it does nothing beyond focusing it.
   - **Confirm is live** from `PlayLiveAt` (Formula 3).
   - **Pause** opens the Menu overlay. The Tracker freezes (resolve beat, fades,
     arm delay) and continues when Menu closes.

9. **Leaving.** The confirm control reads *Play* when the hand-off names a next
   entry and *Close* when there is none (the final visit). On confirm, the
   Tracker:
   1. stops taking input;
   2. fades to the curtain's black over `FadeOut`;
   3. calls Chapter & Scene Flow exactly once: *Play* loads the next entry (Flow
      then requests Watch), and *Close* runs the Title hand-off.

   Flow needs one amendment for this: an entry whose After is Tracker and which
   has no next entry (Open Question 4).

10. **The Tracker keeps no state of its own.** Everything on screen is computed
    when it opens, from Synergy and the hand-off. It writes nothing to Game State,
    and Save/Load saves none of it (Save/Load Rule 6). Opening the same hand-off
    again gives the same screen and the same resolve beat. That resolves Save/Load
    Open Question 7: *Continue* after quitting during the Tracker reopens the
    Tracker and replays the beat. Flow's edge case "resume starts the next entry"
    should read "replays the finished chapter's hand-off" (Open Question 5).

11. **Where the Tracker appears in the MVP.** The running order data is:
    - prologue: Next;
    - `ch09`: Next;
    - `ch10`: Tracker;
    - `ch11`: Tracker (the final visit, *Close*), then Title.

    It does not appear after the Night Desk. The `ch09` → `ch10` crossing is
    quiet and has to land cold at 08:14 ("I stamped that"). A Tracker there could
    only show the mug Waiting on Vance, which would tell the player which 08:14
    choice matters before they have read the batch. That would bias the very
    choice the hypothesis measures. This answers Flow Open Question 9 and Synergy
    Open Question 4: the Tracker comes both before `ch11` (without the state) and
    after it (with the state). In the full game it appears after every POV
    chapter, as the vault has it, set in data.

12. **Each tier adds to it. Later tiers are described here, not built.**

    | Tier | Adds |
    |---|---|
    | **MVP** | Three places, the calendar page, the Next line. Arrived and Landed states. One thread (`SecondMug`). The resolve beat and summary line. Look-closer on focus. Choice input (keyboard, mouse, gamepad core). The final visit. A text label on every object. |
    | **Vertical Slice** | The Waiting state (dotted thread, an outline with "?", "Second mug · depends on Vance") for crossings whose source has not been played. Category glyphs: door (Path), speech mark (Dialogue), shield (Security). A read-only view from the pause menu (Menus & Settings asks for it). List view, which doubles as the screen-reader view. Reduce motion. Opened and closed tones, captioned (Audio). Braided chapters: a segment's crossings draw in that POV's place. |
    | **Alpha** | Band-driven (`AtTargetStart`) crossings. `OnTheNight` crossings shown as Waiting until an ending. Colour-blind palette checks and 200% text scaling (Accessibility). |
    | **Full Vision** | A final visit after an ending, with every object in its final state, then the title (Rhea's chat list). Chapter replay from a finished run's final visit (Flow Open Question 4, Save/Load Open Question 2). |

    The vault's "shelf" is the places themselves. A Landed object stays in its
    place, in its latest state, on every later visit.

### States and Transitions

**The screen.**

| From | To | Trigger | Requested by |
|---|---|---|---|
| Closed | Opening | Hand-off with After = Tracker (curtain down) | Chapter & Scene Flow |
| Opening | Resolving | `FadeIn` complete | this system |
| Resolving | Reading | All changes shown and summary in (Formula 2), or a skip press | this system / player |
| Reading | Leaving | Use on the confirm control at or after `PlayLiveAt` | player |
| Leaving | Closed | `FadeOut` complete; Flow's *Play* or Title called | this system |
| Opening, Resolving, Reading, Leaving | (same, frozen) | Menu overlay open | Menus & Settings |

**A crossing on the screen.** `Cur` is the index of the chapter just completed.
All other values come from Synergy's rows and the running order.

| Display state | Holds when | Shows | Focus panel |
|---|---|---|---|
| **Hidden** | Quiet row; target not in the running order (Dormant); or, before the Vertical Slice, any row that would be Waiting | Nothing | — |
| **Waiting** (VS) | `Index(Source) > Cur`; or an `OnTheNight` row before an ending (Alpha) | Dotted thread, outline with "?" | "Second mug · depends on Vance" |
| **Arrived** | `Index(Source) ≤ Cur < Index(Target)` | Solid thin thread; outline and name | Arrival template |
| **Landed** | `Index(Target) ≤ Cur` | Object in its state; label; Opened or Closed style | Synergy's Look-closer line |

### Interactions with Other Systems

| System | Reads from the Tracker | Gives to the Tracker | Interface owner |
|---|---|---|---|
| Synergy Mechanic | — | Rows (Source, Target, Object, Tier, Default and variant labels), `GetOutcome`, EdgeState, Look-closer lines | Synergy |
| Chapter & Scene Flow | *Play* (load the next entry) or *Close* (Title hand-off), once | The Tracker hand-off: chapter just completed, next entry or none, the running order with POV, Day, display name and time per entry | Chapter & Scene Flow |
| Input | A request for Choice on opening | Choose, Use *pressed*, `ActiveDevice` for glyphs; Pause goes to Menu | Input |
| Menus & Settings (VS) | Frozen while Menu is open; a read-only view on request (VS) | The Menu overlay; the reduce-motion setting | Menus & Settings |
| Save/Load (VS) | — | Nothing directly: a resume replays the hand-off, which opens the Tracker | Chapter & Scene Flow |
| Audio (VS) | Change events (landed Opened, landed Closed, arrived) with timings | — | Tracker (events); Audio (sound) |
| Accessibility (Alpha) | List-view rows | Text scale, palette | Accessibility |
| Game State & Flags | — | Nothing: no direct reads | — |

## Formulas

Values marked `data file` live in the Tracker settings. A value outside its safe
range is clamped and one error is logged. Times are measured from the moment the
Tracker opens. They use the game's clock, which is frozen while Menu is open.

**1. The ChangeCount formula is defined as:**

`ChangeCount = |{x ∈ T : Prev < Index(Target(x)) ≤ Cur}| + |{x ∈ T : Prev < Index(Source(x)) ≤ Cur < Index(Target(x))}|`

**Variables:**
| Variable | Type | Range | Source | Description |
|---|---|---|---|---|
| T | set | 0+ rows | calculated (Synergy rows) | Tracked, non-Dormant crossings that are not Hidden |
| Cur | int | 0–22 | input (hand-off) | Index of the chapter just completed |
| Prev | int | −1–21 | calculated (running order) | Index of the latest earlier entry whose After is Tracker; −1 if there is none |
| Index(·) | int | 0–22 | calculated (running order) | A chapter's position |

The first term counts landings; the second counts arrivals. A crossing whose
source and target both fall in the interval counts once, as a landing.

**Output Range:** 0 or more. With `MaxImports` 3 and writer rule 1, one visit
between two single chapters is typically 1–4.
**Example:** after `ch10`, Prev is −1 and Cur is 2. `SecondMug` (source 2, target
3) is 1 arrival, `NightDeskRows` is quiet and not in T, so ChangeCount = 1. After
`ch11`, Prev is 2 and Cur is 3: `SecondMug` lands, so ChangeCount = 1.

**2. The ResolveTime formula is defined as:**

`ResolveTime = FadeIn + A × ChangeTime + max(0, A − 1) × ChangeGap + [ChangeCount > 0] × SummaryIn`, where `A = min(ChangeCount, MaxAnimated)`

**Variables:**
| Variable | Type | Range | Source | Description |
|---|---|---|---|---|
| FadeIn | float | default 1.0 s; safe 0.3–2.0 | data file | The screen rising out of the curtain's black |
| ChangeTime | float | default 1.5 s; safe 0.5–3.0 (0 under reduce motion, VS) | data file | One thread drawing, or one outline turning into its state. About the pace of handwriting |
| ChangeGap | float | default 0.4 s; safe 0–1.0 | data file | The pause between two changes, so each is seen alone |
| SummaryIn | float | default 0.75 s; safe 0.3–1.5 | data file | The summary line fading in |
| MaxAnimated | int | default 4; safe 3–6 | data file | The most changes played one by one. The rest appear with the summary |
| ChangeCount | int | 0+ | calculated (Formula 1) | Changes this visit |

**Output Range:** 0.3 s (no changes, shortest fade) to 26.5 s at the top of every
safe range. With the defaults, 1.0–8.95 s.
**Example:** MVP, ChangeCount 1: 1.0 + 1.5 + 0 + 0.75 = **3.25 s**. With
ChangeCount 5, four play one by one: 1.0 + 6.0 + 1.2 + 0.75 = **8.95 s**, and
the fifth appears with the summary. With ChangeCount 0: **1.0 s** and no summary
line.

**3. The PlayLiveAt formula is defined as:**

`PlayLiveAt = min(ResolveTime, SkipAt) + PlayArmDelay`

**Variables:**
| Variable | Type | Range | Source | Description |
|---|---|---|---|---|
| ResolveTime | float | see Formula 2 | calculated | When the beat ends on its own |
| SkipAt | float | ≥ 0 s, or ∞ | input | When the first skipping press came (Use, or a Choose direction); ∞ if there was none |
| PlayArmDelay | float | default 0.4 s; safe 0.2–1.0 | data file | Stops one double-tap from both skipping the beat and leaving the screen |

**Output Range:** from PlayArmDelay upwards (0.4 s if the skip comes on the
first frame) to ResolveTime + PlayArmDelay.
**Example:** with no skip in the MVP: 3.25 + 0.4 = **3.65 s**. With a skip at
1.2 s: **1.6 s**. A confirm at 1.5 s does nothing and is not queued; a confirm at
1.7 s leaves.

Other settings (no formula of their own): `FadeOut` 0.75 s, safe 0.3–1.5, the
fade back to the curtain's black on confirm.

## Edge Cases

- **If the hand-off is Tracker and T is empty**: the screen shows the places, the
  calendar, the Next line and the confirm control. ChangeCount is 0, there is no
  summary line, and ResolveTime = FadeIn.
- **If an object has no drawing for a state word**: its slot shows the label
  text, and one error is logged. The thread and the focus panel are unaffected.
- **If a Look-closer line is missing**: the focus panel shows the state label
  alone, and one error is logged.
- **If a label or line is longer than its box**: it wraps upward. It is never
  truncated or shrunk.
- **If two Landed crossings set the same object**: the one whose target is latest
  in the running order is drawn. On a tie, the higher Synergy Priority wins, then
  the earlier row, as in Synergy. Earlier crossings on that object are not drawn.
  The struck prior state is the winner's Default. For example, after Day 17 the
  mug shows "none", with the thread from Day 16.
- **If an object's target place is still unlit** (Rhea's kitchen after `ch10` in
  the MVP): the outline and its name draw in the dark place, and the place stays
  unlit.
- **If a development build starts at `ch11` with no fixture**: Synergy latches
  Two. On the final visit, Vance's place is lit (lighting is computed from
  indices, as if skipped chapters were played), the thread runs from "Vance ·
  08:14", and the mug reads "poured away", Opened.
- **If the running order puts After = Tracker on the prologue**: the Tracker opens
  with all three places unlit and ChangeCount 0, and logs one warning. The vault
  has the first Tracker after the first POV chapter.
- **If Synergy's table failed to load or has no tracked rows**: the Tracker
  behaves as with an empty T and logs one error.
- **If Pause is pressed, or the window loses focus, in any Tracker state**: Menu
  opens over it. Fades, beat progress and `PlayLiveAt` hold, and the Tracker
  continues from the same point when Menu closes.
- **If a key, button or Use was held when the Tracker opened**: it is ignored
  until its next key-down (Input Rule 5). It neither skips nor confirms.
- **If confirm is pressed before `PlayLiveAt`, or during Leaving**: nothing
  happens and nothing is queued. Flow is called exactly once per visit.
- **If the mouse hovers empty space or clicks off a focusable**: focus is
  unchanged and nothing happens (Input Rule 8).
- **If the game quits while the Tracker is open**: in the MVP nothing is saved.
  From the Vertical Slice on, the save made at `ChapterCompleted` already holds
  the state, and *Continue* reopens the same visit (Rule 10).
- **If the hand-off is Tracker and the Tracker is not built**: Flow treats it as
  Next and logs one warning (Flow edge case).
- **If the display is not 16:9**: the layout keeps a 16:9 safe area. Wider or
  taller screens extend the black, and nothing is stretched.

## Dependencies

**Upstream**

| System | Hard/Soft | What the Tracker needs | Status |
|---|---|---|---|
| Synergy Mechanic | Hard | Tracked rows with Source, Target, Object, Default and variant labels (five words or fewer), EdgeState, Look-closer lines; `GetOutcome` | Designed; provides all of this today |
| Chapter & Scene Flow | Hard | The Tracker hand-off (completed chapter, next entry or none, the running order with POV, Day, display name and time); *Play*; a Title hand-off from a Tracker with no next entry | Designed. **Provisional amendments:** the final-visit hand-off (OQ 4), the resume wording (OQ 5), and the MVP order with `ch11` After = Tracker |
| Input | Hard | Choice mode with Choose and Use *pressed*; `ActiveDevice`; the Menu overlay on Pause | Designed. **Provisional amendment:** the Tracker as a Choice requester while Watch is held between chapters (OQ 3) |
| Menus & Settings | Soft (VS) | The Menu overlay over the Tracker; the reduce-motion setting | Not designed (no GDD yet) |
| Audio | Soft (VS) | Plays the change tones | Not designed |
| Accessibility | Soft (Alpha) | Text scale, palette, list view | Not designed |

**Downstream**

| System | Hard/Soft | What it needs | Status |
|---|---|---|---|
| Menus & Settings | Soft (VS) | A read-only Tracker view for the pause menu | Not designed |
| Save/Load | None | Nothing: it saves no Tracker state, and a resume reaches the Tracker through Flow | Designed; agrees |

**Bidirectional check.** The index's two edges (Tracker → Synergy, Tracker →
Chapter & Scene Flow) are confirmed. Both of those GDDs name the Tracker, and so
does Save/Load. Input does not name the Tracker. The index is missing two edges:
- **Symbiosis Tracker → Input** (hard; Choice mode);
- **Menus & Settings → Symbiosis Tracker** (soft, VS; the pause view). With this
  edge, the Tracker is no longer a leaf node from the Vertical Slice on.

**No Tracker → Game State edge is needed** (Rule 3).

## Visual/Audio Requirements

- **The ground is the curtain's black.** The Tracker fades in out of it and back
  into it. There is no frame, panel, logo or background art.
- **Three places, each lit by one practical source** (Black Glass): the kitchen's
  strip light, Vance's terminal, and a lamp over the calendar in Leo's flat. An
  unlit place is a dark outline with its name, like a window at night. How the
  places are drawn is art direction's call. The MVP may use stills captured from
  each chapter's own level, so the mug is the mug the player held.
- **Objects** have one drawing per state word plus an outline, small and true to
  the in-world object. Synergy's state list for each object is its art brief.
- **Threads** are hairlines in the source POV's accent colour, kept desaturated.
  The concept keeps saturated colour for screens, so Vance's terminal is the only
  saturated thing on the Tracker. Line style carries the state: solid, broken
  with a cross, dotted (VS).
- **Never colour alone.** Every place, thread and object has a text name, and
  every state has a line style and a label. The screen must read in greyscale.
- **Typography** is the chapter card's (Flow's UX flag: card, Tracker and title
  share one style).
- **Audio:** the MVP plays nothing of its own, and the mix stays as the curtain
  left it. From the Vertical Slice, Audio supplies two quiet tones (landed Opened,
  landed Closed), always captioned. There is no stinger or music cue.

## Game Feel

- **A breath, not a results screen.** Nothing celebrates: no count-up, no
  particles, no camera move, no sound in the MVP. The screen should feel like
  looking through three windows at night.
- **Cause to effect, in that direction.** Every thread draws from the source place
  to the object, at handwriting pace (`ChangeTime` 1.5 s). The motion itself says
  "this came from there". During the beat the changing thing is the only thing
  moving, so the eye finds it.
- **Anticipation, then recognition.** After `ch10`, an outline in a dark kitchen
  says *something of yours is waiting there* without saying what. After `ch11`,
  the mug in its state says *that was you*, and confirms a "wait —" the player
  already had at the counter.
- **Responsive and patient.** Focus moves on the frame of input, and the confirm
  fade starts on the frame of the press. The screen waits for as long as the
  player wants: no timer and no auto-advance (Flow Rule 12). `PlayArmDelay` means
  the player cannot leave by accident.

## UI Requirements

A between-chapters screen, full-screen over the curtain, in Choice mode.

- **Elements:** three places (lit or unlit, named); objects (outline or state
  drawing, with a name or label); threads with source labels; the calendar page;
  the Next line; the summary line; the focus panel; the confirm control (*Play* or
  *Close*) with the glyph for `ActiveDevice`; the focus highlight.
- **Navigation:** directional focus over objects and the confirm control, mouse
  hover, and the cursor visible (Input Rule 9). Gamepad core: stick or D-pad, and
  A. No information appears on hover only: everything hover shows, focus shows.
- **Text:** every string is data, ready for localisation. State labels are five
  words or fewer. Templates: arrival, Waiting (VS), summary (landings and
  arrivals), Next line.
- **Layout:** a 16:9 safe area. The places sit at equal sizes in data order, and
  threads route between them without crossing a label.

> **📌 UX Flag — Symbiosis Tracker**: this system has UI requirements. In
> Pre-Production, run the UX design pass to specify the Tracker screen: the place
> layout, focus order, the focus panel, the summary line, and the arrival and
> landed styles, alongside Flow's card and the title screen so all three share one
> style. Stories that touch it should cite `design/ux/symbiosis-tracker.md`, not
> this GDD.

## Cross-References

| Referenced document | What this GDD uses | Status |
|---|---|---|
| `design/gdd/game-concept.md` | Pillars 1 and 3, anti-pillars, Black Glass, MVP item 5, the hypothesis | Approved |
| `design/gdd/systems-index.md` | Row 17, Presentation layer edges | Two edges missing |
| `design/gdd/synergy-mechanic.md` | Rules 4–8 and 13, States, the Tracker row in Interactions; answers its OQ 4 and 11 | Pending review |
| `design/gdd/chapter-and-scene-flow.md` | Rules 1, 10 and 12–14, the hand-off states, the MVP order; answers its OQ 9 | Pending review; amendments requested |
| `design/gdd/save-load.md` | Rules 4 and 6; resolves its OQ 7 | Pending review |
| `design/gdd/game-state-and-flags.md` | Rule 13; answers its OQ 10 | Pending review |
| `design/gdd/input.md` | Rules 3, 5, 8 and 9; Choice and Menu modes | Designed; amendment requested |
| Vault `mechanics/Symbiosis Tracker.md` | When it appears, objects, visual language, states, spoiler rules, accessibility | Agrees except OQ 1 and 2 (resolve timing, places vs lanes) |
| Vault `mechanics/The Synergy Mechanic.md` | Writer rules 2, 7 and 9; the domino principle | Agrees |
| Vault `Open Questions.md` #18 and #19 | Chapter select vs replay; objects only | Agrees |
| `docs/engine-reference/unreal/plugins/common-ui.md` | The only UI framework in the reference | Not used for a decision (OQ 11) |

## Acceptance Criteria

[Auto] criteria are UE Automation Specs in
`Source/LastSeenWell/Private/Tests/SymbiosisTracker/`. They inject a fixture
running order, a stub Synergy (rows and outcomes), a stub Flow, a recorded Input
and a manual clock, and assert on the Tracker's view model; no level or device.
[Manual] evidence is retained in `production/qa/evidence/`.

1. [Auto] **Rule 1. GIVEN** the MVP order **WHEN** `ch10`'s `ChapterCompleted`
   listeners have run **THEN** the Tracker opens once, after the stub's
   `SecondMug` resolution. With `ch10` After = Next it never opens. On confirm,
   Flow's *Play* is called once, for `ch11`.
2. [Auto] **Rule 2. GIVEN** the visit after `ch10` **THEN** Julian's and Vance's
   places are lit and Rhea's is unlit. The calendar page is 11. The Next line is
   "Next · Rhea · Day 11 · 07:40". The view model's text contains none of: Quiet,
   Noticed, Wanted, Frayed, Strained, Steady, Loyal, Wavering, Defiant, Nominal,
   Anomalous, Flagged, Broken, Resonance, PTL, FMS, CD, RS, and no chapter number.
3. [Auto] **Rule 3. GIVEN** one quiet row, one Dormant row and `SecondMug`
   **THEN** only `SecondMug` has elements. A stub Game State store records 0
   reads from the Tracker.
4. [Auto] **Rule 4. GIVEN** source index 2 and target index 3 **THEN** the
   display state is Hidden (MVP tier) at Cur 1, Arrived at Cur 2 and Landed at
   Cur 3. With the VS tier, it is Waiting at Cur 1.
5. [Auto] **Rule 5. GIVEN** the visit after `ch10`, once with Purged and once with
   Deferred **THEN** the two view models are identical. Each holds the outline
   "The second mug", the thread "Vance · 08:14" and the arrival line, and neither
   contains "one mug" or "poured away".
6. [Auto] **Rule 6. GIVEN** the visit after `ch11` **THEN** Purged gives a Closed
   thread and "~~poured away~~ one mug" (the struck span is the Default label),
   with Synergy's One line on focus. Deferred gives an Opened thread, "poured
   away" and no struck text.
7. [Auto] **Rule 7. GIVEN** one landing and one arrival **THEN** the landing
   plays first and the summary combines both templates. **WHEN** Use is pressed
   at 0.5 s **THEN** the view is in its final state with the summary line. With
   ChangeCount 0, there is no summary element.
8. [Auto] **Rule 8. GIVEN** the Tracker opens **THEN** Choice is requested once
   and focus is on the confirm control. Choose toward the mug focuses it and its
   panel shows. Use on the mug does not call Flow. With Menu open and the clock
   advanced 5 s, beat progress is unchanged.
   [Manual] **GIVEN** a gamepad only **THEN** every focusable is reachable by
   stick or D-pad, A confirms, and the glyphs are gamepad glyphs. Retain one
   screenshot.
9. [Auto] **Rule 9. GIVEN** the final visit (no next entry) **THEN** the confirm
   control reads *Close*, and confirming calls Flow's Title hand-off once, after
   `FadeOut`. A second press during Leaving calls nothing.
10. [Auto] **Rule 10. GIVEN** the same hand-off opened twice **THEN** the view
    models and the sequences of beat events are equal, and the Game State stub
    received 0 writes.
11. [Manual] **Rule 11. GIVEN** the MVP build **WHEN** it is played once with
    *Approve all* and once with *Defer* **THEN** retained screenshots show: the
    visit after `ch10` (Arrived, identical in both runs); the final visit with One
    (Closed); and the final visit with Two (Opened). Nothing appears after `ch09`.
12. [Manual] **Rule 12 and Pillar 3, the hypothesis. GIVEN** at least 8 MVP
    playtesters who saw One **WHEN** the final visit's resolve beat ends, before
    they move focus, and they are asked "Why was there one mug?" **THEN** at least
    6 name the 08:14 batch, the purge or Vance's approval. **AND** when asked "What
    was that screen?", no more than 1 describes it as a score, rating or progress
    bar. Notes retained.
13. [Manual] **Visual. GIVEN** a greyscale copy of each Rule 11 screenshot **THEN**
    an art-director review confirms: Arrived, Opened and Closed are told apart by
    line style and text alone, and each lit place has one visible light source.
14. [Auto] **Formula 1. GIVEN** the MVP order **THEN** ChangeCount is 1 after
    `ch10` (Prev −1, Cur 2) and 1 after `ch11` (Prev 2, Cur 3). A row with source
    and target both in the interval counts 1.
15. [Auto] **Formula 2. GIVEN** the defaults **THEN** ResolveTime is 3.25 s for
    ChangeCount 1, 8.95 s for 5 (the fifth appears with the summary), and 1.0 s
    with no summary for 0. `ChangeTime` loaded as 5.0 is used as 3.0, and one
    error is logged.
16. [Auto] **Formula 3. GIVEN** the defaults and ChangeCount 1 **THEN** with no
    skip, confirm is live at 3.65 s. With a skip at 1.2 s, a confirm at 1.5 s does
    nothing and one at 1.7 s calls Flow.

## Open Questions

| # | Question | Owner | Resolve by |
|---|---|---|---|
| 1 | **MAJOR — confirmed 2026-11-08 (user accepted the pick):** world first. Before its target chapter is played, a crossing shows only the thread and the object's outline and name; its new state appears on the Tracker after the target is played (Rule 5). Alternative (vault, *Mock-up*: "DOOR LAMP green > RED" before Vance's chapter): tell, then show, with the state on the Tracker before the receiving chapter. That is more legible, but it spoils the room, and the hypothesis would then test reading the screen. | User (creative) | Before the MVP Tracker story |
| 2 | **MAJOR — confirmed 2026-11-08 (user accepted the pick):** a map of places, one room per POV with objects inside, and no lanes, chapter nodes or section columns. Alternative: the vault's lanes × sections graph with numbered chapter nodes, which sits close to the concept's anti-pillar *Not a flowchart: no on-screen branch map*. | User + art-director | The UX design pass for the Tracker |
| 3 | **MAJOR — confirmed 2026-11-08 (user accepted the pick):** the Tracker requests Choice (Choose and Use; Pause opens Menu over it). Input needs to list it as a Choice requester that may replace Watch between chapters (Flow OQ 8). Alternative: Menu mode, which would need Input to define navigation inside Menu and a Menu over a Menu for Pause. | game-designer (Input owner) | Before the MVP Tracker story |
| 4 | Flow amendment: the MVP order sets `ch11` After = Tracker (the final visit), and a Tracker entry with no next entry confirms with *Close* into the Title hand-off. | Chapter & Scene Flow author | Its design review |
| 5 | Flow amendment: the edge case "quit after `ChapterCompleted` … resume starts the next entry" should read "replays the finished chapter's hand-off" (resolves Save/Load OQ 7). | Chapter & Scene Flow author | Its design review |
| 6 | Hypothesis timing: Synergy AC 14 asks "after ch11". This GDD asks as the final visit's resolve beat ends, before focus moves, so the Look-closer line has not been read. Align the playtest plan. | producer + qa-lead | MVP playtest plan |
| 7 | Index: add Symbiosis Tracker → Input (hard) and Menus & Settings → Symbiosis Tracker (soft, VS). | producer | Next index update |
| 8 | Vance's place is his desk in the research wing, not a home. Canon gives him no home object. Is the place right? | narrative-director | Before VS art |
| 9 | Waiting edges (VS) tell the player which upcoming chapter's choice reaches someone. Does that bias choices the way Rule 11 avoids in the MVP? Decide with the VS playtest. | game-designer | Vertical Slice playtest |
| 10 | Can Flow load the next entry while the Tracker is open, to hide its load time (Rule 2 allows one resident chapter, and none is resident now)? → becomes an ADR (loading). | lead-programmer → technical-director | Loading ADR |
| 11 | Widget framework (UMG or CommonUI) → becomes an ADR. **NOT SOURCEABLE** — 5.8 focus navigation and the "Enhanced Input and Common UI unified" change are not covered by `docs/engine-reference/unreal/plugins/common-ui.md`. | lead-programmer → technical-director | Before the MVP Tracker story |
| 12 | The vault's accessibility section names arrow keys, but Input binds Choose to W A S D and the mouse only. Add the arrow keys as default Choose bindings? | game-designer (Input owner) | Input design review |
