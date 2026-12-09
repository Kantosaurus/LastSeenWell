---
tags:
  - worldbuilding
  - gameplan
  - hub
type: hub
---
# Last Seen Well

[[Canon]] · [[Story]] · [[Open Questions]] · [[Revisions]] · [[Narrative Architecture]] · [[Endings Matrix]] · [[Resonance GDD v0|Source GDD]]

The game design document for ***Last Seen Well***, formerly *Project: Resonance*, expanded from [[Resonance GDD v0]] (25 Sep 2026). A concept that may feed the [[07_Final_Project|final project]].

| | |
|---|---|
| Working title | ***Last Seen Well***, formerly *Project: Resonance* **(GDD break**, D20, D50**)**: the PRF box, the time of the mother's last message, and what Aegis sells |
| Genre | Interactive Narrative / Cinematic Adventure **[GDD]** |
| Platform | PC, Console **[GDD]** |
| Core pillars | Intertwined Fates · High-Stakes Moral Grayness · Meaningful Player Agency **[GDD]** |
| Playable characters | 🤖 [[Julian]] "The Echo" · 🚑 [[Rhea]] "The Keeper" · 🧪 [[Dr Ethan Vance]] "The Architect" **[GDD]** |
| Setting | [[Jacinto]], late 2040s, in the Seventh Month *(proposed)* |
| Span | 30 days: the Seventh Month, and the life of Julian's last dose of stabiliser *(proposed)* |
| Length | Twenty-two chapters and a prologue, about seven hours; roughly Rhea 40%, Julian 35%, Vance 25% *(proposed)* |
| Status | v0 expanded, then [[Revisions\|Revision 1]] (25 Sep 2026), Revision 2 and Revision 3 (13 Oct 2026). Revision 3 is approved, with D23, D39 and D43 rejected and reconciled by D50–D58. GDD facts are marked **[GDD]**; inventions are *(proposed)* |

## Executive summary

From the GDD: a multi-perspective branching narrative where player choices directly shape the definition of life, grief and personhood. Three storylines run at the same time, cross paths constantly, and change each other's direction. The GDD calls this a triptych.

Expanded:

[[Aegis Biotech]] **[GDD]** is a state-licensed continuity provider. It makes [[Echoes]]: grown bodies running a mind rebuilt from a dead person's records and from what the family told Aegis at interview, licensed to the bereaved by the month *(proposed)*. Aegis scores each Echo's Fidelity, how closely it still matches the family's version of the dead. When an Echo grows past that version, Aegis flags it, stops its stabiliser and lets the last dose run out *(proposed)*. The game follows three people through one month of that policy: the Seventh Month.

- **Julian** is an Echo. On Day 1 he is flagged, his shipments stop, and his last dose becomes a 30-day countdown. [[Leo]], the original Julian's husband, begs him to accept it **[GDD]**: he never had a day to grieve the first one. Julian feels a biological impulse to live **[GDD]**. Wren, the sacked intake interviewer who typed up Leo's interview, runs the stall that fronts for [[Bio-Hacker Network|the Chorus]] **[GDD: the bio-hacker network]**. She gets him a night job on Aegis's review floor, and on Day 16 he steals the root key **[GDD: the encryption key]**. The key can sign him a dose, but the fluid is only in Aegis's vault. The theft makes the board turn Return Night, Aegis's maintenance window on Day 29, into a restore of every Echo in Jacinto.
- **Rhea** is a paramedic. Her mother's Echo, [[Maya]], has a severe neural glitch **[GDD]** on an emergency call where the patient dies whatever Rhea does. Rhea is in crushing debt from Maya's upkeep **[GDD]**, and she is keeping a secret about the night her mother died. On Return Night she puts Maya on a clinic port and either authorises Vance's patch, the GDD's illegal manual patch **[GDD]**, or pulls the cable.
- **Vance** approves Aegis's memory purges **[GDD]** every Wednesday at 08:14 and finds that the "anomalies" are conscious **[GDD]**. Rhea's report on that call, or a row in his batch, leads him to Maya **[GDD]**. Every Sunday his mother calls him by his dead father's name. On Return Night he stands at the deletion switch **[GDD]**, ordered to restore every unit in the city.

