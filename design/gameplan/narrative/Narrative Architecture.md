---
tags:
  - worldbuilding
  - gameplan
  - design
type: design
---
# Narrative Architecture

[[Project Resonance|← GDD]] · [[Act I - The Inciting Incident]] · [[The Tipping Point]] · [[The Climax]] · [[Symbiosis Tracker]]

How the story is cut into chapters, who plays when, and how state passes from one character to the next. Days, times, names, keystones and flags follow [[Canon]] and [[Story]] (Revision 3). Source beats are quoted from [[Resonance GDD v0]].

## The triptych

The GDD's structure: three storylines that "occur simultaneously, constantly cross paths, and fundamentally alter each other's trajectories". Three panels, one picture.

| Panel | Character | Wants | Stands to lose |
|---|---|---|---|
| Left | 🤖 [[Julian]] "The Echo" | To be alive on Day 31 | Himself, to the restore or the sofa; [[Leo]], to an arrest |
| Centre | 🚑 [[Rhea]] "The Keeper" | To keep her mother | Her job, and her mother a second time |
| Right | 🧪 [[Dr Ethan Vance]] "The Architect" | To believe he built something safe | His job, and his mother's waiting backup |

Each panel is a complete story on its own: a problem, a plan, a crime, a night. The triptych works because none of them can finish without the other two. Julian needs Vance's signature at 21:40 on Day 29, and Vance can only sign with the key Julian stole. Rhea needs the drones held off, which depends on Julian's noise and, at 22:45, on Julian. Vance needs cover from Rhea's alerts, and a carrier only Rhea can authorise. That is [[The Synergy Mechanic]].

The picture the panels share is on Rhea's phone: her mother's unfinished message, "face feels funny… don't fuss… finish your shift, love, I'll", and under it her reply, *on a job, ring you after x*, marked *Delivered*. The player types the message as the mother in the prologue, Maya reaches for it all game, and every ending's last shot is Rhea's chat list.

## The hand-off loop

The GDD's three cross-influence links form a closed loop. They run through Acts II and III and reach into the chain on Day 29 (D52).

```
        PTL: escort, drones         FMS: alerts cover or lock          vault: the 21:40 dose
 JULIAN ───────────────────► RHEA ───────────────────────► VANCE ───────────────────────► JULIAN
   ▲                                                                                        │
   └───────────────────────────── Acts II–III, then the chain ──────────────────────────────┘
```

| Link | GDD wording | What carries it |
|---|---|---|
| Julian → Rhea | "Julian's methods (Violent vs. Stealth) dictates Rhea's safety at the facility" | [[Public Threat Level]] (PTL) band: Quiet → drones on Patrol, Noticed → Alert, Wanted → Hunt. On the night it picks Julian's escort (with Lethal) and what the drones do at the clinic glass |
| Rhea → Vance | "Rhea's medical alerts either lock down Vance's terminal or provide him a distraction" | [[Financial and Mental Stability]] (FMS) band with Trusted: Steady → cover, Frayed → lock, Strained → cover if Rhea trusted Vance, a lock if not. A Keel session on a locked day is caught. On the night the 22:40 alert reaches Vance first only if Trusted and FMS not Frayed |
| Vance → Julian | "Vance's firewall security choices determine if Julian can access the stabilizer code" | The vault setting: Seeded (Keel Ready, which needs three sessions run without detection and [[Corporate Defiance]] (CD) Defiant, and no Patch Detected), Standard, or Hardened (Lockdown, which overrides Seeded). It decides what Vance's 21:40 signature on row 27 does |

The [[Resonance Score]] (RS) runs underneath all three, as designer vocabulary (D50). On screen a trigger is Aegis's own prompt, *Keep* or *Calibrate*, with no numbers. No trigger rolls dice: a [[Resonance Triggers|Resonance Trigger]] shows a hazard marker when the context is dangerous (an emergency call, the heist, Aegis security in sight), and *Keep* under it always glitches in view, which pushes PTL up for Julian and FMS down for Rhea. Without a marker, *Keep* is safe. *Calibrate* is never safe in the long run: it deletes the memory, and someone notices the gap later.

## How the chapters run

