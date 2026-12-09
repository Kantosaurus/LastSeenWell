# Save/Load

> **Status**: Designed — pending /design-review
> **Author**: user + Claude (systems-designer)
> **Last Updated**: 2026-11-08
> **Last Verified**: 2026-11-08
> **Implements Pillar**: Meaningful Player Agency; Intertwined Fates

## Summary

Save/Load keeps a run between sittings. It saves automatically when each chapter
ends, into one of three run slots, and resumes at the start of the first chapter
not yet finished. There are no manual or mid-chapter saves: a choice stands once
its chapter is over, and seeing the other side of it means a new run in another
slot.

> **Quick reference** — Layer: `Feature` · Priority: `Vertical Slice` · Key deps: `Game State & Flags, Chapter & Scene Flow`

## Overview

The game is played a chapter per sitting, and a chapter's end is its natural stop.
Save/Load saves there and nowhere else. When a chapter's curtain falls, it records
everything the run has decided so far (every flag, fact and hidden metric in Game
State) and writes it to the run's slot while the next chapter loads. When the
player returns, *Continue* puts them at the start of the chapter they had not
finished; half a chapter is never kept, so a quit mid-chapter means playing it
again from its first beat. Three slots let a player start a second run to see
what the other choice would have done without losing the first. There is no save
menu during play and no file management. When something goes wrong (a full disk,
a damaged file, a save from a newer version) the game says so plainly and names
where the player will resume; it never quietly drops a choice. The MVP ships
without this system, because its four scenes play in one sitting. It arrives with
the Vertical Slice (Act I: the prologue and Chapters 1–5).

## Detailed Design

### Core Rules

1. **Off in the MVP, on from the Vertical Slice.** The MVP has no Save/Load:
   `ChapterCompleted` writes nothing and there is no *Continue* (Game State edge
   case: "the store writes nothing to disk"). From the Vertical Slice the rules
   below apply.

