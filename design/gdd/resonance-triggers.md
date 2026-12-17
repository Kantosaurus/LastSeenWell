# Resonance Triggers

> **Status**: Designed — pending design review
> **Author**: user + Claude (game-designer)
> **Last Updated**: 2026-11-08
> **Last Verified**: 2026-11-08
> **Implements Pillar**: High-Stakes Moral Grayness; Small Hands; Meaningful Player Agency

## Summary

At an authored moment in a hard conversation, a memory that belonged to the dead
surfaces in an Echo, and Aegis's own screen asks the player to *Keep* it or
*Calibrate* it. *Keep* lets the Echo speak from it and moves her away from the
family's version of the dead; *Calibrate* keeps her level and deletes it while the
player watches it erase. Neither is correct, nothing is a number, and the
consequence is heard later in how the Echo talks, or as a gap.

> **Quick reference** — Layer: `Feature` · Priority: `Vertical Slice` · Key deps: `Dialogue & Choices, Game State & Flags, Phone UI, Character Performance`

## Overview

Julian and Maya are Echoes: grown bodies running minds built from a dead person's
records and the family's interviews. A Resonance Trigger is the moment one of
those minds overloads. Someone says something the dead person knew, the room goes
quiet, and one remembered fragment appears on Aegis's screen with a tag saying
where it came from: *[family interview: Leo]*, *[voice memo, 2044]*. Aegis offers
two words. *Keep* lets the memory stay and the Echo answers from it. *Calibrate*
deletes it from the Echo's live mind; the text erases left to right, and the Echo
says what the family would expect. For Julian the player chooses as Julian, on
his own phone; for Maya, as her daughter Rhea, on Rhea's licensee app. Most
prompts wait. Only in danger does a timer run, and then *Keep* makes the Echo
glitch in front of people; if time runs out, Aegis calibrates. Nothing is undone.
The Vertical Slice carries one trigger: Maya on the Doyle call.

## Detailed Design

### Core Rules

**What a trigger is**

1. **A trigger is authored, never generated.** No threshold, clock or chance
   spawns one. A writer places a **Trigger node** in a conversation (Dialogue
   Rule 1) with these fields:

   | Field | Meaning |
   |-------|---------|
   | Id | Unique; names the key `state.Fragment.<Id>` (Unseen, Kept, Calibrated) |
   | Echo | `Julian` or `Maya` |
   | Cue | The line it fires after: the memory cue the writer names |
   | Intensity | `Conflict`, `Grief`, `Confession` or `Threat` |
   | Fragment | Text; source tag (`Interview`, `Record` or `Lived` + label); Supplier |
   | Weight | `Minor` or `Core` (Formula 1) |
   | Hazard | `None`, `Call`, `Security` or `Heist`; `Public` (bool) |
   | Prelude | Optional nodes played every run between fragment and prompt |
   | KeepThen / CalibrateThen | The two response branches |
   | GapPayoff | Later conversation id, `Goodbye` (Maya), or `None` ([no source] only) |

2. **Two Echoes, two choosers, two screens.** Julian's triggers fire in his
   chapters from Aegis's **self-maintenance app** on his own phone; the player
   chooses as Julian. Maya's fire in Rhea's chapters from Aegis's **licensee
   app** on Rhea's phone; the player chooses as Rhea coaching her, and each branch
   opens with Rhea's coaching line. Both are World surfaces drawn by Phone UI.
   Humans (Vance, Leo, Rhea, Kessler, Claire) never trigger. A Night Desk stamp is
   not a trigger.

3. **Rationing.** A trigger sits only in a **Choice-beat** conversation (Dialogue
   Rule 3), so nothing can preempt it; only in an intense conversation after a
   named Cue, never in walking or pure action; at most `MaxPerScene` (1) per scene
   and `MaxPerChapter` (default 2) per chapter.

**The sequence**

4. **Seven steps, in order.**
   1. **Overload.** The Cue line ends. Sound drops to room tone over `DuckTime`;
      every performer but the chooser holds pose; the Echo's eyes and blinks stay
      live, because the overload shows in her face.
   2. **The phone.** The chooser's phone lights (Rhea's buzzes; Julian's lies on
      the piano lid on Day 1) and the hand brings it up (Small Hands).
   3. **Fragment.** Tag, then text, on the app panel for `FragmentTime`
      (Formula 4). It **stays on screen** through the prompt.
   4. **Prelude**, if any: Julian's grab on Day 3; Maya's "I saw it in the
      mirror…" on Day 16.
   5. **Prompt.** *Keep* and *Calibrate*; under a hazard, the marker and timer.
   6. **Resolve.** The change set is written (Rule 11), then shown: *Keep*, the
      fragment lingers `KeptHold` and fades; *Calibrate*, it erases left to right
      over `EraseTime` (Formula 5).
   7. **Response.** The phone lowers, sound returns over `DuckTime`, performers
      resume, and the chosen branch plays as ordinary lines.