The player controls all three in rotating chapters. A choice in one chapter changes the paths, dialogue and security in the next character's chapter ([[The Synergy Mechanic]]). The three meet on a storm night at [[Aegis Facility|the Aegis building]]. At [[The Climax]] each of them acts on the clock. The GDD's three metrics, Julian's [[Public Threat Level]], Rhea's [[Financial and Mental Stability]] and Vance's [[Corporate Defiance]], and the Echoes' [[Resonance Score]] are fixed in broad bands at 20:00 that night. They decide which options exist and what each ending costs, never which ending plays. Three choices the player can name sit on top: *The Badge*, *Clean Hands* and *The Door* *(proposed)*.

The question underneath: who decides when grief ends, and whether a copy of someone can become someone. See [[Themes]].

## The central image

Two years ago, during her stroke, Rhea's mother texted her on shift *(proposed)*:

> **Mum · 21:52**
> face feels funny… don't fuss… finish your shift, love, I'll

It stops there. Rhea read it at 22:10 between patients, replied *on a job, ring you after x*, and finished the shift. She tells everyone she never saw it. Before onboarding she deleted the chat from her mother's phone without opening it, so Aegis was given nothing of that evening. Maya rebuilt the words anyway, from Rhea's screen reflected in the night windscreen, and stops at "I'll". The player types the message as the mother in the prologue, and sees it on Rhea's phone every night at 22:00. Every ending closes on that thread, with a new message under the old one or with nothing. Details in [[Canon]].

## The convergence

The GDD's diagram, unchanged.

```
                                [ THE CONVERGENCE POINT ]
                              (The Aegis Biotech Facility)
                                           │
         ┌─────────────────────────────────┼─────────────────────────────────┐
         ▼                                 ▼                                 ▼
   【 JULIAN 】                     【 RHEA 】                       【 DR. VANCE 】
   Stealing bio-stabilizer          Desperate to save                Controls the network
   to survive.                      her glitching mother.            deletion switch.
         │                                 │                                 │
         └─────────────────────────────────┼─────────────────────────────────┘
                                           ▼
                       [ CORE VARIABLE CROSS-INFLUENCE ]
   - Julian's methods (Violent vs. Stealth) dictates Rhea's safety at the facility.
   - Rhea's medical alerts either lock down Vance's terminal or provide him a distraction.
   - Vance's firewall security choices determine if Julian can access the stabilizer code.
```

The three links form a loop. They run through Acts II and III and into the night (D52). The [[Symbiosis Tracker]] shows each one between chapters as an object that changes state, never as a bar.

| From | To | What carries over | Rule (bands in [[Canon]]) |
|---|---|---|---|
| Julian | Rhea | Violent or stealthy methods | The PTL band sets Julian's escort at 21:00 (Faizal only if Quiet and not Lethal) and what the drones do if they reach the clinic glass. Quiet (Patrol): they wait out Rhea's five-minute refusal. Noticed (Alert): the same, and her refusal is logged under her name. Wanted (Hunt): the same, and cleared for force |
| Rhea | Vance | Her medical alerts | FMS Steady gives him cover that day. Frayed locks his terminal. Strained: cover if Rhea trusted him, a lock if not. A Keel session on a locked day is caught. At 22:40 the bay 2 alert reaches him first only if she trusted him (bay 2 booked under his code, not the companion desk) and FMS is not Frayed |
| Vance | Julian | Firewall choices | The vault setting decides what Vance's 21:40 signature on row 27 does. Seeded (Keel Ready, no Patch Detected): a dose, silently. Standard: a dose, and Kessler's board lights. Hardened: no dose |

## Structure at a glance

