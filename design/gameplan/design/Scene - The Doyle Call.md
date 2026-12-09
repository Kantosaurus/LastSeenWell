---
tags:
  - worldbuilding
  - gameplan
  - design
type: design
---
# Scene - The Doyle Call

[[Project Resonance|← GDD]] · [[Act I - The Inciting Incident]] · [[Rhea]] · [[Maya]] · [[Claire Doyle]] · [[Canon]] · [[Story]]

The night Irene Doyle dies. It is most of Rhea's first chapter (Chapter 3 of [[Story]], "Twelve Nineteen"): the airway, the back of the ambulance, the arrest, what comes after, and the form. It is the only death the game shows on screen, and the one place the player sees, side by side, how an Echo meets a death and how people do. Added in [[Revisions|Revision 2]]. Revision 3 kept it with four changes (D47, D48): Irene's home is a maisonette, "by the spring" becomes "in six months" (Jacinto has no spring), the clinical verbs stop when the arrest starts, and Claire never says she was upstairs.

## At a glance

| | |
|---|---|
| When | Day 2, 23:30 to Day 3, 00:40. The PRF at 06:00 |
| Where | Irene Doyle's maisonette, two floors inside a block: the kitchen downstairs, the bedroom up. Then the back of the ambulance at the block's drop-off kerb |
| Player | Rhea. At the trigger the player also chooses for Maya, framed as Rhea coaching her |
| Length | 10–14 minutes, and the PRF |
| Reads | Nothing |
| Sets | R1, R2 ([[Act I - The Inciting Incident\|Act I]]); the PRF's *Persons present* entry (chapter state); Claire's complaint wording; *Incident M-0419* |
| On the [[Symbiosis Tracker]] | Day 3, 07:40: the second mug, *poured away*. The drawer phone, on charge |

## Before the call

At 22:00 in the cab Rhea opened *Mum · 21:52*. Under the message was her own reply, *on a job, ring you after x · Delivered 22:10*. The player typed a draft and Rhea held backspace until it was gone. In the phone's black glass, Maya's face over her shoulder, too dark to show where she was looking. Rhea put the phone face down on the dash. It is still there at 00:40.

## The fixed fact

**Irene Doyle always dies.** It is a bleed, not a clot. No choice on the call can save her, and nothing in the game says so until Day 11, when the service's reply to Claire lands on Rhea's manager's desk: "Our review found that nothing would have changed the outcome." The answer does not help Claire ("That isn't what I asked", Day 22), and the player has spent nine days thinking the forty seconds or the eleven seconds might have.

The choices change *how* she dies: who was holding her, what Claire heard, what goes in the complaint and on the form. They never change *whether*.

**Claire was upstairs** (D48). The 22:51 text on Irene's lock screen was sent over the flat's Wi-Fi from the bedroom above the kitchen. Claire heard something downstairs and decided it was the pan lid. She never says so, here or anywhere. This scene shows only the stair light behind her and her house slippers. The rest is in the DOYLE file (Day 4) and one sentence overheard at the wake (Day 6).

## Script

### Beat 1: The kitchen (23:30)

*Claire lets them in. The stair light is on behind her, and she is in her house slippers. Irene is on the kitchen floor, the left side of her face gone.*

*Every paramedic verb works here and gives correct clinical feedback: airway, obs, the question.*

**RHEA:** When was she last seen well?

**CLAIRE:** This evening. I don't know. This evening.

*Maya kneels at Irene's head and holds her airway, as she did for thirty years. Then Irene's face drops further, and Maya's memory bleeds. Her own right hand weakens on the jaw. Her thumb starts moving on her empty palm, as if typing, and she loops: "Somebody ring Rhea. She's on shift." Her hands lock for eleven seconds. This is the severe glitch* **[GDD]**. *It always happens. Aegis logs it as* Incident M-0419 · public freeze.

> **Choice R1: the airway**
> 1. **Patient first.** Rhea takes the airway. Maya rides out the bleed alone, with Rhea's lines coming from across the room on a short timer. *FMS +5.*
> 2. **Maya first.** Rhea steadies Maya. Irene's airway waits forty seconds. *FMS −5. The forty seconds go into Claire's complaint.*

Irene is still talking, badly. Expressive aphasia: the words come out wrong or not at all. She keeps reaching for Claire.