5. **The fragment carries its source** (Canon). *[family interview: X]* plays in
   that family member's voice; *[record: kind, year]* in the original's own voice
   or words; *[lived: date]* is the Echo's own perception. *[no source]* exists
   once (Rule 13). Until Voice exists the fragment is text and the tag names the
   Supplier.

6. **The prompt is two words.** *Keep* and *Calibrate*; from Day 17, if Vance
   wrote the Notice plainly (`state.NoticeWording = Plain`, provisional), the
   label reads *Delete* with identical effect. No number, score, risk label,
   colour or icon; no default highlight (Dialogue Rule 7); confirm is **Press**
   (Dialogue Rule 9). Under a hazard, a **hazard marker** over *Keep* names the
   danger in plain words ("On a call", "Aegis security in sight").

7. **A timer only under a hazard marker.** `TriggerTime` (Formula 3) starts once
   the fragment has displayed and the options are in, so reading speed is never
   punished. **Timeout = *Calibrate***: *FIRMWARE OVERRIDE* shows for
   `OverrideFlashTime`, then it resolves exactly as *Calibrate*. If you do not
   choose, Aegis chooses suppression. (Answers Dialogue Open Question 10.) The
   setting (Standard, Extended, Off) changes at any time without penalty.

**The two answers**

8. ***Keep*.** RS rises by the Weight's delta (Formula 1); the key is set `Kept`;
   *KeepThen* plays, the Echo speaking from the memory.

9. ***Calibrate* deletes the fragment from the live lattice.** RS −5; the key is
   set `Calibrated`; *CalibrateThen* plays, the Echo level and saying the
   family's line. From that frame: every later line whose `ShowIf` needs it `Kept`
   is closed and its gap line (`ShowIf … Calibrated`) is open; Julian's
   self-maintenance tag search no longer lists it; Maya's goodbye has a gap in its
   place. The onboarding backup still holds it; only a RESTORE on Return Night
   brings it back, with everything else the family gave (Alpha; Canon, The switch).

10. **Keeping under a hazard marker always glitches; no hidden roll.** On *Keep*
    or a Refusal under a marker, the Echo glitches in view (freeze, repeat,
    misfire or memory bleed, authored in *KeepThen*, played as a Character
    Performance condition) and Formula 2's cost goes in the same change set.
    *Calibrate* is always safe; *Keep* without a marker is always safe.

11. **One change set, by this system, never undone.** The Trigger choice carries
    no `Writes`. On commit or timeout Dialogue hands the pick to Resonance
    Triggers, which writes one change set as writer `Resonance Triggers` (Game
    State Rule 6): RS delta, any glitch delta, the fragment key, and any Refusal
    keys. It then names the branch for Dialogue to play. Back is not live; there
    is no rewind or "are you sure". Replaying the chapter restores its start
    snapshot (Game State Rule 13): a replay, not an undo. A fragment key leaves
    `Unseen` once and never changes again ([no source] excepted).

**Maya's two exceptions**

12. **Maya's Refusal.** The first time a Maya outcome is *Calibrate* (picked or
    timed out) while `metric.RS.Maya` ≥ `RefusalThreshold` (65) before the write:

    > RHEA: Mum. Look at me. Count the cupboard doors.
    > MAYA: No, love. Not this one.

    It resolves as *Keep* (delta, `Kept`, glitch if marked) and also sets
    `flag.MayasRefusal = true` and `state.MayasRefusalFragment = <Id>` (new key,
    Open Question 6). No override flash: she overruled it. Once per run.

13. **[no source] cannot be deleted** (`state.Fragment.MayaNoSource`).
    *Calibrate* costs RS −5 and leaves the key unchanged, so it can fire again;
    Maya rebuilds it word by word and the cursor stops after "I'll". It has no gap
    line: it is the gap. It is the only fragment allowed in more than one trigger,
    and purges never touch it.

**What the player sees later**

