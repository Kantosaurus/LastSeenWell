---
tags:
  - worldbuilding
  - gameplan
  - mechanic
type: mechanic
---
# The Synergy Mechanic

[[Project Resonance|← GDD]] · [[Symbiosis Tracker]] · [[Endings Matrix]] · [[Canon]] · [[Story]]

Key: **[GDD]** = from [[Resonance GDD v0]]. Unmarked = [[Canon]]. (proposed) = new in this note, open to change.

> Actions taken by one character directly alter the environment, safety, and options available to the others. The story does not operate in silos; it is a domino effect leading to radically different endings. **[GDD]**

This is the core system of *Last Seen Well* ([[Project Resonance]]). [[Julian]], [[Rhea]] and [[Dr Ethan Vance|Vance]] are played in separate chapters, and every chapter one of them plays leaves state behind that another inherits. The player sees the links on the [[Symbiosis Tracker]], as objects changing state. The characters mostly do not. Before Return Night they cross in person only at these points: the Front on Day 3; the pantry on Day 10; "I'm there Sundays" on Day 12; the pantry again on Day 15 (*The Badge*); Rhea's kitchen on Day 16, and the side door at 22:00 that night if she trusts him; St Anne's on Day 21; the platform on Day 23; and Day 26, when Vance tells Rhea and Maya what Keel costs. On Return Night all three are in [[Aegis Facility|the Aegis building]] on one clock.

## The domino principle

- A choice in one chapter changes what is possible in someone else's later chapter.
- The effect travels as state, not as a cutscene: a band, a keystone, a flag, or a world state such as a locked door.
- Effects stack. One loud heist pushes PTL across a band edge; on Return Night that band decides who escorts Julian and what the drones do at the clinic glass.
- Every effect shows in the world as an object: a lamp, a mug, a form on a table. Never as a number.
- Endings are picked on the night, by what the three POVs do plus the flags. The bands, fixed at 20:00 on Day 29, decide which options exist and what each ending costs, never which one plays (D51).

The three GDD rules form a loop. Each character pushes the next one round, all game and into the storm-night chain (D52):

```
          A. PTL band: Julian's escort at 21:00,
             and what the drones do at the clinic glass
   JULIAN ─────────────────────────────────────────► RHEA
     ▲                                                 │
     │ C. vault setting decides what                   │ B. medical alerts:
     │    Vance's 21:40 signature does:                │ Frayed: lock his terminal
     │    Seeded: a dose                               │ Strained: cover if Trusted,
     │    Standard: a dose, and Kessler's board        │           lock if not
     │    Hardened: no dose                            │ Steady: cover
     └────────────────────── VANCE ◄───────────────────┘
```

At [[The Tipping Point]] three more edges fire. Vance's keystone, *The Badge*, goes into Julian: it decides whether the heist is quiet or forced. The heist goes into Vance (Lockdown, if forced) and into everyone: the board turns Return Night into a restore of every unit in Jacinto. Rhea's keystone, *The Door*, goes into Vance: the damper and bay 2, or a retrieval order on his desk. Vance is pushed hardest by the other two, and he makes the last choice at [[The Climax]]. The Architect decides, but only with what the [[Echoes|Echo]] and the Keeper left him.

## What carries an effect

The GDD names three kinds of consequence for the Tracker: physical pathways, dialogue options and security levels. Underneath, these carry them:

| Carrier | What it is | Ending logic reads it? |
|---|---|---|
| Metric bands | [[Public Threat Level]] (Quiet / Noticed / Wanted), [[Financial and Mental Stability]] (Frayed / Strained / Steady), [[Corporate Defiance]] (Loyal / Wavering / Defiant), [[Resonance Score]] (Nominal / Anomalous / Flagged / Broken). Fixed at 20:00 on Day 29 | Yes, as bands: which options exist on the night, and what each ending costs. A band never picks an ending |
| Keystones | *The Badge* (Vance), *Clean Hands* (Julian), *The Door* (Rhea) | Through the flags they set: Badge, Lethal, Trusted |
| Named flags | Lethal, Trusted, Badge, Relay, Lockdown, Keel Ready, Patch Detected, Theft, Maya's Refusal, Sacrifice | Yes |
| Acted choices on Day 29 | The chain, from Vance's signature at 21:40 to the switch at 23:00 | Yes. With the flags, they pick the ending, in a fixed order (D54) |
| Chapter state | Watched, the vault setting (Seeded / Standard / Hardened), the Lean counter, Julian holding a dose, the van and Priya's flat, Leo's cancel, the Notice wording, the PRF *Persons present* entry, the 04:02 hold, Maya purged on Day 10, the Keel sessions run | No. It changes lines, objects and how an ending plays |
| World state | Drone mode, Vance's door lamp, terminal lock, the KEEL slot, who escorts Julian | Through the bands and flags above |

## Cross-influence rules

