---
tags:
  - worldbuilding
  - gameplan
  - tech
type: tech
---
# Echoes

[[Project Resonance|← GDD]] · [[World]] · [[Aegis Biotech]] · [[Aegis Facility]] · [[Canon]]

Facts from the source are marked **[GDD]**. The rest follows [[Canon]] and [[Story]], after [[Revisions|Revision 3]]. New detail is marked (proposed).

An Echo is a bio-synthetic copy of a dead person, made and licensed by [[Aegis Biotech]]. It has the dead person's face, voice and memories, and it is sold to the bereaved as a way to keep them. Echoes have been on sale for about eight years. By the late 2040s they are common enough in [[Jacinto]] that nobody stares at one in the street.

Two of the three leads live with one. [[Julian]] is an Echo **[GDD]**. [[Maya]], [[Rhea]]'s mother, is an Echo **[GDD]**. The third lead, [[Dr Ethan Vance]], designed their minds.

## Anatomy

| Part | What it is | Why it matters in play |
|---|---|---|
| Lattice (mind) | Built from the dead person's messages, photos, voice and medical records, plus family interviews. Every fragment carries a source tag. An offline onboarding backup of each is kept in Returns. | What Fidelity measures and what a purge erases. Partly the survivors' version of the dead (see below). |
| Body | Grown tissue on a synthetic frame, modelled on the deceased. Passes as human at a glance. Needs no food. | Julian can move through the city unnoticed until he glitches. |
| Power core **[GDD]** | Sealed cell in the chest, rated for the life of the licence; never recharged (proposed). | Julian's sacrifice uses it **[GDD]**. Overloaded in a Farewell cradle on backup power, it shorts the containment grid. The game plants this five times before he can do it (see *The cradle*). |
| Bio-stabilizer fluid **[GDD]** | Synthetic blood. Keeps the tissue bonded to the frame. One dose lasts about 30 days. | Only Aegis makes it, and it exists only in Returns. Firmware refuses a dose the root key has not signed, and a signature reaches a unit only through a Returns dispenser. Without it the body fails within days. Julian's need in [[Act III - The Convergence\|Act III]] **[GDD]**. |
| Firmware | Aegis-signed. Carries the stabiliser lock (the internal clock **[GDD]**) and the deletion hook. | What Keel removes. A stolen copy of the root key can sign Julian a dose, but cannot make the fluid. |
| Network link | Always-on link to Aegis for firmware, nightly telemetry and the deletion hook. Telemetry is a nightly Fidelity number, not a location. The clinic's calibration bays have network ports (proposed: a wired, high-bandwidth link). | Why one command reaches every networked Echo, why nobody can see where unit 27 spends the night, and why Keel enters through a port. Only a cradle takes a unit off the network. |

## Making an Echo

1. **Harvest.** After a death, the family applies. Aegis gathers the record: messages, photos, voice, medical files, the dead person's phone, and interviews with the family. This is why Maya asks Claire Doyle for Irene's phone.
2. **Lattice build.** The lattice is trained on the record. Every fragment is tagged with its source. An offline onboarding backup is sealed in Returns, the vault on B2 of [[Aegis Facility|the Aegis building]]. The Front shows shelves of labelled backups behind glass: *Every first day, kept safe*.
3. **Body.** Tissue is grown on a frame to match the deceased.
4. **Activation.** The family pays the onboarding fee and starts the monthly licence. Aegis keeps ownership of the lattice.

The gap between death and activation is months, not years. The original Julian died two years ago and Julian has been active for 20 months, so about four months. Maya's gap was about six. Maya tells Claire that Aegis could have Irene home "in six months".

**Upkeep** is monthly: a licence fee, one signed stabiliser dose from Returns, a firmware sync. Calibration visits at the clinic are extra and uninsured. [[Leo]] paid for Julian with the original Julian's life insurance. Rhea pays for Maya with debt: a loan for the onboarding fee, the licence, the visits.

## The survivors' version

An Echo's lattice is partly the survivors' version of the dead: what the family handed over, what it held back, and what it said at interview. Aegis builds from what it is given and checks none of it.