14. **The consequence is heard, never a number.**
    - **At once:** the chosen branch (Maya asks Claire the question, or reads obs).
    - **Tells:** writers vary an Echo's lines in every scene by
      `band.RS.<Echo>` through `ShowIf`, never raw RS (Game State Rule 9):

      | Tier | Maya | Julian | Writer's brief (vault, Resonance Score) |
      |------|------|--------|------------------------------------------|
      | Low | Nominal 0–49 | Nominal/Anomalous 0–69 | The family's version: the original's phrases, routines, deference |
      | Rising | Anomalous 50–69 | Flagged 70–89 | Own words; habits and opinions no file had |
      | High | Flagged 70–89 | Broken 90–100 | Disagrees to the face; Maya says "your mum" |
      | Past breaking point | Broken 90–100 | (merged into High) | Maya's constant bleed |

      Julian starts at 72, Rising, as his Day 1 twelve bars already are;
      calibrating under 70 turns him Low.
    - **Gaps:** every *Calibrate* scripts its gap in its GapPayoff scene, with the
      person the memory belonged to: "You don't remember the—"; "I don't think I
      was there."
    - **Payoffs** read `state.Fragment.<Id>` (Julian's words at the columbarium
      gate; his taking Leo's hand on Day 29).

15. **Maya's goodbye reads, never writes** (Alpha). Her 22:35 trigger on Day 29
    has no timer, hazard, *Calibrate* or metric. It is an authored conversation:
    per Maya fragment in story order, its kept line if `Kept`, its gap if
    `Calibrated`, nothing if `Unseen`; then the refused fragment, "That one I kept
    myself."; then the message. Story order is keep order (Game State edge case).
    This system validates that each Maya fragment has both lines.

16. **Content is validated at load.** It fails on: a trigger outside a Choice
    beat; no Cue or Intensity; over `MaxPerScene` or `MaxPerChapter`; a reused
    fragment id (bar [no source]); a Maya branch not opening with a Rhea line; a
    hazard without a timer or a timer without a hazard; `GapPayoff = None` on
    anything but [no source]. A GapPayoff in a chapter absent from the build only
    warns, so the Vertical Slice loads. Formula 6 is logged per Echo.

**The Vertical Slice's single trigger**

17. **R2, the Doyle call.** Chapter 3, Day 2, 23:44, the back of the ambulance at
    the drop-off kerb, after the protected severe glitch at 23:30 (Synergy Rule 9).

    | Field | Value |
    |-------|-------|
    | Key; surface | `state.Fragment.MayaWorkNotes2038`; licensee app, Rhea's phone |
    | Fragment | *[work notes, 2038]* "Stroke: ask when last seen well. Never when found." |
    | Weight; Hazard | Core; `Call` (on shift), timed |
    | *Calibrate* | RHEA: "Mum. Read me her obs." Maya reads obs in her ward voice. RS 48 → 43. GapPayoff `Goodbye` |
    | *Keep* | Maya to Claire: "When did you last see her well? Not found. Well." Glitch: she takes Claire's hand, "I'll be home after your shift, Rhea." RS 48 → 58; FMS 45 → 35 |
    | Seen in the slice | Maya's tells on Day 3 at 06:00 (the PRF) and 07:40: Low if calibrated, Rising if kept |

    In the slice Julian's Day 1 07:10 and Day 3 Front moments play without a
    prompt (no fragment, no write; the grab still happens). Both return at Alpha
    (Open Question 1).

### States and Transitions

| State | Entered when | Live input | Leaves to |
|-------|--------------|------------|-----------|
| **Dormant** | No trigger running | — | Overload, at a Trigger node whose key is `Unseen` (or [no source]) |
| **Overload** | Cue line ends | Pause | Fragment, after `DuckTime` and the phone raise |
| **Fragment** | Panel shows fragment | Pause | Prelude or Prompt, after `FragmentTime` |
| **Prelude** | Prelude nodes play | As Dialogue's Line | Prompt |
| **Prompt** | Options in; timer starts if marked | Choose, pointer, Use *pressed*; Pause | Committing |
| **Committing** | Confirm or timeout | None (one frame: the set is written) | Refusal, Erasing or Kept |
| **Refusal** | Rule 12 holds | Pause | Kept |
| **Erasing** | Outcome *Calibrate* (after the flash on timeout) | Pause | Response, after `EraseTime` |
| **Kept** | Outcome *Keep* | Pause | Response, after `KeptHold` |
| **Response** | Branch plays | As Dialogue | Dormant |
| **Frozen** (overlay) | Menu opens | None | The state beneath, unchanged; timer stopped |

### Interactions with Other Systems

| System | Reads from this | Gives to this | Interface owner |
|--------|-----------------|---------------|-----------------|
| Dialogue & Choices | Two options, TimeoutOption (*Calibrate*), `TriggerTime`; branch after commit | Trigger node reached; choice machinery; the pick or timeout | This (rules); Dialogue (presentation, commit). Hand-off **provisional** |
| Game State & Flags | One change set: `metric.RS.<Echo>`, `metric.PTL`/`metric.FMS`, `state.Fragment.<Id>`, `flag.MayasRefusal`, `state.MayasRefusalFragment` | Raw `metric.RS.Maya`; `flag.MayasRefusal`; `flag.Trusted`; fragment keys; `state.NoticeWording` | Game State (API) |
| Phone UI | Panel content: tag, text, labels, marker, timer fraction, erase, flash | Draws both apps; pointer hits | Phone UI (look); this (content) |
| Character Performance | Hold pose; Echo face live; glitch condition; phone raise | — | Character Performance |
| Chapter & Scene Flow | — | Scene/chapter ids; chapter day (damper, Alpha, **provisional**) | Chapter Flow |
| Audio; Camera | Duck and restore; phone buzz; optional settle on the Echo's face | — | Audio; Camera |
| Menus & Settings | — | `TimerScale`, shared with Dialogue | Menus (UI); Dialogue (setting) |
| Tag search (Night Desk; owner unassigned) | Fragment keys | — | Open Question 11 |
| Synergy; Hidden Metric Bands | Nothing directly: deltas reach Rules A/B and the bands through Game State | RS band edges 50/70/90 | Game State; Bands (values) |

## Formulas

Every `data file` value lives in the Resonance Triggers settings data. Metric
writes go through Game State's MetricWrite (clamp 0–100).

**1. The RSDelta formula is defined as:**

`RSDelta = (Outcome = Keep) ? KeepDelta[Weight] : CalibrateDelta`; Outcome is
Keep if the player confirmed *Keep* or `Refuses` (Formula 2) is true, else
Calibrate (confirmed, or timeout).

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| Weight | enum | Minor, Core | input (content) | Set by the writer |
| KeepDelta[Minor] | int | default +5; safe +3 to +7 | data file | Vault |
| KeepDelta[Core] | int | default +10; safe +8 to +12 | data file | Vault. Below the 20-point gap between RS edges, so one trigger never crosses two |
| CalibrateDelta | int | default −5; safe −3 to −8 | data file | Vault; the same for every fragment |

**Output Range:** −5, +5 or +10 at defaults; −8 to +12 across safe ranges. Game
State's EdgesCrossed can never reach 2 from one trigger.
**Example:** R2, Maya 48, Core: *Keep* 58 (Anomalous); *Calibrate* 43 (Nominal).
Julian 98 keeping a Core: 108, clamped to 100.

**2. The GlitchDelta and Refusal formulas are defined as:**

`GlitchDelta = (Hazard ≠ None ∧ Outcome = Keep) ? RoundAway(BaseGlitch × DamperMul) : 0`

`Refuses = (Echo = Maya) ∧ (Picked = Calibrate) ∧ (RSBefore ≥ RefusalThreshold) ∧ ¬flag.MayasRefusal`

BaseGlitch: Julian `JulianGlitchPTL`, or `JulianHeistPTL` if Heist (to
`metric.PTL`); Maya `MayaExposedFMS` if Call or Public, else `MayaGlitchFMS` (to
`metric.FMS`). DamperMul = `DamperFactor` if Maya ∧ `flag.Trusted` ∧
17 ≤ ChapterDay ≤ 16 + `DamperDays`, else 1.

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| JulianGlitchPTL / JulianHeistPTL | int | default +5 / +10; safe +3–8 / +8–15 | data file | He makes noise; in the key room, more |
| MayaGlitchFMS / MayaExposedFMS | int | default −5 / −10; safe −3–8 / −8–15 | data file | In view; on shift or in public |
| DamperFactor | float | default 0.5; safe 0.25–1.0 | data file | Vault (proposed): half while the Day 16 damper holds |
| DamperDays | int | default 10; safe 7–12 | data file | "About ten days" |
| ChapterDay | int | 1–30 | input (Chapter Flow, provisional) | In-world day |
| Picked | enum | Keep, Calibrate | input | Timeout counts as Calibrate |
| RSBefore | int | 0–100 | calculated (raw `metric.RS.Maya`) | Before this write |
| RefusalThreshold | int | default 65; safe 60–69 | data file | Vault; below 70 so it can come before the flag |
| RoundAway | function | — | constant | .5 away from zero, so a halved cost is never 0 |

**Output Range:** PTL 0, +5 or +10; FMS 0, −3, −5 or −10 at defaults. `Refuses`
is true at most once per run.
**Example:** R2 *Keep* (Call, Day 2): FMS 45 → 35, still Strained. Maya at 68 on
Day 23, Security, Public, Trusted, picks *Calibrate*: `Refuses` → RS 73 (Flagged),
FMS −10 × 0.5 = −5.

**3. The TriggerTime formula is defined as:**

`TriggerTime = (Hazard ≠ None) ? TriggerBaseTime × TimerScale : untimed`

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| TriggerBaseTime | float | default 8.0 s; safe 6–12 | data file | Vault's Standard. Replaces Dialogue's ChoiceTime, which gives 5.0 s for these two labels |
| TimerScale | float | Standard 1.0, Extended 2.0, Off 0 (Dialogue allows 0 or 1–3) | data file (player setting) | Off: never times out |

**Output Range:** untimed, or 6–36 s; 8 s or 16 s at defaults. Real time from
options-in, frozen under Menu; timeout on the first frame `Elapsed ≥ TriggerTime`.
**Example:** R2: 8 s at Standard, 16 s Extended, waits at Off.

**4. The FragmentTime formula is defined as:**

`FragmentTime = max(LineTime(Chars), FragmentMin)`; for [no source],
`FragmentTime = Words × RebuildPerWord`

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| LineTime(Chars) | float | 1.5–8.0 s at defaults | calculated (Dialogue Formula 1, `LineScale` included) | Ordinary reading time |
| FragmentMin | float | default 3.0 s; safe 2–5 | data file | Never a flash |
| Words | int | ≥ 1 | calculated | Words Maya rebuilds |
| RebuildPerWord | float | default 0.45 s; safe 0.3–0.8 | data file | One word at a time |

**Output Range:** 3.0–8.0 s at defaults (≤ 24 s at `LineScale` 3). The text stays
afterwards; only then may the prompt appear.
**Example:** R2's 50 characters: 1.2 + 0.05 × 50 = 3.7 s. Maya's 10-word message:
4.5 s.

**5. The EraseTime formula is defined as:**

`EraseTime = clamp(ErasePerChar × Chars, EraseMin, EraseMax)`

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| Chars | int | ≥ 1 | calculated | Fragment text, tag excluded |
| ErasePerChar | float | default 0.03 s; safe 0.02–0.05 | data file | Slow enough to watch |
| EraseMin / EraseMax | float | default 1.2 / 3.0 s; safe 0.8–2 / 2–4 | data file | Seen, never a stall |

**Output Range:** 1.2–3.0 s at defaults; the tag line erases last.
**Example:** R2: 0.03 × 50 = 1.5 s. Leo's 113-character voice memo: 3.39, clamped
to 3.0 s.

**6. The RunEnvelope formula is defined as** (load-time writing aid only):

`RSmax = clamp(Start + Σ KeepDelta[Weight_k], 0, 100)`; `RSmin = clamp(Start + n × CalibrateDelta + PurgeDelta, 0, 100)` over the n triggers for that Echo

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| Start | int | Julian 72, Maya 48 | data file (Bands data) | Game State StartValue |
| n | int | target Maya 6–10, Julian 4–6 | calculated (content) | Triggers per Echo in the build |
| PurgeDelta | int | Maya −10, Julian 0 | constant (Canon) | Day 10 purge, if approved |

**Output Range:** 0–100. Warns if Maya's `RSmax` < 90 (always-*Keep* can no
longer break her) or `RSmin` ≥ 50 (always-*Calibrate* never leaves her Nominal).
Julian is logged, never warned: his RS gates nothing.
**Example:** Maya, 8 triggers (4 Core, 4 Minor): `RSmax` 108 → 100 (Broken, KEEL
greyed); `RSmin` −2 → 0. Keeping half (2 Core, 2 Minor): 48 + 30 − 20 = 58, or 48
after the purge: the middle the vault wants. Julian's five vault triggers: 100 and
47.

