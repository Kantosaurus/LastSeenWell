---
aliases: [The Night Desk]
tags:
  - worldbuilding
  - gameplan
  - design
type: design
---
# The Night Desk

[[Project Resonance|← GDD]] · [[Julian]] · [[Act II - The Intersection]] · [[The Tipping Point]] · [[Act III - The Convergence]] · [[Story]]

The other half of the question the [[Resonance GDD v0|GDD]] ends with: "the specific UI hacking puzzles for Julian" **[GDD]**. Revision 3 answers it differently **(GDD break**, D32, D58**)**. [[Julian]]'s interface is a temp job on the Night Desk, reviewing other families' dead as reviewer **0412**, and his heist is a walk, a door, a wait and a choice. The five puzzle types and the Trace bar are cut. The file keeps its old name so links hold. This note designs the job (nights of Days 9–14), the heist (Day 16, 03:00), what storm night asks of Julian instead of a vault run, and the course prototype slice (D49). Everything below is proposed unless it restates [[Canon]] or [[Story]], or is marked **[GDD]**.

## What it has to respect

- **One clock.** Julian's countdown is his last dose of stabiliser. A flagged unit gets no shipments; on Day 30 the dose runs out and the deletion hook fires as the body fails. The tear-off calendar is the only countdown on screen.
- **The root key** is the GDD's encryption key **[GDD]**. It is single, and signs every dose, every nightly snapshot, every key rotation and every lattice's integrity record. It lives on the key server in the key room on the Floor. Julian needs it "to bypass his internal clock" **[GDD]**: it can sign him a dose, but the fluid exists only in Returns, and a signature reaches a unit only through a Returns dispenser. It does not take him off the network.
- **The stabilizer code** **[GDD]** is the dispenser's authorisation for one dose, behind [[Dr Ethan Vance|Vance]]'s firewall **[GDD]**. Here that is the vault setting, read by Vance's signature at 21:40 on Day 29 (Rule C).
- **Telemetry** is a nightly Fidelity number, not a location, so nobody sees where unit 27 spends the night.
- **Night reviewers** come from agencies and are identified only by number, so families can't lean on them.
- **Julian always gets the key** at the Tipping Point **[GDD]**. How is chosen: Vance's badge, or force. Noise raises his [[Public Threat Level]] (PTL). Forcing the key-room door is the loud heist: PTL +15, and the Floor goes to Lockdown, sealing Vance's lab **[GDD]**. Julian's methods decide [[Rhea]]'s safety at the building **[GDD]**: the PTL band sets the drones (Rule A).
- Every *Keep* / *Calibrate* prompt on the Floor carries a hazard marker, because it is in sight of Aegis security. Keeping under it makes Julian glitch, and a glitch is noise: PTL +5, or +10 in the heist. There is no hidden roll ([[Resonance Triggers]]).
- No POV has an inner voice, and every Aegis string is literally true.

So nothing on the Night Desk can end the game. The stamp moves no metric. Noise is PTL.

## Getting the job

| Day | Beat |
|---|---|
| 4 | Julian's new verb, source-tag search. *Singing* returns only *[family interview: Leo]*. His onboarding file names the interviewer: *W. Lim* |
| 7 | He finds her at a phone-repair stall in an electronics mall. Wren typed "Singing. Our song. The whole way home." Behind the bead curtain is [[Bio-Hacker Network\|the Chorus]]. She can't get him fluid, but her old agency still sends night reviewers, and the key room is on the Floor. When he's ready, she has a rig that copies a key. Her price: "The rig stays behind a bit, that's all." |
| 9 | He collects the agency lanyard from the stall. If Rhea sold her stock the night before, the crates are in the back room, the ambulance service's seals still on. That night, his first shift |
| 13 | Leo finds the lanyard in the wash. "You're working for them?" / "They pay by the row." If it turns into a shouting match, the neighbours hear it through the wall (PTL up) |

> WREN: Funny thing about intake. Everybody's last day was a good one.
> JULIAN: Was his?
> WREN: I wrote down what I was told.

## The booth