| # | Source action | Affected | Effect | Basis |
|---|---|---|---|---|
| 1 | Julian moves PTL (any chapter) | Rhea | The band sets the drones: Quiet → Patrol, Noticed → Alert, Wanted → Hunt. On Return Night it picks Julian's escort at 21:00 and what the drones do at the end of Rhea's refusal (Rule A) | [GDD] |
| 2 | *The Badge*: Vance leaves his badge (Day 15) | Julian, Vance | The quiet heist: Faizal on the stairwell, "You're early, abang." CD up. Flag Badge: Kessler at Vance's side from Day 18 (Watched). In [[The Golden Path]] she testifies to 21:40 (if he signed) and 22:40, and he is charged | Canon |
| 3 | Vance takes the badge home | Julian, Vance | The forced route: PTL +15 and flag Lockdown. Vance's lab sealed to Day 20, the vault Hardened, Keel sessions before Day 20 caught | [GDD] |
| 4 | *Clean Hands*: Julian holds Faizal past the radio (forced route) | Everyone | PTL +25 and flag Lethal: Faizal in Ward 6. A stranger escorts Julian on the night, Kessler names "the boy in Ward 6" at 23:00, and every ending carries arrests. No ending closes (D42) | Canon |
| 5 | Julian leaves Wren's rig on the key server (either route) | Rhea, Vance | Flag Relay. If Maya is staged on a port at 23:00 and Vance doesn't release KEEL, the Chorus pushes Keel raw: [[Radical Uprising]] | Canon |
| 6 | The theft, either route | Everyone | The board turns Return Night into a restore of every unit in Jacinto. The key room is sealed under Kessler's palm, batches pause, and the Notice lands on Day 17. If Julian held at 04:02 his signature is the incident; if not, the 06:00 audit is | Canon |
| 7 | Julian keeps under a hazard marker ([[Resonance Triggers]]) | Julian, then Rhea | A visible glitch: PTL +5, or +10 in the heist, which feeds rule 1 | Canon |
| 8 | Rhea's Day 2 stroke call (Maya's severe glitch **[GDD]**) | Vance, Julian | Claire's complaint (Day 4) becomes the DOYLE file, with Rhea's PRF word for word: Maya's name, "equipment fault", or a blank at *Persons present*. Vance gets Maya's name from it, or from row 19. Maya's freeze is *Incident M-0419* in the reviewers' induction pack (Day 9), and the file is on the console at 20:30 on Day 29. Irene always dies; how she dies changes the file's wording, not its existence | Canon |
| 9 | Rhea raises a medical alert while Frayed, or Strained without having trusted Vance | Vance | His terminal locks for that day, and the login screen says so. A Keel session that day is caught: Patch Detected | [GDD] |
| 10 | Rhea raises a medical alert while Steady, or Strained having trusted Vance | Vance | Cover: Security looks elsewhere that day | [GDD] |
| 11 | Rhea sells ambulance stock on Day 8 (flag Theft) | Julian, Rhea | On Day 9 the crates are in Wren's back room, seals still on, when Julian collects his lanyard. The Day 21 stock audit finds the gap, and on Day 22 four weeks off nights become a suspension | Canon |
| 12 | Vance on row 19 (Day 10): Approve all, or *Defer* | Rhea | Approve all purges Maya's drift: RS −10, one mug on Day 11, the tea relearned by Day 14, which opens an anomaly review. *Defer* (CD up) obliges a field visit within seven days. Either way Vance is at Rhea's door on Day 16 | Canon |
| 13 | *The Door*: Rhea trusts Vance (Day 16) | Vance, Maya | The damper at 22:00, at the clinic's side door, booked under his own name. Bay 2 becomes his calibration slot. Flag Trusted, CD up | [GDD: "helps patch Maya secretly"] |
| 14 | *The Door*: Rhea hides Maya | Vance, Rhea | A retrieval order lands on his desk. Sign it (CD down): a van outside her block, Maya at Priya's for two nights, FMS down, no second mug on Day 17. Stall it (CD up): Kessler logs the stall on Day 18 | [GDD: "pressured by corporate to forcefully retrieve her"] |
| 15 | Vance writes the Notice plainly (Day 16) | Rhea, Julian, Leo | From Day 17 every *Calibrate* reads *Delete*, and the Return Night Farewell queue fills: on Day 18 Rhea's booking page has no slot | Canon |
| 16 | Maya's RS reaches 70 | Rhea, Vance | Flagged: her shipments stop and her last dose becomes her countdown. At 90 (Broken) she bleeds constantly, and KEEL greys: *carrier unstable* | Canon |
| 17 | Maya keeps under a hazard marker | Rhea, then Vance | She glitches in view: FMS −5, or −10 on shift or in public; half while the damper holds (proposed). Rhea's call to Aegis support afterwards is a medical alert (rules 9 and 10) | Canon |
| 18 | Maya keeps in front of Vance (Day 16) | Vance | The Lean counter leans Trust, which adds to CD. He sees a person, not a fault | Canon |
| 19 | Vance's Keel sessions (Day 14, then three in Days 18–26) | Julian, Rhea | Three run without detection (a caught session doesn't count), with CD Defiant by 20:00 on Day 29: Keel Ready. KEEL is lit on the switch, and the vault is Seeded if there is no Patch Detected, unless Lockdown hardened it. The slot reads *build incomplete*, *ready* or *build quarantined* | [GDD: "stealth firewall patch"] |
| 20 | The vault setting (Rule C) | Julian | At 21:40 Vance holds *Sign · row 27* with the key Julian handed him on Day 21. Seeded: a dose, silently. Standard: a dose, and *ROOT SIGNATURE · B2* lights Kessler's board. Hardened: *Remote signature refused*, no dose | [GDD] |
| 21 | Leo books the Farewell Session for Day 29, 22:30 (Day 2) | Julian | The exemption: a booked unit is not restored, and its session ends at 23:30 in deletion unless Leo cancels before 23:00. It also puts Julian in a room with a cradle on the containment grid's bus | Canon |
| 22 | The 22:40 bay alert (Rule B) | Vance, Rhea | *Echo in crisis · bay 2*. Bay 2 booked under Vance's code (Trusted) and FMS not Frayed: it reaches Vance first, and he claims it or lets it go. Otherwise (bay 2 booked under the companion desk on Hide, Rhea Frayed, or let go) it reaches Kessler's board, and two drones come to the clinic glass | Canon |
| 23 | Rhea holds the door (22:42) | Julian | Only while she holds does Vance ring Julian and ask him to sit | Canon |
| 24 | Julian sits in the cradle (22:45, flag Sacrifice) | Vance, Rhea | Containment shorts, the drones drop and the doors fail open. The Targeted wipe appears if CD is Wavering or Defiant. The Golden Path closes | [GDD: the Melancholic sacrifice] |
| 25 | Rhea holds at 22:57 | Vance | Maya is staged: KEEL has a carrier. With Relay, the Chorus has something to push | Canon |