**Other settings data:** `MaxPerScene` 1 (constant); `MaxPerChapter` 2 (safe 1–4;
vault ceiling 4); `DuckTime` 0.4 s (0.2–0.8); `KeptHold` 0.8 s (0.4–1.5);
`OverrideFlashTime` 0.6 s (0.4–1.0).

## Edge Cases

- **If a Trigger node is reached with its key not `Unseen`** (dev preset): no
  prompt, no write; the branch matching the stored value plays and a warning is
  logged. [no source] always fires.
- **If the Cue line fails its `ShowIf`**: the trigger fires after the node that
  ran in its place; if none ran, it is passed over with nothing written and a
  warning.
- **If a trigger is reached after `run.BandsFixed`**: Game State rejects its
  metric writes; key and flags apply. Validation already rejects this.
- **If the player confirms on the timeout frame**: the confirm wins (Dialogue).
- **If Menu is open when the timer would expire**: it cannot; it is frozen.
- **If `TimerScale` changes mid-prompt**: on Menu close the remaining time is the
  new `TriggerTime` × the remaining fraction; at Off the timer vanishes.
- **If timeout fires while Rule 12 holds**: `Refuses` is true; the Refusal plays,
  not the override flash.
- **If Maya is ≥ 65 but `flag.MayasRefusal` is true**: *Calibrate* resolves
  normally.