A booth on the Floor (L2), headphones, reviewer number 0412. Beside the booths are the pantry and the key room. Faizal, 19, a national serviceman, guards the Floor at night.

The induction pack comes first. It includes Kessler's case study, *Incident M-0419 · public freeze*: [[Maya]] at Irene's head, "Somebody ring Rhea. She's on shift." Its last page is *Conduct*: *Connecting an unauthorised relay to Aegis hardware is a criminal offence.* That is the relay's second plant.

### The stamp

Each fragment arrives beside its reference period: what the family gave at onboarding. The reviewer plays the clip, reads the reference, and stamps it **CONSISTENT** or **INCONSISTENT** with a press-and-hold, the game's one gesture.

```
┌─ REVIEW · booth 14 · reviewer 0412 ────────────── clip 6 of 40 ─┐
│ unit   wife · Jacinto                                            │
│ clip   ▶ 00:07   (laughs) "Oh, that's good. Say it again."       │
│ ref    [family interview: husband]                               │
│        "She never laughed at my jokes. Not in thirty years."     │
│                                                                  │
│ hold to stamp     [ CONSISTENT ]        [ INCONSISTENT ]         │
└──────────────────────────────────────────────────────────────────┘
```

- The reference is the family's version. The stamp asks only whether the fragment matches it.
- When a fragment matches its record exactly, INCONSISTENT is greyed out. M-0419 is the first: checked against Maya's own medical record, the stroke she is reliving matches.
- When there is no reference, both stamps are greyed out and the line reads *No reference available*. The first is the next clip, "She's not finished."
- The night's INCONSISTENT stamps go into Wednesday's batch as rows. The first shift runs from Day 9 into Day 10, so the player stamps the evidence as Julian and, at 08:14, approves what it built as Vance.
- A stamp moves no metric and sets no flag.
- Julian's own *Keep* / *Calibrate* prompts can fire at the booth, under the hazard marker.

### Source-tag search

Julian's second verb, on Aegis's self-maintenance screen. He searches his own lattice by tag, and from Day 17 the copied key reaches further.

```
┌─ SELF-MAINTENANCE · unit 27 · fragments ─────── find: singing ─┐
│ [family interview: Leo]   the radio, the wedding song          │
│ [family interview: Leo]   the wet bend, both of us singing     │
│ [family interview: Leo]   the drive home, still singing        │
│                                                                │
│ 3 of 3 · onboarding interview · typed by W. Lim                │
└────────────────────────────────────────────────────────────────┘
```

| Day | Search | Result |
|---|---|---|
| 4 | *Singing* | Only *[family interview: Leo]*, and the interviewer's name |
| 12 | Row 27, his own unit | Leo's interview in Leo's voice: "Singing. Our song. The whole way home." |
| 17 | The copied key's audit log | "Approved: E. Vance, Day 3, 08:14." |
| 17 onwards | Other units' Farewell bookings | Who cancelled, who didn't |
| 20 | None: it arrives as a fragment | *[phone log, 2046] term-end concert · 14 work messages sent*, the first fragment to contradict Leo's singing. He doesn't ask yet |

**Day 17, night.** The kitchen table, late, Leo asleep. The reset form is under the fruit bowl. Julian types his own unit into the copied key's audit log. One match.

```
┌─ ROOT KEY · AUDIT LOG (copy) ─────────────────── find: unit 27 ─┐
│                                                                 │
│ D3 08:14  Wednesday batch · Anomaly Protocol v4 · 40 rows       │
│   row 27  husband · Jacinto · Fidelity 28 · flag: confirm       │
│           status  flagged - pending review  ->  FINAL           │
│           Approved: E. Vance, Day 3, 08:14.                     │
│                                                                 │
│ 1 of 1                                                          │
└─────────────────────────────────────────────────────────────────┘
```

> JULIAN: Eight fourteen. I was buttering Leo's toast.

