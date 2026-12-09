# Hidden Metric Bands

> **Status**: Designed — pending /design-review
> **Author**: user + Claude (systems-designer)
> **Last Updated**: 2026-11-08
> **Last Verified**: 2026-11-08
> **Implements Pillar**: Meaningful Player Agency; High-Stakes Moral Grayness; Intertwined Fates

## Summary

Hidden Metric Bands sets the numbers behind the four hidden measures: Julian's
Public Threat Level, Rhea's Financial and Mental Stability, Vance's Corporate
Defiance, and each Echo's Resonance Score. It defines what moves them, how the
player senses a band without a meter, and what each band opens or costs on Return
Night. It owns values, a budget and checks, not runtime code. Game State & Flags
stores the numbers and works out the bands.

> **Quick reference** — Layer: `Feature` · Priority: `Alpha` · Key deps: `Game State & Flags, Synergy Mechanic`

## Overview

Across 22 chapters, a few dozen choices each nudge one of five hidden numbers by a
few points. A loud row raises Julian's threat. An accepted favour steadies Rhea. An
opened row loosens Vance's loyalty. A kept memory makes an Echo more herself.
Nobody sees a number. Each number sits in one of three or four broad bands, and the
world shows the band: a lamp on a drone dock, a second mug left full and cold, a
console slot that reads *build incomplete*, Maya saying "your mum" instead of "I".
At 20:00 on Day 29 the bands are fixed. On Return Night they decide which options
exist and what each ending costs, never which ending plays. This system is the
budget and the rulebook: every choice that moves a number, a check that ordinary
runs reach every band, and the tells that show a band before the night reads it.

## Detailed Design

### Core Rules

1. **What it owns.** It owns three things and has no runtime code.
   - The Bands data values: names, lower edges and starts, in Game State's format
     (Rule 10).
   - The Metric Budget (Rules 4–5).
   - The rules content must follow (night gating and tells) and the validation
     that checks them.

   It writes no keys. It reads raw metrics only in validation and tests.

2. **Five values, four metrics.** These are Canon's placeholders, unchanged.

   | Metric | Key | Start | Bands (lower edge) | In plain words |
   |---|---|---|---|---|
   | PTL | `metric.PTL` | 10 | Quiet 0 · Noticed 30 · Wanted 60 | How dangerous the public, police and Aegis think Julian is: "may be unwell"; a blurred face on the news; hunted |
   | FMS | `metric.FMS` | 45 | Frayed 0 · Strained 30 · Steady 60 | Whether Rhea can pay for Maya and hold together: failing at both, and off sick from the morning after Day 11; extra shifts; paying and working her rota |
   | CD | `metric.CD` | 15 | Loyal 0 · Wavering 30 · Defiant 60 | How far Vance works against Aegis: approves what he is given; helps but reports; builds and signs Keel |
   | RS | `metric.RS.Maya` | 48 | Nominal 0 · Anomalous 50 · Flagged 70 · Broken 90 | How far Maya has grown past the family's version: her mother's phrases; her own opinions; disagrees, and her shipments stop; constant bleed |
   | RS | `metric.RS.Julian` | 72 | as Maya | The same for Julian; it gates nothing (Rule 12) |

   Fidelity (100 − RS) appears only on Aegis screens and paper. It is content, not
   a key.

3. **Retune rules.** Numbers are placeholders until the paper playtest (Canon).
   Validation rejects Bands data unless all of these hold:
   - Edge_0 is 0, and a metric has 3 or 4 bands.
   - Edges on one metric are at least `MinEdgeGap` (20) apart.
   - Every edge is at least `StartClearance` (10) from the start. RS Julian is
     exempt: his 72 is 2 above the edge at 70, and his RS gates nothing.

4. **Every delta lives in the Metric Budget.** The budget has one row per decision
   point.
   - **Fields**: Id, Chapter, Day, Metric, Options (word → Δ), Kind, Tag, Source
     and Tier.
   - **Kind**: Choice; Fixed (every run); or Compound (a choice folded with its
     later follow-up, so the reach walk stays exact).
   - **Tag**: F or M, on FMS rows only.
   - **Source**: Canon, vault or proposed.

   Content names a row and an option (`Add metric.FMS Budget.F4.Yes`), never a
   number. Dialogue & Choices, Chapter & Scene Flow and Resonance Triggers look the
   number up when they apply the write. A literal metric delta in content is a
   validation error. The one exception is row P3, which reads Synergy's
   `HeistForcedPTL`. An act that moves two metrics has one row per metric, and the
   rows cite each other.