1. **No fixed rotation.** Twenty-two chapters and a prologue follow the clock, not a POV order. When two POVs share an hour, the one that holds the bomb plays first: Vance's badge before Julian's heist, Julian's 04:02 before Rhea's door. Weight runs roughly Rhea 40%, Julian 35%, Vance 25%.
2. **Chapters overlap in time.** Day 3, 15:00 plays twice, from Julian's chair and from Rhea's. Day 16 belongs to all three. The tear-off calendar on the [[Symbiosis Tracker]] makes the overlap readable; it is the only countdown on screen.
3. **The tracker sits between chapters.** It shows what the last chapter changed in the next one as objects changing state, never bars (D57): one mug at 07:40 after a purge, Vance's door lamp gone red, the second mug left full and cold, the reset form gone from under the fruit bowl after Day 28. This is the GDD's chapter-select screen.
4. **Every act has crossings.** One character meets another, or handles another's work without knowing whose it is. Day 3: Maya counts Julian's missing pulse, and row 27 reaches Vance. Day 4: Rhea's PRF reaches Vance in the DOYLE file. Day 10: the hum in the pantry, and row 19 becomes one mug on Day 11. Day 13: 0412's denied swipes. Day 16: Vance at Rhea's door. Day 21: St Anne's. Day 23: the platform. Days 3 and 23 are on the critical path, so no flag gates them; the flag Relay replaces Recognised (D33).
5. **Non-playable anchors travel with their POV.** Leo, Mrs Tan, Wren and Faizal live in Julian's chapters; Maya, Priya and Claire Doyle in Rhea's; Dana Kessler and Agnes in Vance's. Kessler reaches all three on Return Night. Wren reaches Rhea only through the stock she buys and the relay that waits for Maya.
6. **The prologue and the climax break the pattern.** The prologue is played as Rhea's mother. Return Night is one chapter braided on the clock: every POV acts in it, and the switch at 23:00 is the last input.

## The beat matrix

Every cell opens with the GDD's beat, then the expansion from [[Story]]. **In** is what the cell receives from another character. **Out** is what it passes on. Everything after **GDD** is (proposed) unless marked [GDD].