**IRENE:** Claire. Tell— the— *(she can't find it)* Tell the—

**CLAIRE:** Tell who, Mum? Tell who?

*She never finishes it.*

### Beat 2: The back of the ambulance (23:44)

*Irene on the stretcher. Claire on the bench seat, still in her slippers. Priya in the cab, engine running, at the block's drop-off kerb. Rhea's verbs still work: obs, a line in, the pre-alert.*

*Rhea's phone buzzes: Maya's trigger, from her licensee app, with a hazard marker and a timer, because this is an emergency call ([[Resonance Triggers]]). The fragment is her mother's own teaching: "[work notes, 2038] Stroke: ask when last seen well. Never when found."*

> **Choice R2: Maya's trigger (hazard marker)**
> 1. **Calibrate.** "Mum. Read me her obs." Maya reads obs in her ward voice. The fragment is deleted. A timeout counts as Calibrate. *Maya RS −5. Its gap line comes in her goodbye (proposed): "I used to tell the students something about strokes. I don't know what."*
> 2. **Keep.** Maya turns to Claire: "When did you last see her well? Not found. Well." **CLAIRE:** "This evening. I don't know. This evening." It changes nothing: it is a bleed. Under the hazard marker Maya glitches in view: she takes Claire's hand and says, "I'll be home after your shift, Rhea." Claire remembers it. *Maya RS +10. FMS −10 (a glitch in view, on shift).*

*Then Irene's breathing changes. Rhea knows the pattern before the monitor does. Slow, deep, then nothing. A pupil goes wide.*

**RHEA:** Priya. Don't pull off. Come round.

*This is no longer a stroke call. Rhea knows, now, that it was a bleed. She does not say it. From here the clinical verbs stop. The only input is the compression hold.*

### Beat 3: The arrest (23:59)

*The game cuts to small things, not a fight scene. Priya's knees on the floor of the ambulance. The metronome on the defib. Claire pressed into the corner by the oxygen. Rhea counts out loud. Maya does compressions in turn with Priya, perfectly. She has done this a thousand times.*

*The player holds a button to keep compressions going. Letting go only pauses them; it changes nothing. At twenty minutes the monitor has been flat for long enough. Rhea looks at Priya. Priya nods.*

**RHEA:** Stop compressions. *(She checks the time on the monitor.)* Twelve nineteen.

*Priya writes 00:19 on the back of her glove in biro.*

*Maya does not stop.*

### Beat 4: Maya tries to fix her (00:19)

**RHEA:** Mum. Stop. She's gone.

**MAYA** *(still compressing, still counting under her breath):* She's not finished. She was in the middle of something. You can't leave someone in the middle.

*Rhea puts a hand over Maya's hands. Maya stops. She looks down at Irene, and then, slowly, her face clears. She has had an idea. It is the kindest idea she knows.*

**MAYA:** Her phone. Love, where's her phone? *(To Claire.)* Her messages. Voice notes, photos, anything with her voice on. Don't let the network cut it off, don't let anyone wipe it.

*She finds it herself, on the counter by the stretcher where Claire dropped it with Irene's keys. She holds it out to Claire to unlock, urgent, gentle.*

**MAYA:** They'll want an interview. You tell them what she was like. You tell them she was saying something to you. They'll put it back. *(Beat.)* They had me home in six months.

*Claire does not take the phone. She looks at Maya properly for the first time: the uniform that is not a uniform, the hands that stopped for eleven seconds on her mother's face.*

**CLAIRE:** Had you home.

*The phone lights up in Maya's hand: a lock screen, and the last message on it, from Claire to her mother at 22:51. Maya reads it out in the voice she uses for obs.*

**MAYA:** "Recycling's Thursday this week x." *(She turns the screen so Claire can see.)* There. See? We haven't lost her.

> **Choice R2b: the phone (no timer; moves no metric)**
> 1. **"Mum. Give it to me."** Rhea takes the phone off her and puts it in Claire's hands. Maya lets go at once, and looks at her empty hands as if they have done something wrong.
> 2. **"People don't come back, Mum."** **MAYA:** "I did." Rhea has no answer and gives none.
> 3. *Say nothing.* Rhea lets Claire answer. **CLAIRE:** "Put it down. Please. Put it down."

All three end the same way. Claire, to Rhea, not to Maya:

**CLAIRE:** What is she?

*Rhea doesn't answer. The choice sets nothing. It is there because the player has to answer something, and there is no good answer.*

### Beat 5: How people do it (00:25)

*Priya takes Maya by the elbow, gently, and walks her to the cab. "Come and sit with me, Maya. Come on." She does not explain anything.*

*Rhea kneels by the stretcher, beside Claire. She says it the way she was trained to say it, and the way she has said it more times than she can count, with the one plain word in it.*

**RHEA:** Claire, I'm so sorry. Your mum has died.

*Claire's hand goes to her mother's. Rhea does not move it. She closes Irene's eyes, folds the blanket down from her face so Claire can see her properly, and switches off the monitor so it stops beeping.*

**CLAIRE:** She was trying to tell me something.

**RHEA:** I know.

**CLAIRE:** What was it?

**RHEA:** I don't know. *(Beat.)* I don't think anybody gets to know.

*No choice. No one tries to finish Irene's sentence. Rhea sits on the floor of the ambulance with her back against the cupboards, and Claire holds her mother's hand, and nobody does anything for a long time. The game lets it run. There is no prompt to move on until the player stands Rhea up.*

### Beat 6: The cab (00:40)

*Irene is gone with the undertaker's private ambulance. The block is quiet. Priya is in the station car fetching paperwork. Rhea gets into the cab. Maya is in the passenger seat with her hands in her lap.*

**MAYA:** Did I do it right, love?

**RHEA:** You did fine.

**MAYA:** When it was me. *(Beat.)* Did someone keep going like that? For me?

*Rhea's phone is face down on the dash, where she left it at 22:00. Her mother's thread is on it.*

**RHEA:** No, Mum. Nobody was there.

*It is the truest thing she has ever told Maya, and it is also the lie. Maya nods, as if that is what she expected.*

**MAYA:** Then I'm glad I was there for her.

*Rhea starts the engine.*

### Beat 7: The form (06:00)

*The station, end of shift. Rhea writes Irene's PRF. Maya watches from the next chair. Time of death: 00:19, from Priya's glove. At* Last seen well *the cursor waits beside Claire's "This evening. I don't know."*

> **Choice: *Persons present* (no timer; moves no metric)**
> 1. List Maya.
> 2. Write "equipment fault".
> 3. Leave it blank.

The entry is chapter state. Ending logic never reads it. Executive Security files the PRF word for word in the DOYLE file, and three people read it:

| Entry | Vance, Day 4 | Vance, Day 10 | Claire, Day 22 |
|---|---|---|---|
| Maya | He has her name | He knew already when row 19 comes up | — |
| "Equipment fault" | He has the lie and the complaint's "third person" | Row 19 is how he finds her | "You wrote equipment fault." |
| Blank | He has the third person, and a blank where a crew member should have written her | Row 19 is how he finds her | — |

## Two ways of losing someone

The scene puts the Echo and the humans in the same small space and lets the player compare.

| | Maya (Echo) | Rhea, Priya, Claire (human) |
|---|---|---|
| What death is | A loss of data. Recoverable, if the records are kept | An ending |
| First move | Keep going. Then restore | Stop. Say the word "died" |
| What they reach for | The phone: the records | The hand: the body |
| Irene's last sentence | Must be finished, by somebody, from the files | Left unfinished. "I don't think anybody gets to know" |
| Comfort offered | "They'll put it back" | "Take as long as you need," by not moving |

Maya is not cruel. She is offering Claire the only thing she has evidence for: she died, and she came home. For an Echo, every loss so far has had a backup.

**The turn.** The humans are not better at this; they are only better at the first hour. Rhea licensed Maya. Leo had Julian home four months after the funeral. [[Aegis Biotech|Aegis]] is Maya's idea at the scale of a city. Claire is the first person in the game who refuses an Echo, and she says it in the complaint ("I don't want her home"). The complaint lands on Day 4 and is read in all three POVs.

## How Maya carries it

Maya does not forget Irene. The game never names this as growth; the player sees it in what she does next.

| When | What changes |
|---|---|
| Day 3, 07:40 | Two mugs, as always. Maya, setting them down: "Has somebody taken Mrs Doyle's phone in? Before they cut it off." Rhea pours hers away. In the kitchen drawer her mother's old phone is on charge. |
| Day 6, the wake | Maya insists on coming. Claire, at the tent's edge: "Not in here." Maya waits by the letterboxes. |
| Day 23, the platform | Julian goes down at the continuity station. Maya kneels anyway, two fingers at his wrist, past the laminated card (*Echo in difficulty: Do not treat*), and stays until Leo kneels. She does not ask for his backup. |
| Day 27, her own PRF | Maya fills in a blank PRF in block capitals, the way she watched Rhea fill in Irene's at 06:00 on Day 3: *Patient: Maya*, *Wishes: DO NOT RESTORE FROM BACKUP*. She turns it away from Rhea at *Persons present*. Priya witnesses it without reading past the name. Rhea reads the rest at 22:30 on Day 29, with *Time of death* left blank. |
| [[The Melancholic Ending]], 23:05 | Maya comes down from the clinic to the dying Julian. Two fingers at his wrist, no compressions, no request for a backup. "Don't fuss. I'll stay." The player, who saw her in the ambulance on Day 2, sees the difference. |

From fixing to staying to her own form. That is Maya's whole arc, and it starts here.

## Effects and what it feeds

R1: FMS +5 / −5. R2: *Calibrate*, Maya RS −5; *Keep*, Maya RS +10 and FMS −10. R2b, the compression hold and the PRF move nothing.

Claire's complaint (Day 4) always carries the Beat 4 line, and one more:

> "After Mum died, it asked me for her phone. It said they could have her home in six months. I don't want her home. I want her to be allowed to be dead."
>
> "There was a third person in the ambulance."

R1 and R2 add to its wording, never to whether she files it (proposed): *Maya first*, "They left her airway for forty seconds to see to it."; *Keep*, "It held my hand and called me Rhea."

| When | Who | What the call becomes |
|---|---|---|
| Day 4 | Rhea, Vance | Executive Security files the complaint as the DOYLE file, with Rhea's PRF and Irene's lock screen: the 22:51 text was sent over the flat's own Wi-Fi. It reaches Vance inside Kessler's file |
| Day 6 | Rhea | The wake on the void deck. By the tea urn Claire says to nobody, "I thought it was the pan lid." Rhea is the only one who hears it |
| Day 9 | Julian, Vance | *Incident M-0419* is the case study in every reviewer's induction pack, where only CONSISTENT will take. Kessler's slide, written after it: *Echo in crisis at any port → containment* |
| Day 11 | Rhea | "Nothing would have changed the outcome." A written warning; Maya is barred from riding along (D45) |
| Day 14 | Vance | The Keel file's one note: *design ref: unit 19 (M-0419)* |
| Day 16 | Rhea | Vance lays the DOYLE folder on her kitchen table ([[Scene - Rhea Meets Vance]]) |
| Day 22 | Rhea | The mediation room. "I read my mother's last message at ten past ten, and I finished the shift." / "Did you keep it? The message." / "Yes." / "Good." |
| Day 29, 20:30 | Vance | Kessler puts the file on the console: "I don't need to know if they're conscious. I need to know one won't freeze on the next stroke call." |
| Day 29, 22:40 | Rhea | If the bay alert reaches Security, Kessler's policy sends drones to the clinic glass |

## Design notes

- The player keeps compressions going by holding a button and cannot change the outcome by doing it. It is the same press-and-hold as Vance's Approve all and Rhea's door at 22:42 on Day 29: the player's hand is on the thing, and the thing is already decided.
- Every verb before the arrest gives correct clinical feedback, so the player learns the job works. After Irene's breathing changes, the only input is the hold (D47).
- Irene's unfinished "Tell the—" mirrors Rhea's mother's "I'll". Maya cannot bear an unfinished sentence because she is one. The game never draws the line between them; the player will.
- Rhea says "Your mum has died" without softening it. That is real paramedic practice, and it is the opposite of everything Aegis sells.
- Beat 6 is the cruellest line in Act I and it is technically true. Rhea's lie about the message is never a spoken lie; it is always a true sentence used to hide something. On a second play Maya's nod reads differently: she has read the thread in the windscreen for eighteen months, and she lets a true sentence stand.
- Claire's night is shown, never said. The camera gives the stair light and the slippers once and does not linger. A player who works it out does so from the DOYLE file and the wake.
- The scene reads no metric and sets no flag. Its weight is carried by the complaint, the PRF, Kessler's file and Maya's later behaviour, not by numbers.

## Proposed

From [[Canon]] and [[Story]], not proposed: the call and its times; Irene and Claire Doyle; the maisonette, the stair light and the slippers; Maya's severe glitch **[GDD]** and her loop; "Tell the—"; the verbs that stop at the arrest; the compression hold; "Stop compressions. Twelve nineteen." and Priya's glove; "She's not finished"; the phone, "in six months" and "Had you home."; the 22:51 text; "What is she?"; "Come and sit with me, Maya. Come on."; Rhea's "Your mum has died" and what follows; the cab at 00:40; the PRF and its three entries; the complaint's fixed lines; M-0419; and Claire upstairs, never said. R1 and R2 come from [[Act I - The Inciting Incident|Act I]].

Everything else is (proposed): the beat timings, the R2b options, the R2 gap line, the complaint's variable lines, Beat 6's opening exchange, and every number.

## Related

- [[Act I - The Inciting Incident]]
- [[Act II - The Intersection]]
- [[Rhea]]
- [[Maya]]
- [[Claire Doyle]]
- [[The Melancholic Ending]]
- [[Scene - Rhea Meets Vance]]
- [[Canon]]
- [[Story]]
- [[Revisions]]