No choice and no metric. It is the row the player approved, as Vance, on Day 3. Julian puts the key in the envelope with the Day 1 letter: it is no use in a kitchen, and it is going back to the one man in that building who can use it (Day 21, St Anne's).

### The pantry

*Day 10, 02:40.* Vance can't sleep and comes in before his batch. Julian holds a coffee he won't drink.

> VANCE: What's that you're humming?
> JULIAN: Something my husband wrote.

The hum is the piano input, and it stops on the first chord of bar twelve by itself. Vance looks at him a beat too long. When he has gone, Faizal, in the doorway with two teh tarik: "That's Dr Vance, abang. The architect." He drinks both. On Day 12 Vance mentions St Anne's: "She likes a piano. Nobody there can play it. I'm there Sundays."

### 0412's denied swipes

On two nights, at 03:00, Julian walks past the key room and tries 0412's badge on the reader. Denied both times. It is not a choice: it is how he learns the door needs more than a temp's badge. On Day 13 Vance sees both swipes in the access log. Reporting them is one click (CD down), and Security opens a ticket that nobody reads before the fifteenth. Not reporting them is CD up. Either way, he has seen them when he puts his badge on the counter.

## The heist (Day 16, 03:00)

The Tipping Point **[GDD]**. The theft is a forced act: Julian has fourteen days of dose left. How it happens is chosen, first by Vance and then by Julian. There is no puzzle. It is a walk across the dark Floor, a door, a wait while the rig copies, and a choice.

| | By badge | By force |
|---|---|---|
| Set by | *The Badge*, Day 15, 23:30: Vance leaves his badge on the counter. "Lock up for me?" (flag Badge) | Vance takes it home |
| The door | Vance's badge opens the key room. The log shows it at 03:02 | Julian forces it. The Floor goes to Lockdown **[GDD]** |
| Faizal | On the stairwell: "You're early, abang." | In the corridor: *Clean Hands* |
| PTL | Lowered (the quiet heist) | +15 |
| Flags | Badge | Lockdown: Vance's lab sealed to Day 20 (door lamp red), the vault Hardened, Keel sessions before Day 20 caught |
| Day 18 | Kessler questions Vance. "It was lent." From then she doesn't leave his side (Watched) | Vance is questioned as the key's custodian, and she trusts him: "Whoever it was knew the floor." Until the morning the break-in looked like a burglary |

### *Clean Hands* (forced route only)

Faizal is in the corridor. The player chooses:

- talk him down;
- lock him in the pantry;
- hold him down. The hold is a press-and-hold: let go at any moment and he's fine. Hold past the radio's "Faizal? Faizal, check in" and he goes quiet (flag Lethal: Faizal goes to Ward 6 with a hypoxic brain injury, PTL +25).

> FAIZAL: Abang, please. I'll get charged.

The radio is the telegraph. The hold uses the same gesture as the stamp, so the player knows exactly what letting go means.

### The key server and Wren's rig

Julian plugs the rig into the key server's maintenance port and waits while it copies. On both routes the rig copies the key and keeps a copy for Wren. Then her price comes due.

```
┌─ RIG · key server ─────────────────────────────────┐
│ copy    ████████████████████████  complete         │
│                                                    │
│ Relay · 60:00                                      │
│                                                    │
│ [ leave it ]                       [ pull it ]     │
└────────────────────────────────────────────────────┘
```

Wren, in his earpiece: "Leave it an hour after you go, love. That's all." Julian can **leave it** on the key server (flag Relay) or **pull it** and walk out with the copy.

- **What the relay does.** In that hour it plants a relay in the server's maintenance traffic, which the 06:00 audit doesn't look for. The Chorus then has a way in and its own copy of the key, and nothing to push until a build is staged on a port. If Keel is staged through Maya on Return Night and Vance doesn't release it at 23:00, the Chorus pushes it raw, and it outruns the restore: [[Radical Uprising]]. It grows Keel from Maya's fragment through the relay, so even an incomplete or quarantined build strips her family rows and spreads, and the push publishes no formula.
- **Plants.** Day 7: "The rig stays behind a bit, that's all." Day 9: the induction pack's *Conduct* page. Day 16: *Relay · 60:00*. Day 17: "That's you, that is." Day 25, if Relay, Wren rings: "The nurse from the induction case. When's she going on a port?"
- **The heist's one trigger.** While the rig copies, the server room's fans run at the pitch of the car's wipers. Fragment: *[family interview: Leo]*, the wet bend and the radio, both of them singing. Hazard marker and timer. *Keep*: he sings the next line aloud in the key room (PTL +10). *Calibrate*: the fragment goes, and on the storm-night drive Leo slows for the bend and waits for Julian to flinch. He doesn't. The core crash fragment never fires here, so no *Calibrate* can take the drive away.

### 04:02, Leo's kitchen

Julian can sign a shipment request for his own unit with the copied key, to see if it takes. It is a press-and-hold, and the player can let go.

- **Hold.** *Signature: Aegis root · authorised · stabiliser loaded: none · remaining dose: 14 d.* The day counter doesn't move. The fridge hums. That signature is the incident: a root signature from a kitchen.

  > LEO: Did it work?
  > JULIAN: It says yes.

- **Let go.** The key stays on the table untested. "Did it work?" / "I didn't try." The key server's 06:00 audit finds the copy instead.

Either way the theft is caught by morning, and by 15:00 the board has turned Return Night into a restore of every unit in Jacinto.

### What the night leaves behind

| Julian's night | Read by |
|---|---|
| The badge route | Kessler at Vance's side from Day 18. Vance's Keel sessions fall in her hour at five, and she lets them pass. In [[The Golden Path]] she testifies to 21:40 (if he signed) and 22:40, and he is charged |
| The forced route | Vance's lab sealed to Day 20. The vault Hardened, so on Day 29 at 21:40 the dispenser answers *Remote signature refused* |
| No Lethal | If PTL is Quiet on Day 29, Faizal escorts Julian to Returns at 21:00: "You again." |
| Lethal | A Security officer Julian has never met escorts him. At 23:00 Kessler: "There's a boy in Ward 6 who can't say his own name." Arrests in every ending |
| Relay | Wren's call on Day 25. Radical Uprising, if its conditions hold at 23:00 |
| Held at 04:02 | Vance at Rhea's door: "Someone signed something with my key at four this morning. I came here anyway." |
| Let go at 04:02 | "Someone copied my key last night. I came here anyway." |

## Storm night: no vault run

The GDD has Julian infiltrate the facility in the storm to steal the stabilizer fluid **[GDD]**. Here he walks in on Leo's booking **(GDD break)**, and the fluid reaches him only through Vance.

- **20:00, the drive.** Leo drives in rain for the first time since the crash.
- **21:00, the Front.** Leo takes a queue number. Julian is taken through to Returns "to be prepared", escorted by Faizal if PTL is Quiet and he isn't Lethal, otherwise by a stranger (Rule A).
- **21:40, the dispenser.** Julian passes it: *Unit 27: supply concluded.* On the console Vance can hold *Sign · row 27* with Julian's key. *Seeded* (Keel Ready, no Patch Detected): the Returns technician preparing Julian gives him a dose as routine. *Standard*: the same, and *ROOT SIGNATURE · B2* lights Kessler's board. *Hardened* (Lockdown): *Remote signature refused*. Beside the dispenser Julian sees his own backup label, *husband · Jacinto · onboarding*. He can touch it, and that's all.

There is no puzzle, no Force and no forged release. Julian's inputs that night are the drive's stance, sitting or staying at 22:45 if Vance rings, and "Cancel it." or "Let it run." at 22:55 ([[The Climax]]).

## The prototype slice (D49)

***The Night Desk*: one shift, Day 9, 22:00, to Day 10, 08:14**, and one screen on Day 11. About twenty minutes in Twine or plain HTML, made of text, three audio clips and a stamp. It argues the world's one rule, Fidelity, as a job (Nardi), and it is infrastructure rather than plot (Peters): an HR tool for the dead.

1. **22:00, reviewer 0412** (Julian, though the slice never says so). Twelve fragments from three families, each beside its reference period and stamped with a held press. A wife who laughs at a joke she never found funny. Row six: "Has my daughter been told?" Leo's interview: "Singing. Our song." The induction case M-0419: Maya at Irene's head, where only CONSISTENT will take. Then "She's not finished": *No reference available.*
2. **02:40, the pantry.** A man who can't sleep asks what you're humming. The piano input stops on the chord.
3. **08:14, the hands change.** The forty rows the night's stamps produced, Maya's among them. Opening a row holds the clock. *Defer* needs a typed reason. *Approve all (40)* is a three-second hold.
4. **Day 11, 07:40.** One screen: two mugs, or one.

The player stamps the evidence, then approves what it built. This matches the story's calendar: the hum and the batch both fall on Day 10, and a purge approved at 08:14 shows at 07:40 the next morning.

**The fragments that carry the shift** (proposed; the rest are routine and written last):

| Fragment | Reference | The stamp |
|---|---|---|
| A wife laughs at a joke she never found funny | Her husband's interview | Either; INCONSISTENT matches the reference |
| Row six: "Has my daughter been told?" | A father, recorded as he was before his wife died | Either |
| Unit 27's crash: the radio, the wet bend | Leo's interview: "Singing. Our song." | Either; CONSISTENT matches the reference |
| Induction case M-0419: "Somebody ring Rhea. She's on shift." | Her own medical record | CONSISTENT only |
| "She's not finished." | None | *No reference available* |

The three audio clips (proposed): the wife's laugh, row six's question, and Maya's loop.

**Deliverables.** The build; a 2–3 minute capture ending on the hold; the poster as the Notice itself (A4 or A3: the brief is inconsistent, so confirm); and three documents: the flag letter, the Notice, Maya's PRF.

**Schedule.**

- slice script in the owner's own words by **2 Nov**, clear of the mid-term on 5 Nov;
- build by **19 Nov**;
- playtest with three people in late November;
- poster file by **3 Dec**;
- submit by **Fri 11 Dec, 18:00**.

Present it as an argument: *Whose version of the dead do we keep alive?*

## Accessibility

| Option | Effect |
|---|---|
| Timing | The hazard timer ×1.5, ×2 or off. With it off, prompts wait for input, so nothing is deleted by a timeout |
| Holds | Every press-and-hold (the stamp, the 04:02 test, *Clean Hands*, Approve all) can be set to a toggle. Under *Clean Hands* the radio's call drops the toggle; holding on past it takes a second, deliberate press |
| Audio | Every clip is captioned with its speaker and source tag. The hum shows as notation, stopping on the first chord of bar twelve |
| Colour | CONSISTENT and INCONSISTENT carry a shape and a text label as well as a colour |
| Screen reader | The review queue and the tag search read as lists: "clip 6 of 40, wife, reference: husband's interview" |
| Text | Size and a dyslexia-friendly font for clips, references and the audit log |
| Input | Full remapping. No rapid presses |
| Pause | Allowed anywhere, including during prompts. A paused hold doesn't count |

## Proposed

Everything on this page except the bullets marked **[GDD]** and what restates [[Canon]] or [[Story]]. In particular: the booth and tag-search screens and their wording, the stamp feeding the batch, Julian's swipes as a fixed beat, the rig screen, the heist's one trigger and its fans, the slice's fragment table and audio clips, and the accessibility defaults.

**Cut** (D32, D58; use only in [[Revisions]] and in retired-terms lists like this one): the five puzzle types (Handshake, Key Assembly, Log Scrub, Firewall Route, Dispense Forge), the Trace bar and the Force button, fragment frequency by RS band, Wren's practice rig and the Chorus relay practice, the vault run and the Borrow route, Vance's security-choice table (now Rule C and Lockdown), and the HSM export screen (now the key's audit log on Day 17).

## Related

- [[Julian]]
- [[Story]]
- [[Act II - The Intersection]]
- [[The Tipping Point]]
- [[Act III - The Convergence]]
- [[The Climax]]
- [[Public Threat Level]]
- [[Resonance Triggers]]
- [[Corporate Defiance]]
- [[The Synergy Mechanic]]
- [[Bio-Hacker Network]]
- [[Aegis Facility]]
- [[Scene - Rhea Meets Vance]]
- [[Canon]]