- **If the Refusal is under a hazard marker**: it glitches and pays Formula 2.
- **If the Refusal lifts Maya to 70 or more**: she is Flagged from that write; her
  shipments stop as Canon says.
- **If RS is 100 and she keeps, or 0 and she calibrates**: RS stays put; the key
  is still written.
- **If a halved cost is fractional**: −2.5 becomes −3; never 0.
- **If Julian falls below 70**: his tells turn Low; his approved flag stays
  (vault, proposed).
- **If Maya's Day 10 purge is approved**: its RS −10 is written by Dialogue, not
  here; no fragment key changes; [no source] is untouched.
- **If a later line names a fragment still `Unseen`** (its trigger cut from a
  build): neither its kept line nor its gap plays; the goodbye skips it.
- **If [no source] is calibrated, then kept**: the key goes `Unseen` → `Kept`; it
  is never `Calibrated`.
- **If the chapter is replayed**: the start snapshot makes the key `Unseen`; the
  trigger fires fresh.
- **Degenerate: always *Keep***: Maya passes 90 and KEEL greys; every hazard
  costs a glitch; her goodbye is full. Costly, legitimate.
- **Degenerate: always *Calibrate*** (or always time out): Maya stays Nominal; her
  goodbye is mostly gaps and gap lines pile up. Aegis chose for her. Costly,
  legitimate.
