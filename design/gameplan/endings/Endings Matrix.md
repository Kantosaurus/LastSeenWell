---
tags:
  - worldbuilding
  - gameplan
  - ending
type: ending
---
# Endings Matrix

[[Project Resonance|← GDD]] · [[The Climax]] · [[Canon]] · [[Open Questions]] · [[Revisions]]

How the game picks one of five endings on Return Night. The GDD gives the fork and three written endings **[GDD]**. [[Canon]] decides between them by what the three POVs do on the night, read through a fixed selector at 23:00, plus ten named flags (D54). The four bands, fixed at 20:00 on Day 29, decide which options exist and what each ending costs, never which one plays (D51). Numbers are placeholders until the paper playtest.

## The GDD diagram

Verbatim from [[Resonance GDD v0]]:

```
                                  [ THE CLIMAX ]
                                        │
         ┌──────────────────────────────┴──────────────────────────────┐
         ▼                                                             ▼
[ CHOICE: Vance purges servers ]                             [ CHOICE: Vance uploads open-source ]
         │                                                             │
         ├──────────────────────────────┐                              ├──────────────────────────────┐
         ▼                              ▼                              ▼                              ▼
  [ Julian dies /                [ Rhea resets Maya /           [ Radical Uprising /           [ The Golden Path /
   Leo grieves ]                  Vance corporate slave ]        Digital Wilderness ]           Synthetics Liberated ]
```

Three endings are written out in full: 🌟 Golden, 🍂 Melancholic and 🖤 Tragic. Two leaves have no text: Radical Uprising and "Rhea resets Maya". Canon keeps Vance's fork as the switch in control room B1. Its purge side is RESTORE and ABSOLUTE; its upload side is KEEL. The Targeted wipe sits beside them for the Melancholic, and Radical Uprising is the upload Vance doesn't make, pushed by the Chorus through Wren's relay.

## What decides the ending