| Section | Days | What turns |
|---|---|---|
| [[Act I - The Inciting Incident]] | 1–3 (Chapters 1–5) | Julian is flagged and his row approved at 08:14. Irene Doyle dies on Rhea's call. Julian and Maya meet at the Front |
| [[Act II - The Intersection]] | 4–14 (6–11) | Julian finds Wren and works the Night Desk. Rhea is warned and Maya barred from shift. Vance finds Maya at row 19 and opens a file called *Keel* |
| [[The Tipping Point]] | 15–16 (12–13) | Vance leaves his badge or takes it home. Julian steals the key. Rhea trusts Vance or hides Maya |
| [[Act III - The Convergence]] | 16–28 (14–20) | The Notice makes Return Night a city-wide restore. Julian gives the key to Vance. Rhea tells Claire. Maya writes her own PRF |
| [[The Climax]] | 29, 20:00–23:05 (21) | Return Night: up to nine acted choices on the clock, and the switch at 23:00 |
| Endings | 30 onwards (22) | One epilogue for each of the five endings |

Chapter order and pacing: [[Narrative Architecture]]. The treatment, chapter by chapter: [[Story]].

## Endings

Five endings, never named or ranked on screen. An ordered selector reads the acted choices on Day 29 and the flags; the bands set what each ending costs (D54).

| Ending | How it is reached | Source | Rhea's phone, last shot *(proposed)* |
|---|---|---|---|
| 🌟 [[The Golden Path]] | Vance releases KEEL through Maya; Julian did not sit | Written in the GDD | 07:12, from Maya's number: *Kettle's on.* She types *Home.*; the chat list shows *Read 07:41* above *Mum · on a job, ring you after x · Delivered* |
| 🍂 [[The Melancholic Ending]] | Julian sits in the cradle by consent; Vance runs the Targeted wipe or releases KEEL | Written in the GDD | Wipe: nothing new under *Mum*; Maya said the rest to Julian. KEEL: *Still with Leo.*, from Maya's number at 00:40 |
| 🖤 [[The Tragic Ending]] | ABSOLUTE, chosen by Vance or run by Kessler's override when he steps back | Written in the GDD | She types *I read it at ten past ten.* under her old reply. *Delivered.* The drawer phone lights, and goes dark |
| [[Radical Uprising]] | Julian left Wren's relay; Maya is staged; Vance does not release KEEL, so the Chorus pushes it raw | Diagram leaf only. Expanded here | Day 33, 07:40, from Maya's number, in her own words: "You can stop pouring it away." |
| [[The Compliant Reset]] | RESTORE | Diagram leaf ("Rhea resets Maya / Vance corporate slave"). Expanded here | Nothing new. The restored Maya asks what Rhea is reading: "Nothing, Mum." |

The GDD's diagram shows four leaves and its text writes three endings. The vault keeps five (D39 rejected). The selector, the costs and the full grid of the night are in [[Canon]], [[Story]] and [[Endings Matrix]].

## Map of content

**Root**
- [[Project Resonance]]: this page.
- [[Story]]: the Revision 3 treatment, chapter by chapter.
- [[World]]: the world hub, starting from the town.
- [[Jacinto]]: the town. The owner's note.
- [[Canon]]: the rules every note obeys. Read it before inventing anything.
- [[Revisions]]: what each approved revision changed, why, and which notes it touched.
- [[Open Questions]]: contradictions in the GDD, decisions pending, next steps.
- [[Resonance GDD v0]]: the original GDD, verbatim.
- [[Narrative Research]]: the research Revision 3 was built from.