- **Degenerate: Julian's unmarked triggers**: *Keep* costs nothing mechanical
  (his RS gates nothing), so *Calibrate*'s upside must be in the scene: it gives
  the person facing him the Julian the family expects. Writers owe every Julian
  *CalibrateThen* that upside (Open Question 9).

## Dependencies

**Upstream:**

| System | Hard/Soft | What it needs | Status |
|--------|-----------|---------------|--------|
| Dialogue & Choices | Hard | Trigger node in Choice beats; choice machinery; **commit hand-off** and **`TriggerTime` in place of ChoiceTime** (**provisional** additions) | Designed |
| Game State & Flags | Hard | Writer rights on RS, PTL, FMS, `state.Fragment.*`, `flag.MayasRefusal`; raw RS read; **new key `state.MayasRefusalFragment`** (provisional) | Designed |
| Phone UI | Hard | Both Aegis apps as World surfaces (licensee app in the VS) | Not designed |
| Character Performance | Hard | Hold pose; Echo face live; glitch condition (Maya's, VS) | Designed |
| Chapter & Scene Flow | Soft | Scene/chapter ids; chapter day (Alpha, **provisional**) | Designed |
| Audio; Menus & Settings | Soft | Duck and buzz; the timer setting | Not designed |

**Downstream:**

| System | Hard/Soft | What it needs |
|--------|-----------|---------------|
| Hidden Metric Bands (Alpha) | Soft, via Game State | RS values to band at 20:00 on Day 29 |
| Synergy Mechanic | Via Game State | PTL/FMS glitch deltas, as bands for Rules A and B |
| Maya's goodbye / ending selector (Alpha) | Hard | Fragment keys in story order; Refusal flag and key |
| Tag search (Night Desk) | Soft | Fragment keys |
| Accessibility | Soft | Timer Off; `LineScale` in FragmentTime |

**Bidirectional check against the systems index.** Row 14 lists only Dialogue &
Choices and Game State & Flags. **Missing:** Phone UI and Character Performance
(Hard), Chapter & Scene Flow and Audio (Soft). Phone UI's row does not list this
system as a dependent. Hidden Metric Bands correctly has no direct edge.

## Visual/Audio Requirements

- **Panel** (Phone UI's look, Aegis's chrome, small and clinical): tag line above,
  dimmer and smaller (0.6), exactly as Canon writes it; fragment text below in the
  Dialogue line style (0.85). No portrait of the dead, no avatar.
- **Options:** *Keep* and *Calibrate* side by side, same weight and colour.
- **Hazard marker:** a small open triangle and plain words above *Keep*. Grey,
  never red. **Timer:** Dialogue's thin shortening rule; no digits.
- **Erase:** characters vanish left to right, no cursor or particles; tag last;
  the panel stays empty a beat. As the phone lowers its dark glass may show the
  Echo's face (Reflections & Black Glass).
- **[no source]:** words appear one at a time; the cursor keeps blinking after
  "I'll". **FIRMWARE OVERRIDE:** Aegis's capitals, centred.
- **Faces and hands:** the overload is in the Echo's eyes; the chooser's hand on
  the phone is in frame. Camera may settle on the Echo's face.
- **Audio** (Audio owns): duck to room tone; Rhea's phone buzzes once. No sting,
  no commit tone, no erase sound: silence is the deletion.

## Game Feel

- Overload begins within 0.5 s of the Cue line ending; performers hold on the
  next frame while the Echo keeps blinking: a held breath, not a pause screen.
- The prompt never comes before `FragmentTime`; the timer never before options-in.
- One press, no confirm dialog: the weight is what the player then watches.
- The erase is slow enough to want to stop, and nothing stops it.
- Sound returns as the response begins; the room resumes mid-moment, not on a cut.

## UI Requirements

- Two app screens on Phone UI, one layout: the **licensee app** (Rhea, VS) and the
  **self-maintenance app** (Julian, Alpha): tag, fragment, options, marker, timer
  rule, erase, override flash.
- Readable at 1080p held in frame; the whole option is the mouse hit area; the
  confirm glyph follows `ActiveDevice` (Input Rule 10); pad uses Choose and Use.
- *Delete* replaces *Calibrate* in the same slot after a plain Notice.
- No trigger screen shows "Resonance", "RS" or "Fidelity".

> **📌 UX Flag — Resonance Triggers**: The two Aegis app panels need a screen spec
> before the VS build. Run the UX design pass for `design/ux/aegis-prompt.md`, as a Phone
> UI World surface.

## Cross-References

| Referenced document | What this GDD uses | Status |
|---------------------|--------------------|--------|
| `design/gdd/dialogue-and-choices.md` | Rules 1, 3, 7, 9, 10, 12; LineTime; timer edge cases; Open Question 10 (answered) | Designed |
| `design/gdd/game-state-and-flags.md` | Rules 6, 7, 9, 10, 13; MetricWrite, LiveBand, EdgesCrossed; fragment keys; `flag.MayasRefusal`; story-order edge case | Designed |
| `design/gdd/synergy-mechanic.md` | Rule 8e (never "Resonance"); Rule 9 protected beats | Designed (parallel) |
| `design/gdd/character-performance.md` | Rule 4 conditions; Rule 5 per-channel takeover | Designed |
| `design/gdd/input.md` | Rule 10 `ActiveDevice` | Designed |
| `design/gdd/systems-index.md`; `game-concept.md` | Row 14; VS "one Resonance Trigger"; Pillar 2 | Designed |
| Vault `mechanics/Resonance Triggers.md`, `Resonance Score.md` | Presentation, timer, effects, hazards, Refusal, [no source], goodbye, tells, starts, tension | Canon / proposed |
| Vault `Canon.md`; `narrative/Act I - The Inciting Incident.md` | Echoes, tags, RESTORE, bands, flags; J1 and R2 | Canon |

## Acceptance Criteria

[Auto] specs live in `Source/LastSeenWell/Private/Tests/ResonanceTriggers/` with
injected Game State, clock and content; [Manual] keeps a screenshot in
`production/qa/evidence/`.

- **AC-1 (Rule 1)** [Auto] **GIVEN** a chapter with no Trigger node **WHEN** played
  through with every choice **THEN** no `metric.RS.*` or `state.Fragment.*` write
  occurs.
- **AC-2 (Rule 2)** [Manual] **GIVEN** R2 **WHEN** it fires **THEN** the prompt is
  on Rhea's phone in the licensee app and both branches open with a Rhea line.
- **AC-3 (Rules 3, 16)** [Auto] **GIVEN** two triggers in one scene, or three in a
  chapter at `MaxPerChapter` 2, or one in an Ambient conversation **WHEN** content
  loads **THEN** validation fails naming the trigger.
- **AC-4 (Rule 4)** [Auto] **GIVEN** a trigger with a Prelude **THEN** states run
  Overload, Fragment, Prelude, Prompt, Committing, Erasing/Kept, Response,
  Dormant, and options never show before `FragmentTime`.
- **AC-5 (Rule 5)** [Manual] **GIVEN** R2 **THEN** the tag reads *[work notes,
  2038]* above the text, and both stay visible with the options up.
- **AC-6 (Rule 6)** [Manual] **GIVEN** any prompt **THEN** no digit, bar,
  percentage, colour difference, "Resonance" or "Fidelity" shows, and no option is
  highlighted on appearance.
- **AC-7 (Rule 6)** [Auto] **GIVEN** `state.NoticeWording = Plain`, Day 17 **THEN**
  the label reads *Delete* and writes what *Calibrate* writes.
- **AC-8 (Rule 7, Formula 3)** [Auto] **GIVEN** R2 at TimerScale 1.0, no input
  **THEN** at 8.0 s after options-in the outcome is *Calibrate*, the flash state is
  entered and RS is 43; at 2.0 timeout is at 16.0 s; at 0, none after 600 s.
- **AC-9 (Rule 7)** [Auto] **GIVEN** Hazard `None` **WHEN** 600 s pass without
  input **THEN** nothing commits.
- **AC-10 (Rule 8, Formula 1)** [Auto] **GIVEN** Maya 48 **WHEN** a Core trigger
  is kept **THEN** RS 58 and key `Kept`; a Minor gives 53.
- **AC-11 (Rule 9)** [Auto] **GIVEN** Maya 48 **WHEN** calibrated **THEN** RS 43,
  key `Calibrated`, a `ShowIf … Kept` line is skipped and its `ShowIf …
  Calibrated` gap line plays.
- **AC-12 (Rule 10, Formula 2)** [Auto] **GIVEN** R2, FMS 45 **WHEN** kept **THEN**
  FMS 35 in the same set as RS; **WHEN** calibrated, FMS 45. A Julian Security
  keep gives PTL +5; Heist +10.
- **AC-13 (Formula 2)** [Auto] **GIVEN** `flag.Trusted`, a Maya Public keep **THEN**
  FMS −5 on Day 23 and −10 on Day 27; a private keep on Day 23 gives −3.
- **AC-14 (Rule 11)** [Auto] **GIVEN** any commit **THEN** exactly one change set,
  writer `Resonance Triggers`, is applied before the first response node; a second
  write to that fragment key is rejected.
- **AC-15 (Rule 12)** [Auto] **GIVEN** Maya 65, Refusal unset **WHEN** *Calibrate*
  is picked or times out **THEN** RS 70 (Minor) or 75 (Core), key `Kept`,
  `flag.MayasRefusal` true, `state.MayasRefusalFragment` = the id, no flash. At 64
  it calibrates; a second qualifying *Calibrate* calibrates.
- **AC-16 (Rule 13)** [Auto] **GIVEN** [no source] **WHEN** calibrated **THEN** RS
  −5, key not `Calibrated`, and it fires at its next authored node.
- **AC-17 (Rule 14)** [Auto] **GIVEN** a Day 3 07:40 line `ShowIf band.RS.Maya =
  Anomalous` **THEN** it plays if R2 was kept and its Nominal variant if calibrated.
- **AC-18 (Rule 15)** [Auto] **GIVEN** Maya fragments Kept, Calibrated, Unseen in
  story order **THEN** the goodbye plays kept line, gap, nothing, message; a
  refused fragment plays last before the message.
- **AC-19 (Rule 17)** [Manual] **GIVEN** the VS **WHEN** Act I is played **THEN**
  exactly one prompt (R2) appears, Day 1 07:10 and Day 3's grab play without one,
  and testers can say unprompted what *Calibrate* did.
- **AC-20 (Formula 4)** [Auto] 50 characters at `LineScale` 1.0 give 3.7 s; 20 give
  3.0 s; a 10-word rebuild gives 4.5 s.
- **AC-21 (Formula 5)** [Auto] 50 characters give 1.5 s; 113 give 3.0 s; 10 give
  1.2 s.
- **AC-22 (Formula 6)** [Auto] **GIVEN** 3 Maya triggers, all Minor **WHEN** loaded
  **THEN** a warning reports `RSmax` 63 < 90 and the content still loads.
- **AC-23 (experiential)** [Manual] **GIVEN** five first-time VS testers **WHEN**
  R2 prompts **THEN** at least three hesitate over 3 s (or time out), and a
  majority do not call either option "the right one" in debrief.

## Open Questions

| # | Question | Owner | Resolve by |
|---|----------|-------|------------|
| 1 | MAJOR — confirmed 2026-11-08 (user accepted the pick): the VS's single trigger is **R2, Maya on the Doyle call** (hazard, timer, glitch; both answers cost; on the built phone), not **J1, Julian on Day 1** (untimed canonical first trigger, scaffolded, but *Keep* costs nothing there). | User | Before VS build |
| 2 | MAJOR — confirmed 2026-11-08 (user accepted the pick): Julian's prompt is the **self-maintenance app on his own phone** (one Phone UI surface, Small Hands, black glass), not a **firmware overlay over the frozen scene**. | User + ux-designer | Before Alpha |
| 3 | MAJOR — confirmed 2026-11-08 (user accepted the pick): confirm is **Press** on every trigger (Dialogue forbids Hold on timed choices; the erase carries the weight), not **Hold on untimed triggers**. | User | Before VS build |
| 4 | Dialogue must add the commit hand-off (Rule 11) and accept `TriggerTime` for Trigger choices. | game-designer | Before VS build |
| 5 | Confirm key names `band.RS.Julian` / `band.RS.Maya` and `state.NoticeWording`. | systems-designer | Before VS build |
| 6 | Add `state.MayasRefusalFragment` (enum of Maya fragment ids + None; writer Resonance Triggers) to the key table. | systems-designer | Before Alpha |
| 7 | Vault's "two to four per chapter" is read as a ceiling (default 2), since its own run plan has about nine triggers in all. | narrative-director | Before Alpha content |
| 8 | Julian's High and past-breaking-point tells merge (both Broken). Acceptable? | narrative-director | Before Alpha content |
| 9 | Is "every Julian *CalibrateThen* gives the person facing him what they wanted" enough to keep *Calibrate* a real choice? Paper-playtest J1 and Day 20. | narrative-director + game-designer | Paper playtest |
| 10 | The damper window needs the chapter's day from Chapter & Scene Flow; is Days 17–26 right? | systems-designer | Before Alpha |
| 11 | Who owns Julian's self-maintenance tag search? It reads fragment keys and is not in the index. | Producer | Before Alpha |
| 12 | How performers and sound hold during Overload (per-performer hold vs scene time dilation) → becomes an ADR. | technical-director | Before VS build |
| 13 | Systems index row 14 should add Phone UI, Character Performance (Hard), Chapter & Scene Flow, Audio (Soft). | Producer | Next index update |