Notes on the less obvious rules:

- **Rules 9 and 10.** A "medical alert" is Rhea calling Aegis support about one of Maya's glitches. Maya's file has been on Vance's desk since the DOYLE file (or row 19), so those calls route to his team. A Frayed Rhea's call is logged as a critical incident and Security freezes his terminal pending review. A Steady Rhea's call is routine, and the Security officer walks off to handle the paperwork. A Strained Rhea is in between, and trust decides it: if she let him into her kitchen, he knows the voice on the line and claims the ticket himself. On Return Night the same rule routes the 22:40 alert (rule 22).
- **Rule 20.** The vault setting is never chosen directly. Keel Ready with no Patch Detected seeds it, Lockdown hardens it, and otherwise it is Standard. Vance signs row 27 a second time, with the key Julian brought him, and the setting decides whether the dose reaches him. A forced heist on Day 16 is the only thing that can refuse it.
- **Rule 5.** Relay is set by one act at the heist and read by one ending. Between them it shows once, in Wren's call on Day 25.
- **Rule 4.** Violence changes what an ending costs, never whether it can be reached (D42). No PTL band and no Lethal flag can close The Golden Path. FMS Frayed (Rule B routes the 22:40 alert to Security), CD below Defiant (no Keel Ready) and Maya Broken (*carrier unstable*) can remove options it needs.

## Worked example: four chapters

Start of Day 15 (values proposed): PTL 28 (Quiet), FMS 44 (Strained), CD 50 (Wavering), Maya RS 55 (Anomalous). Vance opened rows six and 27 on Day 3, deferred row 19 on Day 10, opened row 27 again on Day 12 and let 0412's swipes sit. Keel session 1 ran on Day 14. No flags yet.

**1. Vance, The Tipping Point, Day 15, 23:30.** The pantry. His badge lies on the counter between him and the temp who hums row 27's tune. "Lock up for me?" The player takes it home.
- No flag Badge. CD stays at 50.
- Tracker: Vance's badge, taken home.

**2. Julian, The Tipping Point, Day 16, 03:00.** No badge, so the heist is forced.
- PTL 28 → 43 (+15): Quiet to Noticed. The drones move from Patrol to Alert.
- Flag Lockdown: Vance's lab is sealed to Day 20, and the vault is Hardened. Julian still gets the key. He always does.
- *Clean Hands*: Faizal is in the corridor, and the player talks him down. PTL 43 → 38 (sparing Faizal). Still Noticed.
- Wren's rig reads *Relay · 60:00*. He pulls it. No Relay.
- 04:02, Leo's kitchen: he holds. *Signature: Aegis root · authorised · stabiliser loaded: none · remaining dose: 14 d.* The signature is the incident.
- Tracker: Vance's door lamp, green to red.

**3. Rhea, The Tipping Point, Day 16, 07:40.** Maya has just made two mugs. Vance at the door: "Someone signed something with my key at four this morning. I came here anyway." The [no source] fragment fires in front of him and the player keeps it (Maya RS 55 → 65, Lean +1). This is *The Door*. The player lets him in.
- Flag Trusted. That night at 22:00 he calibrates Maya at the side door; bay 2 is now his slot.
- CD 50 → 63 (the damper, +13 with the Lean at +2): Wavering to Defiant.
- FMS stays at 44, Strained, but from now on her alerts give Vance cover instead of locking him out.
- Tracker: the second mug, still poured away. Rhea's phone: a new thread, *22:00. Side door. E.*

