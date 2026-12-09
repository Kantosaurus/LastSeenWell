# Game State & Flags

> **Status**: Designed — pending /design-review
> **Author**: user + Claude (systems-designer)
> **Last Updated**: 2026-11-08
> **Last Verified**: 2026-11-08
> **Implements Pillar**: Intertwined Fates; Meaningful Player Agency

## Summary

Game State & Flags is the one place the game remembers what happened. It holds
the facts a chapter leaves for later chapters, Canon's ten named flags, and the
hidden metrics with their bands. Systems that act write to it in small, checked
change sets. Systems that react read it and are told when something changes. The
player never sees any of it.

> **Quick reference** — Layer: `Foundation` · Priority: `MVP` · Key deps: `None`

## Overview

Every choice in *Last Seen Well* is meant to land in someone else's chapter. Vance
approves a batch at 08:14, and the next morning Rhea's kitchen has one mug
instead of two. Something has to hold the fact ("Maya was purged") between the
chapter that causes it and the chapter that shows it, and give everyone who asks
the same answer.

That is this system: a store of named facts, called keys. Each key holds a
yes/no, a small whole number, or one word from a fixed list. Each is declared in
a data table, with its type, its default, how long it lives (the whole run, or
one chapter) and which systems may change it. The store holds:

- Canon's ten named flags;
- the five hidden values behind the four metrics: PTL, FMS, CD, and RS, which is
  kept for Julian and for Maya separately;
- the bands those values fall in. The bands are live until 20:00 on Day 29, then
  fixed.

The store notifies subscribers on the frame a key changes, and gives Save/Load a
complete snapshot at every chapter boundary. The same choices always lead to the
same state. The player never sees it, not as a meter, a number or a band word.
They see only what other systems do with it: a mug, a door lamp, a line of
dialogue.

## Detailed Design

### Core Rules

1. **One store per run.** Every fact that outlives its moment lives here, and
   only here.
   - Other systems keep working state for the moment in hand, such as a hold
     timer, a typing cursor or the prologue's slump. It dies with the moment.
   - `PrologueDirector` keeps only this kind of state today, and writes nothing to
     the store.

2. **Every key is declared.** The *key table* is a data file. For each key it gives
   the type, scope, default, range or word list, and writers. Reading or writing
   an undeclared key is an error. Once a build that can save has shipped, no key
   is renamed or removed. A retired key is marked deprecated and stays declared,
   so old saves still load.

3. **Keys are named by namespace.**
   - The form is `namespace.Name`, with optional `.Qualifier` parts.
   - Keys use ASCII letters and digits, with no spaces. The namespace is
     lower-case, and every later part starts with a capital.
   - A Canon name loses its spaces and apostrophes: *Keel Ready* becomes
     `flag.KeelReady`, and *Maya's Refusal* becomes `flag.MayasRefusal`.
   - This follows the vault's convention (`flag.Trusted`, `band.PTL == Wanted`;
     *The Synergy Mechanic*, writer rule 10).

   | Namespace | Holds | Type | Scope | First needed |
   |-----------|-------|------|-------|--------------|
   | `run` | `run.Chapter` (the last chapter finished, or NotStarted); `run.BandsFixed` | enum, bool | Run | MVP |
   | `scene` | Facts only the current chapter reads: `scene.<Chapter>.<Name>`, e.g. `scene.Prologue.PetFed`, Day 16's Lean counter | bool, int, enum | Chapter | MVP (prologue beats) |
   | `state` | Other facts a later chapter reads. Examples: Canon's chapter state (Keel sessions run, the Notice wording, the PRF *Persons present* entry, Maya purged), and each trigger's outcome `state.Fragment.<Id>` (Unseen, Kept, Calibrated) | bool, int, enum | Run | MVP (the one crossing) |
   | `flag` | The ten named flags (Rule 6) | bool, write-once | Run | Vertical Slice schema; first set on Day 8 (Theft) |
   | `metric` | `metric.PTL`, `.FMS`, `.CD`, `.RS.Julian`, `.RS.Maya` | int 0–100 | Run | Vertical Slice (the first trigger moves RS) |
   | `band` | The band each metric is in (Rule 10) | enum, computed | Run | Vertical Slice live; Alpha fixed |
   | `act` | Day 29's acted choices, e.g. `act.Switch` (NotReached, Restore, Keel, Absolute, TargetedWipe, StepBack) | enum, set once | Run | Alpha |