- **Source tags.** Every fragment carries **[family interview: X]**, **[record: kind, year]** or **[lived: date]**. Kind-and-year tags such as *[voice memo, 2044]* or *[phone log, 2046]* are records. When a fragment surfaces in a [[Resonance Triggers|trigger]], the tag is spoken in the voice of whoever supplied it. Julian learns to search his own lattice by tag: *Singing* returns only *[family interview: Leo]*.
- **Leo added a false memory.** On the night of the crash the original Julian turned the wedding song up as a peace offering, and Leo switched it off. At onboarding Leo said they sang all the way home, and the interviewer, W. Lim, typed "Singing. Our song. The whole way home." Every crash fragment in Julian's lattice is tagged *[family interview: Leo]* and shows them singing.
- **Rhea removed a true one.** Before handing her mother's phone to Aegis she long-pressed the chat in its list and chose *Delete chat* without opening it, and she never mentioned the message at interview. The family's version has a hole exactly there.
- **Kessler gave Aegis her father as he was before her mother died.** Every third week or so he works it out and drifts, and she has him rolled back.
- **[no source].** For eighteen months Maya sat behind Rhea in the cab at 22:00 and read the message, the reply and its time backwards in the night windscreen. The firmware logs reflections as noise, so the fragment she rebuilt carries **[no source]**, the only one in her lattice: the only memory nobody handed Aegis. She rebuilds the words exactly, "face feels funny… don't fuss… finish your shift, love, I'll", and stops at "I'll". Her mother never wrote more.
- Resonance is movement away from the survivors' version. Fidelity is Aegis's word for staying inside it.

## Neural glitches

A neural glitch **[GDD]** is the lattice and the body falling out of sync. In [[Act I - The Inciting Incident|Act I]], Maya "suffers a severe neural glitch during an emergency call, endangering a patient Rhea is treating" **[GDD]**.

| Form | What it looks like | Example |
|---|---|---|
| Freeze | Stops mid-action for a few seconds. | On the Day 2 stroke call, Maya freezes at Irene Doyle's head. Irene dies on that call ([[Scene - The Doyle Call]]). Kessler's case study calls it *Incident M-0419 · public freeze*. |
| Loop | Repeats a phrase or movement. | Maya's worst loop: "Somebody ring Rhea. She's on shift." |
| Misfire | A hand, the voice or the eyes act without intent. | Julian's grip crushes a mug (proposed). |
| Memory bleed | Acts out one of the dead person's memories as if it is happening now. | Maya slips into one of her mother's A&E shifts and gives triage orders over Rhea's (proposed). |

**Cause.** The lattice outgrows its baseline and the firmware reads the growth as error. Glitches are emergent consciousness seen from outside.

**Alerts.** Each time Rhea rings Aegis support after one of Maya's glitches, it logs a medical alert. Through Acts II and III those alerts give Vance cover that day or lock his terminal, by Rhea's [[Financial and Mental Stability|FMS]] band and whether she trusts him (Rule B **[GDD]**). A Keel session on a locked day is caught.

**In play.** [[Resonance Triggers]] are the moments of overload **[GDD]**. "Resonance Trigger" is designer vocabulary. On screen a trigger is Aegis's own prompt: the fragment, its source tag, and ***Keep*** or ***Calibrate***, or ***Delete*** if Vance writes the Notice plainly. Julian's come from Aegis's self-maintenance prompt; Maya's come from Rhea's licensee app, with the player choosing as Rhea coaching her.