**4. Vance, Day 16, 15:00, to Day 29, 20:00.** The board's order, and the Notice. The player writes it plainly, so from Day 17 every *Calibrate* reads *Delete*. The lab is sealed to Day 20, and the red lamp says a session there would be caught, so he waits. On Day 21 Julian gives him the key on the bench at St Anne's. He runs sessions on Days 22 and 25, on days Rhea's alerts cover him.
- CD 63 → 73 (+5 a session). Three sessions run without detection (Days 14, 22 and 25), CD Defiant: Keel Ready at 20:00 on Day 29. No Patch Detected. The KEEL slot reads *ready*.
- The vault stays Hardened: Lockdown overrides Seeded.

At 20:00 on Day 29 the bands are fixed: PTL 43 (Noticed, after Julian's collapse on Day 23), FMS 34 (Strained, after the Day 22 four weeks off nights, −10), CD 73 (Defiant), Maya RS 65 (Anomalous).

**The domino.** At 21:00 PTL is Noticed, so a Security officer Julian has never met escorts him to Returns, not Faizal. At 21:40 Vance holds *Sign · row 27* with Julian's own key, and the Hardened vault answers *Remote signature refused*. At 22:40 Rhea is Trusted and not Frayed, so the bay alert comes to Vance first, and he claims it. No drones come to the glass, Rhea never holds the door, and Vance never has to ring Julian. At 22:57 Rhea holds; at 23:00 KEEL is lit, and Vance releases it: The Golden Path. The loud night on Day 16 closed nothing. It cost Julian his month: in this Golden Path he has days, and then the Chorus's brew, days at a time (proposed). Vance is dismissed but not charged, because Kessler was never at his side. Had Rhea's FMS fallen to Frayed by 20:00, the alert would have gone to Security, the drones would have come, and at 22:45 Vance would have had to ring Julian and ask him to sit.

## Design rules for writers (proposed)

1. **Import and export.** Every chapter reads at least one effect from another character and writes at least one.
2. **Show the cause early.** An imported effect must be visible in the first scene of the receiving chapter, in-world (an alarm, a letter, a locked door), not only on the Tracker.
3. **Protect the GDD beats.** Effects change how a beat plays, never whether it happens. Julian always gets the key. Maya always glitches on the Act I call, and Irene always dies. Rhea always confesses, on Day 22 and on Day 29. The storm always comes on Day 29.
4. **No dead chapters.** Every chapter must be playable in every state. A closed route is swapped for a harder one, never for nothing.
5. **Keystones carry the weight before the night.** No other single choice before Day 29 should matter as much as *The Badge*, *Clean Hands* or *The Door*, and the player must be able to name each one. *Clean Hands* must be telegraphed before the player commits: the press-and-hold, the radio, "Abang, please."
6. **Every POV acts on the night.** A band or flag can remove an option, but the screen always shows why: Kessler's hand on the desk, drones at the glass, an empty port, a greyed slot with its reason.
7. **Characters don't know, players do.** Keep the dramatic irony. Kessler lets Vance's sessions pass and says nothing. Julian learns which vault setting he got only when the dispenser answers.
8. **Keep deltas small.** ±5 routine, ±10 major, ±15 set piece, +25 Lethal only. No single choice should cross two band edges.
9. **Name it as an object.** Every cross-effect shows on the Tracker as an object changing state, in five words or fewer ("Lab door lamp: red"). If it cannot, it is too complicated.
10. **Read state by Canon names.** Endings read bands, the ten named flags and the acted choices only: `band.PTL == Wanted`, `flag.Trusted`, `flag.Relay`, `act.switch == KEEL`. Chapter state stays inside act notes.
11. **No knife-edges.** Bands are fixed once, at 20:00 on Day 29, and never pick an ending. Every band edge the night reads must be visible in play before it is read.

## Related

- [[Symbiosis Tracker]]
- [[Canon]]
- [[Story]]
- [[The Tipping Point]]
- [[The Climax]]
- [[Resonance Triggers]]
- [[Julian Hacking Puzzles|The Night Desk]]
- [[Public Threat Level]]
- [[Financial and Mental Stability]]
- [[Corporate Defiance]]
- [[Resonance Score]]
- [[Endings Matrix]]
- [[Narrative Architecture]]