4. **Three value types; every key has a default.** A key is a bool, an int with a
   declared minimum and maximum, or an enum (one word from a declared list). There
   are no floats, strings or lists. Facts therefore compare exactly, saves stay
   small, and no free text enters the store (players never compose text). A key
   that has never been written reads its default.

5. **Writes come in change sets.** A *change set* is an ordered list of writes
   from one system, made on behalf of one act: a choice's consequences, a beat's
   outcome, or a rule firing.
   - A write is `Set key value`, or `Add key delta` for an int.
   - The store checks each write against Rules 6–7. It drops and logs any that
     fail, applies the rest in order as one step, and only then notifies (Rule
     11).
   - No reader ever sees half a set.
   - Everything one act changes goes in one set. Forcing the key-room door is
     `{flag.Lockdown = true, metric.PTL +15}`.

6. **Each key names its writers.** Only these may write:
   - **Content runners**, which apply consequences authored on content:
     - **Chapter & Scene Flow** applies beat outcomes, including the outcomes
       that Exploration & Interaction, Small-Hands Interactions and Scripted
       Sequences report to a beat;
     - **Dialogue & Choices** applies choices, including Day 29's acts.
   - **Rule systems**, which derive facts: **Synergy Mechanic** and **Resonance
     Triggers**.
   - **The store itself**, for `band` and `run.BandsFixed` at the fix (Rule 10),
     and for `run.Chapter` at EndChapter (Rule 12).
   - **Save/Load**, which replaces the whole run state through Restore. That is
     not a write (Rule 13).

   Hidden Metric Bands writes no keys; it owns the Bands data values (Rule 10).
   By default, `state` and `scene` keys are written by the content runners.
   Metrics are written by the content runners, Synergy and Resonance Triggers. A
   write from a system missing from the key's writer list is rejected and logged.

   | Key | Set when | Writers |
   |-----|----------|---------|
   | `flag.Badge` | Vance leaves his badge, Day 15, 23:30 (*The Badge*) | Content runners |
   | `flag.Lethal` | Julian holds Faizal past the radio, Day 16, 03:00 (*Clean Hands*; set = broken) | Content runners |
   | `flag.Trusted` | Rhea trusts Vance, Day 16, 07:40 (*The Door*) | Content runners |
   | `flag.Relay` | Julian leaves Wren's rig on the key server | Content runners |
   | `flag.Theft` | Rhea sells ambulance stock, Day 8 | Content runners |
   | `flag.Sacrifice` | Julian sits in the cradle, Day 29, 22:45 | Content runners |
   | `flag.Lockdown` | The heist goes the forced route (no Badge) | Synergy Mechanic |
   | `flag.PatchDetected` | A Keel session runs in the sealed lab or on a locked day | Synergy Mechanic |
   | `flag.KeelReady` | At the fix: three uncaught sessions and CD Defiant | Synergy Mechanic |
   | `flag.MayasRefusal` | First *Calibrate* for Maya at RS 65 or more | Resonance Triggers |

   The three keystones set three of these flags: *The Badge* sets Badge, *Clean
   Hands* sets Lethal, and *The Door* sets Trusted. The other seven flags are not
   keystones.

7. **Write rules by type.**
   - `flag`: false → true only, never cleared. Canon: Lethal is "never cleared",
     and Patch Detected "never clears". Setting a true flag to true again does
     nothing.
   - `metric`: Add only (Formula 1). The default is the start value in the Bands
     data.
   - `act`: Set once, from NotReached.
   - Other ints: Set or Add, clamped to the declared range.
   - Enums: only to a declared word.
   - `band`: never written by a system.
   - `scene`: only for the running chapter.

8. **Store what happened, not what follows from it.** A key records an act or an
   event. A value that other keys determine is worked out by the system that owns
   the rule, and is not stored. So the vault setting (from Keel Ready, Patch
   Detected and Lockdown) and *Watched* (Badge, from Day 18) are not keys.

   Canon's ten flags are the exception. A rule decides some of them (Lockdown,
   Keel Ready, Patch Detected), but each is stored at its moment. Ending logic
   reads flags by name, and a later retune of a rule must not rewrite history.

9. **Reads are open, except raw metrics.**
   - Any system may read any `run`, `scene`, `state`, `flag`, `band` or `act`
     key. A write is readable on the frame it is made.
   - Raw `metric` values are read only by Synergy Mechanic, Resonance Triggers and
     Hidden Metric Bands, which pass their system ID. Any other reader gets the
     default, and an error is logged.
   - Presentation reads bands, flags and state, never a number (Anti-Pillar: NOT
     a meter game).
   - No shipping build displays any key.