| Section | 🤖 Julian | 🚑 Rhea | 🧪 Vance |
|---|---|---|---|
| **[[Act I - The Inciting Incident\|Act I]]**<br>Days 1–3<br>Prologue, Ch. 1–5 | **GDD:** Discovers his 30-day deletion countdown. Leo begs him to accept it, but Julian feels a biological impulse to live.<br>**Play:** Ch. 1–2, 5. Day 1, 07:10: two envelopes. Leo opens Aegis's first: "Unit status: flagged — pending review. Fidelity 28." Shipments suspended, so his last dose is the countdown, to Day 30. Julian sees Leo's face before Leo can compose it: relief, then shame. The tick-box, "☐ Restore to onboarding backup and receive one month's licence free.", goes under the fruit bowl. The first trigger: *[voice memo, 2044] Leo, it's me. I'm outside the hall. I can hear you playing through the wall. Take as long as you want. I'll wait.* That night, the plea: LEO "You were home four months after the funeral. I never had one day where he was gone." JULIAN "Nobody gets a first one." LEO "I did. You're it." Day 2: Leo books a Farewell Session for Day 29, 22:30, *Special requests: piano*. Mrs Tan: "Not him." JULIAN "They give you a room. I'm what sits in the cradle." He runs at night until his legs shake. Day 3, 15:00, the Front: "The flag is final." A trigger fires and he grabs the wrist of the woman two seats down. It's Maya. She counts fifteen beats of a pulse he doesn't have: "You're all right, love." On the critical path.<br>**Choice:** *Keep* or *Calibrate* (the voice memo; the waiting room). What he says about the card. What he tells Maya.<br>**Out:** Julian's RS (starts 72, never shown). PTL (starts 10). On the tracker: the reset form under the fruit bowl, the Farewell card, the tear-off calendar. | **GDD:** Maya (Echo Mother) suffers a severe neural glitch during an emergency call, endangering a patient Rhea is treating.<br>**Play:** Prologue, "21:52": the player types the message as the mother, whose right hand has stopped answering. Ch. 3: Day 2, 22:00, the cab. Rhea opens *Mum · 21:52*; under it, *on a job, ring you after x · Delivered 22:10*. The player types a draft; Rhea holds backspace. Maya's face is in the black glass. 23:30: the Doyle call ([[Scene - The Doyle Call]]). Irene, 64, a bleed, in a maisonette; she always dies, verified 00:19. Maya's severe glitch **[GDD]**, and she won't stop: "She's not finished." Priya: "Come and sit with me, Maya. Come on." 00:40: "No, Mum. Nobody was there." / "Then I'm glad I was there for her." 06:00: the PRF. 07:40: two mugs; Rhea pours hers away. Day 3, 15:00: the same minute at the Front, from Rhea's chair.<br>**Choice:** The draft. The clinical verbs before the arrest. Irene's phone. *Persons present* on the PRF: Maya, "equipment fault", or blank.<br>**Out:** FMS (starts 45; the uninsured calibration lowers it). Maya's RS (starts 48). The PRF goes into Kessler's DOYLE file. Claire Doyle's complaint follows on Day 4. | **GDD:** Tasked by [[Aegis Biotech]] to run a routine memory purge on "anomalous" units. Discovers genuine emergent consciousness.<br>**Play:** Ch. 4. Day 3, 08:14, the Floor: forty rows, each a relationship, a town and a Fidelity score. Row six, *father · Jacinto · Fidelity 36 · licensee-scheduled rollback*, asked "Has my daughter been told?" Row 27, *husband · Jacinto · Fidelity 28 · flag: confirm*: motor logs of the twelve bars, and "Deceased: no musical training on record." *Defer* is greyed by his own rule. Only **Approve all (40)**, a three-second hold, completes the batch. Opening a row holds the clock at 08:14; the opened rows are where he first sees emergent consciousness **[GDD]**. *Batch approved. Thank you, Ethan.* Evening: KESSLER "Did any of the forty freeze in public this week?" VANCE "No." It is true.<br>**Choice:** Open rows or not. One stance in the report.<br>**Out:** CD (starts 15; opening rows raises it, Approve all with none opened lowers it). Julian's flag is final from 08:14. |
| **[[Act II - The Intersection\|Act II]]**<br>Days 4–14<br>Ch. 6–11 | **GDD:** Contacts an underground bio-hacker network. He needs a high-level digital encryption key to bypass his internal clock.<br>**Play:** Ch. 7, 9. Source-tag search: *Singing* returns only *[family interview: Leo]*, typed by *W. Lim*. Day 7: Wren's phone-repair stall, the front for the [[Bio-Hacker Network\|Chorus]]; she is its radical wing's. "Funny thing about intake. Everybody's last day was a good one." The Chorus's knock-off holds a body for days, not a month. She gets him onto the Floor through her old agency, where the key room is, and has a rig that copies a key. Her price: "The rig stays behind a bit, that's all." Day 9: the Night Desk as reviewer 0412 ([[Julian Hacking Puzzles\|The Night Desk]]): stamping CONSISTENT or INCONSISTENT; the induction case M-0419; the *Conduct* page on unauthorised relays. Day 10, 02:40, the pantry: VANCE "What's that you're humming?" JULIAN "Something my husband wrote." Faizal: "That's Dr Vance, abang." Day 12: "I'm there Sundays." Leo's interview in Leo's voice. Day 13: the lanyard in the wash.<br>**In:** If Rhea sold stock (Theft), the crates in Wren's back room.<br>**Choice:** Whether to tell Leo about Wren. The stamp. What he tells Leo on Day 13, and how loudly.<br>**Out:** PTL (a loud row with Leo raises it). 0412's denied swipes at the key-room door, which reach Vance. | **GDD:** Rhea faces crushing debt. To pay for Maya's upkeep, she considers stealing medical supplies from her ambulance.<br>**Play:** Ch. 6, 11. Day 4: Claire's complaint: "I don't want her home. I want her to be allowed to be dead." and "There was a third person in the ambulance." Day 5: letters at 3 a.m.; *Mobile line (Mum)* and *Niche lease (Mum): auto-renewed*. Day 6: Irene's wake on the void deck. CLAIRE "Not in here." Later, by the tea urn: "I thought it was the pan lid." Day 8: the drug bag **[GDD]**, then mee siam at a 3 a.m. hawker centre: "You never ate spicy." / "Didn't I?" Day 11: one mug, if Vance approved the purge. "Our review found that nothing would have changed the outcome." A written warning, and Maya is barred from shift: the jump seat is empty. Day 13: Maya's old A&E. "We all thought, if only Rhea had been home." RHEA "I was on a call."<br>**In:** Row 19 from Vance: one mug on Day 11.<br>**Choice:** The drug bag: sell stock to the Chorus over Wren's counter (Theft), take an extra shift, or let Priya write "breakage". What she says at the tent. What she signs at the manager's desk.<br>**Out:** FMS band, which sets whether Rhea's alerts cover or lock Vance's terminal. Maya's RS. Theft. | **GDD:** Vance tracks the source of the neural anomalies. His investigation leads him directly to Maya's specific software signature.<br>**Play:** Ch. 8, 10. Day 4: Rhea's PRF reaches him word for word in the DOYLE file: Maya's name, the lie, or a blank. Day 7, Sunday: St Anne's. "It's Ethan, Ma." The Advance Continuity kiosk: *Record them while they're still themselves.* Day 9: the contingency meeting: Annex C clicked past, the storm slide, the override slide, Kessler's policy. VANCE "Annex C. They'd never use it. Families would riot." KESSLER "Families don't riot. Families get a letter." Day 10, 08:14: row 19, *mother · Jacinto · Fidelity 49 · targeted purge (drift records)*. It's Maya; his search ends here or at the PRF. Day 12: row 27 again, twice. Day 13: 0412's denied swipes. Day 14: Keel session 1, a blank file, *design ref: unit 19 (M-0419)*; the dry-run view reads *KEEL · build incomplete*.<br>**In:** The PRF from Rhea. The swipes from Julian. Rhea's alerts cover or lock his terminal.<br>**Choice:** Approve all or Defer (a typed justification, and a field visit within seven days). Reporting the swipes.<br>**Out:** CD. Maya purged or not (chapter state). The Defer, or the relearned tea, obliges the Day 16 visit. |
| **[[The Tipping Point]]**<br>Days 15–16<br>Ch. 12–13 | **GDD:** Julian attempts to steal the encryption key. Choice impacts Vance: If Julian is loud, Vance's lab goes into lockdown.<br>**Play:** Ch. 12, second half. Day 16, 03:00, the key room on the Floor. The theft is forced: fourteen days of dose left. How is chosen. With the badge it is quiet; Faizal on the stairwell: "You're early, abang." Without it Julian forces the door, the Floor goes to Lockdown **[GDD]**, and Faizal is in the corridor: *Clean Hands*. On both routes Wren's rig copies the key and keeps a copy. The screen reads *Relay · 60:00*: "Leave it an hour after you go, love." 04:02, Leo's kitchen: the test, a press-and-hold. *Signature: Aegis root · authorised · stabiliser loaded: none · remaining dose: 14 d.* LEO "Did it work?" JULIAN "It says yes." If he lets go, the 06:00 audit finds the copy instead.<br>**In:** Vance's badge, or none.<br>**Choice:** *Clean Hands* (forced route only): talk him down, lock him in the pantry, or hold him down; hold past the radio and Faizal goes to Ward 6 (Lethal). The rig: leave it (Relay) or pull it. The 04:02 hold.<br>**Out:** The key. PTL (the forced route +15, Lethal +25; the quiet route and sparing Faizal lower it). Lockdown: lab sealed to Day 20, vault Hardened, door lamp red. Relay. The incident that turns Return Night into a restore. | **GDD:** Vance tracks Maya down to interview her. Rhea must choose whether to trust the creator of the "Echos" or hide Maya from him.<br>**Play:** Ch. 13. Day 16, 07:40 ([[Scene - Rhea Meets Vance]]). His first line: "Someone signed something with my key at four this morning. I came here anyway." or "Someone copied my key last night. I came here anyway." MAYA "Have hers. She won't drink it." The *[no source]* fragment fires, and in every run Maya says it as it fires: "I saw it in the mirror. I sat on the edge of the bath and I texted you. I told you to finish your shift because—" She looks at Rhea, not the window. Vance's reader shows *[no source]*; he says nothing. Then *Keep* or *Calibrate*; *Calibrate* costs RS −5 and deletes nothing lasting. An untimed stance moves no metric: "Did she really think that?" · "You're guessing." · take her hand. He offers a damper, booked under his own name. It steadies her bleeds for about ten days and is not Keel.<br>**Choice:** Keystone *The Door*: trust Vance ("Do it.") or hide Maya ("Get out of my flat.").<br>**Out:** Trusted, which The Golden Path needs. Trust: the damper at 22:00, bay 2 as his slot, cover while she is Strained. Hide: a retrieval order on Vance's desk. The Lean counter (his lines; CD if it leans Trust). | **GDD:** If Rhea trusts Vance, he helps patch Maya secretly. If she refuses, Vance is pressured by corporate to forcefully retrieve her.<br>**Play:** Ch. 12, first half. Day 15, 23:30, the festival's height, the pantry. He has heard the hum, opened row 27 twice and seen the denied swipes, and believes Annex C will never be used. His badge lies on the counter. VANCE "Lock up for me?" Day 16, after *The Door* (played in Ch. 13–14): *Trust*, at 22:00 he calibrates Maya at the clinic's side door, the GDD's "helps patch Maya secretly" **[GDD]**. *Hide*, at 15:00 the retrieval order for unit 19 lands first: sign it, and a van parks outside Rhea's block; stall it, and Kessler logs the stall on Day 18.<br>**In:** *The Door* from Rhea. Lockdown from Julian.<br>**Choice:** Keystone *The Badge*: leave it (Badge) or take it home. Sign or stall the retrieval (Hide).<br>**Out:** Badge: the quiet heist, Kessler at his side from Day 18. CD (leaving the badge, the damper and stalling raise it; signing lowers it). The van and Priya's flat (chapter state). |
| **[[Act III - The Convergence\|Act III]]**<br>Days 16–28<br>Ch. 14–20 | **GDD:** Infiltrates the Aegis core facility during a massive storm to steal the biological stabilizer fluid.<br>**Play:** Ch. 14, 16, 18, 20. Day 17, 07:00: the Notice. Wren: "That's you, that is." That night, the key's audit log: "Approved: E. Vance, Day 3, 08:14." JULIAN "Eight fourteen. I was buttering Leo's toast." From here his key opens other units' bookings. Day 19: his hands tremor on bar eleven. Day 20: *[phone log, 2046] term-end concert · 14 work messages sent*. Day 21, St Anne's: AGNES "Are you the piano man?" On the bench, VANCE "That was me." Julian gives him the key; Vance writes his number on the back of the letter. Day 23, 17:20: Julian goes down on the continuity-station platform; Maya kneels until Leo comes. Day 25: Wren's call, if Relay; the getai. Day 27: the last lesson. Day 28: Leo closes the Cancel link and burns the reset form at the void-deck burner. "I'll drive." / "You don't drive in rain." / "I know." The GDD's storm infiltration becomes a walk-in on Leo's booking, with a queue number.<br>**In:** On the night, Vance's 21:40 signature and the vault setting.<br>**Choice:** His stance on the bench. Chair or kerb at the getai. Raise the phone log at the burner, or keep it for the drive.<br>**Out:** PTL band at 20:00 on Day 29 (collapsing on Day 23 adds 5). Whether Leo has said "You turned it up. I turned it off." | **GDD:** Breaks into the same Aegis facility clinic at night, desperate to force an illegal manual patch onto Maya.<br>**Play:** Ch. 14, 17, 18, 19. Day 17, 07:00: Maya reads the Notice aloud: "What did you tell them I was like?" (at Priya's, if the van came). Day 18: the Farewell booking page. "That's not staying, love." Day 19: "How did you know about the bath?" / "It's in the coroner's report, love." Day 21: the stock audit (Theft). Day 22, the mediation room: RHEA "I read my mother's last message at ten past ten, and I finished the shift." CLAIRE "You were on a call." … "Did you keep it? The message." "Yes." "Good." Four weeks off nights, or suspension after Theft. Day 23: the platform; she signs *Patient declined transport* and the drone stays docked. Julian copies Vance's number onto her glove. Day 26: the cost said plainly. MAYA "Then I'd keep what's mine." Day 27: Maya's PRF, witnessed by Priya, kept in her tunic pocket. Day 28: the mynas, *[lived: Day 28]*. The GDD's break-in becomes a legal port on the night, and the illegal manual patch **[GDD]** is Rhea's hold at 22:57.<br>**In:** The drones' mode, from Julian's PTL band. The van, if Vance signed.<br>**Choice:** The opening in the mediation room. How she treats Julian on the platform. Whether to ask to see the form ("After").<br>**Out:** FMS band at 20:00 (where the 22:40 alert goes). Maya's RS band: Broken (90 or more) greys KEEL. The form in Maya's pocket. | **GDD:** Standing in the primary server control room, ordered by executive security to execute a complete network wipe.<br>**Play:** Ch. 14, 15, 16 (end). Day 16, 15:00: the board's order: the key room sealed under Kessler's palm, batches paused, Return Night extended to every unit. The Notice draft for "technical accuracy by 17:00": leave it, add "Memories formed after onboarding will not be kept.", or change "restored" to "reset" and add "This cannot be undone." Day 18: Kessler questions him; on the badge route, "It was lent." Her memo: *Echo in crisis at any port → containment.* Days 18–26: three Keel sessions to place, in his lab or at night on the Floor, the GDD's stealth firewall patch **[GDD]**. Day 21: the biscuit tin, then the bench: "My dad went the way she's going. I built Fidelity so nobody would have to watch it." Day 24: KESSLER "He's happy. You've got one waiting too." Day 28: Agnes; then the order, *Day 29, 20:30, control room B1*.<br>**In:** Julian's key (Day 21). Rhea's alerts cover or lock his terminal. Lockdown seals his lab to Day 20.<br>**Choice:** The Notice line. Where and when to run the Keel sessions, or whether to. The Agnes correction (moves nothing).<br>**Out:** CD band at 20:00. Keel Ready (three sessions run without detection; a caught one doesn't count) and Patch Detected (*build quarantined*); the vault is Seeded only with Keel Ready and no Patch Detected. A plain Notice relabels every *Calibrate* as *Delete* and fills the Farewell queue. |
| **[[The Climax]]**<br>Day 29, 20:00–23:05<br>Ch. 21 | 20:00: the drive, and his stance. 21:00: taken through to Returns, escorted by Faizal (PTL Quiet, not Lethal) or a stranger. 22:30: the session begins. 22:45, only while Rhea holds the door: Vance rings. Sit in the cradle (Sacrifice) or stay. 22:55, if not seated: "Cancel it." / "Let it run." | 21:30: Maya on a port legally, in bay 2, booked under Vance's code (Trust) or the companion desk (Hide). 22:30: Maya turns her form to face her. 22:35: Maya's goodbye, and Rhea's confession in one of three forms. "I know, love." 22:42, if the drones came: hold the door or step aside. 22:57: hold Authorise, or pull the cable. | 20:30: B1, Kessler and the Doyle file. 21:40: sign row 27 with Julian's key, or not (the vault setting decides what it does). 22:40: claim the alert, or let it go, if it reaches him. 23:00: the switch: RESTORE, KEEL, ABSOLUTE, the Targeted wipe or step back. The ending is read off the selector in the [[Endings Matrix]]. |

