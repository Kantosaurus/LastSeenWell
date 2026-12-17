# Chapter & Scene Flow

> **Status**: Designed — pending design review
> **Author**: user + Claude (systems-designer)
> **Last Updated**: 2026-11-08
> **Last Verified**: 2026-11-08
> **Implements Pillar**: Intertwined Fates; Meaningful Player Agency

## Summary

Chapter & Scene Flow plays the game as a fixed running order of POV chapters.
It loads each chapter, runs its beats in order (a playable stretch, a scripted
sequence or a choice), and hands off to the next chapter, the Symbiosis Tracker
or the title screen.

> **Quick reference** — Layer: `Core` · Priority: `MVP` · Key deps: `Game State & Flags, Input`

## Overview

The game is a prologue and twenty-two chapters, each played as one of three people
(or, in a few braided chapters, two or three of them in turn). Chapter & Scene Flow
is the stage manager. It puts the right chapter on stage, with the right person
standing in the right room. It runs the chapter's beats one after another: a
stretch where the player walks and uses things, a scripted moment the player only
watches, or a choice. It waits for each beat to finish, never hurries the player,
and drops a black curtain whenever the room, the person or the chapter changes.
When a chapter ends it records that the chapter is done, lets the systems that
carry consequences do their work, and hands the player on: straight into the next
chapter, to the chapter-select map that shows what changed, or to the title screen.
Its first use is the prologue "21:52": off the bus, food for the man at the bus
stop, tea and the pet in the flat, the bath, and then the stroke, which takes the
player's control without a cut, and the card *The seventh month.*

## Detailed Design

### Core Rules