10. **Bands are live until the fix, then fixed.**
    - **Before the fix**, `band.<Metric>` is Formula 2 applied to the current
      value. A metric write that changes a band also notifies `band` subscribers.
      Rule B reads this live band day by day, and so do the Tracker's band-driven
      edges at chapter start.
    - **The fix** happens once, on Chapter 21's first beat (20:00, Day 29), when
      Chapter & Scene Flow requests it. The store copies every live band into a
      fixed record and sets `run.BandsFixed`. From then on, `band` reads return
      the fixed record, and every metric write is rejected (Canon: "Nothing in the
      chain moves them").
    - `flag`, `state` and `act` stay writable after the fix, because Sacrifice is
      set at 22:45. Synergy derives `flag.KeelReady` when `run.BandsFixed`
      changes.
    - **Bands data** is a file holding each metric's band names, lower edges and
      start value. This GDD owns the format; Hidden Metric Bands owns the values.
      Until that system exists, the file ships Canon's placeholder values. Julian's
      RS has bands too, though Canon says they gate nothing.

11. **Change notification.**
    - Systems subscribe to one key, or to a prefix such as `flag.` or
      `scene.Prologue.`.
    - After a set is applied, each subscriber gets one notification for every key
      whose value changed, in write order. A notification carries the key, the old
      value, the new value and the writer. A band change comes after the metric
      change that caused it. Unchanged values notify nobody.
    - Delivery is synchronous, on the same frame.
    - A change set written inside a handler is queued. It applies after every
      notification for the current set, first in, first out.
    - Within one cascade (a set plus every set its handlers cause), each key may
      change once. A second change is rejected and logged. This guard stops loops
      without needing a tuning number.
    - A subscriber that has been removed or destroyed receives nothing.

12. **Two scopes, divided by chapter boundaries.**
    - Chapter & Scene Flow calls **BeginChapter(id)** and **EndChapter(id)**.
      `scene.<id>` keys can be written only between the two calls.
    - EndChapter first lets every queued set apply. It then resets `scene.<id>`
      keys to their defaults, without notifying, and sets `run.Chapter`.
    - Between chapters, therefore, only run-scope state exists, so a save made at
      a boundary is complete.
    - Pillar 1 decides which scope a key belongs in. A fact another chapter reads
      is `state`; a fact only its own chapter reads is `scene`. Moving a key
      between scopes is a data change.

13. **What is saved.**
    - **Snapshot()** and **Restore(snapshot)** work only between chapters.
      **Reset()** starts a new game: every key returns to its default, and the fix
      is cleared.
    - A snapshot holds every run-scope value and the key table's version. If the
      fix has happened, it also holds the fixed bands.
    - A snapshot does not hold `scene` keys (they are empty at a boundary), live
      bands (they are computed), subscriptions, writer lists, or the Bands data.
    - Restore replaces the run state in one step and notifies nothing. Systems
      read what they need at BeginChapter.
    - The format and storage location are decided by an ADR.
    - Chapter replay (vault: *Symbiosis Tracker*, proposed) and development
      presets (start 07:40 with or without the purge) are both a Restore. Neither
      needs anything new from the store.

14. **Deterministic.** The store has no randomness and no clock. The same change
    sets from Reset always give the same state. Tests, replays and bug reports
    rely on this.

**The MVP crossing as the store sees it.** The key name is provisional, because
Synergy owns the crossing.
1. At 08:14, Dialogue & Choices applies `{state.MayaPurged = true}`.
2. After EndChapter, Synergy reads the key for the Tracker's resolve beat ("mug:
   one").
3. At 07:40, after BeginChapter, Chapter & Scene Flow reads it and plays the
   one-mug beat.

### States and Transitions

| State | Entered by | Writes accepted | Snapshot / Restore |
|-------|------------|-----------------|--------------------|
| **Empty** | Boot | None | Only Reset or Restore |
| **Between chapters** | Reset, Restore, EndChapter | All namespaces except `scene` | Allowed |
| **In chapter** | BeginChapter(id) | All that Rules 6–7 allow, including `scene.<id>` | Refused (logged) |

`run.BandsFixed` applies on top of either non-Empty state. While it is true,
metric writes are refused. Only Reset, or restoring a snapshot from before the
fix, clears it.

| From | To | Trigger | Requested by |
|------|----|---------|--------------|
| Empty | Between chapters | Reset (new game) or Restore (load) | Chapter & Scene Flow at MVP boot; later Menus & Settings via Save/Load |
| Between chapters | In chapter | BeginChapter(id) | Chapter & Scene Flow |
| In chapter | Between chapters | EndChapter(id): drain the queue, clear `scene.<id>`, set `run.Chapter` | Chapter & Scene Flow |
| In chapter (21) | In chapter, fixed | FixBands, 20:00 on Day 29 | Chapter & Scene Flow |
| Between chapters | Between chapters | Restore (load, replay) or Reset | Save/Load; Chapter & Scene Flow |

### Interactions with Other Systems

| System | Reads | Gives | Interface owner |
|--------|-------|-------|-----------------|
| Chapter & Scene Flow | `run.Chapter`; flags, state, bands (beat variants); `scene` (beat gating) | BeginChapter, EndChapter, FixBands, Reset; beat outcomes as change sets, including those reported by Exploration, Small-Hands and Scripted Sequences | Game State (API); Chapter Flow (timing) |
| Dialogue & Choices | Flags, state, bands (which options and lines exist) | Choice consequences; `act` keys | Game State (API); Dialogue (authoring) |
| Synergy Mechanic | Flags, state, live bands, raw metrics; `run.BandsFixed` | Lockdown, PatchDetected, KeelReady; cross-chapter state; rule deltas (the forced heist's PTL +15) | Synergy (rules); Game State (storage) |
| Resonance Triggers | Raw `metric.RS.Maya` (the Refusal at 65); RS bands | RS, PTL and FMS deltas; `state.Fragment.<Id>`; `flag.MayasRefusal` | Resonance Triggers |
| Hidden Metric Bands | Raw metrics, bands | Bands data values | Game State (format); Bands (values) |
| Save/Load | Snapshot at boundaries | Restore, Reset | Game State (contents); Save/Load (when, where); ADR (format) |
| Symbiosis Tracker | Through Synergy (per index) | — | Synergy |
| Ending selector (no owner yet) | Flags, fixed bands, `act` | — | Open Question 5 |
| Dev tools (not shipped) | Everything | Writes that skip the writer list (logged as `Debug`); preset Restore | Game State |

## Formulas

These are storage-side rules. Band names, edges and start values come from the
Bands data. Hidden Metric Bands owns those values. The defaults are Canon's
placeholders, which are marked "until the paper playtest".

**1. The MetricWrite formula is defined as:**

`MetricAfter = clamp(MetricBefore + Σ Delta_i, MetricMin, MetricMax)`

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| MetricBefore | int | 0–100 | calculated | The stored value before this set; starts at StartValue |
| Delta_i | int | typically ±5, ±10, ±15; +25 (Lethal) only | input | Each `Add` to this metric in the set (Canon writer rule 8) |
| MetricMin, MetricMax | int | 0, 100 | constant | Canon's range for every metric |
| StartValue | int | default PTL 10, FMS 45, CD 15, RS Julian 72, RS Maya 48; safe 0–100, ≥ 10 from every edge | data file (Bands data) | The value after Reset |

**Output Range:** 0–100, clamped. The output is 0 when MetricBefore + ΣDelta ≤ 0
and 100 when that sum is ≥ 100. Deltas in one set are summed before clamping, so
their order within the set does not matter. Clamping loses the overshoot: 95 + 15
gives 100, and a later −10 gives 90. Canon's run totals end well inside the
range. The only edge near a limit is RS 90, where the lost overshoot only makes
it easier to fall back.

**Example:** PTL 28 on Day 16. The forced heist applies `{flag.Lockdown = true,
metric.PTL +15}`, giving 43. Talking Faizal down applies `{metric.PTL −5}`,
giving 38. FMS 12 with the Day 22 suspension (−20) gives 0, not −8.

**2. The LiveBand formula is defined as:**

`BandIndex = max{ i ∈ 0..N−1 : Edge_i ≤ Value }`; `Band = Names[BandIndex]`

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| Value | int | 0–100 | calculated | Current metric value (Formula 1) |
| Edge_i | int | Edge_0 = 0, strictly increasing, ≤ 100; default PTL/FMS/CD 0, 30, 60 and RS 0, 50, 70, 90; safe range owned by Hidden Metric Bands (Canon: ≥ 20 apart) | data file (Bands data) | Inclusive lower edge of band i |
| N | int | 2–4 | data file (Bands data) | 3, or 4 for RS |
| Names | enum list | N words | data file (Bands data) | PTL Quiet/Noticed/Wanted; FMS Frayed/Strained/Steady; CD Loyal/Wavering/Defiant; RS Nominal/Anomalous/Flagged/Broken |

**Output Range:** exactly one band, index 0 to N−1. A band always exists because
Edge_0 = 0 ≤ Value. A value on an edge belongs to the band above.

**Example:** FMS 34 is Strained (30 ≤ 34 < 60). PTL 29 is Quiet and PTL 30 is
Noticed. Maya's RS 89 is Flagged and 90 is Broken.

**3. The EdgesCrossed formula is defined as:**

`EdgesCrossed = |BandIndex(MetricAfter) − BandIndex(MetricBefore)|`. When a set
gives `EdgesCrossed ≥ CrossWarn` on a metric, one content warning is logged for
it. The set still applies.

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| BandIndex(·) | int | 0–3 | calculated | Formula 2, before and after the set |
| CrossWarn | int | 2 | constant | Canon writer rule 8: "No single choice should cross two band edges" |

**Output Range:** 0 to N−1, so at most 3 (for RS). It is a writing aid only and
never changes state.

**Example:** PTL 28 + 15 = 43, Quiet to Noticed: 1, no warning. PTL 28 + 25
(Lethal) = 53: 1, no warning. PTL 25 + 40 = 65, Quiet to Wanted: 2, one warning.

## Edge Cases

**Keys and writes**

- **If a write breaks Rules 2, 6 or 7**: that write is dropped, the rest of its
  set applies, and one error is logged naming the key and the writer. This
  covers:
  - an undeclared key;
  - a writer that is not on the key's writer list (for example, a choice
    authored to set `flag.Lockdown`);
  - a true flag set to false;
  - a metric Set;
  - an undeclared enum word;
  - a second `act` write;
  - a `scene` write for a chapter that is not running.
- **If a system reads an undeclared key**: it gets false, 0 or NotSet, by the type
  it asked for. One error is logged per key per run.
- **If a true flag is set true again**: nothing changes, nothing is notified, and
  nothing is logged.
- **If an int is Set outside its range**: it is clamped, and one warning is
  logged.
- **If one set writes the same key more than once**:
  - metric deltas are summed (Formula 1);
  - other ints apply in order;
  - for bools and enums, the last write wins.

  The key notifies once, from the old value to the final one. The cascade rule
  in Rule 11 counts sets, not writes.
- **If two systems send sets in the same frame**: they apply in the order
  received. Each set notifies separately.

**Bands and the fix**

- **If a metric is written after the fix**: the write is dropped and an error is
  logged. Day 29 content that moves a metric is a content bug.
- **If FixBands is requested a second time**: it is ignored, with a warning. The
  store fixes whenever it is asked; Chapter & Scene Flow owns when that happens.
- **If the Bands data is invalid** (the first edge is not 0, the edges do not
  increase, an edge is above 100, or a start value is outside 0–100): one error is
  logged, and that metric uses Canon's placeholders.
- **If a band is read before its metric has been written**: it is the band of the
  start value. PTL 10 reads Quiet, and Maya's RS 48 reads Nominal.
- **If one set moves a metric across two or more edges**: the set applies, and one
  warning is logged (Formula 3).
- **If a metric clamps at 0 or 100**: nothing is logged.

**Notifications**

- **If a handler changes a key already changed in the same cascade**: that write
  is dropped, and one error names the writer of the cascade's first set. The rest
  of the set applies, and the cascade always ends.
- **If a system subscribes or unsubscribes during a notification**: the change
  takes effect from the next set.
- **If a handler reads the store during a notification**: it sees the whole
  current set and none of the queued sets.

**Chapters and saves**

- **If EndChapter arrives while sets are still queued**: they apply and notify
  first. Then the `scene` keys clear.
- **If BeginChapter arrives while a chapter is running**: it is refused with an
  error, and the running chapter continues.
- **If Snapshot or Restore is requested during a chapter**: it is refused with an
  error.
- **If the game quits mid-chapter**: the store writes nothing to disk, so only the
  last snapshot Save/Load wrote survives. In the MVP there is none, because the
  four scenes play in one sitting.
- **If a snapshot holds a key the table does not declare**: the key is dropped,
  with a warning. Under Rule 2, only a damaged or hand-edited save can do this.
- **If a snapshot lacks a declared key**, such as a key added in a patch: the key
  reads its default, and nothing is logged.
- **If a snapshot holds a retired enum word or an out-of-range int**: the key gets
  its default or the clamped value, with a warning.
- **If a snapshot is marked fixed but holds no fixed bands**: the bands are
  recomputed from the saved metrics with Formula 2, with a warning.
- **If a flag is read before the chapter that can set it**: it reads false. False
  means both "not reached" and "not chosen". A reader that must tell them apart,
  such as the Tracker's waiting edge, checks `run.Chapter`.
- **If Maya's goodbye needs her fragments in the order she kept them**: the store
  keeps no timestamps. There is one trigger per scene at most, and chapter order
  is fixed, so story order is the order she kept them in. Resonance Triggers lists
  the fragments in story order.

## Dependencies

**Upstream (this system depends on):** none. This is a Foundation system. It needs
only the engine and its own two data files, the key table and the Bands data.

**Downstream (depend on this system):** none has a GDD yet, so every contract
below is **provisional** until that GDD confirms it.

| System | Hard / Soft | What it needs |
|--------|-------------|---------------|
| Chapter & Scene Flow | Hard | Chapter calls, the `scene` scope, `run.Chapter`, FixBands, beat outcomes as change sets. **Designed in parallel**: Rule 12 and FixBands are the contract this GDD expects |
| Dialogue & Choices | Hard | Change sets, reads for option availability, `act` keys |
| Synergy Mechanic | Hard | All reads including raw metrics; the `run.BandsFixed` notification; writer rights on three flags |
| Save/Load | Hard | Snapshot, Restore and Reset at boundaries; the key table version |
| Resonance Triggers | Hard | Raw RS, deltas, `state.Fragment.<Id>`, `flag.MayasRefusal` |
| Hidden Metric Bands | Hard | The Bands data format, live and fixed bands, the fix |

**Bidirectional check:** these six are exactly the systems the index lists as
depending on Game State & Flags. Each must list it upstream. Gaps:
- **No system in the index owns the ending selector** (Open Question 5).
- **Symbiosis Tracker** needs an edge if it reads keys directly (Open Question
  10).
- **Exploration & Interaction, Small-Hands Interactions and Scripted Sequences**
  have no edge, by design. They report to Chapter & Scene Flow, which writes.
- **Hidden Metric Bands** supplies data values, not code. The store ships Canon's
  placeholders and runs without it.

## Visual/Audio Requirements

None of its own. No shipping build shows any key, metric or band, as a number, a
bar or a word (Anti-Pillars). What the player perceives of state belongs to the
system that reads it.

## Game Feel

The store is not felt directly. Through other systems, players feel two
properties:
- A consequence lands on the frame of the act, with no "saving" pause.
- The same choices always give the same world, with no hidden roll (Canon,
  *Hazard markers*).

## UI Requirements

None. There is no player-facing screen. The dev-build state view is a tool, not a
UX deliverable, so there is no UX flag.

## Cross-References

| Referenced document | What this GDD uses | Status |
|---------------------|--------------------|--------|
| `design/gdd/systems-index.md`: Overview, Enumeration #1, Dependency Map, High-Risk Systems | Six dependents; the store as the contract between systems; ADR before the Vertical Slice | Draft |
| `design/gdd/game-concept.md`: Anti-Pillars, MVP Definition, Technical Risks | No meters; the one crossing (the mug) | Draft |
| Vault `mechanics/The Synergy Mechanic.md`: What carries an effect; writer rules 8, 10, 11 | Carriers vs chapter state; Canon names; delta sizes; no two-edge crossings; no knife-edges | Canon / proposed |
| Vault `Canon.md`: Metrics, Bands, Keystones and flags, Selector | The ten flags; starts; edges; the fix at 20:00 on Day 29; chapter state | Canon (placeholders) |
| Vault `mechanics/` Resonance Score, Resonance Triggers, PTL, FMS, CD | RS with two owners; the Refusal at 65; fragments; flags that never clear | Canon / proposed |
| Vault `mechanics/Symbiosis Tracker.md`: States | Band-driven edges resolve at chapter start; chapter replay | Proposed |
| Vault `Open Questions.md` #16, #18 | FMS as one bar or two; fixed chapter order | Partly resolved |
| `docs/engine-reference/unreal/` | No coverage of save games or subsystems (Open Question 4) | Verified 2026-10-17 |

## Acceptance Criteria

[Auto] criteria are UE Automation Specs in
`Source/LastSeenWell/Private/Tests/GameState/`. They inject fixture key tables
and fixture Bands data, with no level, device or disk. The store must therefore
be plain C++ with its tables and writer IDs injected. [Manual] criteria keep
their evidence in `production/qa/evidence/`. Criteria 1–19 back Logic stories and
block.

**Keys and writes**

1. [Auto] **Rule 2. GIVEN** a fixture table without `state.Nope` **WHEN** Chapter
   & Scene Flow writes it in a set alongside one valid write, and Dialogue reads
   it as a bool **THEN** the valid write applies, the read returns false, and
   exactly two errors are logged.
2. [Auto] **Rule 3. GIVEN** the shipped key table **THEN**:
   - every key matches `^(run|scene|state|flag|metric|band|act)(\.[A-Z][A-Za-z0-9]*)+$`;
   - `flag` holds exactly the ten keys of Rule 6.
3. [Auto] **Rule 4. GIVEN** Reset **THEN** every key reads its declared default.
   An enum Set to an undeclared word is dropped, with one error.
4. [Auto] **Rule 5. GIVEN** a subscriber on A whose handler reads B **WHEN** one
   set writes A and then B **THEN** the handler sees B's new value. A set of
   {valid, invalid, valid} applies both valid writes and logs one error.
5. [Auto] **Rule 6. GIVEN** `flag.Lockdown`, whose only writer is Synergy
   **WHEN** Dialogue sets it **THEN** it stays false, with one error. **WHEN**
   Synergy sets it **THEN** it becomes true.
6. [Auto] **Rule 7.** Each of these is dropped with one error:
   - setting a true flag to false;
   - a metric Set;
   - a second `act` write;
   - a `scene` write for a chapter that is not running.

   Setting 12 on an int declared 0–4 stores 4 and logs one warning.
7. [Auto] **Content validation. GIVEN** every authored change set **WHEN** it is
   checked against the key table at cook time **THEN** there are zero undeclared
   keys, zero writes by unlisted writers, and zero metric Sets.

**Reads and bands**

8. [Auto] **Rule 9.** A write on frame N is read by another system on frame N.
   **GIVEN** FMS 34:
   - a raw read with the Tracker's ID returns 45 and logs one error;
   - a raw read with Synergy's ID returns 34;
   - every system reads `band.FMS` as Strained.
9. [Auto] **Rule 10, live. GIVEN** FMS 45 and subscribers on `metric.FMS` and
   `band.FMS` **WHEN** `{metric.FMS −16}` applies **THEN** the metric subscriber
   is notified 45 → 29, then the band subscriber Strained → Frayed.
10. [Auto] **Rule 10, the fix. GIVEN** PTL 43, FMS 34, CD 63 and Maya's RS 65
    **WHEN** FixBands runs **THEN** `run.BandsFixed` is true, and the bands are
    Noticed, Strained, Defiant and Anomalous. After that:
    - a metric Add is dropped with one error, and the bands do not change;
    - setting `flag.Sacrifice` is accepted;
    - a second FixBands logs one warning and changes nothing.

**Notifications**

11. [Auto] **Rule 11. GIVEN** subscribers on `flag.` and on `state.Mug` **WHEN**
    one set writes `flag.Badge = true`, `state.Mug = One` and
    `flag.Trusted = false` (already false) **THEN**:
    - the `flag.` subscriber gets exactly one notification (Badge, false → true,
      with the writer);
    - the `state.Mug` subscriber gets one notification;
    - nothing fires for Trusted.
12. [Auto] **Rule 11, cascade. GIVEN** a handler on A that writes B, and a
    handler on B that writes A **WHEN** a set writes A **THEN**:
    - B applies only after every notification for A has been delivered;
    - the second change to A is dropped with one error, and A keeps its first
      new value;
    - the test terminates.

**Chapters and saves**

13. [Auto] **Rule 12. GIVEN** BeginChapter(Prologue), `scene.Prologue.PetFed =
    true`, and one queued set **WHEN** EndChapter(Prologue) runs **THEN**:
    - the queued set applies first;
    - PetFed then reads false, and nothing is notified;
    - the `state` keys are unchanged;
    - `run.Chapter` is Prologue.
14. [Auto] **Rule 13. GIVEN** a run reached by a 20-set fixture that includes the
    fix **WHEN** Snapshot, Reset and Restore run in turn **THEN** every run key,
    every fixed band and `run.BandsFixed` read as they did before, and Restore
    fires no notification. A Snapshot taken during a chapter is refused with one
    error.
15. [Auto] **Rule 13, compatibility. GIVEN** a snapshot with an undeclared key, a
    missing key, a retired enum word and an out-of-range int **WHEN** it is
    restored **THEN** it loads:
    - the undeclared key is dropped, with one warning;
    - the retired word becomes the default, with one warning;
    - the int is clamped, with one warning;
    - the missing key reads its default, with no warning.
16. [Auto] **Rule 14.** The same 50-set fixture, run twice from Reset, gives two
    snapshots that are equal key for key.

**Formulas**

17. [Auto] **F1.**
    - PTL 28 with `{+15}` gives 43.
    - FMS 12 with `{−20}` gives 0.
    - PTL 95 with `{+15, −5}` in one set gives 100.
18. [Auto] **F2.**
    - With edges 0, 30, 60: 0 and 29 are Quiet, 30 and 59 are Noticed, and 60
      and 100 are Wanted.
    - With RS edges 0, 50, 70, 90: 89 is Flagged and 90 is Broken.
    - Edges 0, 60, 30 fall back to Canon's placeholders, with one error.
19. [Auto] **F3.**
    - PTL 25 with `{+40}` gives 65, with one warning.
    - PTL 28 with `{+25}` gives 53, with no warning.
    - Two sets of +20 from 25 give no warning.

**Review**

20. [Manual] **Rules 1 and 8. GIVEN** the key table and the downstream GDDs at
    each milestone gate **WHEN** they are reviewed **THEN**:
    - no other system keeps a cross-chapter story fact;
    - no key outside `flag` can be computed from other keys (the vault setting
      and *Watched* are absent).

    The evidence is a review note.
21. [Manual] **Rule 9. GIVEN** a shipping build **WHEN** the four MVP scenes are
    played and the dev state view is invoked **THEN** no key, metric or band
    appears on screen. The evidence is one screenshot per scene.

## Open Questions

| # | Question | Owner | Resolve by |
|---|----------|-------|------------|
| 1 | **MAJOR — confirmed 2026-11-08 (user accepted the pick):** keep raw 0–100 metric values, compute bands live, and copy them once at the fix. The alternative is to store bands only, moved by authored steps. That is simpler, but it loses Canon's ±5/±10 deltas and the RS 65 Refusal. | User + game-designer | Before the Hidden Metric Bands GDD |
| 2 | **MAJOR — confirmed 2026-11-08 (user accepted the pick):** flags are write-once, and replay restores a snapshot. The alternative is clearable flags, needed only if a design undoes a flag in play; Canon has no such design. | User | Before the Synergy Mechanic GDD |
| 3 | **MAJOR — confirmed 2026-11-08 (user accepted the pick):** two scopes, with `scene` keys cleared at EndChapter, so saves happen only at chapter boundaries and quitting mid-chapter replays the chapter. The alternative is mid-chapter saves, which would also need to save the `scene` keys, the beat position and every system's working state. | User + Save/Load author | Before the Save/Load GDD (Vertical Slice) |
| 4 | How the store is built and the persistence format → becomes an ADR in `/create-architecture`. It covers the store's lifetime across level loads, how keys are represented (names, gameplay tags or data-table rows), and the snapshot format and version. **NOT SOURCEABLE** — `UGameInstanceSubsystem`, `USaveGame` and the save calls, and core Gameplay Tags are not covered by `docs/engine-reference/unreal/`. Only the GAS plugin page shows `FGameplayTag`. | gameplay-programmer → technical-director | Before the MVP build of Chapter & Scene Flow |
| 5 | No system in the index owns the ending selector (Canon, *Selector*, D54). It reads only this store's flags, fixed bands and `act` keys. Should it belong to Chapter & Scene Flow, to Hidden Metric Bands, or to a new Return Night system? | producer + game-designer | Before Alpha planning |
| 6 | The index and the concept (Technical Risks) say "ten keystone flags". Canon has three keystones and ten named flags, of which the keystones set three. The wording should be corrected. | producer | Next systems-index update |
| 7 | The tiers disagree. The concept puts "Synergy Rules A–C" in the Vertical Slice, but those rules read bands, and the index puts Hidden Metric Bands in Alpha. This GDD provides live bands, using Canon's placeholders, as soon as a reader needs them. Which tier is that? | producer | Before Vertical Slice planning |
| 8 | Is FMS one bar or two (vault Open Question 16)? If it is split, the store gains `metric.FMS.Finance` and `metric.FMS.Mind` as data rows, and Rule B needs a rule for combining them. | User (creative) | Before the Hidden Metric Bands GDD |
| 9 | Chapter & Scene Flow is being designed in parallel. Its GDD should confirm or amend the contract this GDD expects: Rule 12, `run.Chapter`, FixBands on Chapter 21's first beat, and beat outcomes as change sets. | Chapter & Scene Flow author | Its `/design-review` |
| 10 | Does Symbiosis Tracker read keys directly, which would need an index edge, or only through Synergy, as the index has it? | Symbiosis Tracker author | Symbiosis Tracker GDD |