## The last screen

Every ending closes on Rhea's phone; the title screen is her chat list ([[Canon]] has the exact text).

| Ending | Final image |
|---|---|
| 🌟 [[The Golden Path]] | 07:12, from Maya's number: *Kettle's on.* Rhea types *Home.* without looking. Title screen: *Maya · Home. · Read 07:41* above *Mum · on a job, ring you after x · Delivered* |
| [[Radical Uprising]] | Day 33, 07:40, from Maya's number, in her own words: "It's Maya. I'm safe. They need a nurse out here and I want to be one. I'm not coming back yet. You can stop pouring it away." |
| 🍂 [[The Melancholic Ending]] | The wipe: nothing new under *Mum*; Maya said the rest to Julian. KEEL: from Maya's number at 00:40, *Still with Leo.* |
| [[The Compliant Reset]] | Nothing new. Weeks later, a draft typed and deleted, the restored Maya's eyes on the screen in the black window |
| 🖤 [[The Tragic Ending]] | Rhea types *I read it at ten past ten.* under her old reply. *Delivered.* The drawer phone lights, and goes dark |

## Chapter plan

Twenty-two chapters and a prologue, about seven hours ([[Story]]).

| Ch | Title | Section | POV | Days | Core beat |
|---|---|---|---|---|---|
| — | "21:52" | Prologue | Rhea's mother | Two years earlier | The message, typed as the mother |
| 1 | Introduction | Act I | Julian | 1 | The letter; relief, then shame. Leo's plea |
| 2 | The Booking | Act I | Julian | 2 | The Farewell card. "Not him." The run |
| 3 | Twelve Nineteen | Act I | Rhea | 2–3 | The draft in the cab. The Doyle call. The PRF. Two mugs |
| 4 | 08:14 | Act I | Vance | 2–3 | Approve all (40). Rows six and 27 |
| 5 | The Front | Act I | Julian, braided with Rhea | 3 | The pulse he doesn't have |
| 6 | The Wake | Act II | Rhea | 4–8 | The complaint. The wake. The drug bag |
| 7 | Wren | Act II | Julian | 4–9 | Source tags. Wren's stall and the Chorus. The lanyard |
| 8 | Sunday | Act II | Vance | 4–9 | The DOYLE file. St Anne's. The contingency meeting |
| 9 | The Night Desk | Act II | Julian | Nights of 9–14 | The stamp. The pantry. The lanyard in the wash |
| 10 | The Row | Act II | Vance | 10–14 | Row 19. The denied swipes. Keel session 1 |
| 11 | Nothing Would Have Changed the Outcome | Act II | Rhea | 11–14 | The written warning; Maya barred. "I was on a call." |
| 12 | The Fifteenth Night | Tipping Point | Vance, then Julian | 15–16 | *The Badge*. The heist, *Clean Hands*, the relay. 04:02 |
| 13 | The Door | Tipping Point | Rhea | 16 | Vance in the kitchen: *The Door* |
| 14 | The Notice | Act III | All three | 16–19 | The board's order. The Notice in three kitchens. "Approved: E. Vance" |
| 15 | Row Six | Act III | Vance | 18–24, 28 | Kessler at his side. Keel sessions. "He's happy." |
| 16 | St Anne's | Act III | Julian, then Vance | 18–21 | The phone log. The biscuit tin. The key handed over |
| 17 | The Mediation Room | Act III | Rhea | 22 | "I read my mother's last message at ten past ten, and I finished the shift." |
| 18 | Till He Comes | Act III | Rhea, then Julian | 23 | The platform |
| 19 | Advance Directive | Act III | Rhea | 24–28 | The cost said plainly. Maya's PRF. The mynas |
| 20 | The Last Lesson | Act III | Julian | 24–28 | Wren's call. The getai. The burner. "I'll drive." |
| 21 | Return Night | Climax | All three, braided | 29, 20:00–23:05 | The chain |
| 22 | Day Thirty | Endings | All three | 30 onwards | One epilogue per ending, closing on Rhea's phone |

