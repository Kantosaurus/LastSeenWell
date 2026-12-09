# Synergy Mechanic

> **Status**: Designed — pending /design-review
> **Author**: user + Claude (game-designer)
> **Last Updated**: 2026-11-08
> **Last Verified**: 2026-11-08
> **Implements Pillar**: Intertwined Fates (primary); Meaningful Player Agency

## Summary

Synergy carries a choice made as one character into a later chapter played as
someone else, where it shows as a changed object, route, line or security level
in the room that chapter opens in. This GDD defines what a crossing is, how
crossings are authored and resolved when the receiving chapter loads, Canon's
Rules A–C, and the limits that keep every crossing noticeable. The MVP runs one
chain: Julian's stamps become rows in Vance's batch, and Vance's 08:14 decides
whether Rhea's kitchen has two mugs or one.

> **Quick reference** — Layer: `Feature` · Priority: `MVP` · Key deps: `Game State & Flags, Chapter & Scene Flow`

## Overview

Julian, Rhea and Vance rarely share a room before the last night, but each of
them inherits the others' mornings. Synergy makes "my last chapter did this to
them" true and visible. A crossing starts with something the player did as one
character, recorded as a fact: Vance held *Approve all* with Maya's row in the
batch. It lands in a later chapter played as someone else, in that chapter's
first room, as something the player can see and touch: one mug on the counter
instead of two. The characters mostly do not know why; the player does. Nothing
appears as a number, a bar or a band word. Between chapters, the Symbiosis
Tracker draws the same crossing as an object changing state. Synergy also owns
the three standing rules the story is built on: Julian's public noise sets what
the drones do around Rhea (Rule A), Rhea's calls to Aegis lock or cover Vance's
terminal (Rule B), and Vance's quiet work decides what his signature does for
Julian on the last night (Rule C).

## Detailed Design

### Core Rules

**Terms.** A **crossing** is one declared edge from a source chapter to a target
chapter played by a different POV. Its **cause** is a set of facts in Game State;
its **outcome** is one word chosen from its variants. An **effect object** is a
placed thing in the target location with declared state words (the second mug,
Vance's door lamp). A **latch** records the outcome a running chapter showed. A
**rule firing** is a fact Synergy itself writes.

1. **A crossing is a row in the crossing table** (data file):

   | Field | Content |
   |---|---|
   | Id | A name, e.g. `SecondMug` |
   | Source / Target | Chapter id and POV; a braided chapter names the POV segment |
   | Category | Path (route or reachable thing), Dialogue (option or line), Security (lock, lamp, guard, drone mode): the GDD's three |
   | Cause | Keys read: `state`, `flag`, `band`, `run.BandsFixed` |
   | Resolve | `AtSourceEnd`, `AtTargetStart` or `OnTheNight(<beat>)` (Rule 4) |
   | Variants | Ordered. Each: When (condition list), Outcome word, object state word, EdgeState (Opened/Closed), Look-closer line |
   | Default | The same fields, used when no When holds. Mandatory |
   | Object | Effect object id, or `None` (quiet crossing, Rule 7) |
   | FirstScene | Target beat in which the effect is first in view |
   | Priority | Int; breaks ties when two crossings set one object |
   | Tier | MVP, VS or Alpha |

   Source and target POVs differ: a choice landing in the same POV's next chapter
   is chapter state, not a crossing. The target is later in the running order, or
   a later segment of the same braided chapter.

2. **Causes are facts in Game State, never events.** Whoever acts writes what
   happened as a content consequence (at 08:14, Dialogue & Choices applies
   `{state.Row19 = Purged}`); Synergy reads it only through the store and never
   listens to Dialogue, Small-Hands or Exploration. A cause naming a raw `metric`
   (content sees bands only) or a `scene` key (it dies with its chapter) is a load
   error and the row is dropped. For `AtSourceEnd` crossings Synergy subscribes to
   the cause keys: a change outside the source chapter logs one content error and
   stands.

3. **Variants resolve first-match, with a mandatory default.** The outcome is the
   first variant, top to bottom, whose When holds, else the Default. A row with no
   Default is a load error. The same store always gives the same outcome: no
   randomness, no clock.

4. **Three resolve times.**
   - **`AtSourceEnd`** (choice-driven): on `ChapterCompleted(source)` Synergy
     computes the outcome and publishes `CrossingResolved(id, outcome)` once.
   - **`AtTargetStart`** (band-driven, Rules A and B by day): computed when the
     target loads; until then Waiting ("Changes when the chapter starts").
   - **`OnTheNight(<beat>)`**: edges into Chapter 21, computed when that beat
     starts, against the fixed bands. Never resolved on the Tracker (vault:
     *Avoiding spoilers*).

5. **Latch at the receiving chapter's load.** On `ChapterReady(c)` (or the
   segment-ready of a braided chapter's later POV), inside the call and before the
   curtain lifts, for every non-Dormant crossing targeting `c`, Synergy computes
   the outcome, writes one change set `{scene.<C>.Crossing.<Id> = <Outcome>}`, and
   sets each effect object to its variant's state word. Content in `c` (beat
   `PlayIf`, dialogue conditions, interaction availability) reads the latch, never
   the cause. The latch holds until EndChapter clears it, so a band that moves
   mid-chapter never makes a mug appear or vanish.