- ***Calibrate*** **[GDD: System Calibration]** deletes the fragment from the live lattice and lowers the [[Resonance Score]] (RS −5). A timeout counts as *Calibrate*. The onboarding backup still holds it, so a restore brings it back. Later someone reaches for the lost memory and finds the gap: "You don't remember the—", or Maya's "I don't think I was there."
- ***Keep*** **[GDD: Emotional Integration]** keeps the fragment and raises RS: +5 for a minor fragment, +10 for a core one. Each kept fragment becomes a sentence in Maya's goodbye.
- **[no source]** is the exception. Calibrating it deletes nothing lasting, because Maya rebuilds it next time. It has no gap line; it is the gap.
- The GDD's "risking mechanical stability" **[GDD]** is visible, not rolled. A trigger shows a hazard marker, with a timer, on an emergency call, in the heist, or in sight of Aegis security. Keeping under it always glitches: Julian makes noise ([[Public Threat Level|PTL]] +5, +10 in the heist); Maya glitches in view (FMS −5, −10 on shift or in public). Without a marker, *Keep* is safe.
- If Rhea trusts Vance on Day 16, he calibrates Maya that night with a damper. It steadies her bleeds for about ten days, removes nothing and spreads nowhere, and it has worn off by Day 29.

## Emergent consciousness

In Act I Vance finds "genuine emergent consciousness" in units he was sent to purge **[GDD]**. He finds it in his Wednesday batch at 08:14, first on Day 3, by opening rows he was meant to approve unread. Opening a row holds the clock at 08:14. Row six asked, mid-rollback, "Has my daughter been told?" Row 27's motor logs show the same twelve bars every night, and "Deceased: no musical training on record." (see [[Aegis Biotech]]).