"The final chapter evaluates three core metrics tracked throughout the game: Julian's Public Threat Level, Rhea's Financial/Mental Stability, and Vance's Corporate Defiance." **[GDD]** It still reads them, as bands, but a band never picks an ending. Endings are decided by acted choices on the night (D24) plus the flags. Ending logic reads only the ten flags, the four bands and the acted choices on Day 29. (KEEL's *no key* guard also reads the Day 21 key handover, which always happens.)

### Three keystones

| Keystone | POV | The question | Decided | Flag | On the night |
|---|---|---|---|---|---|
| ***The Badge*** **(GDD break**: replaces *The Trace*, D31**)** | [[Dr Ethan Vance\|Vance]] | Does Vance leave his badge for the temp who hums row 27's tune? | Day 15, 23:30 | Badge | Kessler at his shoulder; in The Golden Path she testifies and he is charged |
| ***Clean Hands*** | [[Julian]] | Does Julian hold the guard past the radio? | Day 16, 03:00, forced route only | Lethal (set means broken) | The escort; "the boy in Ward 6"; arrests in every ending |
| ***The Door*** **[GDD]** | [[Rhea]] | Did Rhea trust Vance, or hide [[Maya]] from him? | Day 16, 07:40 ([[Scene - Rhea Meets Vance]]) | Trusted | Where the 22:40 alert goes. The Golden Path needs it |

Each is one choice on one day, and the player can say which way it went. Nothing on Return Night undoes a keystone. None of them closes an ending by itself; purge severity set by keystones is retired (D41).

### Bands

Fixed once, at 20:00 on Day 29. Nothing in the chain moves them.

| Metric | Bands | On the night | How the player sees the edge first |
|---|---|---|---|
| [[Public Threat Level]] (PTL) | Quiet 0–29 · Noticed 30–59 · Wanted 60–100 | Julian's escort; what the drones do at the glass; Rhea's charge; emergency powers | The drones go from Patrol to Alert to Hunt. The news. Leo's car |
| [[Financial and Mental Stability]] (FMS) | Frayed 0–29 · Strained 30–59 · Steady 60–100 | At Frayed the 22:40 alert skips Vance and goes to Security | At Frayed, the second mug is left full and cold; from Day 12, Rhea is signed off sick |
| [[Corporate Defiance]] (CD) | Loyal 0–29 · Wavering 30–59 · Defiant 60–100 | Keel Ready needs Defiant. The Targeted wipe needs Wavering or Defiant | The KEEL slot on the dry-run view |
| Maya's [[Resonance Score]] (RS) | Nominal 0–49 · Anomalous 50–69 · Flagged 70–89 · Broken 90–100 | At Broken, KEEL greys: *carrier unstable* | Maya's tells. At Broken they turn to constant bleed |

Band edges on one metric are at least 20 points apart, and every edge sits at least 10 points from every start value (PTL 10, FMS 45, CD 15, Maya's RS 48). No ending turns on a single point. No PTL band and no Lethal flag can close The Golden Path (D42). FMS Frayed (Rule B routes the 22:40 alert to Security), CD below Defiant (no Keel Ready) and Maya Broken (*carrier unstable*) can remove options it needs. Julian's own RS feeds no ending.

### The ten flags

| Flag | Set when | On the night |
|---|---|---|
| Lethal | Julian holds Faizal past the radio: Ward 6, a hypoxic brain injury | Kessler's "boy in Ward 6"; arrests and charges in every ending |
| Trusted | Rhea trusts Vance at *The Door* | Bay 2 is booked under his code (on Hide, under the companion desk), so the 22:40 alert can reach him first. The Golden Path |
| Badge | Vance leaves the badge. Replaces Buried | Watched: Kessler sees the 21:40 hold, if he signs, and the 22:40 claim. Golden's cost to Vance |
| Relay | Julian leaves Wren's rig on the key server, either route. Replaces Recognised | The Chorus's push at 23:00: Radical Uprising |
| Lockdown | The forced route | The vault is Hardened: no dose at 21:40 |
| Keel Ready | Three Keel sessions run without detection (a caught one doesn't count), and CD Defiant by 20:00 on Day 29 | KEEL on the switch; the vault Seeded, if no Patch Detected |
| Patch Detected | A session in a sealed lab or on a locked day | Greys KEEL: *build quarantined*; the vault is not Seeded |
| Theft | Rhea sells ambulance stock to the Chorus on Day 8 | Rhea suspended, in every ending |
| Maya's Refusal | Maya refuses a *Calibrate*, once, at RS 65 or more | Maya's goodbye: "That one I kept myself." |
| Sacrifice | Julian sits in the cradle at 22:45, by consent | Grid down; drones drop; the Targeted wipe; closes The Golden Path |

## Return Night, in order

| Time | POV | Beat | Choice |
|---|---|---|---|
| 20:00 | Julian | The drive. Bands fixed | Stance |
| 20:30 | Vance | B1. Kessler and the Doyle file | — |
| 20:50 | — | Mains fail. "Containment's on one bus." | — |
| 21:00 | Julian | Taken through to Returns, escorted (Rule A) | — |
| 21:30 | Rhea | Maya on a port legally, in bay 2: booked under Vance's code (Trust) or under the companion desk's attended restore (Hide) | — |
| 21:40 | Vance | *Unit 27: supply concluded.* | Sign row 27 with Julian's key, or not (Rule C) |
| 22:30 | Julian, Rhea | The session begins. Maya turns her form to Rhea | — |
| 22:35 | Rhea | Maya's goodbye. It moves nothing | Confess, in one of three forms |
| 22:40 | Vance | *Echo in crisis · bay 2*. Booked under Vance's code (Trust), it reaches him first if FMS is not Frayed; booked under the companion desk (Hide), it goes to Security (Rule B) | If it reaches him: claim it, or let it go |
| 22:42 | Rhea | If drones came: "Step away from the unit." | Hold the door (five minutes), or step aside |
| 22:45 | Julian | While Rhea holds, Vance rings | Sit, or stay |
| 22:55 | Julian | If not seated: Leo's Cancel link | "Cancel it." / "Let it run." |
| 22:57 | Rhea | If Maya is on the port: *Licensee authorisation required.* | Hold, or pull the cable |
| 23:00 | Vance | The switch; the relay push, if its conditions hold | See below |
| 23:01 | — | If Vance stepped back: Kessler's override | — |

The full chain is in [[The Climax]].

### The sacrifice (22:45)

Offered only while Rhea is holding the door against the drones, so only if the alert reached Security (*Hide*, FMS Frayed, or Vance let it go). Vance rings Julian: "They're taking her off the port. I need containment down." If Julian sits, Leo sits back down because the card told him to, and Julian's core shorts containment: "his own power core to short-circuit the facility's containment grid" **[GDD]**. He burns down over twenty minutes, off the network, beside [[Leo]]. It is planted five times beforehand (D38), and Julian sits because he is asked, not after a violent break-in **(GDD break**, D40**)**. See [[The Melancholic Ending]].

### The switch (23:00)

| Option | On the switch when |
|---|---|
| **RESTORE** | Always. It is the order |
| **KEEL** | Greyed with its reason unless: Keel Ready (*build incomplete*); no Patch Detected (*build quarantined*); Vance holds Julian's key (*no key*); Maya staged by Rhea's hold at 22:57 (*no authorised carrier*, or *port empty*); Maya not Broken (*carrier unstable*) |
| **ABSOLUTE** | Always |
| **Targeted wipe** | Only after Sacrifice, and CD Wavering or Defiant |
| **Step back** | Always. Kessler's override runs ABSOLUTE at 23:01 |

### ABSOLUTE and the override

Purge severity set by keystones is retired (D41). ABSOLUTE is always on the switch: Vance chooses it, with Claire's file on the console, or steps back and Kessler's override runs it, because the override knows only one way. RESTORE is the order, and the keystones no longer turn it into ABSOLUTE.

## The selector

Applied in order; the first match plays (D54).

| # | If | Ending |
|---|---|---|
| 1 | Vance chooses ABSOLUTE | 🖤 [[The Tragic Ending]] |
| 2 | Relay; Maya staged on a port at 23:00 (Rhea held at 22:57: the drones never took her and she didn't pull the cable); and Vance does not release KEEL (RESTORE, the wipe, step back, or KEEL greyed) | [[Radical Uprising]]: the Chorus pushes Keel raw through Wren's relay with its copy of the key, seeded from Maya. It outruns the restore and lands before Kessler's 23:01 override |
| 3 | Sacrifice, and Vance chooses the Targeted wipe or KEEL | 🍂 [[The Melancholic Ending]] |
| 4 | KEEL released, no Sacrifice | 🌟 [[The Golden Path]] |
| 5 | RESTORE | [[The Compliant Reset]] |
| 6 | Step back, no relay push | Kessler's override runs ABSOLUTE: 🖤 [[The Tragic Ending]] |

- **Sacrifice variants.** The Compliant Reset, The Tragic Ending and Radical Uprising play with Julian already burning down in the cradle beside Leo. Sacrifice closes The Golden Path.

In plain words:

- **Golden.** Rhea trusted Vance and was not Frayed, Vance built Keel unseen and claimed the alert, Julian stayed out of the cradle, Rhea let Maya carry it, and Vance released it.
- **Radical Uprising.** Julian left Wren's rig, Rhea staged Maya, and Vance neither released KEEL nor deleted everyone.
- **Melancholic.** The drones came, Rhea held the door, Julian sat when Vance asked, and Vance used the dark for Maya.
- **Compliant Reset.** Vance obeyed the order, and no relay push outran it.
- **Tragic.** Vance deleted everyone, or walked away and let Kessler do it.

```mermaid
flowchart TD
    S["23:00: the switch"] --> Q1{"ABSOLUTE?"}
    Q1 -->|yes| TRA["The Tragic Ending"]
    Q1 -->|no| Q2{"Relay, Maya staged, KEEL not released?"}
    Q2 -->|yes| RAD["Radical Uprising"]
    Q2 -->|no| Q3{"Sacrifice, and the wipe or KEEL?"}
    Q3 -->|yes| MEL["The Melancholic Ending"]
    Q3 -->|no| Q4{"KEEL released?"}
    Q4 -->|yes| GOLD["The Golden Path"]
    Q4 -->|no| Q5{"RESTORE?"}
    Q5 -->|yes| RES["The Compliant Reset"]
    Q5 -->|"no: step back"| OVR["23:01: Kessler's override runs ABSOLUTE"]
    OVR --> TRA
    class MEL,RES,TRA,GOLD,RAD internal-link;
```

### Every cell of the night

Each combination gets at least one line or object. KEEL needs Rhea's hold; the Targeted wipe needs Julian in the cradle; the cradle only happens while Rhea holds the door, so a seated Julian means the drones never took Maya.

| Switch | Julian: Leo let it run | Julian: Leo cancelled | Julian: in the cradle |
|---|---|---|---|
| **KEEL** | The Golden Path. At 23:30 the session ends and nothing happens | The Golden Path. No session to end. Day 30, Leo: "I cancelled it. You told me to." | The Melancholic Ending, KEEL. Bar twelve plays under Leo's hands |
| **Targeted wipe** | Not offered: containment is up | Not offered: containment is up | The Melancholic Ending, wipe. Maya kneels by him: "Don't fuss. I'll stay." |
| **RESTORE** | The Compliant Reset. At 23:30 the lights go to room-reset, and Leo is holding someone who has stopped | The Compliant Reset. "Hi, Leo. It's me." | The Compliant Reset. Off the network, burning down beside Leo: the restore can't reach him |
| **ABSOLUTE** or step back | The Tragic Ending. He stops on the sofa at 23:00 (ABSOLUTE) or 23:01 (step back) | The Tragic Ending. He stops on the sofa at 23:00 (ABSOLUTE) or 23:01 (step back). Day 30, a mail: *Your cancellation was received at 22:55.* | The Tragic Ending. Out of the switch's reach, he burns down beside Leo, the last Echo in Jacinto |
| **Relay**, Maya staged, no KEEL or ABSOLUTE | Radical Uprising. At 23:30 the session ends and nothing happens: the push took the hook out | Radical Uprising. The restore never reaches him | Radical Uprising. Nothing the Chorus pushes reaches a seated unit; he burns down beside Leo |

| Switch | Maya: Rhea held | Maya: Rhea pulled the cable | Maya: the drones took her |
|---|---|---|---|
| **KEEL** | The carrier. Her family rows burn at 23:00 | KEEL greyed: *no authorised carrier* | KEEL greyed: *port empty* |
| **Targeted wipe** | *Authorisation lapsed.* Her glitch log goes row by row; her mind stays. With Relay, Radical Uprising instead | Her glitch log goes row by row, the cable in Rhea's hand | Can't happen: Julian sat, so the drones dropped |
| **RESTORE** | *Authorisation lapsed.* Restored whole on the port. With Relay, Radical Uprising: the push goes through her before the restore arrives | Restored on the port, Rhea's hand on the cable | Restored in Returns; handed back in the morning |
| **ABSOLUTE** or step back | Stops mid-sentence on the port. Step back with Relay: Radical Uprising | Stops mid-sentence on the port, the cable in Rhea's hand | Stops in Returns; Rhea hears it on the Returns intercom she has been ringing since the drones took her |

### Leaves to endings

| GDD leaf | Canon ending | Note |
|---|---|---|
| Julian dies / Leo grieves | [[The Melancholic Ending]] | The Targeted wipe, a one-unit command narrowed to Maya's glitch log, so it sits on the purge side (confirmed in [[Revisions\|Revision 1]]). Revision 3 adds KEEL after the sacrifice, which sits on the upload side |
| Rhea resets Maya / Vance corporate slave | [[The Compliant Reset]] | RESTORE. Vance's palm runs it; Rhea's hand is on the hold or the cable. He keeps his job and faces a bigger batch on Day 31 |
| Radical Uprising / Digital Wilderness | [[Radical Uprising]] | The upload Vance doesn't make: Wren's relay, Maya staged, KEEL not released |
| The Golden Path / Synthetics Liberated | [[The Golden Path]] | KEEL released through Maya, no Sacrifice. No new law **(GDD break)** |
| Not in the diagram | [[The Tragic Ending]] | GDD text only. ABSOLUTE, chosen or by Kessler's override, without the lethal-force prerequisite **(GDD break)** |

## The matrix

| Ending | At the switch | Needs | [[Julian]] | [[Rhea]] | [[Dr Ethan Vance\|Vance]] | [[Maya]] | [[Leo]] | [[Dana Kessler\|Kessler]] |
|---|---|---|---|---|---|---|---|---|
| 🌟 [[The Golden Path]] | KEEL released | Trusted; FMS not Frayed and the alert claimed; Keel Ready; no Patch Detected; Maya not Broken; Rhea held at 22:57; no Sacrifice. Either heist route **(GDD break)** | Lock and hook gone. A month if 21:40 dosed him, days if not. Day 30 at the columbarium gate: "Take as long as you want. I'll wait." Plays all twelve bars. Charged after Lethal | Loses her mother a second time. Back on nights; drinks her tea | Dismissed; testifies with his own Approve-all log. On the badge route, charged | Carries Keel; loses everything the family gave; calls her daughter "Rhea"; keeps what is *[lived]* | Pays the niche's renewal and goes in for the first time. Arrested at the gate after Lethal | Her father will work it out again, and nobody can put him back. Testifies on the badge route |
| [[Radical Uprising]] | RESTORE, the wipe, step back, or KEEL greyed; the Chorus pushes | Relay; Maya staged at 23:00 | On the run with Leo, unless in the cradle. A month if dosed, otherwise the Chorus's brew, days at a time. The relay traces to 0412 | Maya leaves on Day 30. Day 33, pouring a mug away | Underground: the one person in B1 who held a copy of the key | The seed. Her family rows burn with nobody watching; on Day 30 she takes her form and goes to the Chorus | On the run with Julian | Her father will work it out again, and nobody can put him back. If Vance stepped back, her palm is on the override at 23:01, and nothing answers it |
| 🍂 [[The Melancholic Ending]] | Targeted wipe or KEEL, after Sacrifice | The drones came; Rhea held the door; Julian sat; CD Wavering or Defiant (wipe) or KEEL's conditions | Sits because Vance asks; burns down over twenty minutes; dies in Leo's arms **[GDD]** | Takes Maya home **[GDD]** (wipe) | Loses his job. *KEEL*, badge route: charged if he signed at 21:40 (proposed) | *Wipe*: glitch log deleted row by row, mind intact **[GDD]**. *KEEL*: carries Keel, loses her mother-layer | Holds Julian. Bar twelve plays under his hands. *Farewell Session completed. We're sorry for your loss.* Arrested after Lethal (proposed) | *Wipe*: her father is still put back every third week. *KEEL*: he will work it out again |
| [[The Compliant Reset]] | RESTORE, no relay push | Nothing: it is the order | Cancelled: restored, "Hi, Leo. It's me." Let run: stops at 23:30. In the cradle: burning down beside Leo, out of the restore's reach | "Nothing, Mum." | Keeps his job. Day 31, 08:14, a bigger batch. No coda | Restored whole from backup; what she grew is gone | Burned the reset form on Day 28; cancels at 22:55 if Julian told him to. Arrested after Lethal (proposed) | Her father is happy |
| 🖤 [[The Tragic Ending]] | ABSOLUTE, or step back and the override | Nothing: always on the switch | Stops on the Farewell sofa at 23:00 (ABSOLUTE) or 23:01 (step back, Kessler's override); in the cradle, burns down beside Leo, the last Echo in Jacinto | Day 30, visits her mother's niche for the first time | Agnes's waiting backup goes with everyone's. Coda: "Yes, Ma. It's me." or "It's Ethan, Ma." | Stops mid-word: "Your tea's gone c—" **[GDD]** | Arrested only after Lethal **(GDD break)** | Her father is deleted with everyone else, by her palm if Vance stepped back |

### Costs, never access

| If | Then |
|---|---|
| Lethal | Julian is charged in every ending he survives; Kessler's "boy in Ward 6" at 23:00; Leo is arrested in every ending unless he is on the run with Julian (Radical Uprising), in The Golden Path at the columbarium gate on Day 30 |
| Badge | In The Golden Path, Kessler testifies to 21:40 (if he signed) and 22:40, and Vance is charged. In The Melancholic Ending's KEEL variant, if he signed at 21:40, she testifies to that and he is charged (proposed) |
| PTL Noticed or Wanted, and Rhea held the door | Her refusal was logged under her name, and she is charged in the epilogue |
| PTL Wanted | Security is granted emergency powers in every ending; if the drones came and the five minutes ran out (Rhea held, Julian stayed), Rhea's wrist was broken on the panel |
| Theft | Rhea is suspended (from Day 22) |

## Final message screen

Every ending closes on Rhea's phone. The title screen is her chat list, with her mother's thread on it:

> **Mum · 21:52**
> face feels funny… don't fuss… finish your shift, love, I'll

| Ending | Final image |
|---|---|
| 🌟 Golden | Her first night shift back. 07:12, from Maya's number: *Kettle's on.* She types *Home.* without looking, goes in, and drinks her tea. The phone stays face down. Title screen: *Maya · Home. · Read 07:41* above *Mum · on a job, ring you after x · Delivered* |
| Radical | Day 33, 07:40, her kitchen, pouring one mug away. From Maya's number: "It's Maya. I'm safe. They need a nurse out here and I want to be one. I'm not coming back yet. You can stop pouring it away." |
| 🍂 Melancholic | *Wipe*: nothing new under *Mum*; Maya said the rest to Julian: "Don't fuss. I'll stay." *KEEL*: from Maya's number at 00:40, *Still with Leo.* |
| Compliant Reset | Weeks later, 21:45, the kitchen table: a draft typed and deleted, Maya's eyes on the screen in the black window. Nothing new |
| 🖤 Tragic | Under her old reply she types *I read it at ten past ten.* *Delivered.* In the kitchen drawer the old phone lights, and goes dark |

**Vance's coda** comes before Rhea's final image in every ending except The Compliant Reset: a Sunday at St Anne's. "Francis." / "Yes, Ma. It's me." if he chose at the switch; "Francis?" / "It's Ethan, Ma." if he stepped back. In Radical Uprising he visits once more, under a false name.

The rituals pay off in four endings (Canon):

| Ending | The twelve bars | The second mug |
|---|---|---|
| 🌟 Golden | Day 30: Julian plays all twelve. There is no thirteenth | Rhea drinks hers |
| Radical | — | Day 33: Rhea makes two and is pouring one away |
| 🍂 Melancholic | Bar twelve plays once, under Leo's hands | — |
| Compliant Reset | Leo plays them and stops on the chord; the restored Julian asks, "One of your pupils'?" | — |

## Near misses

No ending turns on one point of a number the player never saw. Every flip is an act on the night, a flag, or a band edge the player could see coming.

| From | To | What flips it | When it is decided |
|---|---|---|---|
| Golden Path | Radical Uprising | With Relay and Maya staged, KEEL is greyed or Vance doesn't release it | The heist (Relay); the Keel sessions; 23:00 |
| Golden Path | Compliant Reset | KEEL greyed (*build incomplete*, *build quarantined*, *carrier unstable*, *no authorised carrier*, *port empty*), or Vance chooses RESTORE anyway | Keel sessions, Days 14–26; bands at 20:00; 22:57; 23:00 |
| Golden Path | Melancholic | Vance lets the alert go, Rhea holds, and Julian sits | 22:40; 22:45 |
| Golden Path | Tragic Ending | ABSOLUTE, or step back | 23:00 |
| Compliant Reset | Tragic Ending | ABSOLUTE instead of RESTORE, or walking away from both | Vance's last input |
| Melancholic | Tragic or Compliant Reset | Julian stays; or CD is Loyal, so there is no wipe and no KEEL; or Vance chooses RESTORE or ABSOLUTE | 22:45; the CD band; 23:00 |
| Melancholic | Radical Uprising | With Relay and Maya staged, Vance wipes instead of releasing KEEL | 23:00 |
| Radical Uprising | Any other | Julian pulled the rig; Rhea pulled the cable or stepped aside; Vance released KEEL or chose ABSOLUTE | Day 16, 03:00; 22:42; 22:57; 23:00 |

Three edges need design attention, and one is settled:

- **Same hand, two doors.** ABSOLUTE and stepping back both end in The Tragic Ending. Only the coda tells them apart: "Yes, Ma. It's me." or "It's Ethan, Ma."
- **The sacrifice that buys nothing.** With CD Loyal and no Relay, Julian can burn down for Rhea and Maya, and Vance still has only RESTORE, ABSOLUTE or step back. Keep it as the cruellest result, or let the console show the wipe's absence before 22:45? See [[Open Questions]].
- **KEEL's *no key*.** It stays as a guard (owner ruling, 13 Oct 2026), although it cannot fire while Julian always hands the key over on Day 21. The handover stays fixed.
- **What is permanent.** The three keystones, Lockdown, Relay, Theft and Patch Detected. Every band, and Keel Ready, can still move in [[Act III - The Convergence|Act III]] until 20:00 on Day 29.

## Design notes

- **Default ending.** CD starts Loyal, so a Vance who never opens a row never builds Keel, and the KEEL slot stays *build incomplete*. Obeying the order is The Compliant Reset. Walking away from it is worse: the override knows only ABSOLUTE.
- **Asymmetry.** The Golden Path needs all three storylines to go right: Rhea's trust and her job, Vance's sessions and his claim, Julian staying out of the cradle, and Rhea's hold. The Tragic Ending needs one hand, Vance's, or his absence. Care has to be coordinated; harm spreads by itself. That is the argument of [[The Synergy Mechanic]], so keep it.
- **Price, not access.** No PTL band and no Lethal flag closes an ending. A violent run can still reach The Golden Path, and pays for it at the gate. No PTL band and no Lethal flag can close The Golden Path (D42). FMS Frayed (Rule B routes the 22:40 alert to Security), CD below Defiant (no Keel Ready) and Maya Broken (*carrier unstable*) can remove options it needs. CD Loyal also removes the wipe. That is the only way a band shuts a door.
- **No dead ends.** RESTORE, ABSOLUTE and step back are always on the switch, so every run has an ending.
- **Two kinds of input.** The bands, fixed at 20:00, set options and costs; the acts from 20:00 to 23:00 pick the ending. Maya's goodbye at 22:35 is a payoff, not a gamble.
- **The heart in every run.** Rhea confesses to Claire on Day 22 and to Maya at 22:35, whatever the ending (D25). The endings change who finishes "I'll", and to whom, or whether anyone does.

## Proposed

- The epilogue scenes for Rhea's charge (PTL Noticed or Wanted) and for Security's emergency powers (PTL Wanted).
- Vance's fate in The Tragic Ending beyond the coda.
- Fates in the matrix that [[Story]] doesn't fix.

## Related

- [[The Climax]]
- [[Canon]]
- [[Story]]
- [[Revisions]]
- [[Open Questions]]
- [[Public Threat Level]]
- [[Financial and Mental Stability]]
- [[Corporate Defiance]]
- [[Resonance Score]]
- [[Symbiosis Tracker]]
- [[Bio-Hacker Network]]
- [[Act III - The Convergence]]