6. **Outcomes are computed, not stored** (Game State Rule 8). `GetOutcome(id)`
   returns Waiting or the outcome word, a pure function of the store and
   `run.Chapter`. Save/Load saves nothing for crossings: latches are chapter-scope,
   and rule firings (Rule 11) record events, not outcomes.

7. **What an effect is.** Only two things realise a variant: Synergy setting an
   effect object's state, and target-chapter content reading the latch (a `PlayIf`
   gives a route, a dialogue condition an option or line, an interaction's
   availability a thing to use). A **tracked crossing** has one effect object,
   which is also its Tracker object; every variant names its state in five words
   or fewer (vault writer rule 9). A **quiet crossing** (Object `None`) lands only
   in the world, as a line or a row, with no Tracker edge: the vault's "Characters
   don't know, players do". It must still meet Rule 8a.

8. **Every crossing is built to be noticed within one rotation.** Load-time
   validation enforces a–c.
   - **a. First scene.** FirstScene is the target POV's first Play or Choice beat
     in the target chapter, and the effect object (or, for an absence, its usual
     place: an empty hook, one cup's worth in the kettle) is in view from its start
     marker or within its reach. Absence is shown, not omitted.
   - **b. Next chapter.** The target is the target POV's first chapter after the
     source chapter.
   - **c. One rotation.** `LandingDistance ≤ MaxLandingDistance` (Formula 3).
   - **d. Hands meet it.** Every variant offers at least one Use on the effect
     object or its usual place (Pillar 4, *Small Hands*).
   - **e. Never a meter.** No number, bar, band word or "Resonance"; no in-chapter
     UI announces a crossing. Only the Tracker, between chapters, names one.
   - **f. Look closer.** Written from the receiving character's side; names the
     cause in plain words, never a number.

9. **Effects change how a beat plays, never whether it happens** (vault writer
   rules 3–4). The settings list Canon's protected beats: Julian gets the key;
   Maya glitches on the Act I call; Irene dies; Rhea confesses on Days 22 and 29;
   the storm comes on Day 29. A protected beat whose `PlayIf` reads a latch is a
   load error. Every variant leaves the target POV at least one Play or Choice
   beat: a closed route is swapped for a harder one, never for nothing.

10. **Limits per chapter** (Formula 2). Each chapter imports at least `MinImports`
    and exports at least `MinExports` crossings, and shows at most `MaxImports`
    imports. Exempt: the prologue (no lane) and the running order's first POV
    chapter import nothing; its last chapter exports nothing; Chapter 21 is exempt
    from `MaxImports` (the convergence). These are load warnings; nothing is cut at
    runtime.

11. **Rule firings are Synergy's own writes**, each one change set queued by the
    store when a fact changes (Game State Rule 11). Synergy never clears a flag
    (agrees with Game State Open Question 2).

    | Firing | Fires when | Change set | Tier |
    |---|---|---|---|
    | Forced heist | `state.Heist.Route` becomes Forced (Day 16, 03:00) | `{flag.Lockdown = true, metric.PTL +HeistForcedPTL}` | Alpha |
    | Day's terminal (Rule B) | `state.MedicalAlert.Day<dd>` becomes true | `{state.Terminal.Day<dd> = TerminalStatus}`; skipped if already Locked | VS (concept) |
    | Keel session | `state.Keel.SessionDay<dd>` becomes true | Caught (Formula 5): `{flag.PatchDetected = true}`; else `{state.Keel.Uncaught +1}` | Alpha |
    | Keel Ready | `run.BandsFixed` becomes true | `{flag.KeelReady = true}` if Formula 4 holds | Alpha |

12. **Rules A–C.** Bands are Game State Formula 2: live until 20:00 on Day 29,
    fixed after. The concept puts these rules in the Vertical Slice (Game State
    Open Question 7 asks which tier live bands are).

    | Rule | Edge | Exact rule | Resolve |
    |---|---|---|---|
    | **A** day | Julian → Rhea, Security | `DroneMode` = Patrol (PTL Quiet), Alert (Noticed), Hunt (Wanted), on the drones in Rhea's chapters that place them | `AtTargetStart` |
    | **A** night | Julian → Rhea, Julian | Escort at 21:00 = Faizal if PTL Quiet and not `flag.Lethal`, else a stranger. Drones at the end of Rhea's refusal use `DroneMode` from the fixed band | `OnTheNight` |
    | **B** day | Rhea → Vance, Security | `TerminalStatus` = Locked if FMS Frayed, or Strained without `flag.Trusted`; Covered if Strained with Trusted, or Steady. Read when the alert is raised and stored as the day's terminal (Rule 11). Locked: his login screen says so that day | `AtTargetStart` (reads `state.Terminal.Day<dd>`) |
    | **B** lamp | Julian, Rhea → Vance, Security | Red if `flag.Lockdown` and day ≤ `LabSealedUntilDay`; else amber if that day's terminal is Locked or he is Watched (`flag.Badge` and day ≥ `WatchedFromDay`); else green | `AtTargetStart` |
    | **B** night | Rhea → Vance | The 22:40 bay alert reaches Vance first if `flag.Trusted` and fixed FMS is not Frayed; else Kessler's board, and two drones come to the clinic glass | `OnTheNight` |
    | **C** | Vance → Julian | `VaultSetting` = Hardened if `flag.Lockdown`; else Seeded if `flag.KeelReady` and not `flag.PatchDetected`; else Standard. Computed, never stored. At 21:40 *Sign · row 27*: Seeded, a dose, silently; Standard, a dose and *ROOT SIGNATURE · B2* on Kessler's board; Hardened, *Remote signature refused*, no dose | `OnTheNight` |

13. **The MVP chain.** Running order: ch09 → ch10 → Tracker → ch11 → Title
    (Chapter & Scene Flow Rule 1). Two crossings; no band, no metric, no firing.

    | | `NightDeskRows` (quiet) | `SecondMug` (tracked) |
    |---|---|---|
    | Edge | ch09 Julian, The Night Desk → ch10 Vance, 08:14 | ch10 Vance → ch11 Rhea, Day 11, 07:40 |
    | Category | Dialogue (rows he can open) | Path (the pour-away is there, or gone) |
    | Cause | `state.NightDesk.Stamp.Laugh`, `.RowSix`, `.Unit27` (Unstamped / Consistent / Inconsistent) | `state.Row19` (NotReached / Purged / Deferred) |
    | Resolve | `AtSourceEnd` | `AtSourceEnd` |
    | Variants | Per fragment, Inconsistent puts its row in the batch, signed *reviewer 0412*; otherwise a routine row fills the slot (Formula 1) | Purged → **One**: object Absent, usual place in frame; Closed; "Second mug: one mug" |
    | Default | All slots routine | **Two**: object Full (Rhea's to pour away); Opened; "Second mug: poured away" |
    | FirstScene | ch10 batch screen | ch11 first Play beat, kitchen |
    | Look closer | — | One: "Maya made one mug this morning. Her drift was purged at 08:14 yesterday." Two: "Maya made your tea again. Someone deferred her purge." |

    Row 19 (*mother · Jacinto · Fidelity 49 · targeted purge*) is in every run's
    batch (Canon). M-0419 takes only CONSISTENT and "She's not finished." takes
    neither, so the stamps decide which rows Vance recognises; Vance decides the
    mug. *Approve all* with row 19 not deferred writes Purged. Deferred needs row
    19 opened and *Defer* press-and-held; its justification is authored text
    advanced by any key (Input Rule 7: players never compose text).

### States and Transitions

One crossing in the current run. Every state is computed from `run.Chapter` and
the running order, so Reset, Restore and replay need no transitions of their own.

| State | Holds when | `GetOutcome` |
|---|---|---|
| **Dormant** | Target chapter not in this running order | Default; no Tracker edge |
| **Waiting** | Source not completed; or `AtTargetStart` and target not loaded | Waiting |
| **Resolved** | `AtSourceEnd`, source completed, target not loaded | Outcome |
| **Latched** | Target chapter running (from `ChapterReady` or segment-ready) | Latched outcome |
| **Landed** | Target chapter completed | Outcome |

### Interactions with Other Systems

| System | Reads from Synergy | Gives to Synergy | Interface owner |
|---|---|---|---|
| Game State & Flags | Latches, rule firings | Cause keys, notifications, `run.Chapter`, `run.BandsFixed`, bands | Game State (API); Synergy (its keys) |
| Chapter & Scene Flow | — (Synergy acts inside its events) | `ChapterReady`, `ChapterCompleted`, segment-ready (provisional), running order | Chapter & Scene Flow |
| Symbiosis Tracker | Rows, `GetOutcome`, `CrossingResolved`, labels, EdgeState, Look-closer lines | — | Synergy |
| Dialogue & Choices | Latches as option and line conditions | Cause facts, via Game State | Dialogue |
| Small-Hands, Exploration & Interaction | Effect-object states | Stamp facts, via beat outcomes | Synergy (states); Exploration (Use) |
| Hidden Metric Bands (Alpha) | Which band edges Rules A–B read | Band names and edges (Bands data) | Bands |
| Ending selector (unowned) | `VaultSetting`, fired flags | — | Game State OQ 5 |

## Formulas

Values marked `data file` live in the Synergy settings. A value outside its safe
range is clamped and one error logged.

**1. The FillerRows formula is defined as:**

`FillerRows = BatchSize − FixedRows − OwnRows`, where `OwnRows = Σ_f [Stamp_f = Inconsistent]`

**Variables:**
| Variable | Type | Range | Source | Description |
|---|---|---|---|---|
| BatchSize | int | default 40; safe 4–60 (≥ FixedRows + CarriedCount) | data file | Rows in the Day 10 batch and the N on *Approve all (N)*. Canon: 40 |
| FixedRows | int | 1 | constant | Rows in every run: row 19 |
| CarriedCount | int | 3 | data file (crossing's fragment list) | The wife's laugh, row six, unit 27's crash |
| Stamp_f | enum | Unstamped, Consistent, Inconsistent | input | Julian's stamp on fragment f |
| OwnRows | int | 0–CarriedCount | calculated | Rows signed *reviewer 0412* |

**Output Range:** 36–39 with defaults; the total is always BatchSize.
**Example:** Laugh Inconsistent, RowSix Consistent, Unit27 Inconsistent: OwnRows
2, FillerRows 40 − 1 − 2 = 37. The batch shows the laugh, the crash and row 19
among 37 routine rows.

**2. The CrossingLoad formula is defined as:**

`Imports(c) = |{x : Target(x) = c, x not Dormant}|`, `Exports(c) = |{x : Source(x) = c, x not Dormant}|`;
warn if `Imports < MinImports`, `Imports > MaxImports` or `Exports < MinExports`, unless Rule 10 exempts `c`.

**Variables:**
| Variable | Type | Range | Source | Description |
|---|---|---|---|---|
| MinImports | int | default 1; safe 0–1 | data file | Vault writer rule 1: every chapter reads an effect |
| MinExports | int | default 1; safe 0–1 | data file | Vault writer rule 1: every chapter writes one |
| MaxImports | int | default 3; safe 2–4 | data file | Most crossings a player must notice on arrival |

**Output Range:** 0+ warnings per chapter; never changes state.
**Example:** MVP: ch09 0 in (exempt) / 1 out; ch10 1/1; ch11 1/0 (exempt): 0
warnings. Without `NightDeskRows`: 2 warnings (ch09 out, ch10 in).

**3. The LandingDistance formula is defined as:**

`LandingDistance(x) = Index(Target(x)) − Index(Source(x))`; warn if > MaxLandingDistance; error if < 1, except 0 for a braided crossing.

**Variables:**
| Variable | Type | Range | Source | Description |
|---|---|---|---|---|
| Index(·) | int | 0–22 | calculated (running order) | Chapter position |
| MaxLandingDistance | int | default 3; safe 2–5 | data file | "One rotation": three POVs, so a crossing lands within three chapters, before the cause is forgotten |

**Output Range:** 0–22; the full game should stay ≤ 3.
**Example:** `SecondMug` 3 − 2 = 1. Vault Act I, Julian's Day 1 flag (Ch 1) →
row 27 (Ch 4): 3. Lockdown, Ch 12 → Vance's Ch 14: 2.

**4. The KeelReady formula is defined as:**

`KeelReady = (Uncaught ≥ KeelSessionsNeeded) ∧ (FixedBand(CD) = Defiant)`, evaluated once when `run.BandsFixed` becomes true.

**Variables:**
| Variable | Type | Range | Source | Description |
|---|---|---|---|---|
| Uncaught | int | 0–4 | input (`state.Keel.Uncaught`) | Sessions run undetected (Rule 11) |
| KeelSessionsNeeded | int | default 3; safe 2–4 | data file | Canon: "Three run without detection" |
| FixedBand(CD) | enum | Loyal, Wavering, Defiant | input | CD's band at 20:00, Day 29 |

**Output Range:** true or false (`flag.KeelReady` set or not).
**Example:** the vault's worked example: Days 14, 22, 25 uncaught (3), CD 73
Defiant: true. A Day 18 session in the sealed lab would be caught (PatchDetected)
and leave 2: false.

**5. The SessionCaught formula is defined as:**

`Caught(d) = (flag.Lockdown ∧ d ≤ LabSealedUntilDay) ∨ (state.Terminal.Day<d> = Locked)`

**Variables:**
| Variable | Type | Range | Source | Description |
|---|---|---|---|---|
| d | int | 14–26 | input (session key's day) | Day the session ran |
| LabSealedUntilDay | int | default 20; safe 17–22 | data file | Canon: lab sealed to Day 20; the red lamp shows it |

**Output Range:** true or false.
**Example:** with Lockdown, Day 18 is caught; Day 22 is not, unless Rhea's alert
locked the terminal that day.

Other settings (no formula of their own): `WatchedFromDay` 18 (Canon: Kessler at
his side from Day 18; the lamp), `HeistForcedPTL` 15, safe 10–15 (Canon rule 3;
Game State Formula 3 warns on two band edges).

## Edge Cases

- **If `state.Row19` is NotReached when ch11 loads** (dev start, no fixture):
  `SecondMug` latches Two (mug Full) and one warning is logged.
- **If the running order lacks the source chapter but has the target**: the
  crossing latches its Default and shows no Tracker edge.
- **If the running order lacks the target chapter**: Dormant; never evaluated, no
  edge. In the MVP every non-MVP crossing is Dormant.
- **If a cause names an undeclared key**: the row is dropped at load with one
  error; the target chapter plays as if the crossing did not exist.
- **If the effect object is missing from the target location**: one error; the
  latch is still written, so beats, lines and the Tracker still follow it.
- **If two crossings set one effect object in one target chapter**: higher
  Priority wins, with a load warning naming both; on a tie, the earlier row wins.
  Day 17: Hide's "none" (Priority 2) beats Frayed's "left full and cold" (1),
  because there is no second mug at Priya's flat.
- **If a band moves while the target chapter runs**: latch and object keep the
  load-time outcome until EndChapter.
- **If Rhea raises two alerts on one day**: a later alert can move Covered to
  Locked, never Locked to Covered.
- **If an alert is raised after the fix**: no terminal firing; the 22:40 bay
  alert follows Rule B's night row.
- **If `flag.Lockdown` and `flag.KeelReady` are both true**: Hardened.
- **If `state.Heist.Route` becomes Forced after the fix** (dev start only): the
  store rejects the PTL write; `flag.Lockdown` is still set.
- **If a variant would leave the target POV no Play or Choice beat, or gate a
  protected beat**: load error; the row is dropped and the chapter plays its
  Default content.
- **If the player opens row 19 and then holds *Approve all***: Purged. Opening a
  row never protects it (Canon).
- **If every carried fragment is stamped Consistent**: OwnRows 0; Vance recognises
  nothing; the mug crossing is unaffected.

## Dependencies

**Upstream**

| System | Hard/Soft | What Synergy needs | Status |
|---|---|---|---|
| Game State & Flags | Hard | Declared keys, change sets, subscriptions, `run.Chapter`, `run.BandsFixed`, live and fixed bands; writer rights for `scene.<C>.Crossing.*`, `state.Terminal.*`, `state.Keel.Uncaught`, Lockdown, PatchDetected, KeelReady; `state.Row19` replacing its provisional `state.MayaPurged` | Designed; changes requested (OQ 5) |
| Chapter & Scene Flow | Hard | `ChapterReady` (Synergy acts inside it, before the curtain lifts), `ChapterCompleted`, the running order and indices; **segment-ready** for braided chapters (provisional, VS) | Designed; segment-ready missing |
| Dialogue & Choices | Soft (via Game State) | Writes cause facts as choice consequences | Not designed |
| Small-Hands, Exploration & Interaction | Soft | Stamps reported as beat outcomes; a Use on effect objects | Not designed |

**Downstream**

| System | Hard/Soft | What it needs | Status |
|---|---|---|---|
| Symbiosis Tracker (MVP) | Hard | Rows, `GetOutcome`, `CrossingResolved`, labels, EdgeState, Look-closer lines; reads only through Synergy (answers Game State OQ 10) | Not designed |
| Hidden Metric Bands (Alpha) | Soft | The band edges Rules A–B read, so each is visible in play first (vault writer rule 11) | Not designed |
| Ending selector (unowned) | Soft | `VaultSetting`, fired flags | Unowned |

**Bidirectional check.** The index's four edges (Synergy → Game State, Chapter &
Scene Flow; Bands, Tracker → Synergy) are confirmed, and both upstream GDDs name
Synergy. Missing from the index: **Exploration & Interaction ↔ Synergy** (soft;
effect objects).

## Visual/Audio Requirements

- **Effect objects read in the first frame**, from the start view or a few steps
  of it. MVP kitchen: **Two**, the second mug full by the kettle; **One**, Maya's
  mug beside the empty place. Staging is art direction's call.
- **States never differ by colour alone** (the lamp also differs in shape; vault
  *Accessibility*). Each object's state list is its art brief.
- **No crossing sting** in sound or music. Request to Audio (proposed): the
  kettle pours once or twice in the 07:40 room sound.
- **Look-closer lines are text data**, for localisation and subtitles.

## Game Feel

- **Quiet arrival.** The effect is there when the curtain lifts: no camera push,
  highlight, extra prompt or timer.
- **Recognition, not reward.** A "wait —" within the first 10–20 s, then a hand
  on the object; pouring the mug away and reaching for one that is not there
  feel equally deliberate (Pillar 4). At 08:14 a *reviewer 0412* row reads as "I
  stamped that" through familiar words alone.
- **Trustworthy causality.** The same choices always give the same room, so a
  replayed hunch is never contradicted; that is what makes a hidden system fair.

## UI Requirements

None of its own. Synergy supplies the Symbiosis Tracker with each crossing's
source, target, category, object, state labels, EdgeState, Waiting/Resolved status
and Look-closer line. No crossing text appears inside a chapter.

## Cross-References

| Referenced document | What this GDD uses | Status |
|---|---|---|
| `design/gdd/game-concept.md` | MVP Definition, hypothesis, pillars | Approved |
| `design/gdd/systems-index.md` | Row 12, edges, High-Risk note | One edge missing |
| `design/gdd/game-state-and-flags.md` | Rules 3–12, Formulas 1–3, writer table | Pending review |
| `design/gdd/chapter-and-scene-flow.md` | Rules 1, 9, 10, 12; MVP order | Pending review |
| `design/gdd/input.md` | Rule 7; Use | Designed |
| Vault `mechanics/The Synergy Mechanic.md`, `Symbiosis Tracker.md` | Rules 1–25, writer rules 1–11, worked example; edge states, objects | Agrees except OQ 3, 8 |
| Vault `Canon.md`, `design/Julian Hacking Puzzles.md` | Batch, row 19, mug; the stamp, the slice | Agrees |
| Vault `narrative/Narrative Architecture.md`, `Act I…` | No fixed rotation; Act I crossings | Agrees except OQ 8 |

## Acceptance Criteria

[Auto] criteria are UE Automation Specs in
`Source/LastSeenWell/Private/Tests/Synergy/`, injecting a fixture crossing table,
settings, running order and Game State, with stub effect objects that record the
state set; no level or device. [Manual] evidence is retained in
`production/qa/evidence/`.

1. [Auto] **Rule 1. GIVEN** a table with one valid row, one whose Source POV equals
   its Target POV, and one with no Default **WHEN** it loads **THEN** only the
   valid row is active and exactly 2 errors are logged.
2. [Auto] **Rule 2. GIVEN** a row whose cause names `metric.FMS` **WHEN** it loads
   **THEN** it is dropped with 1 error. **GIVEN** `SecondMug` **WHEN**
   `state.Row19` changes while ch11 runs **THEN** 1 content error, and the ch11
   latch is unchanged.
3. [Auto] **Rule 3. GIVEN** variants V1 (When A) and V2 (When A ∧ B) **WHEN** A and
   B hold **THEN** V1's outcome; **WHEN** neither holds **THEN** the Default.
4. [Auto] **Rule 4. GIVEN** Purged written in ch10 **THEN** `GetOutcome(SecondMug)`
   is Waiting until `ChapterCompleted(ch10)`, then One, and `CrossingResolved` is
   published exactly once. An `AtTargetStart` row stays Waiting until its target's
   `ChapterReady`.
5. [Auto] **Rule 5. GIVEN** Purged **WHEN** `ChapterReady(ch11)` is called **THEN**
   before it returns, `scene.Ch11.Crossing.SecondMug = One` and the mug stub is
   Absent. **GIVEN** a latched band-driven row **WHEN** its band changes
   mid-chapter **THEN** latch and stub are unchanged.
6. [Auto] **Rule 6. GIVEN** a snapshot after ch10 **WHEN** restored twice, loading
   ch11 each time **THEN** both latch the same outcome, and the snapshot holds no
   Synergy-written key.
7. [Auto] **Rule 7. GIVEN** a tracked row with a six-word label **WHEN** it loads
   **THEN** 1 warning. **GIVEN** a quiet row **WHEN** the Tracker fixture lists
   edges after its source completes **THEN** it is absent, and its latch is still
   written at target load.
8. [Auto] **Rule 8b–c. GIVEN** a row whose target is the target POV's second
   chapter after the source **THEN** 1 warning at load.
   [Manual] **Rule 8a, d, e. GIVEN** the MVP build **WHEN** ch11 starts once with
   One and once with Two **THEN** retained screenshots of the first frame after
   `CurtainIn` show the second mug or its empty place with no UI over the scene,
   and a Use prompt is reachable on it in both.
9. [Auto] **Rule 9. GIVEN** a protected beat whose `PlayIf` reads a latch **WHEN**
   the table loads **THEN** the row is dropped with 1 error and the beat plays.
10. [Auto] **Rule 10 / Formula 2. GIVEN** the MVP table and running order **THEN**
    0 warnings; without `NightDeskRows`, exactly 2.
11. [Auto] **Rule 11. GIVEN** PTL 28 **WHEN** `state.Heist.Route` becomes Forced
    **THEN** one queued set gives `flag.Lockdown = true` and PTL 43; a second
    Forced write notifies nothing; no Synergy write ever sets a flag false.
12. [Auto] **Rule 12.** `TerminalStatus`: Frayed → Locked; Strained, no Trusted →
    Locked; Strained, Trusted → Covered; Steady → Covered; a second alert on a
    Locked day stays Locked. `DroneMode`: Quiet/Noticed/Wanted → Patrol/Alert/Hunt.
    Escort is Faizal only for Quiet without Lethal. `VaultSetting`: {Lockdown,
    KeelReady} → Hardened; {KeelReady} → Seeded; {KeelReady, PatchDetected} and {}
    → Standard. Lamp: {Lockdown, Day 19} → red; {Locked, Day 22} → amber; {} →
    green.
13. [Auto] **Rule 13. GIVEN** the MVP fixture **WHEN** ch10 commits *Approve all*
    with row 19 not deferred **THEN** ch11 latches One; with Defer, Two; on a dev
    start at ch11 with no fixture, Two with 1 warning.
14. [Manual] **Rule 13, the hypothesis. GIVEN** at least 8 MVP playtesters who saw
    **One** **WHEN** asked after ch11 "Why was there one mug?" **THEN** at least 6
    name the 08:14 batch, the purge or Vance's approval, unprompted or after one
    neutral follow-up. Notes retained in `production/qa/evidence/`.
15. [Auto] **Formula 1. GIVEN** Laugh and Unit27 Inconsistent, RowSix Consistent
    **THEN** OwnRows 2, FillerRows 37, 40 rows including row 19, and the hold reads
    *Approve all (40)*.
16. [Auto] **Formula 3. GIVEN** `MaxLandingDistance` 3 **THEN** a crossing from
    Index 2 to 6 gives 1 warning, and from 4 to 4 without braiding, 1 error.
17. [Auto] **Formula 4. GIVEN** Uncaught 3 and fixed CD Defiant **WHEN**
    `run.BandsFixed` becomes true **THEN** `flag.KeelReady` is set; with Uncaught 2
    or CD Wavering, it is not.
18. [Auto] **Formula 5. GIVEN** `flag.Lockdown` **WHEN** `state.Keel.SessionDay18`
    is set **THEN** `flag.PatchDetected` is set and Uncaught is unchanged; **WHEN**
    `SessionDay22` is set with no lock that day **THEN** Uncaught rises by 1.

## Open Questions

| # | Question | Owner | Resolve by |
|---|---|---|---|
| 1 | **MAJOR — confirmed 2026-11-08 (user accepted the pick):** the MVP chain is two crossings: `NightDeskRows` quiet (stamps become rows Vance recognises, no Tracker edge) and `SecondMug` tracked (the one edge the minimal Tracker shows). Alternative: give the stamps a Tracker object too, for two edges; more legible, but it dilutes the one change the hypothesis tests. | User + Symbiosis Tracker author | Symbiosis Tracker GDD |
| 2 | **MAJOR — confirmed 2026-11-08 (user accepted the pick):** the stamps cannot reach Maya's row (vault: row 19 in every run, M-0419 CONSISTENT-only, "She's not finished." ungradeable), so the mug has one cause, Vance's 08:14. Alternative: a Night Desk stamp decides whether row 19 is in the batch, a three-hand chain; contradicts the vault and blurs "what caused the one mug?" | User + narrative-director | MVP content lock |
| 3 | **MAJOR — confirmed 2026-11-08 (user accepted the pick):** Rule B uses the FMS band at the moment Rhea raises the alert, stored as the day's terminal. Alternative (vault Tracker note): resolve at the start of Vance's chapter with the live band then, which can contradict the call the player just watched. | User | Hidden Metric Bands GDD |
| 4 | Tracker before ch11 (vault model, current order) or after it (the kitchen lands cold)? The order is data; the playtest can run both. | Tracker author + producer | MVP playtest plan |
| 5 | Game State: rename provisional `state.MayaPurged` to enum `state.Row19` (NotReached/Purged/Deferred); list Synergy as writer of `scene.<C>.Crossing.*`, `state.Terminal.Day<dd>`, `state.Keel.Uncaught`; declare `state.NightDesk.Stamp.*`, `state.Heist.Route`, `state.MedicalAlert.Day<dd>`, `state.Keel.SessionDay<dd>`. | Game State author | Its `/design-review` |
| 6 | Chapter & Scene Flow needs a segment-ready event under the curtain when a braided chapter cuts to a later POV (Chapters 5, 12, 14, 16, 18). Provisional. | Chapter & Scene Flow author | Before VS (Chapter 5) |
| 7 | How effect objects are marked in a level, and the crossing table's format → becomes an ADR. **NOT SOURCEABLE** — data-table and level-actor tagging APIs not verified against `docs/engine-reference/unreal/modules/`. | lead-programmer → technical-director | Before the MVP ch11 build |
| 8 | "Within one rotation" vs the vault's "No fixed rotation" (*Narrative Architecture* rule 1): this GDD defines a rotation as 3 chapters. Does it fit the 22-chapter order? | narrative-director | Alpha chapter breakdown |
| 9 | Escort under PTL Wanted is assumed a stranger (Canon covers Quiet → Faizal, Noticed/Lethal → stranger). Confirm. | narrative-director | Climax content |
| 10 | Vault OQ 41: if calibration keeps Maya under RS 50, is row 19 still in the batch? A "no" adds a third path into `SecondMug`. | User | Before VS |
| 11 | Should a Deferred mug show as Opened ("poured away"), as here, or as an "unchanged" style the vault's three edge states lack? | Tracker author | Symbiosis Tracker GDD |
| 12 | The systems index lacks the soft edge Exploration & Interaction ↔ Synergy (effect objects). | producer | Next index update |