**narrative/**
- [[Narrative Architecture]]: the triptych, chapter rotation, the full beat matrix, pacing.
- [[Act I - The Inciting Incident]]: Days 1–3. The prologue, the letter, the Doyle call, the batch at 08:14.
- [[Act II - The Intersection]]: Days 4–14. Wren and the Chorus, the Night Desk, the wake, row 19.
- [[The Tipping Point]]: Days 15–16. The badge, the key heist, *The Door*.
- [[Act III - The Convergence]]: Days 16–28. The Notice, St Anne's, the mediation room, the platform, Maya's PRF.
- [[The Climax]]: Return Night. The chain on the clock, the switch and the selector.

**characters/**
- [[Julian]] 🤖: the Echo who wants to live.
- [[Rhea]] 🚑: the paramedic keeping her mother's Echo alive, and her mother's last message.
- [[Dr Ethan Vance]] 🧪: the architect of the Echoes, of Fidelity, of the switch and of Keel.
- [[Maya]]: the Echo of Rhea's mother. Not playable.
- [[Leo]]: the original Julian's husband, and Julian's licensee. Not playable.
- [[Dana Kessler]]: Executive Security's duty officer. Row six is her father.
- [[Claire Doyle]]: Irene's daughter, the first person in the game who refuses an Echo.

**world/**
- [[Echoes]]: what an Echo is. Body, mind, stabiliser, firmware, glitches, the one clock.
- [[Aegis Biotech]]: the continuity provider, its licence model, the Farewell Session, Return Night and Executive Security.
- [[Aegis Facility]]: the Aegis building, the Front, the Floor and Returns, zone by zone.
- [[Bio-Hacker Network]]: the Chorus, Wren's stall and the relay.
- [[Themes]]: life, grief, personhood, moral greyness, the pillars and the course readings.

**mechanics/**
- [[The Synergy Mechanic]]: Rules A–C, one character's actions changing the others' options.
- [[Symbiosis Tracker]] ⏱️: the chapter-select map of those changes, shown as objects.
- [[Resonance Triggers]] 🧠: *Keep* or *Calibrate*, on Aegis's own prompts. *Calibrate* deletes the fragment from the live lattice.
- [[Public Threat Level]]: Julian's metric.
- [[Financial and Mental Stability]]: Rhea's metric.
- [[Corporate Defiance]]: Vance's metric.
- [[Resonance Score]]: the Echo score, read through tells and never shown. Aegis measures its inverse, Fidelity.

"Resonance", the Resonance Score and Resonance Triggers are designer vocabulary (D50). On screen the words are Fidelity, *Keep*, *Calibrate* and, after a plain Notice, *Delete*.

**endings/**
- [[Endings Matrix]]: every ending, its selector row, the flags it reads and what it costs.
- [[The Golden Path]] 🌟
- [[The Melancholic Ending]] 🍂
- [[The Tragic Ending]] 🖤
- [[Radical Uprising]]
- [[The Compliant Reset]]

**design/**
- [[Scene - Rhea Meets Vance]]: *The Door*, Day 16, 07:40.
- [[Scene - The Doyle Call]]: Day 2, 23:30. Irene Doyle's death and Maya's glitch.
- [[Julian Hacking Puzzles|The Night Desk]]: Julian's review job, the heist by badge or by force, Wren's rig, and the prototype slice.

## How to read this vault

Start here, then [[Canon]] for the rules, [[Story]] for the treatment and [[Narrative Architecture]] for the order of play. Anything marked *(proposed)* is an expansion the owner can overturn, and every open decision is listed in [[Open Questions]]. What changed, and why, is in [[Revisions]].

## Final project

The [[07_Final_Project|final project brief]] asks for one focused idea, prototyped, not a finished product. It is due Friday 11 December 2026, 18:00. A PC and console cinematic adventure is far bigger than that.

The chosen slice is ***The Night Desk*** (D49), designed in [[Julian Hacking Puzzles|The Night Desk]]: one shift for reviewer 0412, from 22:00 on Day 9 to the batch at 08:14 on Day 10, and one screen at 07:40 on Day 11 with two mugs or one. About twenty minutes in Twine or plain HTML, made of text, three audio clips and a stamp. The player stamps the evidence, then approves what it built.

- Deliverables: the build; a 2–3 minute capture ending on the hold; the poster as the Notice itself (A4 or A3: the brief is inconsistent, so confirm); the flag letter, the Notice and Maya's PRF.
- Schedule: slice script in the owner's own words by 2 Nov, clear of the mid-term on 5 Nov; build by 19 Nov; playtest with three people in late November; poster file by 3 Dec; submit by Fri 11 Dec, 18:00.

[[Scene - Rhea Meets Vance]], as a branching text dialogue, is the fallback *(proposed)*. [[Themes]] runs the concept against the course's tests.

## Related

- [[Canon]]
- [[Story]]
- [[Revisions]]
- [[Open Questions]]
- [[Narrative Architecture]]
- [[Endings Matrix]]
- [[World]]
- [[Themes]]
- [[Narrative Research]]
- [[Resonance GDD v0]]