2. **The only save points are a chapter's end and a new run.**
   - **Chapter end:** Save/Load saves as the *last* step of `ChapterCompleted`,
     after Game State's `EndChapter` (so the store is between chapters and the
     snapshot is complete) and after every other listener has applied its change
     sets (Synergy's choice-driven crossings). Chapter & Scene Flow calls it
     explicitly after those listeners; the order is not left to subscription.
   - **New run:** *New Game* resets Game State and saves at once
     (`run.Chapter = NotStarted`), claiming the slot before the prologue.
   - No manual save, beat checkpoint, save on quit or save on focus loss.

3. **Capture is instant; writing is not.** The snapshot is taken on the frame of
   the save point, so nothing the next chapter does can leak into it. The disk
   write runs in the background under the curtain; the hand-off never waits for
   it. The captured snapshot is also kept in memory as the **boundary snapshot**,
   the exact state the next chapter starts from.

4. **A run resumes at a chapter boundary (Formula 1).** *Continue* and *Load*
   restore Game State from the slot and replay the hand-off of the last chapter
   finished: **Next** loads the next entry, **Tracker** opens the Symbiosis
   Tracker (whose *Play* loads the next entry), **Title** means the run is
   finished. A run with no finished chapter starts the prologue. Progress inside
   an unfinished chapter is never resumed (Game State Open Question 3).

5. **Restart chapter** restores the in-memory boundary snapshot and asks Chapter
   & Scene Flow to load the current chapter from beat 1. It writes nothing: the
   disk already holds that state, or a not-saved notice has said it doesn't.

6. **A save is a header plus Game State's snapshot.**

   | Part | Holds | Why |
   |------|-------|-----|
   | Header | `SaveFormatVersion`; build id; `SaveSeq` (per-install counter, +1 per write); `SavedAt` (real date-time, display only); resume chapter id; slot state; integrity check over the payload | Slots list without restoring a run; versions and damage are caught before any Restore |
   | Payload | `Snapshot()`: every run-scope key, the key table version, the fixed bands once fixed (Game State Rule 13) | The whole story so far, nothing else |

   Not saved: settings or bindings (Rule 12), `scene` keys, the beat position, any
   system's working state, the Tracker's view, screenshots, play time. `SavedAt`
   never enters Game State, which stays clock-free (Game State Rule 14).

7. **Slots hold one run each.** `SlotCount` slots (data file, default 3).
   - *New Game* takes the lowest-numbered Empty slot; if none is empty, the player
     picks one to overwrite and confirms. The confirm names the chapter that run
     had reached.
   - *Continue* resumes the InProgress slot with the highest `SaveSeq`; *Load*
     resumes any InProgress slot the player picks.
   - A Finished slot is kept as a record and can only be overwritten (Full Vision:
     chapter replay from the Tracker would start from it).
   - Slots share nothing: no unlocks, no "seen endings", no global progress.
     Replay to see the other side of a choice is a new run in another slot, and
     the first run is untouched. That is all "replay is for understanding" needs.

8. **Choices stand; nothing is enforced against save-scumming, and nothing invites
   it.** There is no fail state, score or ranked ending, so there is nothing to
   retry for.
   - A choice stands from its chapter's end. No state inside a chapter can be
     loaded, and a slot cannot return to an earlier boundary: it keeps no
     history, and there is no chapter select before Full Vision.
   - Inside the running chapter, quitting or *Restart* discards everything since
     the chapter began, choices included. Choosing again costs the whole chapter;
     the game adds no other friction.

9. **Never lose a choice silently.**
   - **Writing:** a write never replaces the last good save until the new one is
     complete and verified; the previous good save then becomes the **backup**
     (one generation). A failed write is retried (Formula 3). If every attempt
     fails, a notice says the chapter was not saved, the run continues, and the
     next save point tries again; one success catches up, because a snapshot is
     the whole state.
   - **Loading:** every load checks payload integrity. If the primary fails, the
     backup loads and the player is told which chapter they resume at. If both
     fail, the slot is **Damaged**. A damaged file is never deleted or
     overwritten without the player's confirm.

10. **Versions.**
    - `SaveFormatVersion` is this system's. Each bump ships a migration from the
      previous version; a load chains them in order.
    - Key compatibility (undeclared, missing, retired, out-of-range) is Game
      State's Restore rule (its Rule 13 and edge cases).
    - A newer-format save is **TooNew**: listed, never loaded, never overwritten
      without a confirm.
    - The resume point is found by chapter id, never by position. Once a saving
      build ships, chapter ids follow Game State Rule 2 (never renamed or
      removed), so patch-added chapters never break old saves. A save whose last
      finished chapter is absent from the running order is **Unresumable**: kept,
      listed, never loaded.

11. **Quitting saves nothing and waits for a write (Formula 2).** The player quits
    through the Menu in any mode, including Watch (Pause is live everywhere, Input
    Rule 4), or by closing the window. If a write is in flight, the quit waits up
    to `SaveWriteTimeout`.
    - Save/Load gives the Menu a **resume description**: the chapter *Continue*
      would start, and whether progress since its start will be lost. The quit
      confirm says it in words ("You'll return to the start of *21:52*.").
    - **Quitting during a Watch sequence** is a mid-chapter quit: the chapter is
      not done, and *Continue* replays it from beat 1 with the sequence in full.
      Quitting during the stroke replays the prologue from the bus. Once the
      curtain falls after the stroke, `ChapterCompleted` has saved: quitting
      during *The seventh month.* resumes at the next entry, without the card.

12. **Settings belong to the install, not the run.** Bindings, sensitivity, invert
    and hold-to-toggle (stored by Input, Input Rule 11), audio and display live in
    a separate settings store owned by Menus & Settings. Switching slots never
    changes a setting, and no save depends on one.

13. **Development runs never touch player slots.** A run started with `-Chapter` /
    `-Beat` (Chapter & Scene Flow Rule 15) or a development preset Restore saves
    only to a slot named `dev`. Shipping builds have no `dev` slot.

### States and Transitions

**Slot states** (read from the header alone):

| State | Meaning | Menu offers |
|-------|---------|-------------|
| **Empty** | No save | New Game |
| **InProgress** | A run with a next chapter | Continue / Load; overwrite (confirm) |
| **Finished** | Last running-order entry done | Overwrite (confirm) |
| **Damaged** | Primary and backup fail integrity | Overwrite (confirm; damaged files set aside) |
| **TooNew** | Newer save format | Overwrite (confirm) |
| **Unresumable** | Last finished chapter not in the running order, or no migration path | Overwrite (confirm) |

**Session states:**

| From | To | Trigger | Requested by |
|------|----|---------|--------------|
| Unbound (boot, title) | Bound | New Game (Reset, then save); Continue / Load (Restore) | Menus & Settings |
| Bound | Writing | A save point (Rule 2) | Chapter & Scene Flow |
| Writing | Bound | Write verified; old primary becomes backup | this system |
| Writing | Bound, *not saved* | All attempts failed (F3); notice shows | this system |
| Bound, *not saved* | Writing | Next save point | Chapter & Scene Flow |
| Bound (any) | Unbound | Quit to title, or exit after the quit hold (F2) | Menus & Settings |

At most one write is in flight and one pending; a new save point replaces the
pending one, since the newer snapshot contains everything.

### Interactions with Other Systems

| System | Reads | Gives | Interface owner |
|--------|-------|-------|-----------------|
| Game State & Flags | `Snapshot()`, key table version, `run.Chapter` | `Restore`, `Reset` (between chapters) | Game State (contents); Save/Load (when, where); ADR (format) |
| Chapter & Scene Flow | The save call after `ChapterCompleted`'s listeners; the running order (ids, After) | Resume entry and hand-off (F1); Restart | Chapter & Scene Flow (timing); Save/Load (resume) |
| Menus & Settings | — | Slot headers and states; New Game, Continue, Load, Restart; resume description; notices | Save/Load (data); Menus & Settings (screens) |
| Symbiosis Tracker | — | Nothing directly: a resume onto a Tracker hand-off opens it | Chapter & Scene Flow |
| Dev tools (not shipped) | — | The `dev` slot | Save/Load |

## Formulas

Tunable values live in the Save/Load data file. A value loaded outside its safe
range is clamped to the nearest end with one error.

**F1. Resume entry.**

The resume entry formula is defined as:

`ResumeEntry = 0 if LastDone = NotStarted, else IndexOf(RunningOrder, LastDone) + 1`

If `LastDone = NotStarted`, entry 0 loads. Otherwise the hand-off `After(LastDone)`
runs toward `ResumeEntry`; `ResumeEntry = EntryCount` means Finished.

**Variables:**

| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| LastDone | enum (chapter id) | NotStarted or a chapter id | input (save's `run.Chapter`) | Last chapter the run finished |
| RunningOrder | list | 1–23 entries (MVP 4, VS 6, full 23) | data file (Chapter & Scene Flow) | The build's running order |
| IndexOf | int | −1 to EntryCount − 1 | calculated | LastDone's position; −1 if absent (Unresumable) |
| EntryCount | int | 1–23 | calculated | Number of entries |
| After | enum | Next, Tracker, Title | data file (Chapter & Scene Flow) | What follows LastDone's entry |
| ResumeEntry | int | 0 to EntryCount | calculated | Entry to play next; EntryCount = Finished |

**Output Range:** 0 to EntryCount. An absent id is never mapped to entry 0; the
slot becomes Unresumable.

**Example:** VS order `prologue`, `ch01`–`ch05` (placeholder ids). `LastDone =
ch02` gives IndexOf 2, ResumeEntry 3 (`ch03`); if `ch02`'s After is Tracker, the
Tracker opens first. `LastDone = ch05` gives 6 = EntryCount: Finished. A fresh
save gives 0, the prologue.

**F2. Quit hold.**

The quit hold formula is defined as:

`QuitHold = WriteInFlight ? min(WriteRemaining, SaveWriteTimeout) : 0`

**Variables:**

| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| WriteInFlight | bool | true/false | calculated | A current or pending write exists |
| WriteRemaining | float | ≥ 0 s, unbounded | input (measured) | Time until current and pending writes finish |
| SaveWriteTimeout | float | default 5.0 s; safe 2.0–15.0 | data file | Longest a quit waits |
| QuitHold | float | 0 to SaveWriteTimeout | calculated | Wait before the process exits |

**Output Range:** 0 to SaveWriteTimeout, so a stalled disk never traps the player.
On timeout the last good save stands and the next launch reports it.

**Example:** 0.08 s of write left gives a 0.08 s hold. A stalled network drive
gives 5.0 s, then exit; *Continue* resumes at the previous boundary, with a notice.

**F3. Not-saved notice time.**

The not-saved notice formula is defined as:

`NotSavedAt = (1 + SaveRetryCount) × AttemptTime + SaveRetryCount × SaveRetryDelay`

**Variables:**

| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| SaveRetryCount | int | default 2; safe 0–5 | data file | Retries after the first failed attempt |
| SaveRetryDelay | float | default 0.5 s; safe 0.1–2.0 | data file | Wait between attempts |
| AttemptTime | float | ≥ 0 s, unbounded | input (measured) | Time for one attempt to fail |
| NotSavedNoticeHold | float | default 6.0 s; safe 3.0–15.0 | data file | How long the notice stays on screen |
| NotSavedAt | float | ≥ 0 s | calculated | Save point to notice |

**Output Range:** ≥ 0 s, unbounded above because AttemptTime is; 1.0 s with the
defaults and instant failures. The notice shows for `NotSavedNoticeHold`; the Menu
repeats it until a later save succeeds.

**Example:** a full disk failing each attempt in 0.05 s: 3 × 0.05 + 2 × 0.5 =
**1.15 s**, well inside the prologue's 12.0 s hand-off (Chapter & Scene Flow
Formula 1), so the notice appears on the curtain before the next chapter shows.

**F4. Save size budget.**

The save size formula is defined as:

`SaveBytes = HeaderBytes + KeyCount × BytesPerKey`; `Footprint = SlotCount × (1 + BackupCount) × SaveBytes`

**Variables:**

| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| HeaderBytes | int | ~256 | input (measured) | Header size |
| KeyCount | int | VS ~60; Alpha ≤ 500 | calculated (key table, run scope) | Keys in a snapshot |
| BytesPerKey | int | 8–48 | input (set by the format ADR) | Bytes per key, name included if stored |
| SlotCount | int | default 3; safe 1–8 | data file | Run slots (Rule 7) |
| BackupCount | int | 1 | constant | Backup generations (Rule 9) |
| SaveBudgetBytes | int | default 65,536; safe 16,384–262,144 | data file | Ceiling a test enforces |
| SaveBytes / Footprint | int | SaveBytes ≤ SaveBudgetBytes | calculated | One save / all slots on disk |

**Output Range:** bounded by the key table, since Game State has no lists or
strings (Game State Rule 4). Exceeding `SaveBudgetBytes` fails a test, not the
game; it sends the format back to its ADR.

**Example:** Alpha, 400 keys at 40 bytes with names: 256 + 400 × 40 = **16,256
bytes** per save; 3 × 2 × 16,256 = **97,536 bytes** (~95 KB) on disk.

## Edge Cases

**Saving**

- **If the save call arrives while Game State is still in a chapter**: the
  snapshot is refused, one error is logged, the not-saved notice shows, and the
  run continues.
- **If `ChapterCompleted` saves twice for one chapter**: both writes happen; the
  payloads are identical and `SaveSeq` rises by two.
- **If a save point arrives while a write is in flight**: the new snapshot becomes
  the pending write, replacing any older pending one.
- **If the disk is full, read-only or denies permission**: attempts fail, the
  notice shows at `NotSavedAt`, and primary and backup are untouched.
- **If the Menu opens during a write**: the write continues (the Menu freezes the
  flow, not the disk).
- **If the process dies mid-write** (crash, power cut, quit hold expired): the
  primary is untouched. At next launch the slot list and *Continue* say once:
  "The end of *<chapter>* was not saved. Continue starts *<chapter>* again."
- **If the New Game save fails**: the run continues with the notice; after a
  relaunch the slot is Empty unless a later save succeeded.

**Loading**

- **If the primary fails integrity and the backup passes**: the backup loads, and
  the player is told "The latest save could not be read. Continuing from the
  start of *<chapter>*." The next save rewrites both.
- **If both fail, or the header reads but the payload is missing**: the slot is
  Damaged. Overwriting it first moves the damaged files aside (one set kept for
  bug reports).
- **If the format is newer than the build**: TooNew (Rule 10).
- **If the format is older and a migration step is missing**: Unresumable, one
  error logged. A shipping build must never contain this (Criterion 13).
- **If the snapshot has undeclared keys or lacks declared ones**: Game State's
  Restore rules apply and the slot loads.
- **If `LastDone` is not in the running order**: Unresumable (F1).
- **If a patch inserts a chapter before a save's resume point**: that run never
  plays it; one warning is logged at load.
- **If two InProgress slots share a `SaveSeq`** (a copied file): *Continue* takes
  the lower slot number and logs one warning.
- **If the system clock moves backwards**: `SavedAt` may show an odd date;
  *Continue* still uses `SaveSeq`.

**Quit, Watch and Restart**

- **If the window loses focus**: Input opens the Menu (Input Rule 3); nothing is
  saved.
- **If the player quits during the Tracker**: *Continue* opens the Tracker again
  (F1, After = Tracker).
- **If Restart is chosen during a Sequence**: allowed; the boundary snapshot is
  restored and the chapter loads from beat 1. This needs Game State to leave the
  chapter without completing it (Open Question 6).
- **If Restart follows a failed write**: it uses the in-memory boundary snapshot,
  which is correct; only a relaunch falls back to disk.
- **If the run is Finished**: no save point remains; the slot stays Finished until
  overwritten.

## Dependencies

**Upstream:**

| System | Hard / Soft | What it needs | Status |
|--------|-------------|---------------|--------|
| Game State & Flags | Hard | `Snapshot`, `Restore`, `Reset` between chapters; key table version; `run.Chapter`; Restore's compatibility rules; leaving a chapter without completing it (OQ 6) | Designed |
| Chapter & Scene Flow | Hard | An explicit save call after `ChapterCompleted`'s other listeners; the running order (ids, After); resume and Restart entry points | Designed; call order and resume-to-Tracker are proposed amendments (OQ 5, 7) |

**Downstream:**

| System | Hard / Soft | What it needs | Status |
|--------|-------------|---------------|--------|
| Menus & Settings | Hard | Slot headers and states; New Game, Continue, Load, Restart; the resume description; notices; ownership of the settings store (Rule 12) | **Provisional**: no GDD yet |

**Bidirectional check against `systems-index.md`:** row 13 lists Game State &
Flags and Chapter & Scene Flow; row 18 (Menus & Settings) lists Save/Load. Both
upstream GDDs list Save/Load as a Hard dependent. No edge is missing; the
Symbiosis Tracker needs none, since a resume reaches it through Chapter & Scene
Flow's hand-off. Minor: the index numbers this system 13 in the enumeration and
15 in the effort table.

## Visual/Audio Requirements

None of its own during play. No save icon and no sound on success: a chapter's end
is always the save, and the curtain already marks it. The not-saved, backup-used
and interrupted-write notices are one static line, bottom right, in the curtain
card's colour, styled like Chapter & Scene Flow's load notice: no icon, animation
or sound (Black Glass restraint).

## UI Requirements

Save/Load supplies data; Menus & Settings draws every screen.

- **Slot list:** per slot, the resume chapter's title and POV name and the date
  saved; Finished, Damaged, TooNew and Unresumable are said in plain words. Never
  a percentage, chapter count, choice, flag, band or ending name (Anti-Pillars:
  not a flowchart, not a meter game, not a ranked ending).
- **Confirms:** overwrite names the chapter the overwritten run reached; quit
  states the resume description (Rule 11); Restart says the chapter starts again
  from its beginning.
- **Notices:** as in Visual/Audio; the Menu shows an unresolved not-saved state
  until a later save succeeds.

> **📌 UX Flag — Save/Load**: the slot list, the three confirms and the notice text
> need a screen spec. In Pre-Production, run `/ux-design` for the title and Menu
> screens (owned by Menus & Settings) and include them.

## Cross-References

| Referenced document | What this GDD uses | Status |
|---------------------|--------------------|--------|
| `design/gdd/game-state-and-flags.md` Rules 2, 4, 12–14; "Chapters and saves" edge cases; OQ 3 | Snapshot/Restore/Reset, boundary-only saves, compatibility | Designed |
| `design/gdd/chapter-and-scene-flow.md` Rules 1, 10, 13–15; quit edge cases; Formula 1; OQ 4 | Save point, running order, Restart, dev starts, no chapter replay before Full Vision | Designed |
| `design/gdd/input.md` Rules 3, 4, 11 | Pause live in Watch; focus loss opens Menu; Input stores bindings | Designed |
| `design/gdd/game-concept.md` Flow State Design, Retention Hooks, Anti-Pillars, Target Player Profile | "Choices stand"; replay for understanding; a chapter per sitting | Approved |
| `design/gdd/systems-index.md` rows 13, 18; Save/Load paragraph | Tier, edges, ADR need | Current |
| Vault `mechanics/Symbiosis Tracker.md` (chapter replay after a first ending); `Open Questions.md` #18 | Chapter replay deferred, not built | Vault, proposed |
| `docs/engine-reference/unreal/` | No save-game, file I/O or async-write coverage (OQ 4) | Checked 2026-11-08 |

## Acceptance Criteria

Automated tests live in `Source/LastSeenWell/Private/Tests/SaveLoad/` with an
injected fake storage (fail, stall or corrupt on demand), a fake clock and a fake
Game State; no maps load.

1. [Auto] **Rule 1. GIVEN** the MVP configuration **WHEN** all four chapters
   complete **THEN** no storage write is requested and no *Continue* exists.
2. [Auto] **Rule 2. GIVEN** a Synergy listener that writes `state.X = true` on
   `ChapterCompleted` **WHEN** the save runs **THEN** the snapshot holds
   `state.X = true` and `run.Chapter` = that chapter. **AND** *New Game* writes
   one save with `run.Chapter = NotStarted` before the prologue loads.
3. [Auto] **Rule 3. GIVEN** storage stalled 3 s at a save point **WHEN** the next
   chapter writes `state.Y` meanwhile **THEN** the file lacks `state.Y`, and the
   hand-off reached Loading without waiting.
4. [Auto] **Rule 4 / F1. GIVEN** order `prologue`, `ch01`–`ch05` **THEN**:
   NotStarted → entry 0; `ch02` with After Next → entry 3 (`ch03`); `ch02` with
   After Tracker → Tracker opens; `ch05` → Finished; an absent id → Unresumable,
   never entry 0.
5. [Auto] **Rule 5. GIVEN** a chapter with run-scope writes since it began **WHEN**
   Restart runs **THEN** Game State equals the boundary snapshot key for key, the
   chapter reloads from beat 1, and no storage write happens.
6. [Auto] **Rule 6. GIVEN** a save **THEN** its header parses without restoring
   the payload; it holds no `scene` key and no settings value; two runs of one
   fixture differ only in `SavedAt` and `SaveSeq`.
7. [Auto] **Rule 7. GIVEN** slot 1 InProgress (`SaveSeq` 4), slot 3 InProgress
   (`SaveSeq` 9) **WHEN** *Continue* **THEN** slot 3 loads; **WHEN** *New Game*
   **THEN** slot 2 is used; **WHEN** all are full **THEN** *New Game* writes
   nothing until an overwrite is confirmed.
8. [Manual] **Rule 8. GIVEN** a VS build **WHEN** a tester chooses, quits before
   the chapter ends and continues **THEN** the chapter starts at beat 1 with the
   choice unmade; **WHEN** the tester finishes the chapter, quits and continues
   **THEN** no menu path reaches a state before that choice in that slot.
   Evidence: screenshots of the quit confirm and the resumed first beat.
9. [Auto] **Rule 9, writing. GIVEN** storage failing every write **WHEN** a save
   point runs **THEN** three attempts are made, the notice fires, and primary and
   backup are byte-identical to before. **GIVEN** storage recovers **WHEN** the
   next save point runs **THEN** the primary is the newest snapshot and the old
   primary is the backup.
10. [Auto] **Rule 9, loading. GIVEN** a corrupt primary and good backup **THEN**
    the backup restores and the notice names its resume chapter. **GIVEN** both
    corrupt **THEN** the slot is Damaged and nothing is deleted until an
    overwrite is confirmed.
11. [Auto] **Rule 10. GIVEN** saves at format N−2, N and N+1 **WHEN** a format-N
    build loads them **THEN** N−2 migrates and loads, N loads, N+1 is TooNew and
    unchanged on disk.
12. [Auto] **Rule 11 / F2. GIVEN** 0.08 s of write left **WHEN** quit **THEN** exit
    waits 0.08 s (±1 frame). **GIVEN** a stalled write **THEN** exit waits 5.0 s
    and the next launch reports it once. **GIVEN** a quit mid-chapter in Watch
    **THEN** nothing is written and the resume description names that chapter
    with progress lost.
13. [Auto] **Rule 10, release gate.** The shipping migration list has a path from
    every shipped `SaveFormatVersion` to the current one.
14. [Auto] **Rule 12. GIVEN** two slots **WHEN** a binding changes with slot 1
    loaded and slot 2 is then loaded **THEN** the binding is unchanged and neither
    save file changed.
15. [Auto] **Rule 13. GIVEN** a run started with `-Chapter=ch02` **WHEN** a save
    point runs **THEN** only the `dev` slot is written; a shipping configuration
    ignores the switch and has no `dev` slot.
16. [Auto] **F3.** Instant failures at defaults → notice at 1.0 s; 0.05 s attempts
    → 1.15 s; `SaveRetryCount` loaded as 9 → clamped to 5 with one error.
17. [Auto] **F4. GIVEN** the VS key table with every key non-default **WHEN** saved
    **THEN** `SaveBytes` ≤ `SaveBudgetBytes` (65,536).
18. [Manual] **Rule 11, the stroke. GIVEN** a VS build **WHEN** the tester presses
    Esc during the stroke, quits and continues **THEN** the prologue starts at
    `pro.bus`; **WHEN** instead they quit during *The seventh month.* **THEN**
    *Continue* starts the next entry. Evidence: two screenshots in
    `production/qa/evidence/`.

## Open Questions

| # | Question | Owner | Resolve by |
|---|----------|-------|------------|
| 1 | **MAJOR — confirmed 2026-11-08 (user accepted the pick):** automatic saves only at chapter ends and New Game; no manual saves, no mid-chapter resume. Alternative: manual saves or beat checkpoints, which need `scene` keys, beat position and every system's working state saved (Game State OQ 3). | User | Before Vertical Slice planning |
| 2 | **MAJOR — confirmed 2026-11-08 (user accepted the pick):** three slots of one run each; replay = new run in another slot; no slot history or chapter select before Full Vision. Alternatives: one slot (a second run erases the first), or chapter replay from saved boundaries now (vault Tracker future work; Chapter & Scene Flow OQ 4). | User (creative) | Before the Menus & Settings GDD |
| 3 | **MAJOR — confirmed 2026-11-08 (user accepted the pick):** no anti-save-scum enforcement; a choice stands when its chapter ends, and quit/Restart mid-chapter discards the chapter. Alternative: ironman-style commit of each choice to disk as made, which needs mid-chapter resume and removes Restart. | User | Before the Dialogue & Choices GDD |
| 4 | Storage format, location, atomic replace, integrity check, background write, exit hold on window close, Steam Cloud → becomes an ADR in `/create-architecture`. **NOT SOURCEABLE** — `USaveGame`, slot save/load calls, async saving and platform file I/O are not covered by `docs/engine-reference/unreal/` (no save API matches there). | gameplay-programmer → technical-director | Before the VS build of Save/Load |
| 5 | Chapter & Scene Flow Rule 10 lists "Save/Load saves" among `ChapterCompleted` listeners; this GDD needs an explicit last call after `EndChapter` and Synergy's change sets. Amend Rule 10. | Chapter & Scene Flow author | Its `/design-review` |
| 6 | Restart and quit-to-title mid-chapter need Game State to leave **In chapter** without completing it: its States table refuses Restore/Reset in a chapter, and `EndChapter` sets `run.Chapter`. Add `AbortChapter(id)` (clear `scene.<id>`, keep `run.Chapter`) then Restore, or let Restore abort. | Game State author | Its `/design-review` |
| 7 | After a Tracker hand-off, *Continue* reopens the Tracker (F1); Chapter & Scene Flow's edge case says "resume starts the next entry". This GDD reads it as replaying the hand-off so the Tracker's payoff is not skipped. Confirm. | Symbiosis Tracker + Chapter & Scene Flow authors | Symbiosis Tracker GDD |
| 8 | Chapter & Scene Flow writes `flow.chapter`, `flow.beat`, `flow.done.<id>`; Game State declares `run.Chapter` and no `flow` namespace. This GDD reads `run.Chapter` as LastDone. Reconcile. | systems-designer | `/design-review` of both |
| 9 | The concept says "the player replays a chapter or the game to see another path"; before Full Vision only Restart of the current chapter and a new run exist. Confirm or reword the concept. | User (creative) | Next concept edit |
| 10 | Where the settings store lives (format, location, cloud sync). Menus & Settings owns it; Save/Load holds none of it. | Menus & Settings author → ADR | Menus & Settings GDD |