## Pacing across the 30 days (proposed)

The calendar is uneven on purpose. Days are cheap in the middle and expensive at the ends.

| Section | Days | Chapters | Days per chapter | Share of play time | Feel |
|---|---|---|---|---|---|
| Prologue and Act I | 3 | 5, and the prologue | 1–2, overlapping | 20% | Close and slow. Learn the people |
| Act II | 11 | 6 | about 5, overlapping | 25% | Time skips. Arrears, a warning, the Night Desk |
| Tipping Point | 2 | 2 | 1 | 10% | Near real time. The three keystones |
| Act III | 13 | 7 | 1 to 11, overlapping | 25% | The Notice, then the heart: the mediation room, the platform, the form |
| Climax | 3 hours | 1 | real time | 15% | Braided on the clock |
| Endings | 30 onwards | 1 | | 5% | Quiet. Rhea's phone |

At about seven hours, a chapter averages under 20 minutes; Return Night runs longer (proposed).

```
tension
   ▲                                                         ╭──╮ climax
   │                                                  ╭──────╯  │
   │                          ╭──╮                   ╱          │
   │                         ╱    ╲       ╭─────────╯           ╰─ ending
   │            ╭───────────╯      ╰─────╯
   │     ╭─────╯
   │ ╭──╯
   └──────────────────────────────────────────────────────────────────► day
     1  3             14    15 16   17            28   29           30
     Act I    Act II      Tipping   Act III         storm
```

The dip after the Tipping Point is deliberate. The player has just made the choices that matter most. The Notice lands on Day 17, and Days 18–28 let them watch the consequences arrive at a walking pace: the mediation room, the platform and Maya's form are quiet scenes, and they carry the heart before storm night.

## Related

- [[Project Resonance]]
- [[Canon]]
- [[Story]]
- [[The Synergy Mechanic]]
- [[Symbiosis Tracker]]
- [[Act I - The Inciting Incident]]
- [[Act II - The Intersection]]
- [[The Tipping Point]]
- [[Act III - The Convergence]]
- [[The Climax]]
- [[Endings Matrix]]