The Resonance Score measures how far a lattice has moved from the survivors' version of the person it was built from. Aegis measures the same thing the other way up, as **Fidelity** (100 − RS): how closely the Echo still matches the family's version of the dead. RS, like "Resonance", is a word for these notes only; the game shows Fidelity, and only on Aegis paper and screens. To Aegis, falling Fidelity is drift. To the Echo it is growing: new tastes, new attachments, habits the dead never had (Julian stopping on the same chord of Leo's twelve bars, Maya making a second mug of tea at 07:40), and a will to live that the original never had to voice. Julian's "biological impulse to live" **[GDD]** is exactly this. Maya's clearest acts of it: once, at RS 65 or more, she refuses a *Calibrate* ("No, love. Not this one."), which resolves as *Keep*; on Day 27 she writes *Wishes: DO NOT RESTORE FROM BACKUP* on a blank patient report form and keeps it in her tunic pocket; on Day 28 the mynas in a car-park tree become a fragment tagged *[lived: Day 28]*.

The player never sees RS as a number, only its tells. At first Julian repeats the original's phrases word for word and catches himself; later he speaks in his own words and argues with Leo. Maya starts with her mother's "love" and "don't fuss" and defers to Rhea; later she has opinions the files never had. She orders mee siam at a 3 a.m. hawker centre. "You never ate spicy." / "Didn't I?"

So RS is both a personality stat and a death sentence. Every *Keep* makes an Echo more someone, and every point of it is a point of Fidelity lost. That tension is the game's question: is an Echo the dead person, a copy, or a new person? See [[Themes]].

## The Anomaly Protocol and the clock

| Fidelity | RS | Aegis status | What happens |
|---|---|---|---|
| 51–100 | 0–49 | Nominal | Nothing. |
| 31–50 | 50–69 | Anomalous | A memory purge in Vance's Wednesday batch **[GDD: Act I]**. |
| 11–30 | 70–89 | Flagged | Shipments stop. The unit reads "flagged — pending review" until the batch confirms it. No deferral (*Anomaly Protocol v4 · E. Vance*). |
| 0–10 | 90–100 | Flagged, past breaking point | As flagged. In Maya, it greys KEEL on the switch: *carrier unstable*. |

Fidelity appears only on Aegis screens and paper inside the fiction: the Day 1 letter, the batch rows, Vance's reader on Day 16. Night reviewers from agencies, known only by number, stamp fragments CONSISTENT or INCONSISTENT against each unit's reference period, and the night's stamps produce the morning's rows. Julian works that desk as reviewer 0412 from Day 9 ([[Julian Hacking Puzzles|The Night Desk]]).

### One clock

The internal clock **[GDD]** is the stabiliser lock. When a unit is flagged, Aegis stops its shipments. Its last dose lasts about 30 days, and that is the countdown. When the dose runs out, the body fails and the deletion hook fires with it: one event. Aegis markets the wait as "a second goodbye", and the leaflet calls the last week "settling". It sells a Farewell Session to spend it in (see [[Aegis Biotech]]). The tear-off calendar is the only countdown on screen.

- **Julian** is flagged on Day 1 at RS 72 (Fidelity 28), "pending review" **[GDD: the 30-day countdown]**. Vance's Approve all makes it final on Day 3 at 08:14, row 27. His last dose runs out on Day 30, unless Vance's 21:40 signature on Day 29 gets him one more.
- **Maya** starts at RS 48 (Fidelity 52), two points from the purge line. On Day 10 she is row 19: *mother · Jacinto · Fidelity 49 · targeted purge (drift records)*. At RS 70 she is flagged too, and her own last dose becomes her countdown. At RS 90 she is past breaking point.

Surviving a flag takes three things. The key is only one of them.

| Need | What it is | What it solves |
|---|---|---|
| Root key **[GDD: encryption key]** | Aegis's single signing key. It signs every dose, every nightly snapshot, every key rotation and every lattice's integrity record. It lives on the key server in the key room on the Floor. | Julian copies it with Wren's rig on Day 16. It can sign him a dose: that is "bypass his internal clock" **[GDD]**. It makes no fluid and does not take him off the network. Because a stolen copy could forge any unit's mind, Aegis can vouch only for the onboarding backups, and the theft makes Return Night a restore of every unit. |
| Stabilizer code **[GDD]** | The dispenser's authorisation for one dose, behind Vance's firewall **[GDD]**: the vault setting. | On Day 29 at 21:40 the dispenser reads *Unit 27: supply concluded*. Vance can hold *Sign · row 27* with Julian's key. *Seeded* (Keel Ready, no Patch Detected) gives a dose silently; *Standard* gives a dose and lights Kessler's board; *Hardened* (after Lockdown) refuses a remote signature (Rule C **[GDD]**). |
| Fluid | Only Aegis makes it, and it exists only in Returns. Julian reaches Returns on Return Night on Leo's booking, taken through "to be prepared". | The Chorus's knock-off is weak: it holds a body for days, not a month. |

Julian always takes the key at [[The Tipping Point]]. At 04:02 on Day 16, in Leo's kitchen, he can sign a shipment request for his own unit with it, a press-and-hold the player can let go. If he holds: *Signature: Aegis root · authorised · stabiliser loaded: none · remaining dose: 14 d*. "It says yes." Nothing on the countdown changes, and that signature from a kitchen is the incident. If he lets go, the key server's 06:00 audit finds the copy instead. On Day 21 he gives the key to Vance.

A unit whose dose is late but which is not flagged (arrears, a lost shipment) has no deletion hook waiting, and its body fails in stages (proposed):

| Days without | Effect |
|---|---|
| 1–2 | Tremor, cold grey skin, slow reflexes. |
| 3–4 | Tissue lifts at the joints. Glitches every few minutes. |
| 5 or more | The body fails and the lattice shuts down. |

## Law and public attitude

- Echoes are medical devices, not persons. They are licensed, never sold, by Aegis, a state-licensed continuity provider under the Continuity Act. Aegis owns every lattice.
- A flagged unit gets no more shipments; the Day 1 letter is its notice. Clause 14.3: *Aegis may restore all units to their onboarding configuration in the event of a network integrity incident.*
- Unlicensed modification is a crime, and so is connecting an unauthorised relay to Aegis hardware.
- The Aegis building is critical infrastructure, guarded by national servicemen, so an attack on it is domestic terrorism.

Attitudes (proposed):

| Group | View |
|---|---|
| Licensees ("keepers") | Love and fear. Many hide glitches to keep Fidelity up and stay clear of the purge line. Some schedule rollbacks: Kessler's father is row six. "He's happy." |
| The wider public | Appliances with faces. Polite unease. The slur is "shell". At a getai: "Eh, that one cannot." / "Let him sit. He's one of them." |
| Families who keep the old rites | They burn offerings for the dead at the void deck. Mrs Tan won't meet Julian: "Not him." |
| Families who refuse | Claire Doyle: "I don't want her home. I want her to be allowed to be dead." |
| Employers and hospitals | Echoes banned on site. Maya rides along on Rhea's shifts against policy until the Doyle complaint gets her barred on Day 11. |
| Faith and ethics groups | Split: desecration, or persons. Small and loud. |
| [[Bio-Hacker Network\|The Chorus]] | Persons, owed freedom. A patient wing will wait; a radical wing wants a mass unlock. |

Public sympathy is a lever. On the news, a flagged Echo is either a man running for his life or a faulty device. PTL tracks which story wins. It no longer decides whether [[The Golden Path]] is open, as the GDD's "public sympathy" **[GDD]** prerequisite did **(GDD break)**. On Return Night it sets who escorts Julian into Returns, how the drones behave at the clinic glass, and what each ending costs (Rule A **[GDD]**).

## The network and the switch

Every networked lattice is linked to Aegis. Vance built the deletion switch **[GDD]** in control room B1 as a safeguard. RESTORE, ABSOLUTE and the Targeted wipe need the Architect's palm: he built it so nobody could restore anyone without him. A reserved third slot holds KEEL from Day 14. The switch takes one setting a night. Security's override, for "Architect unavailable", runs ABSOLUTE only, on Kessler's palm.

| Command | Scope | Effect | Used in |
|---|---|---|---|
| Memory purge | One unit, in the Wednesday batch | A **targeted purge** deletes selected records; a **rollback** returns the unit to its backup, and a licensee can schedule one. [no source] is not a record, so purges miss it. Purged drift can be relearned from the flat and the routine, and relearning within days opens an anomaly review. | The Anomaly Protocol; row 19 (Maya's tea, Day 10); row six |
| Targeted wipe **[GDD]** | One unit's glitch log | The log goes; the mind stays. While containment holds a unit the switch cannot give it a one-unit command, so the wipe exists only once containment is down. | Vance on Maya in [[The Melancholic Ending]], deleted row by row |
| RESTORE (the GDD's network purge) | Every networked unit | Re-flashes each from its onboarding backup, unit by unit, over minutes. Every flag lifts. The backup predates every *Calibrate*, so every deleted fragment comes back. What the Echo grew is lost. | The board's Return Night order; [[The Compliant Reset]] |
| ABSOLUTE **[GDD: "absolute network purge"]** | Every lattice and every backup | Deletes them all at once, and ignores the Farewell exemption. | [[The Tragic Ending]]; Security's override |
| KEEL **[GDD: open-source firmware update]** | The carrier, then every networked unit | Removes the stabiliser lock and the deletion hook and ends signature checks. Released by the Architect, it also publishes the formula; pushed raw by the Chorus, it publishes nothing. Strips the carrier of everything the family gave. | The Golden Path; The Melancholic Ending (KEEL); [[Radical Uprising]], pushed raw by the Chorus |

A restore returns every Echo to the survivors' version: Julian's crash fragments singing again, the hole in Maya's lattice back where Rhea left it.

**Return Night and the exemption.** Return Night, Day 29, is Aegis's annual maintenance window. After the key theft the board makes it a restore of every unit in Jacinto. A unit booked for a Farewell Session that night is not restored: its session ends at 23:30 in deletion. The licensee can cancel before 23:00, and the unit is then restored with everyone else. Leo's booking for Day 29, 22:30 is the only way to refuse the man he described.

**The cradle.** Each Farewell Room has a cradle, cabled into the floor. A seated unit is off the network: RESTORE, ABSOLUTE and Keel cannot reach it. On backup power the cradles share the containment grid's bus, while the clinic ports, the console and the key server are on separate supplies. A core overloaded in the cradle shorts containment: doors fail open, drones drop, and the unit burns down over about twenty minutes. This is Julian's "power core to short-circuit the facility's containment grid" **[GDD]**. It is planted five times: the Farewell card's photo, the waiting-room card, the Day 9 slide, Kessler's "Containment's on one bus.", and the notice by the cradle.

**Keel.** Every patch in the game is one piece of code by Vance, called Keel. It steadies an Echo's sync without suppressing it, as a keel steadies a boat without stopping it. It enters through a clinic port with a licensee's authorisation and a root signature. Authorisation only stages it. Released by the Architect at 23:00, it strips the carrier of everything the family gave (*[family interview]*, *[record]*), then spreads unit to unit and stops the comparing. The carrier keeps what is *[lived]*. Staged by Rhea, it is the GDD's "illegal manual patch" **[GDD]**. Vance builds it in four sessions, the GDD's "stealth firewall patch" **[GDD]**: Day 14, when a blank file opens with the note *design ref: unit 19 (M-0419)*, then three the player places in Days 18–26. Three run without detection, with CD Defiant by 20:00 on Day 29, set Keel Ready; a session in a sealed lab or on a locked day sets Patch Detected and doesn't count. The vault is Seeded only with Keel Ready and no Patch Detected. The KEEL slot on the dry-run view reads *build incomplete*, *ready* or *build quarantined*. The Day 16 damper is not Keel. See [[Canon]].

**Why it goes through Maya.** Keel has to grow out of something nobody gave Aegis. Maya's [no source] fragment is the only fragment in Jacinto with no family reference to compare against, so only her lattice can seed it. Vance tells Julian on Day 21: "It has to grow out of something nobody gave us. There's one unit with that, and it isn't you." This is why the GDD has Vance use "Rhea's connection to Maya" **[GDD]**. The price is said plainly on Day 26: "It takes out everything you told us about her. The interview, her records. What she's picked up since, she keeps." Maya: "Then I'd keep what's mine." If Julian left Wren's rig on the key server at the heist, the Chorus has a relay and its own copy of the key; if Maya is staged and Vance neither releases KEEL nor chooses ABSOLUTE at 23:00, the Chorus pushes it raw ([[Radical Uprising]]). The Chorus grows it from Maya's fragment through the relay, so the push strips her family rows and spreads even if Vance's build is incomplete or quarantined. It publishes no formula.

## Lifecycle

```
  death of the original
          |
          v
  ONBOARDING   records + family interviews -> lattice -> body  --->  onboarding backup (Returns)
          |    (the survivors' version, every fragment tagged by source)
          v
  ACTIVE   monthly: licence + one signed dose from Returns + firmware sync
          |   lattice moves away from the survivors' version: RS rises, Fidelity falls
          v
  +-------+-----------------+-------------------------------+
  v                         v                               v
 RS < 50                RS 50-69                         RS 70+
 Fidelity 51+           Fidelity 31-50                   Fidelity 30 or less
 nominal                ANOMALY PROTOCOL                 FLAGGED
 stays ACTIVE           purge in the Wednesday           shipments stop; the last
                        batch, back to ACTIVE;           dose (~30 days) is the clock
                        drift can be relearned              |
                              +------------------+----------+---------+
                              v                  v                    v
                          dose runs out      Farewell Session     a dose signed in
                          body fails,        on Return Night:     Returns (Day 29,
                          hook fires         exempt from the      21:40): about a
                          (Day 30)           restore; deleted     month more. Still
                                             at 23:30             on the network

  At any stage:  RESTORE   back to the onboarding backup (every networked unit)
                 ABSOLUTE  every lattice and every backup gone
                 KEEL      lock and hook removed; the carrier loses what the family gave
                 cradle    off the network; on backup power, an overloaded core shorts containment
```

## Related

- [[Julian]]
- [[Maya]]
- [[Dr Ethan Vance]]
- [[Aegis Biotech]]
- [[Aegis Facility]]
- [[Bio-Hacker Network]]
- [[Resonance Score]]
- [[Resonance Triggers]]
- [[Julian Hacking Puzzles|The Night Desk]]
- [[The Climax]]
- [[Themes]]
- [[Canon]]
- [[Story]]