1. **The running order is data and is fixed.** A running order is a list of
   chapter entries, played first to last. Each entry names a chapter and what
   follows it: **Next** (load the next entry at once), **Tracker** (open the
   Symbiosis Tracker, then the next entry) or **Title** (the title screen). The
   player never picks the next chapter: the Tracker's *Play* starts the next
   entry. The full game and the MVP ship different running orders, with no code
   change. The prologue is its own entry (chapter 0, POV Rhea's mother).

   MVP running order (proposed; the Symbiosis Tracker GDD may move the Tracker):

   | # | Chapter | POV | After |
   |---|---------|-----|-------|
   | 0 | `prologue` "21:52" | Rhea's mother | Next |
   | 1 | `ch09` The Night Desk (slice: 22:00 to the 02:40 pantry) | Julian | Next |
   | 2 | `ch10` 08:14 (slice: Approve all) | Vance | Tracker |
   | 3 | `ch11` 07:40 (slice: two mugs, or one) | Rhea | Title |

2. **One chapter is resident at a time.** The current chapter is unloaded before
   the next one is loaded, never alongside it. Each MetaHuman scene is expensive
   on the 8 GB dev GPU, and two resident chapters would be the first thing to
   break. A chapter is made of one or more **locations** (a named set of level
   content). One location is active per beat.
3. **A chapter is an ordered list of beats, and every beat has one owner that
   ends it.**

   | Kind | The player | Owner | Ends when |
   |------|-----------|-------|-----------|
   | **Play** | Walks, looks and uses (Explore, or Hands/Typing if the data says so) | Chapter & Scene Flow | Every exit condition in its list holds in Game State (all-of) |
   | **Sequence** | Watches; only Pause works | Scripted Sequences | Scripted Sequences reports it finished |
   | **Choice** | Picks a line or a decision | Dialogue & Choices | Dialogue & Choices reports the choice committed (after recording it in Game State) |

   A beat's data: id, kind, POV (defaults to the chapter's first), location
   (defaults to the previous beat's), the sequence or choice id, the exit
   conditions (Play), an optional `PlayIf` condition list, and an optional entry
   mode (Play: Explore by default).
4. **Beats run strictly in order, one at a time.** A beat whose `PlayIf` is false
   when it is reached is skipped: it never starts and is never reported. Choices
   offered *inside* a Play beat (a line to the man at the bus stop) belong to
   Dialogue & Choices and are not beats. A Choice beat is for a decision the
   chapter stops for, such as a keystone.
5. **Exit conditions are facts in Game State, tested whenever Game State changes.**
   Systems never tell Chapter & Scene Flow that something was done. Exploration &
   Interaction and Small-Hands Interactions record the fact (`pro.tea_made`), and
   the active Play beat completes on the first test where all its conditions hold.
   A fact recorded earlier in the chapter, or in an earlier chapter, still counts,
   so the order of the tea and the pet never matters.
6. **Chapter & Scene Flow never ends Watch.** It requests Watch once per chapter,
   when loading begins (Input: Chapter & Scene Flow sets Watch at chapter load).
   Control comes back only through a Sequence ending. So:
   - the first beat of every chapter is a Sequence. If the data has none, the
     **Hold** sequence (Scripted Sequences: no content, lasts until Chapter &
     Scene Flow releases it) plays while the curtain lifts, and a warning is
     logged;
   - when Chapter & Scene Flow starts a Sequence, it names the mode to return to:
     the entry mode of the next beat (Play: Explore unless the data says Hands
     or Typing; Choice: Choice). Before another Sequence, a cut or the chapter's
     end, the return mode is **Watch**: control is not given back.
   - The last beat of every chapter is a Sequence; if the data ends on a Play or
     Choice beat, Hold plays under the closing curtain.
7. **Location and POV change only under the curtain.** When the next beat names
   a different location or POV, Chapter & Scene Flow makes a **cut**: Hold
   starts, the curtain falls (`CutOut`), the location is swapped and the POV
   character is placed at that location's start marker for that POV, the curtain
   lifts (`CutIn`), and Hold ends into the beat. A Sequence beat may cut inside
   itself (the stroke's floor shot) if all its locations are listed on the beat.
   When the location and POV stay the same, there is no curtain: the bath runs
   and the stroke begins in the same shot.
8. **The curtain belongs to Chapter & Scene Flow.** It is one full-screen black
   cover, down during every load, cut and hand-off. It can carry one **card**:
   a single line of text set in the chapter's data, at its start or its end
   (Formulas 2 and 3). Only the prologue uses one in the MVP: *The seventh
   month.* at its end.
9. **A chapter starts in this order.**
   1. *Loading*: the curtain is down; Watch is requested; the previous chapter is
      unloaded; the first beat's location loads; `flow.chapter` is written.
   2. *Ready*: the POV character stands at the start marker. `ChapterReady` is
      published: listeners (Synergy putting one mug on the counter) act within
      the call. Game State is told the chapter has started (provisional: it
      takes the chapter-start snapshot here).
   3. No earlier than the next frame, the curtain lifts (`CurtainIn`) and the
      first beat starts.
10. **A chapter ends in this order.** The last beat completes, the curtain falls
    (`CurtainOut`), and `ChapterCompleted` is published exactly once: Game State
    marks `flow.done.<id>`, Synergy resolves choice-driven crossings, and
    Save/Load saves (Vertical Slice). The chapter is unloaded while the card (if
    any) plays, and the hand-off follows: the next chapter loads behind the
    curtain, or the Tracker or the title screen opens over it.
11. **Where the game is, is written to Game State.** `flow.chapter` (the chapter
    running or about to run) and `flow.beat` (the active beat, empty between
    beats and chapters) are always current. A system that only needs to react to
    a moment (Hidden Metric Bands fixing at 20:00 on Day 29, a beat in Chapter
    21) watches Game State and does not depend on this system.
12. **Nothing in the flow is timed against the player.** Play and Choice beats
    wait for as long as the player takes; there is no fail state, nudge timer or
    auto-advance. (A timed choice is Dialogue & Choices', and always resolves to
    an option.) The one clock is the watchdog on Sequence beats (Formula 4),
    which exists so a broken sequence cannot strand the player in Watch.
13. **The Menu overlay freezes the flow.** While Menu is open, no beat starts or
    ends, the curtain and the card do not move, and no hand-off happens. Loading
    continues underneath. Anything that completed during Menu takes effect on the
    frame Menu closes.
14. **Restart and resume go back to the start of a chapter** (Vertical Slice,
    with Save/Load and Menus & Settings). There are no mid-chapter saves. Restart
    restores Game State's chapter-start snapshot and loads the chapter again from
    beat 1. Quitting before `ChapterCompleted` resumes at that chapter's start;
    quitting after it resumes at the next entry.
15. **Development builds can start anywhere.** Non-shipping builds accept a start
    chapter and beat on the command line (`-Chapter=prologue -Beat=pro.bath`);
    facts the skipped beats would have set come from a named test fixture. The
    running order is otherwise followed from that point. Shipping builds ignore
    both switches.

**First use: the prologue "21:52"** (data, proposed; level and beat ids are
placeholders for the prologue's data file)

| # | Beat | Kind | Location | Ends when | Then |
|---|------|------|----------|-----------|------|
| 1 | `pro.bus` | Sequence: off the bus after her A&E shift | BusStop | Sequence finished | return Explore |
| 2 | `pro.food` | Play | BusStop | `pro.food_given` | cut |
| 3 | `pro.home` | Play | Flat | `pro.tea_made` ∧ `pro.pet_fed`, in either order | — |
| 4 | `pro.bath` | Play | Flat | `pro.bath_running` | no cut |
| 5 | `pro.stroke` | Sequence: the stroke (`PrologueDirector`), Typing to Glass | Flat (bathroom, floor shot) | Sequence finished | return Watch |
| — | end | Curtain `CurtainOut` 2.5 s, card *The seventh month.* | — | Formula 1 | Next |

The cut between beats 2 and 3 keeps the MVP's one exterior to a bus-stop set.
The concept defers exteriors of Jacinto, so she does not walk home on screen.

**Retrofit of the built prologue.** `PrologueDirector` starts its sequence on
`BeginPlay` and sets the view target and a UI-only input mode itself. Under this
GDD it starts when Chapter & Scene Flow starts `pro.stroke`, and it reports
finished at the end of the Glass stage (7 s after the screen goes dark). The
*Title* stage in `SPhone` (black over 2.5 s, the line fading in from 3 s to
5 s) becomes this system's curtain and card, with the same timings (Formulas 1
and 3), so the text leaves code for the chapter's data. The `-PrologueAutoPlay`
exit after the title moves to the end of the running order. `GameDefaultMap`
stays the prologue's map until the boot map is decided by the loading ADR.

### States and Transitions

| From | To | Trigger | Requested by |
|------|----|---------|--------------|
| Idle (boot, title, Tracker) | Loading | New run, Continue, Restart, Tracker *Play*, or a Next hand-off | Menus & Settings, Save/Load, Symbiosis Tracker, this system |
| Loading | Ready | Unload done, first location loaded, POV placed | this system |
| Loading | Failed | The chapter or location data is missing or will not load | this system |
| Ready | Running (beat 1) | Next frame, Menu closed: curtain starts to lift | this system |
| Running (beat *n*) | Running (beat *n+1*) | Beat *n* ends; same location and POV | beat owner |
| Running (beat *n*) | Cutting | Beat *n* ends; next beat has another location or POV | beat owner |
| Cutting | Running (beat *n+1*) | Swap done, `CutIn` finished | this system |
| Running (last beat) | Ending | Last beat ends | beat owner |
| Ending | Handing off | Curtain down; `ChapterCompleted` published | this system |
| Handing off | Loading | After = Next, or the Tracker's *Play* | this system, Symbiosis Tracker |
| Handing off | Idle | After = Tracker (Tracker opens) or Title (title screen opens) | this system |
| any but Idle | (same, frozen) | Menu overlay open (Rule 13) | Menus & Settings |

### Interactions with Other Systems

| System | Reads from Chapter & Scene Flow | Gives to Chapter & Scene Flow | Interface owner |
|--------|--------------------------------|-------------------------------|-----------------|
| Game State & Flags | Chapter started / completed; writes to `flow.chapter`, `flow.beat`, `flow.done.<id>` | Condition tests for exit and `PlayIf`; change notifications; chapter-start snapshot and restore | Game State (store, conditions); Chapter & Scene Flow (the `flow.` keys) |
| Input | — | Accepts the Watch request at chapter load | Input |
| Scripted Sequences | Which sequence to play, its return mode; Hold start and release | Sequence finished; each sequence's declared maximum length | Chapter & Scene Flow (beat contract); Scripted Sequences (playback) |
| Dialogue & Choices | Which Choice beat to present | Choice committed (already recorded in Game State) | Same split |
| Exploration & Interaction, Small-Hands Interactions | The POV character, placed at the location's start marker | Nothing directly: they record facts in Game State, which Play beats test | Game State |
| Synergy Mechanic | `ChapterReady` (set the world before the curtain lifts); `ChapterCompleted` (resolve choice-driven crossings) | — | Chapter & Scene Flow |
| Symbiosis Tracker | The Tracker hand-off: chapter just completed, next entry | *Play* (continue the running order) | Chapter & Scene Flow |
| Save/Load (VS) | `ChapterCompleted` (save point); `flow.` keys | The chapter to resume at | Save/Load |
| Menus & Settings (VS) | The Title hand-off; whether Restart is possible | New run, Continue, Restart chapter; the Menu overlay | Menus & Settings |
| Audio (VS) | Curtain fall and lift, with durations; `ChapterReady`; beat starts | — | Chapter & Scene Flow (events); Audio (the mix) |
| Camera | Nothing directly: it follows the placed POV character | — | Camera |

## Formulas

Every value marked `data file` lives in the Chapter & Scene Flow settings or in a
chapter's data, never in code. A value loaded outside its safe range is clamped
into it and one error is logged. All times are seconds of unpaused game time.

**1. The HandOffTime formula is defined as:**

`HandOffTime = CurtainOut + max(CurtainMinHold, CardTime, LoadTime) + CurtainIn`

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| CurtainOut | float | default 1.0 s; safe 0.3–3.0 | data file (per-chapter override) | Fall to black at a chapter's end. The prologue overrides it to 2.5 s, the value playtested in `SPhone` |
| CurtainMinHold | float | default 0.75 s; safe 0.25–2.0 | data file | Shortest black, so a fast load never flashes the next room |
| CardTime | float | 0, or 3.0–17.0 s | calculated (Formula 2) | The card's timeline; 0 when the boundary has no card |
| LoadTime | float | ≥ 0 s, unbounded | input (measured) | From the curtain fully down to Ready: unload plus load. It runs while the card plays |
| CurtainIn | float | default 1.5 s; safe 0.3–3.0 | data file (per-chapter override) | Rise from black at a chapter's start |

A cut inside a chapter uses the same formula with `CutOut` (default 0.6 s, safe
0.2–2.0) and `CutIn` (default 0.8 s, safe 0.2–2.0) in place of the curtain
values, and CardTime 0. If the screen is still black `LoadNoticeAfter` (default
4.0 s, safe 2.0–10.0) after CardTime ends, a static load notice shows until
Ready.

**Output Range:** 0.85 s at minimum (0.3 + 0.25 + 0.3, with an instant load),
unbounded above because LoadTime is. A long load can never lift the curtain
early, and the load notice covers it.
**Example:** the prologue's end into the Night Desk: CurtainOut 2.5, card 8.0,
load 6.0, min hold 0.75, CurtainIn 1.5: 2.5 + max(0.75, 8.0, 6.0) + 1.5 =
**12.0 s**. With an 11 s load: 2.5 + 11 + 1.5 = 15.0 s, and no notice (it would
appear at 8.0 + 4.0 = 12.0 s of black). Bus stop to flat, a 1.2 s cut load:
0.6 + max(0.75, 0, 1.2) + 0.8 = 2.6 s.

**2. The CardTime formula is defined as:**

`CardTime = CardDelay + CardTextIn + CardHold + CardTextOut`

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| CardDelay | float | default 0.5 s; safe 0–2.0 | data file | Black before the line begins to appear (in `SPhone`: text at 3.0 s, black complete at 2.5 s) |
| CardTextIn | float | default 2.0 s; safe 0.5–4.0 | data file | Fade in of the line (`SPhone`: 3.0–5.0 s) |
| CardHold | float | default 4.0 s; safe 2.0–8.0 | data file (per-card override) | Time fully readable. Long enough to read it twice |
| CardTextOut | float | default 1.5 s; safe 0.5–3.0 | data file | Fade out before the next chapter or screen |

**Output Range:** 3.0–17.0 s across the safe ranges; 0 when a boundary has no
card. Measured from the curtain fully down.
**Example:** the defaults give 0.5 + 2.0 + 4.0 + 1.5 = **8.0 s** for *The seventh
month.*

**3. The CardAlpha formula is defined as:**

`CardAlpha(t) = clamp(min((t − CardDelay) / CardTextIn, (CardTime − t) / CardTextOut), 0, 1)`

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| t | float | ≥ 0 s | input | Time since the curtain was fully down; frozen while Menu is open |
| CardDelay, CardTextIn, CardTextOut | float | as Formula 2 | data file | As Formula 2 (both are > 0 after clamping, so neither division is by zero) |
| CardTime | float | 3.0–17.0 s | calculated | Formula 2 |

**Output Range:** 0–1, clamped. It rises linearly, holds at 1, falls linearly,
and is 0 outside the card's timeline.
**Example:** with the defaults (CardTime 8.0): t = 0.5 → 0; t = 1.5 → 0.5;
t = 4.0 → 1; t = 7.25 → 0.5; t = 8.0 → 0.

**4. The WatchdogAt formula is defined as:**

`WatchdogAt = t_start + SequenceMaxLength + WatchdogGrace`

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| t_start | float | ≥ 0 s | input | When the Sequence beat started |
| SequenceMaxLength | float | > 0 s; 300 s if undeclared | input (declared by Scripted Sequences per sequence) | Upper bound of the sequence's length, randomness included |
| WatchdogGrace | float | default 10 s; safe 5–30 | data file | Slack before the sequence is presumed stuck |

**Output Range:** at least t_start + 5 s; unbounded above. If the sequence has
not reported finished by `WatchdogAt`, the beat completes, one error is logged,
and the return mode named for it applies. The Hold sequence has no watchdog.
**Example:** the stroke, declared at 45 s (typing jitter, slips, misses, slump,
dimming and the 7 s glass hold), starting at 120.0 s: 120 + 45 + 10 = 175.0 s.
Twenty seconds of Menu during it move the deadline to 195.0 s of wall time,
because Menu time does not count.

## Edge Cases

**Beats**

- **If a Play beat's exit conditions already hold when it starts**: `BeatStarted`
  fires, the beat completes on that frame, and the next beat starts. Nothing is
  shown to the player.
- **If a fact is recorded and then cleared before the beat's other conditions
  hold**: the beat does not complete. Conditions must all hold at one test.
- **If a Play beat's exit never comes** (the player stands at the bus stop for an
  hour): nothing happens. No timer, prompt or warning (Rule 12).
- **If every remaining beat has a false `PlayIf`**: the chapter goes straight to
  its closing (Hold under the curtain), then Ending.
- **If Scripted Sequences or Dialogue & Choices reports a finish for a beat that
  is not active**: it is ignored and one warning is logged.
- **If the watchdog fires and the sequence reports finished later**: the late
  report is ignored (previous case).
- **If Scripted Sequences declares no maximum length**: 300 s is used and one
  warning is logged when the chapter loads.
- **If a sequence is started while the player holds a key or a stick**: Input
  Rule 5 zeroes the axes and cancels held Use. Nothing extra is needed here.

**Curtain, cuts and loading**

- **If the next beat changes both location and POV**: one cut does both.
- **If a location has no start marker for the beat's POV**: the character is
  placed at the location's default start and one error is logged.
- **If a chapter's or location's data is missing or fails to load**: state
  Failed. The curtain stays down and shows one line, "This chapter could not be
  loaded." (development builds add the chapter id). Pause still opens Menu,
  where the player can quit. No partly loaded chapter is ever shown.
- **If the load outlasts the card plus `LoadNoticeAfter`**: the static load
  notice shows until Ready, then the curtain lifts as normal.
- **If Pause is pressed, or the window loses focus, while the curtain is down**:
  Menu opens over the curtain. Loading continues; the curtain, the card's `t`
  and any cut hold where they are until Menu closes. If Ready arrives during
  Menu, the first beat waits.
- **If Menus & Settings does not exist yet (MVP)**: Pause does what Input says
  (the engine's default Esc in development builds), and the flow is not frozen.

**Chapters and hand-offs**

- **If `ChapterCompleted` would be published a second time for the same play
  of a chapter**: it is not. It is published once per chapter start.
- **If the hand-off is Tracker and the Symbiosis Tracker is not built**: it
  behaves as Next and one warning is logged.
- **If the hand-off is Title and no title screen exists (MVP)**: the curtain stays
  down after the card, the screen stays black, and only Pause acts. The MVP
  playtest ends here.
- **If the running order has no entry after the current one and its After is
  Next**: it behaves as Title.
- **If the game quits during Loading, Ready or Running**: the chapter is not
  done. Resume (VS) restarts it from beat 1 with the chapter-start snapshot.
- **If the game quits after `ChapterCompleted` but before the next chapter is
  Ready**: resume starts the next entry.
- **If a chapter's map is opened directly in the editor (no run)**: Chapter &
  Scene Flow finds the chapter entry that owns that map and runs it alone with
  After = Title. If no entry owns it, nothing starts, one error is logged, and
  Input stays in Watch (Input's own edge case).
- **If a Synergy listener on `ChapterReady` needs content that is not loaded**:
  the listener logs an error and the chapter starts anyway. Listeners must act
  within the call (Rule 9); anything slower is a loading-ADR question.

## Dependencies

**Upstream (this system depends on):**

| System | Hard / Soft | What it needs | Status |
|--------|-------------|---------------|--------|
| Game State & Flags | Hard | The contract below | **Provisional**: its GDD is being written in parallel; align when it lands |
| Input | Hard | Watch requested at chapter load (Input's States table); Watch accepted as a return mode for a Sequence | Designed (`design/gdd/input.md`) |

The provisional contract expected from Game State & Flags:

- **G1. Conditions.** Test a list of conditions, all-of, where each is a key and
  either "is set" or "equals a value". It is used for Play exits and `PlayIf`.
- **G2. Change notification.** Tell listeners when any fact changes, so exits are
  tested on change. (Without it, testing the active beat's exits once per frame
  is the fallback.)
- **G3. Writable `flow.` keys** owned by this system: `flow.chapter`,
  `flow.beat`, `flow.done.<chapterId>`.
- **G4. Chapter boundaries.** Accept "chapter started" (take a chapter-start
  snapshot) and "chapter completed". What a snapshot and a commit contain, and
  how facts are scoped, are Game State's decisions.
- **G5. Restore** the chapter-start snapshot (VS: Restart and resume).
- **G6. Test fixtures** to preset facts for the development start (Rule 15).

**Downstream (depend on this system):** none has a GDD yet, so each contract is
**provisional**.

| System | Hard / Soft | What it needs |
|--------|-------------|---------------|
| Scripted Sequences | Hard | Start a sequence by id with a return mode; the Hold sequence; report finished; declare a maximum length |
| Dialogue & Choices | Hard | Start a Choice beat by id; report committed after recording to Game State |
| Synergy Mechanic | Hard | `ChapterReady` before the curtain lifts; `ChapterCompleted` |
| Save/Load | Hard | `ChapterCompleted` as the only save point; resume by chapter |
| Symbiosis Tracker | Hard | The Tracker hand-off (completed chapter, next entry, the running order with POVs and Days for its lanes and calendar); a *Play* call back |
| Menus & Settings | Hard | New run, Continue, Restart chapter; the Title hand-off |
| Audio | Soft | Curtain fall and lift with durations; `ChapterReady`; beat starts (without them, the mix does not follow the curtain) |

**No edge needed:** Exploration & Interaction and Small-Hands Interactions reach
this system only through facts in Game State, and Camera follows the placed
POV character. Hidden Metric Bands reads `flow.beat` from Game State.

**Bidirectional check against `systems-index.md`:**
- All seven downstream edges and the Game State edge match the index.
- **Missing edge:** row 6 lists only Game State & Flags under Depends On, but
  `input.md` lists Chapter & Scene Flow as a Hard dependent (Watch at chapter
  load). Add Input to row 6.
- Exploration & Interaction's GDD must say that an interaction records its fact
  in Game State on completion, because Play beats depend on it.

## Visual/Audio Requirements

Core system: little of its own, but the curtain and the card are on screen in
every chapter.

- **Curtain:** pure black, full screen, above all game UI and below Menu.
  Linear fades (Formula 1). There is no logo, no tip text and no progress bar.
- **Card:** one line, centred, italic, light grey (0.85) on black: the styling
  `SPhone` already uses for *The seventh month.* Linear alpha (Formula 3). No
  sound of its own.
- **Load notice:** one small static word, bottom right, the card's colour at
  half opacity. It never spins and never counts: it is not a meter.
- **Audio:** this system plays nothing. It publishes the curtain's fall and lift
  with their durations so Audio fades the mix with the picture. The prologue's
  silence over the card is Audio's call, set with the scene.

## Game Feel

- **Losing control at 21:52 has no seam.** The bath beat ends and the stroke
  begins in the same frame and the same shot. Input zeroes her movement on that
  frame (Input Rule 5).
- **No black flash.** Black is never shorter than `CurtainMinHold`, so a fast
  load still reads as a deliberate cut.
- **No dead air on hand-over.** The first beat starts as the curtain begins to
  lift, so she can move as soon as the room can be seen.
- **The cut is "later".** Bus stop to flat is 2.6 s of black at defaults: a
  film's time skip, not a loading screen.

## UI Requirements

Chapter & Scene Flow draws three non-interactive elements: the curtain, the card
and the load notice (Visual/Audio Requirements). It has no screen the player
navigates; the Tracker and the title screen are their own systems.

> **📌 UX Flag — Chapter & Scene Flow**: this system has UI requirements. In
> Pre-Production, run the UX design pass to fix the card's typography and the load
> notice alongside the Symbiosis Tracker and the title screen, so all three
> between-chapter surfaces share one style.

## Cross-References

| Referenced document | What this GDD uses from it | Status |
|---------------------|----------------------------|--------|
| `design/gdd/game-concept.md`: MVP Definition, Core Loop (Session-Level), Anti-Pillars | The four MVP scenes; one chapter per session ending on a hand-off; no fail state; exteriors deferred | Approved concept |
| `design/gdd/systems-index.md`: rows 1, 2, 6 and the Dependency Map | Upstream and the seven downstream edges | Draft |
| `design/gdd/input.md`: Rules 3–5, States and Transitions | Watch at chapter load; only Scripted Sequences ends Watch; mode changes zero the axes | Designed |
| `design/gdd/game-state-and-flags.md` | Contract G1–G6 | **Provisional** (being written in parallel) |
| `design/quick-specs/prologue-stroke-sequence-2026-11-08.md` | The stroke's stages and knobs; the title card | Written |
| `Source/LastSeenWell/PrologueDirector.{h,cpp}`, `SPhone.{h,cpp}` | The built stroke sequence; Title-stage timings (2.5 s black, text 3–5 s) | Built; retrofit described in Core Rules |
| Vault `narrative/Narrative Architecture.md`: How the chapters run, Chapter plan | 22 chapters and a prologue; fixed calendar order; braided chapters; the tracker between chapters | Owner's vault |
| Vault `narrative/Act I - The Inciting Incident.md`: Chapters, Scene 1 | Prologue placement and content | Owner's vault; out of date (Open Questions 6–7) |
| Vault `mechanics/Symbiosis Tracker.md`: When it appears, States | No lane for the prologue; choice-driven edges resolve at the end of the source chapter, band-driven ones at the start of the receiving chapter | Owner's vault |
| Vault `Story.md`: The prototype slice | The MVP running order (Night Desk, 08:14, 07:40) | Owner's vault |
| `docs/engine-reference/unreal/current-best-practices.md`, `deprecated-apis.md` | World Partition and Data Layers are the only streaming facts in the reference | Verified 2026-02-13 |

## Acceptance Criteria

- **[Auto]** criteria run as UE Automation Specs in
  `Source/LastSeenWell/Private/Tests/ChapterFlow/`. They inject a fake loader, a
  clock, a fake Game State and fake beat owners, with no maps loaded, so the flow
  controller and Formulas 1–4 must be plain C++ that accepts them.
- **[Manual]** criteria leave a retained screenshot in `production/qa/evidence/`.

**Rules**

1. [Auto] **GIVEN** the MVP running order and fake chapters **WHEN** each
   chapter's beats are completed by injection **THEN** the chapters start in the
   order prologue, ch09, ch10, ch11, each exactly once. The hand-offs are Next,
   Next, Tracker and Title. A running order with ch10 and ch11 swapped plays in
   the swapped order with no code change.
2. [Auto] **GIVEN** chapter A is resident **WHEN** it hands off to B **THEN**
   the fake loader records A's unload as complete before B's load is requested.
3. [Auto] **GIVEN** a chapter with beats Play, Sequence and Choice **WHEN**
   their owners report finished out of turn **THEN** only the active beat's
   report advances the flow. Each out-of-turn report logs one warning.
4. [Auto] **GIVEN** a beat whose `PlayIf` is false **WHEN** it is reached
   **THEN** `BeatStarted` never fires for it, `flow.beat` never holds its id,
   and the next beat starts on the same frame.
5. [Auto] **GIVEN** `pro.home` is active **WHEN** `pro.pet_fed` is set and then
   `pro.tea_made` **THEN** the beat completes on the frame of the second fact,
   not the first. In a second run where `pro.tea_made` was set during `pro.food`,
   setting `pro.pet_fed` alone completes it.
6. [Auto] **GIVEN** any chapter **THEN** this system requests Watch exactly once,
   at Loading, and no other mode, ever. Return modes are Explore before a Play
   beat (Hands if its data says so), Choice before a Choice beat, and Watch
   before a Sequence, a cut or the chapter's end. A chapter whose data begins
   with a Play beat plays Hold under the rising curtain and logs one warning.
7. [Auto] **GIVEN** `pro.food` (BusStop) is followed by `pro.home` (Flat)
   **WHEN** `pro.food_given` is set **THEN**:
   - Hold starts;
   - the curtain is fully down before the Flat load is requested;
   - the POV is at the Flat's start marker before the curtain begins to lift;
   - `pro.home` starts as `CutIn` begins.

   **WHEN** `pro.bath_running` is set **THEN** `pro.stroke` starts on the same
   frame, with no curtain.
8. [Auto] **GIVEN** a chapter's last beat ends **THEN** the events come in this
   order: curtain fully down, `ChapterCompleted` (once), unload, hand-off.
   **AND GIVEN** a chapter is loading **THEN** `ChapterReady` comes at least one
   frame before the curtain starts to lift. A test listener that moves an object
   during `ChapterReady` sees it moved on the first frame with the curtain below
   full opacity.
9. [Auto] **GIVEN** a run in progress **THEN**:
   - at every `BeatStarted`, `flow.chapter` and `flow.beat` in the fake Game
     State name that chapter and beat;
   - `flow.beat` is empty during every cut and hand-off;
   - `flow.done.prologue` is set on the prologue's `ChapterCompleted`, and not
     before.
10. [Auto] **GIVEN** a Play beat whose exit is never set **WHEN** 30 minutes
    of clock are injected **THEN** the beat is still active, and nothing is
    logged.
11. [Auto] **GIVEN** the curtain is down and loading **WHEN** Menu opens and the
    load finishes during Menu **THEN** the curtain does not move and no beat
    starts until Menu closes, and the first beat starts on that frame. A
    Sequence finish reported during Menu starts the next beat on the frame Menu
    closes.
12. [Auto] (VS) **GIVEN** ch11 at its third beat with facts set during it
    **WHEN** Restart chapter is called **THEN** the fake Game State's restore is
    called with ch11's start snapshot, and ch11 runs again from beat 1.
13. [Auto] **GIVEN** a development build started with `-Chapter=prologue
    -Beat=pro.bath` **THEN** the first beat started is `pro.bath`, with the
    fixture's facts set. A shipping configuration given the same switches starts
    at the running order's first entry.
14. [Manual] **GIVEN** a packaged MVP build and no input except what each beat
    needs **WHEN** the prologue is played **THEN**:
    - the bus sequence plays, then she walks;
    - giving food cuts to the flat;
    - tea and the pet complete in either order;
    - running the bath starts the stroke with no cut;
    - after the black glass, the curtain falls over 2.5 s, *The seventh month.*
      fades in and out, and the Night Desk begins.

    Take one screenshot per beat start and one of the card at full opacity.
15. [Manual] **GIVEN** a development build with an artificial 15 s chapter load
    **THEN** the load notice appears 4 s after the card ends and goes when the
    curtain lifts. Take one screenshot of it.

**Formulas**

16. [Auto] **F1 — GIVEN** CurtainOut 2.5, CardTime 8.0, CurtainMinHold 0.75 and
    CurtainIn 1.5 **THEN**:
    - with a 6.0 s load, HandOffTime is 12.0 s;
    - with an 11.0 s load, it is 15.0 s;
    - with no card, CurtainOut 1.0 and a 0.1 s load, it is 3.25 s;
    - a cut with a 1.2 s load at the cut defaults takes 2.6 s;
    - CurtainOut loaded as 0.1 is used as 0.3 and logs one error.
17. [Auto] **F2 — GIVEN** the defaults **THEN** CardTime is 8.0 s, and a
    boundary with no card gives 0. CardHold loaded as 12 is used as 8.0 and
    logs one error.
18. [Auto] **F3 — GIVEN** the defaults **THEN** CardAlpha is 0, 0.5, 1, 0.5 and 0
    at t = 0.5, 1.5, 4.0, 7.25 and 8.0. With Menu open from t = 2.0 to t = 12.0
    of wall time, the alpha stays at 0.75 for that whole interval.
19. [Auto] **F4 — GIVEN** a sequence declared at 45 s, started at 120.0 s,
    with a grace of 10 s **THEN**:
    - at 174.9 s the beat is still active, and at 175.0 s it completes with one
      error logged;
    - with 20 s of Menu during it, the beat completes at 195.0 s of wall time;
    - a finish reported at 180.0 s is ignored with one warning;
    - an undeclared sequence uses 300 s and logs one warning at load.

## Open Questions

| # | Question | Owner | Resolve by |
|---|----------|-------|------------|
| 1 | MAJOR — confirmed 2026-11-08 (user accepted the pick): control is given back only by a Sequence ending, so the flow uses Scripted Sequences' Hold sequence for openings, closings and cuts, and Input stays as written. The alternative is to amend Input so this system may end the Watch it sets. | User + game-designer | Before the Scripted Sequences GDD |
| 2 | MAJOR — confirmed 2026-11-08 (user accepted the pick): location and POV change only under a curtain cut, so the prologue cuts from the bus stop to the flat. The alternative is seamless streaming while she walks home, which needs a Jacinto exterior the MVP defers. | User (creative) | Before the prologue evening build |
| 3 | MAJOR — confirmed 2026-11-08 (user accepted the pick): chapter cards belong to this system as chapter data, and *The seventh month.* moves out of `SPhone`'s Title stage with the same timings. The alternative is to leave the card inside the stroke sequence and give other chapters none. | User + game-designer | Before the prologue retrofit story |
| 4 | MAJOR — confirmed 2026-11-08 (user accepted the pick): the running order is fixed and there is no chapter replay before Full Vision (the vault's Open Question 18 leaves replay open). The alternative is replay of any played chapter from the Tracker, which rewrites every later chapter's state. | User (creative) | Before the Symbiosis Tracker GDD |
| 5 | How is a chapter loaded and a location swapped: travel to one map per chapter, a persistent map with streamed sub-levels, or World Partition Data Layers? And which is the boot map? NOT SOURCEABLE — map travel, level streaming and async loading calls for 5.8 are not covered by `docs/engine-reference/unreal/` (only a World Partition summary in `current-best-practices.md`, and `deprecated-apis.md`'s note on `LoadStreamLevel`). → becomes an ADR | technical-director, gameplay-programmer | The architecture pass, before the prologue evening build |
| 6 | The vault still says the player types the prologue's message. That claim is in `Act I - The Inciting Incident.md` (Chapter 1, scene 1), `Story.md` (Chapter 1), `Canon.md` (Prologue, D44) and `Narrative Architecture.md` (the triptych; the chapter plan's "typed as the mother"). The user changed this on 2026-11-08: the message types itself, under Watch. The vault also lacks the playable evening (bus stop, the man, tea and the pet, the bath). | User (vault owner) | Next vault edit |
| 7 | `Act I` and `Story.md` put the prologue inside Chapter 1 ("Rhea's mother, then Julian"). `Narrative Architecture.md`'s chapter plan lists it separately, and so does this GDD (entry 0). Confirm. | User (creative) | Before the Symbiosis Tracker GDD |
| 8 | Input clarifications. Its States table lists no "Watch → Watch" return, which Rule 6 needs (a Sequence followed by a Sequence, a cut, or the chapter's end). Its Rule 3 does not name the Symbiosis Tracker or the title screen as Menu requesters, although both must take input between chapters while Watch is held. | game-designer (Input owner) | Before the Scripted Sequences and Symbiosis Tracker GDDs |
| 9 | Where the Tracker appears in the MVP: after 08:14 only (as proposed), or also after the Night Desk? The vault proposes no Tracker after the prologue. | Symbiosis Tracker designer | Symbiosis Tracker GDD |
| 10 | The concept's MVP defers "exteriors of Jacinto", but the playable evening starts at a bus stop. Is one small bus-stop set within the MVP's scope? | User + producer | Before the prologue evening build |
| 11 | Align contract G1–G6 with `game-state-and-flags.md` when it lands: key names, snapshot contents, and whether change notification exists. | systems-designer | Design review of both GDDs |