5. **The Alpha budget.** The vault's example deltas are kept. Rows marked
   *proposed* fill the two shortfalls Formula 2 finds in those examples: FMS cannot
   reach Steady, and Maya cannot reach Broken. A proposed row sets the amount and
   the chapter; the writers choose the moment.

   | Row | Ch · Day | Decision | Options → Δ | Kind | Source |
   |---|---|---|---|---|---|
   | **P1** | 5 · D3 | Keeps a fragment under the hazard marker at the Front (J2) | Calibrate 0 · Keep +5 | Choice | vault |
   | **P2** | 9 · D4–14 | The lanyard row, or a quiet stretch | Quiet −5 · Row +5 | Compound | vault |
   | **P3** | 12 · D16 | Heist route (C6) × *Clean Hands* | Quiet route −5 · Forced: talked down +10, pantry +15, held and released +20, Lethal +40 | Compound | Canon (+15, +25); vault |
   | **P4** | 12 · D16 | Keeps a fragment under a hazard marker in the heist (J4) | 0 · +10 | Choice | Canon |
   | **P5** | 18 · D23 | Goes down on the platform | +5 | Fixed | Canon |
   | **P6** | 20 · D24–28 | The getai's front-row chair, or a quiet stretch | Quiet −5 · Front row +5 | Compound | vault |
   | **F1** | 3 · D2 | The Doyle call: trigger R1, then her handling of the glitch | Keep: flustered −10, calm −5 · Calibrate: flustered 0, calm +5 | Compound, M | vault |
   | **F2** | 5 · D3 | Uninsured calibration | −5 | Fixed, F | vault |
   | **F3** | 6 · D5 | Misses the licence payment | −10 | Fixed, F | vault |
   | **F4**, **F5** | 6 · D4–8 | Extra paid shift (F); accepts Priya's cover (M) | 0 · +5 each | Choice | vault |
   | **F6** | 6 · D8 | The drug bag | Sells stock (Theft) 0 · Priya writes "breakage" +5 | Choice, M | vault |
   | **F7** | 11 · D11 | The written warning | −5 | Fixed, M | vault |
   | **F8** | 11 · D11–14 | Two steadying choices | 0 · +5 each | Choice ×2 | proposed |
   | **F9** | 13–14 · D16–19 | *The Door*, then Vance's follow-up on Hide | Trust 0 · Hide, he stalls −5 · Hide, he signs −10 | Compound, M | Canon |
   | **F10** | 14 · D16–19 | Two steadying choices | 0 · +5 each | Choice ×2 | proposed |
   | **F11** | 17 · D22 | The sanction (set by F6) | −10 · Theft −20 | Fixed, F | Canon |
   | **F12** | 18 · D23 | Clinic trigger R8 and its glitch | Keep −10 (−5 under the damper), +5 if calm · Calibrate 0: net {−10, −5, 0} | Compound, M | vault |
   | **F13** | 19 · D24–28 | Three steadying choices | 0 · +5 each | Choice ×3 | proposed |
   | **C1** | 4 · D3 | 08:14, forty rows | None opened −5 · One row +5 · Rows six and 27 +10 | Choice | vault |
   | **C2** | 10 · D10 | Row 19 (R3) | Approve all, unopened −5 · *Defer* +10 | Choice | vault |
   | **C3** | 10 · D12 | Opens row 27 again | 0 · +5 | Choice | vault |
   | **C4** | 10 · D13 | 0412's swipes | Reports −5 · Lets them sit +5 | Choice | vault |
   | **C5** | 10 · D14 | Keel session 1 | +5 | Fixed | vault |
   | **C6** | 12 · D15 | *The Badge* | Takes it 0 · Leaves it +10 | Choice | vault |
   | **C7** | 13–14 · D16–18 | *The Door* (Rhea's choice), then his follow-up on Hide | Hide, signs −10 · Hide, stalls +5 · Trust +10 · Trust, Lean ≥ +2 +13 | Compound | vault |
   | **C8** | 14 · D16 | Defect report | Files −5 · Doesn't 0 | Choice | vault |
   | **C9** | 15–16 · D18–26 | Keel sessions 2–4 | 0 · +5 · +10 · +15 | Choice | vault |
   | **R1** | 3 · D2 | Doyle call, core, hazard | −5 · +10 | Trigger | vault (Story) |
   | **R2** | 6 · D5 | Final notice, minor | −5 · +5 | Trigger | vault |
   | **R3** | 10 · D10 | Row 19 (C2) | Purged −10 · Deferred 0 | Choice (Vance) | Canon |
   | **R4** | 11 | Minor | −5 · +5 | Trigger | proposed |
   | **R5** | 13 · D16 | The mirror, core, *[no source]* | −5 · +10 | Trigger | vault (Story) |
   | **R6**, **R7** | 14; 17 | Core | −5 · +10 | Trigger | proposed |
   | **R8** | 18 · D23 | The clinic, minor, hazard | −5 · +5 | Trigger | vault |
   | **R9** | 19 | Minor | −5 · +5 | Trigger | proposed |
   | **J1**, **J5** | 1 · D1; 16 · D20 | Voice memo; phone log (core) | −5 · +10 | Trigger | vault (Story) |
   | **J2**–**J4** | 5 · D3; 7 · D4; 12 · D16 | The Front; *Singing*; the crash (minor) | −5 · +5 | Trigger | vault |

   - **Trigger rows.** The first value is *Calibrate* or a timeout; the second is
     *Keep*.
   - **Maya's Refusal.** Her Refusal belongs to Resonance Triggers. It changes
     which option a row takes, never the row.
   - **Quiet stretches (P2, P6).** A quiet stretch is a beat outcome that applies
     only if the stretch recorded no loud state key.

6. **Size and timing.**
   - **Sizes.** Canon's writer rule 8 allows ±5, ±10 and ±15, and +25 for Lethal
     only. Canon's two exceptions are −20 (F11) and +13 (C7).
   - **No double crossing.** No act moves a metric across two edges (Game State
     Formula 3).
   - **Day 29.** Nothing on Day 29 moves anything.
   - **No hidden roll.** A glitch that costs PTL or FMS happens only under a hazard
     marker the player saw first.

7. **Every band is reachable, and none needs a perfect run.**
   - PTL, FMS, CD and Maya's RS pass Formula 2.
   - The archetypes pass Formula 3.
   - A failing budget fails a test and nothing else. There is no runtime catch-up
     or rubber-banding.

8. **On Return Night a band opens or closes an option, or sets a cost. It never
   picks an ending** (Canon D51, D42). The night's owner (Open Question 2)
   implements this table.

   | Fixed band | Opens or closes | Costs | Read at |
   |---|---|---|---|
   | PTL Quiet | Faizal escorts Julian (if not Lethal). The drones at the glass wait out Rhea's refusal | — | 21:00, 22:42 |
   | PTL Noticed | A stranger escorts him. The drones wait the same way | The refusal is logged under her name: she is charged if she held the door | 21:00, 22:42 |
   | PTL Wanted | A stranger escorts him. The drones are cleared for force: if the refusal runs out (Julian did not sit), they lift Maya by force | As Noticed, and in that case her wrist breaks on the panel. Security gets emergency powers in every ending | 21:00, 22:42, epilogue |
   | FMS Frayed | The 22:40 alert goes straight to Security, so Vance cannot claim it. The drones come, which opens the 22:42 door and the 22:45 call | — | 22:40 |
   | FMS Strained or Steady | The alert reaches Vance first if Trusted, otherwise Security | — | 22:40 |
   | CD Loyal | No Targeted wipe. KEEL greyed *build incomplete* (Keel Ready needs Defiant) | — | 20:00, 23:00 |
   | CD Wavering | The wipe after Sacrifice. KEEL still greyed | — | 23:00 |
   | CD Defiant | The wipe after Sacrifice. KEEL if Keel Ready and its other guards hold | — | 23:00 |
   | RS Maya Broken | KEEL greyed *carrier unstable*. The relay push ignores it | — | 23:00 |
   | Other RS bands, and all of Julian's | Nothing | — | — |

   - RESTORE, ABSOLUTE and step back never read a band.
   - A band appears only as a precondition on an option or as a cost line. No
     selector clause names a band.
   - No PTL band and no Lethal flag closes The Golden Path.

9. **Live bands by day.**
   - Synergy latches band-driven crossings at the receiving chapter's start
     (Synergy Rules 4–5).
   - Rule B reads FMS when Rhea raises an alert and stores the day's terminal.
     This GDD agrees with Synergy Open Question 3.
   - A band that changes mid-chapter shows nothing until the next chapter that
     reads it.

10. **Sensing a band without a meter.**
    - **Nothing on screen or in sound.** No shipping text, screen or sound shows a
      number, bar, percentage, metric name or band label, and nothing marks a band
      change (Anti-Pillar: NOT a meter game).
    - **What tells are.** Tells are objects, `ShowIf band` lines, phone notices and
      the Echoes' manner, in view in the first Play beat (Synergy Rule 8a).
    - **Where.** PTL: the docks in Rhea's chapters from Day 16; the news and the
      car in Julian's and Leo's. FMS: her kitchen and phone. CD: Vance's console
      (his door lamp is not a CD tell). RS: every Echo scene.

    | Metric | Band | Tells |
    |---|---|---|
    | PTL | Quiet | Docks dark (Patrol). "A unit may be unwell. Do not approach." Leo's car in its bay |
    | PTL | Noticed | A scanner sweeping on the docks (Alert). A blurred CCTV still and a reward line. A police car idling across the road |
    | PTL | Wanted | A red lamp on the docks (Hunt). The still, sharpened, on every screen. A notice under the wiper; officers at the flat |
    | FMS | Frayed | The second mug left full and cold at 07:40. Final notices, unread. From the morning after Day 11, a blank rota |
    | FMS | Strained | The mug poured away. Arrears reminders; *Niche lease (Mum): auto-renewed* |
    | FMS | Steady | The mug poured away. Payment confirmations; she works her rota |
    | CD | Below Defiant | The KEEL slot from Day 14: *build incomplete*, or *build incomplete · unsigned* after three sessions. Passive grammar, a warm Aegis inbox (proposed) |
    | CD | Defiant | *ready* after three uncaught sessions (*build quarantined* after Patch Detected, in any band). He says "I" (proposed) |
    | RS | Nominal | The original's phrases, word for word ("love", "don't fuss", "maestro"); she defers |
    | RS | Anomalous | Their own words. Maya: the second mug; mee siam at 3 a.m. Julian: the phone face down on the piano |
    | RS | Flagged | They argue; Maya says "your mum". Maya: the Aegis letter, shipments stopped, a countdown |
    | RS | Broken | Maya lays out her mother's A&E uniform at 21:00 and asks about handover. Julian: the original's memories play over the present |

11. **Every edge the night reads is seen twice.**
    - **(a) Before 20:00 (Canon).** A tell appears in the owner's last chapter
      before the night:
      - PTL: Chapter 20;
      - FMS and RS: Chapter 19;
      - CD: Chapter 15, on Day 28.
    - **(b) On the night.** Those chapters still move metrics after their latch,
      so Chapter 21 shows each fixed band again before the beat that reads it:
      - PTL: on Julian's 20:00 drive;
      - CD: on the dry-run view at 20:30;
      - FMS: on Rhea's phone at 21:30;
      - RS: Maya on the port at 21:30.

    CD's 30 edge has no tell yet (Open Question 8).

12. **Julian's RS gates nothing.** No crossing, option, cost or selector clause reads
    `band.RS.Julian`; only tells do. He is exempt from every margin rule.

13. **FMS is one bar.** The F and M tags make a later split (Game State Open
    Question 8) a data change. Nothing is built for it.

14. **The fix.**
    - It happens once, at Chapter 21's first beat, through the store's FixBands
      (Game State Rule 10).
    - This system requires the fix before any night read, but does not trigger it.
    - No budget row sits in Chapter 21 or later.

### States and Transitions

Game State holds both phases. This system adds no state.

| Phase | Entered by | Left by | Band reads | Metric writes | Tells |
|---|---|---|---|---|---|
| **Live** | Reset; Restore of a save from before the fix | FixBands | Game State Formula 2 on the current value; the band changes when a write crosses an edge, either way | Accepted | Latched at each chapter start |
| **Fixed** | FixBands, 20:00 on Day 29 | Reset; Restore of a save from before the fix | The fixed record | Rejected | Chapter 21's second look |

### Interactions with Other Systems

| System | Reads | Gives | Interface owner |
|---|---|---|---|
| Game State & Flags | Storage, clamp, live and fixed bands | Bands data values | Game State (format); Bands (values) |
| Synergy Mechanic | `HeistForcedPTL`, Keel Ready, crossing Priority | Edges for Rules A–C; the night table | Synergy |
| Resonance Triggers (provisional) | Trigger list, sizes, Refusal | Rows R and J | Resonance Triggers |
| Dialogue & Choices; Chapter & Scene Flow | Content that names rows; `ShowIf band` tells; Chapter 21's beat order | Budget numbers; Rule 11b | Each (authoring); Bands (numbers) |
| Phone UI | — | FMS notice sets | Phone UI |
| Return Night (no owner) | — | The night table | Open Question 2 |

## Formulas

`Walk(v, d_1…d_K)` repeats `v ← clamp(v + d_k, 0, 100)` for k = 1…K in running order
(Game State Formula 1). Settings marked `data file` live in the budget's settings.

**1. The BandReach formula is defined as:**

`MaxReach(m) = Walk(Start_m, max O_1, …, max O_K)`; `MinReach(m) = Walk(Start_m, min O_1, …, min O_K)`

**Variables:**
| Variable | Type | Range | Source | Description |
|---|---|---|---|---|
| Start_m | int | 0–100 | data file (Bands data) | Start value (Rule 2) |
| O_k | set of int | each −20…+40 | data file (Metric Budget) | Options of row k, in running order; a ×n row counts as n rows |
| K | int | 5–14 | calculated | Number of rows for m |
| MinReach, MaxReach | int | 0–100 | calculated | Lowest and highest value any run can hold at the fix |

**Output Range:** 0 ≤ MinReach ≤ MaxReach ≤ 100.
- **Exact or loose.** Clamping is monotone, so the bounds are exact for independent
  rows. They may be loose where an option needs another row (F11 needs F6's
  Theft); compound rows keep P3, F9 and C7 exact.
- **By chapter.** A walk over the rows up to chapter c gives the reach after it:

| After ch | PTL | FMS | CD | RS Maya | RS Julian |
|---|---|---|---|---|---|
| start | 10 | 45 | 15 | 48 | 72 |
| 1–4 | 10 | 35–50 | 10–25 | 43–58 | 67–82 |
| 5 (VS ends) | 10–15 | 30–45 | 10–25 | 43–58 | 62–87 |
| 6–9 | 5–20 | 20–50 | 10–25 | 38–63 | 57–92 |
| 10 | 5–20 | 20–50 | 5–50 | 28–63 | 57–92 |
| 11 | 5–20 | 15–55 | 5–50 | 23–68 | 57–92 |
| 12 | 0–70 | 15–55 | 5–60 | 23–68 | 52–97 |
| 13–14 | 0–70 | 5–65 | 0–73 | 13–88 | 52–97 |
| 15–16 | 0–70 | 5–65 | 0–88 | 13–88 | 47–100 |
| 17 | 0–70 | 0–55 | 0–88 | 8–98 | 47–100 |
| 18 | 5–75 | 0–55 | 0–88 | 3–100 | 47–100 |
| 19 | 5–75 | 0–70 | 0–88 | 0–100 | 47–100 |
| 20 (fix) | 0–80 | 0–70 | 0–88 | 0–100 | 47–100 |

Through Chapter 5 (the Vertical Slice), PTL can only be Quiet, FMS only Strained
and CD only Loyal.

**Example:** PTL maximum: 10, then 15, 20, 60, 70, 75, 80. PTL minimum: 10, then
10, 5, 0, 0, 5, 0. The reach is 0–80.

**2. The BandsReachable formula is defined as:**

`Reachable(m) = (MinReach ≤ Edge_1 − 1 − ReachMargin) ∧ (MaxReach ≥ min(Edge_{N−1} + ReachMargin, 100)) ∧ (MaxGap ≤ MinWidth)`

**Variables:**
| Variable | Type | Range | Source | Description |
|---|---|---|---|---|
| Edge_i, N | int | Rule 3 | data file (Bands data) | Lower edges; band count |
| ReachMargin | int | default 10; safe 5–15 | data file | How far past the outer edges a run can reach, so the outer bands need no perfect run |
| MaxGap | int | 0–45 | calculated | Largest gap between neighbouring sorted options of one row |
| MinWidth | int | 30 (PTL, FMS, CD); 20 (RS) | calculated | `min (Edge_{i+1} − Edge_i)` for 1 ≤ i ≤ N−2: the narrowest middle band |
| ReachExempt | set of keys | default {`metric.RS.Julian`} | data file | Metrics no night rule reads |

**Why it is enough:** the end value never decreases when one row's option goes up,
and it moves by no more than that change, because clamping never stretches a
difference. Raise each row from its lowest option to its highest, one neighbouring
option at a time. The end value then goes from MinReach to MaxReach in steps of at
most MaxGap, and a step no wider than a middle band cannot jump over it.

**Output Range:** true or false for each metric. False fails the test, naming the
metric and the condition that failed.

**Example:**
- FMS with the shipped budget is true: 0 ≤ 19, 70 ≥ 70, and MaxGap 10 ≤ 30.
- FMS without F8, F10 and F13 has MaxReach 35 < 70. It is false: Steady is
  unreachable.
- Maya with only R1, R2, R3, R5 and R8 has MaxReach 78 < 100. It is false: Broken
  is unreachable.

These two failures are why the proposed rows exist.

**3. The ArchetypeRun formula is defined as:**

`Final(m, a) = Walk(Start_m, o_{1,a}, …, o_{K,a})`; it passes if `Band(Final) = Expected(m, a)` and `min over i ≥ 1 of |Final − Edge_i| ≥ ArchetypeMargin`

**Variables:**
| Variable | Type | Range | Source | Description |
|---|---|---|---|---|
| o_{k,a} | int | an option of row k | test fixture | The option archetype a takes at row k |
| Expected(m, a) | enum | a band name | test fixture | The band the archetype should end in |
| ArchetypeMargin | int | default 5; safe 3–10 | test fixture | Keeps archetypes off knife-edges (Canon: "No ending turns on a single point") |

**Output Range:** Final is 0–100; the check is pass or fail. Exempt metrics are
reported, not checked.

**Example:** these match the vault's rough totals.

| Metric | Archetype | Final | Band |
|---|---|---|---|
| PTL | Badge route, calibrates under markers, no row, quiet | 0 | Quiet |
| PTL | Forced route, talks Faizal down, one keep, one row, front-row chair | 40 | Noticed |
| PTL | Lethal, otherwise quiet | 45 | Noticed |
| PTL | Forced, Lethal, keeps under every marker, loud | 80 | Wanted |
| FMS | Works, accepts help, calm, trusts, every steadying choice | 70 | Steady |
| FMS | Half the steadying choices, one keep under the damper, trusts | 35 | Strained |
| FMS | The same with Theft / careful with Theft | 25 / 55 | Frayed / Strained |
| FMS | Theft, hides, Vance signs, keeps while flustered | 0 | Frayed |
| CD | Opens rows, defers, keeps quiet, leaves the badge, Trust, three sessions | 85 | Defiant |
| CD | One row, defers, reports, takes the badge, Trust, defect report, one session | 40 | Wavering |
| CD | Approves all, reports, Hide and signs, no sessions | 0 | Loyal |
| RS Maya | Always keeps (row 19 deferred / purged); alternates from *Keep*; always calibrates, purged | 100 / 98; 58; 0 | Broken; Anomalous; Nominal |
| RS Julian | Alternates from *Keep* (exempt) | 87 | Flagged |

## Edge Cases

- **If content names a row or option that does not exist**: validation fails,
  naming both. At runtime the content runner drops that write, applies the rest of
  the set and logs one error.
- **If content writes a literal metric delta**: validation fails. At runtime the
  write applies as authored, because the store checks writers, not sources.
- **If a retune breaks `MinEdgeGap` or `StartClearance`, or the budget fails
  Formula 2**: the test fails and names the cause. Play is unaffected, and nothing
  compensates at runtime.
- **If a value lands on an edge (FMS 30)**: it belongs to the band above, Strained.
- **If a metric hits 0 and later rises**: the overshoot is lost. The trap run sits
  at 0 after Day 22, and +5 on Day 24 gives 5. The Walk models the same clamp.
- **If a change crosses an edge after the latch of the character's last chapter
  before the night** (F13 takes Rhea from 25 to 30 on Day 27): Chapter 19 showed
  Frayed. Chapter 21's second look shows Strained before 22:40, and nothing
  re-latches in Chapter 19.
- **If the purge and FMS Frayed both set the second mug in Chapter 11**: absence
  from a choice wins. One (purge), none (the van) and drunk (Golden) all win over
  *left full and cold*, through Synergy's Priority.
- **If Maya is at 65 or more when Rhea first calibrates**: the Refusal resolves it
  as *Keep*. The reach bounds do not change, because the maximum path never
  calibrates and the minimum path never reaches 65.
- **If Julian's RS crosses 70 or 90**: his tells change at his next chapter start.
  Nothing else changes.
- **If a save from before the fix is restored, or a dev preset starts mid-game**:
  bands are recomputed from the snapshot's values, and tells latch at the next
  chapter start. Start values apply only at Reset.
## Dependencies

**Upstream:**

| System | Hard / Soft | What it needs | Status |
|---|---|---|---|
| Game State & Flags | Hard | The Bands data format; storage and clamp; live and fixed bands; FixBands; the double-crossing check | Designed |
| Synergy Mechanic | Hard | Rules A–C as band readers; `HeistForcedPTL`; Keel Ready; crossing Priority | Designed |
| Resonance Triggers | Soft | Trigger list; *Keep* +5 minor or +10 core; *Calibrate* and timeout −5; the Refusal | **Provisional**: not designed; index edge missing |

**Downstream:**

| System | Hard / Soft | What it needs |
|---|---|---|
| Return Night (no owner) | Hard | The night table (Open Question 2) |
| Dialogue & Choices; Chapter & Scene Flow | Soft | Budget numbers; tell conditions; Rule 11b in Chapter 21 |
| Resonance Triggers | Soft | Rows R and J |
| Phone UI | Soft | FMS notice sets (it reads the band from Game State) |

**Bidirectional check against `systems-index.md`:**
- The index's edges to Game State & Flags and to Synergy Mechanic match, and both
  GDDs list this system.
- Missing from the index:
  - Resonance Triggers → this system;
  - this system → Dialogue & Choices and → Chapter & Scene Flow;
  - this system → Return Night.
- Under Open Question 4 this system is no longer a leaf.

## Visual/Audio Requirements

None of its own. Rule 10's tells set the states other systems' assets carry: the
dock lamp, the news screen, Leo's car, the cold mug, Rhea's phone notices, the KEEL
slot strings and Maya's bleed props. No sting, chime or music cue marks a band
change.

## Game Feel

Weather, not a score. A change shows at a later chapter start, often in someone
else's room, never as an answer to its choice. Every tell is something a character
would notice anyway, and the drift is audible before the player could name it
(vault). Success is a player saying "the drones were red by the end", not "I was Wanted".

## UI Requirements

None. No screen, HUD, menu, Tracker label or shipping debug text shows a metric,
band, delta or the budget (Anti-Pillar; Synergy Rule 8e).

## Cross-References

| Referenced document | What this GDD uses | Status |
|---|---|---|
| `design/gdd/game-state-and-flags.md`: Rules 6, 9, 10, 13; Formulas 1–3; Open Questions 5, 7, 8 | Storage, clamp, bands, writers, double-crossing check | Designed |
| `design/gdd/synergy-mechanic.md`: Rules 4, 5, 8, 11, 12; Formula 4; Open Questions 3, 10 | Rules A–C, `HeistForcedPTL`, Keel Ready, latching | Designed |
| `design/gdd/chapter-and-scene-flow.md`: Rule 11 | `flow.beat`; when the fix happens | Designed (Open Question 6) |
| `design/gdd/dialogue-and-choices.md`: `ShowIf` | Band-gated lines | Designed |
| `design/gdd/game-concept.md`: Anti-Pillars; Scope Tiers. `systems-index.md`: rows 15 and 20 | No meter; tiers and edges | Approved; Living |
| Vault `mechanics/` (PTL, FMS, CD, Resonance Score); `Canon.md` (Metrics) | Bands, tells, example deltas, rough totals, no knife-edges | Owner's vault |
| Vault `endings/Endings Matrix.md`; `narrative/The Climax.md`; `narrative/Narrative Architecture.md` (Chapter plan) | Night reads, costs, selector; chapter, day and POV per row | Owner's vault |

## Acceptance Criteria

Tests live in `Source/LastSeenWell/Private/Tests/HiddenMetricBands/`, with
fixtures injected. Criteria 2, 7 and 13 load the shipped files.

1. **[Auto] Rules 1, 13**: **GIVEN** the Game State key table and the budget
   **WHEN** validated **THEN** Hidden Metric Bands writes no key, and every FMS row
   is tagged F or M.
2. **[Auto] Rules 2, 5**: **GIVEN** the shipped Bands data and budget **WHEN**
   loaded **THEN** names, edges and starts equal Rule 2's table, and rows P1–P6,
   F1–F13, C1–C9, R1–R9 and J1–J5 carry Rule 5's options, each with a Source.
3. **[Auto] Rule 3**: **GIVEN** FMS edges 0/30/45 **WHEN** validated **THEN** it
   fails on `MinEdgeGap`.
   - **AND GIVEN** CD edge 25 with start 15, **THEN** it fails on
     `StartClearance`.
   - **AND GIVEN** RS Julian at 72 against edge 70, **THEN** it passes.
4. **[Auto] Rule 4**: **GIVEN** a choice with consequence `Add metric.PTL 5`
   **WHEN** validated **THEN** exactly one error names it.
   - **AND GIVEN** `Budget.P4.Keep`, **THEN** it adds 10.
5. **[Auto] Rules 6, 14**: **GIVEN** the budget **WHEN** validated **THEN** no row
   is on Day 29 or in Chapter 21 or later, and no single act's delta exceeds
   MinWidth.
   - **AND GIVEN** a run entering Chapter 21, **THEN** `run.BandsFixed` is true
     before any Chapter 21 band read.
6. **[Auto] Rule 8** (provisional on the night's owner): **GIVEN** fixed PTL
   Wanted, FMS Steady, CD Loyal and Maya Broken, with Trusted set **WHEN** the
   switch options are built **THEN** RESTORE, ABSOLUTE and step back are offered,
   KEEL is greyed *build incomplete*, and the wipe is absent.
   - **AND** for fixed acts, changing only the bands never changes the selected
     ending.
7. **[Auto] Rule 7**: **GIVEN** the shipped budget **WHEN** Formulas 2 and 3 run
   **THEN** every non-exempt metric is Reachable and every non-exempt archetype
   passes.
8. **[Auto] Rule 9**: **GIVEN** FMS 32 with Trusted **WHEN** the Day 13 alert is
   raised and a −5 then lands **THEN** `state.Terminal.Day13` stays Covered.
   - **AND GIVEN** PTL 28 → 43 during a Rhea chapter, **THEN** the docks stay dark
     until her next chapter.
9. **[Auto] + [Manual] Rule 10**: **GIVEN** every shipping string table **WHEN** it
   is scanned **THEN** none contains "PTL", "FMS", "Threat Level", "Corporate
   Defiance" or "Resonance".
   - **[Manual] GIVEN** FMS Frayed when Chapter 13 starts **WHEN** the 07:40 Play
     beat starts **THEN** the mug is full and cold in frame, and no number, bar or
     band label is on screen. A screenshot is retained in
     `production/qa/evidence/`.
10. **[Manual] Rule 11**: **GIVEN** FMS rising from 25 to 30 in Chapter 19 after
    its first beat **WHEN** Chapter 21 reaches 21:30 **THEN** Rhea's phone shows
    Strained notices before 22:40. A screenshot is retained.
11. **[Auto] Rule 12**: **GIVEN** all crossing rows, option conditions and selector
    clauses **WHEN** they are scanned **THEN** none reads `band.RS.Julian`.
12. **[Auto] Formula 1**: **GIVEN** the shipped budget **WHEN** BandReach runs
    **THEN** the reach at the fix is PTL 0–80, FMS 0–70, CD 0–88, Maya 0–100 and
    Julian 47–100, and each chapter prefix matches the table.
    - **AND** through Chapter 5, PTL is only Quiet, FMS only Strained and CD only
      Loyal.
13. **[Auto] Formula 2**: **GIVEN** the budget without F8, F10 and F13 **WHEN** it
    is checked **THEN** FMS is false, with MaxReach 35 < 70.
    - **AND GIVEN** an added PTL row {0, +35}, **THEN** PTL is false, with MaxGap
      35 > 30.
14. **[Auto] Formula 3**: **GIVEN** the archetype fixture **WHEN** each archetype
    runs **THEN** its final value and band match the table, and every non-exempt
    archetype is at least 5 from an edge.

## Open Questions

| # | Question | Owner | Resolve by |
|---|---|---|---|
| 1 | **MAJOR — confirmed 2026-11-08 (user accepted the pick):** this system stays at Alpha. Through Chapter 5, PTL, FMS and CD cannot cross an edge, so Rules A–C read constant bands in the VS. The VS builds their wiring on placeholder data, tests variation with dev presets, and its concept row should read "Rules A–C wiring" (answers Game State Open Question 7). Alternative: pull this system into the VS with larger Act I deltas, which breaks Canon's. | User + producer | Before VS planning |
| 2 | **MAJOR — confirmed 2026-11-08 (user accepted the pick):** the ending selector does not belong here. Recommended: a new Alpha Feature system, *Return Night*, owning Chapter 21's chain, the switch options (Rule 8) and the selector (D54); a selector beside the bands invites the coupling D51 forbids. Alternatives: Chapter & Scene Flow, or Dialogue & Choices. Answers Game State Open Question 5. | producer + game-designer | Before Alpha planning |
| 3 | **MAJOR — confirmed 2026-11-08 (user accepted the pick):** add the proposed rows F8, F10 and F13 (+35 of steadying choices) and R4, R6, R7 and R9 (four more Maya triggers, two of them core), because the vault's examples fail Formula 2 (FMS tops out at 35, Maya at 78). Alternative: cut FMS's fixed costs (F2, F3, F7) instead; fewer new moments, but a softer squeeze in Act II. | User + narrative-director | Alpha chapter breakdown |
| 4 | **MAJOR — confirmed 2026-11-08 (user accepted the pick):** the Metric Budget is the only home of deltas, and content names rows. Alternative: literal numbers in content, collected by a validator. This system then stays a leaf, but a playtest retune touches every chapter. | User + lead-programmer | First Alpha content |
| 5 | FMS stays one bar with F and M tags (Canon; vault Open Question 16; Game State Open Question 8). Confirm. | User (creative) | Before Alpha |
| 6 | Conflict: Game State Rule 10 has Chapter & Scene Flow request FixBands, but Chapter & Scene Flow's Rule 11 says this system watches `flow.beat` and fixes. This GDD follows Game State; amend Chapter & Scene Flow. | Chapter & Scene Flow author | Its `/design-review` |
| 7 | Conflict: Game State's StartValue safe range ("≥ 10 from every edge") fails for RS Julian (72 against 70). Canon lists four starts only. Exempt RS Julian. | Game State author | Its `/design-review` |
| 8 | CD's 30 edge has no tell. Proposed: Vance's grammar and inbox. Should the dry-run view also show the wipe's absence before 22:45? | narrative-director + game-designer | Alpha Chapter 15 |
| 9 | A careful thief ends Strained (55): Theft costs Steady, not access; the vault's "usually Frayed" holds for a mixed run (25). Confirm. All numbers are placeholders; the archetype fixture is the paper playtest's baseline. | User + systems-designer | Paper playtest |
| 10 | The budget's format and how validation runs in the editor and in CI → becomes an ADR. **NOT SOURCEABLE** — data-table and editor-validation APIs are not covered by `docs/engine-reference/unreal/`. | lead-programmer → technical-director | First Alpha content |
| 11 | Add the missing index edges (Dependencies). | producer | Next index update |
| 12 | Resonance Triggers is not yet designed. Confirm one Maya trigger in each Rhea chapter (eight, four of them core) and Julian's J1–J5. Which state keys count as "loud" for P2 and P6? | Resonance Triggers author + narrative-director | Their GDD; Alpha chapter breakdown |
