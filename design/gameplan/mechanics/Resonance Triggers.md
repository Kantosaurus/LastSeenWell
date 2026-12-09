---
tags:
  - worldbuilding
  - gameplan
  - mechanic
type: mechanic
---
# Resonance Triggers

[[Project Resonance|← GDD]] · [[Resonance Score]] · [[Echoes]] · [[The Synergy Mechanic]] · [[Canon]] · [[Story]]

Key: **[GDD]** = from [[Resonance GDD v0]]. Unmarked = [[Canon]]. (proposed) = new in this note, open to change.

> During intense conversations, characters running Echo software will experience sensory overload (remembering fragments of a life that isn't technically theirs). The player must choose between System Calibration (suppressing the memory to remain logical/objective) or Emotional Integration (leaning into the chaotic human emotion, raising their "Deviance/Resonance" score but risking mechanical stability). **[GDD]**

The GDD calls this "the Quick-Time Dilemma". "Resonance Trigger" is designer vocabulary only (D50): no screen in *Last Seen Well* uses the word. In the game a trigger is Aegis's own prompt on Aegis's own screen, offering ***Keep*** or ***Calibrate*** (D46). *Keep* is the GDD's Emotional Integration; *Calibrate* is its System Calibration. Both options cost something the player can see before choosing. *Calibrate* costs the memory. *Keep*, in a dangerous place, costs a glitch.

## Who it applies to

| Echo | When | The prompt | Who chooses |
|---|---|---|---|
| [[Julian]] | His own chapters | Aegis's self-maintenance prompt | The player, as Julian |
| [[Maya]] | [[Rhea]]'s scenes | Rhea's licensee app | The player, as Rhea coaching her. Rhea's coaching line follows the choice |

[[Dr Ethan Vance|Vance]], [[Leo]], Rhea, Kessler and Claire are human and never trigger. Vance can watch Maya trigger, though, and on Day 16 that matters (see Why Keep).

The Night Desk stamp is not a trigger. Julian judges other units' fragments there, and RS does not move ([[Julian Hacking Puzzles|The Night Desk]]).

## Trigger conditions (proposed)

- **Intense conversation only.** Conflict, grief, confession, or talking under threat. Never in silent walking or pure action.
- **A memory cue.** Something in the scene the dead person knew: a song, a place, a phrase, a smell, a uniform. The writer names the cue in the script.
- **Rationed.** At most one per scene, two to four per chapter.

## Source tags

Every fragment shows where it came from. There are three kinds:

| Tag | Meaning | Example |
|---|---|---|
| **[family interview: X]** | What a family member said at onboarding | *[family interview: Leo]*: every crash fragment, with the two of them singing |
| **[record: kind, year]** | Something the dead person left: messages, photos, voice, medical and work records. Kind-and-year tags are records | *[voice memo, 2044]*, *[phone log, 2046]*, *[work notes, 2038]* |
| **[lived: date]** | Something the Echo perceived itself | *[lived: Day 28]*: the mynas in the car-park tree |

**[no source]** belongs only to Maya's message (see below).

An Echo's lattice is partly the survivors' version of the dead: what the family handed over, what it held back, and what it said at interview. Leo added a false memory. Rhea removed a true one. Kessler gave Aegis her father as he was before her mother died. Interview fragments are that version in its plainest form. Resonance is movement away from the survivors' version; Fidelity is Aegis's word for staying inside it.

Writer rules:

- An interview fragment plays in the voice of the family member who gave it, not the dead person's. Leo's crash fragment is Leo, at the onboarding desk, telling it.
- *Calibrate* keeps the Echo inside the family's version. *Keep* is where the Echo can find the seam: doubt it, add to it, or answer it in his or her own words.
- Julian can also search his own lattice by tag, from Day 4 ([[Julian Hacking Puzzles|The Night Desk]]). *Singing* returns only *[family interview: Leo]*.

## Presentation

1. The cue lands. Sound drops out, the other speaker freezes mid-line.
2. The fragment plays: text on screen with its source tag, in the voice of whoever supplied it.
3. Aegis's prompt appears: *Keep* or *Calibrate*. There is no number on screen: no score, no risk label, no percentage. In a dangerous place a **hazard marker** sits over *Keep* and names the danger ("Aegis security in sight", "On a call"), and a timer runs.
4. The timer, when there is one, starts only once the fragment has finished displaying, so reading speed is never punished. The fragment text stays on screen.
5. On *Calibrate* the fragment text erases itself, left to right, before the scene resumes. The player watches the memory go.

**The plain Notice.** If Vance writes the Notice plainly on Day 16, every *Calibrate* reads ***Delete*** from Day 17. The effect and the numbers are the same.

## Timer

There is a timer only in danger: on a hazard-marked trigger. Everywhere else the prompt waits for input.

| Setting (proposed) | Length |
|---|---|
| Standard (default) | 8 seconds |
| Extended | 16 seconds |
| Off | Waits for input |

The setting sits in accessibility options and can change at any time without penalty. With the timer off there is no timeout.

**Timeout.** If the timer runs out, the firmware decides: *Calibrate*, with a brief *FIRMWARE OVERRIDE* flash. The fragment is deleted like any other. If you do not choose, [[Aegis Biotech|Aegis]] chooses for you, and it always chooses suppression.

## Effects

| | *Calibrate* **[GDD: System Calibration]** | *Keep* **[GDD: Emotional Integration]** |
|---|---|---|
| [[Resonance Score]] (RS) | −5 | +5 for a minor fragment, +10 for a core one. The writer sets it |
| The fragment | Deleted from the live lattice. The onboarding backup still holds it, so a RESTORE brings it back | Kept |
| No hazard marker | Safe | Safe |
| Hazard marker | Safe | Always a visible glitch (see Hazard markers) |
| In the scene | The Echo stays level and says the family's line | The Echo speaks from the memory |
| Later | A gap line, when someone reaches for the deleted memory | A sentence in Maya's goodbye; Julian's words at the columbarium gate in [[The Golden Path]] |

RS shows only as tells: Julian moves from the original's phrases to his own words and habits; Maya moves from her mother's "love" and "don't fuss" to opinions the files never had, and to disagreeing with Rhea. Maya's Day 10 purge, if Vance approves it, is not a trigger: RS −10 and her drift deleted, relearned by Day 14 ([[Resonance Score]]).

### Gap lines

Every *Calibrate* pays off later as a gap. When someone reaches for the deleted memory, it is not there.

- Leo or Rhea: "You don't remember the—"
- Maya: "I don't think I was there."

A writer who scripts a *Calibrate* scripts its gap line, in a later scene, with the person the memory belonged to. A *Calibrate* late in the game can pay off in an ending instead. The examples below each carry one.

### What the switch does to fragments

On Return Night the setting at 23:00 decides what survives ([[The Climax]]).

| Setting | Deleted fragments | Family-given fragments | What the Echo grew |
|---|---|---|---|
| RESTORE | Back, from the backup | Back, whole | Gone, and Maya's [no source] with it |
| KEEL, in Maya, the carrier | Stay gone | Burn, from the bottom up | Kept: what is *[lived]* |
| KEEL, in every other networked unit | Stay gone | Kept; the comparing stops | Kept |
| Targeted wipe (Maya only) | Stay gone | Kept | Kept; only her glitch log goes |
| ABSOLUTE | Gone | Gone | Gone |

## Hazard markers

The GDD's "risking mechanical stability" **[GDD]** is visible and deterministic. There is no hidden roll.

A trigger shows a hazard marker, with its timer, when the context is dangerous:

- an emergency call (Maya on shift with Rhea, until she is barred on Day 11);
- the heist (Julian, Day 16);
- in sight of Aegis security, the Front and the Floor included.

Keeping under a hazard marker always causes a visible glitch **[GDD: neural glitch]**: the lattice and body fall out of sync, and the Echo freezes, repeats a line, misfires, or has memory bleed (acting out the memory as if it were happening now).

| Echo | The glitch costs |
|---|---|
| Julian | He makes noise: +5 [[Public Threat Level]], or +10 in the heist |
| Maya | She glitches in view: −5 [[Financial and Mental Stability]], or −10 on shift or in public. While the Day 16 damper holds (Trust, about ten days), half that (proposed) |

With no hazard marker, *Keep* is safe. *Calibrate* is always safe.

After a Maya glitch, Rhea gets one follow-up response. Handling it calmly earns the usual +5 FMS for calm handling (proposed amount). If Rhea then rings Aegis support about the glitch, that call is a medical alert, and Rule B decides whether it covers Vance or locks his terminal that day ([[The Synergy Mechanic]]).

## Why Keep

*Keep* needs a real upside, or players will always calibrate. It has several:

- **Lines that reach people.** Some scenes need the Echo speaking from the memory: reaching Leo, answering Wren at the stall, letting Rhea hear what the interview left out.
- **Vance as witness.** On Day 16, in Rhea's kitchen, a *Keep* in front of Vance leans the scene towards Trust (the Lean counter), and a Lean towards Trust adds to [[Corporate Defiance]]. He sees emergent consciousness, not a fault. See [[Scene - Rhea Meets Vance]].
- **Julian's words on Day 30.** Keep the Day 1 voice memo and, in The Golden Path, Julian knows whose words he chooses at the columbarium gate. Calibrate it and he says them without knowing.
- **Maya's goodbye.** Her last words are built from the fragments the player kept.
- **The memory stays.** Only a RESTORE brings a deleted fragment back, and it brings back everything else the family gave with it.

*Calibrate*'s upside is safety. In a hazard-marked scene it is the only way to stay quiet.

## Maya's Refusal

The first time the player picks *Calibrate* for Maya while her RS is 65 or more, she refuses. A timeout counts as picking it (proposed).

> RHEA: Mum. Look at me. Count the cupboard doors.
> MAYA: No, love. Not this one.

It resolves as *Keep*: the RS gain, the fragment kept, and a glitch if there is a hazard marker. It happens once per game and sets the flag Maya's Refusal, which [[The Climax|her goodbye]] reads. With *DO NOT RESTORE FROM BACKUP* on her own form on Day 27, it is one of the two times she says no.

## The fragment with no source

One fragment in Maya's lattice is tagged **[no source]**, the only one in Jacinto: her mother's last message.

- Two years ago, Rhea's mother texted her at 21:52: "face feels funny… don't fuss… finish your shift, love, I'll". It stops there. Rhea read it at 22:10, replied *on a job, ring you after x*, finished the shift, and tells everyone she never saw it. Before handing her mother's phone to Aegis she deleted the chat from its list without opening it, and she never mentioned the message at interview. The player sees it on Rhea's phone on Day 2 at 22:00, in the ambulance cab.
- For eighteen months Maya sat behind Rhea in the cab at 22:00 and read the message, the reply and its time backwards in the night windscreen. The firmware logs reflections as noise, so the fragment she rebuilt has no source. It is the only memory nobody handed Aegis.
- When a trigger reaches that evening, Maya rebuilds the words herself, one at a time on the fragment panel, word for word, and the cursor stops after "I'll". There is nothing past it to rebuild: her mother never wrote it. Only Rhea knows the rebuilt words are exact.
- **It cannot be deleted.** Calibrating it costs RS −5 like any other trigger, but there is nothing in the files to erase, and Maya rebuilds it next time. Purges miss it too, because it is not a record. It has no gap line. It is the gap.
- On Day 16, in front of Vance, she gets furthest. In every run she says it as the fragment fires: "I saw it in the mirror. I sat on the edge of the bath and I texted you. I told you to finish your shift because—". She stops and looks at Rhea, not the window. The message never said *because*. Vance's reader shows *[no source]*; he says nothing. The *Keep*/*Calibrate* prompt comes after the line, as it does after Julian's grab on Day 3: *Calibrate* costs RS −5 and deletes nothing lasting. Rhea then gets an untimed choice that moves no metric: "Did she really think that?" · "You're guessing." · take her hand. See [[Scene - Rhea Meets Vance]].
- It is why Keel can grow only in Maya: it is the one fragment in Jacinto with no family reference to compare against.

## Maya's goodbye

Her last trigger, at the clinic port at 22:35 on Return Night, is different from every other:

- no timer, no hazard marker;
- no *Calibrate*: Rhea's "Stay with it, Mum. Tell me what you remember." is the only line;
- it moves nothing. The bands were fixed at 20:00, and nothing on Day 29 moves anything.

Her words are assembled from the fragments the player kept, in the order they were kept, with a gap wherever they calibrated. If Maya refused a *Calibrate*, that fragment comes last before the message, and she names it as hers: "That one I kept myself." (proposed). It ends: "Face feels funny. Don't fuss. Finish your shift, love. I'll—". Then Rhea confesses, in one of three forms, and Maya answers, "I know, love." Every mix of kept and deleted fragments needs writing; that is logged in [[Open Questions]].

The goodbye is a full bleed, with no damper in her (on Trust, the Day 16 damper wore off days ago), and at 22:40 the port logs the end of it as *Echo in crisis · bay 2* (Rule B).

## Example script: Julian, Day 1

```
SCENE    Act I / Julian / Leo's flat, Day 1, 07:10
         Two envelopes on the mat. Leo opens Aegis's first, in the
         hall, his back to the room. Julian is at the upright piano.
CUE      LEO   (not turning round) Give me a minute.

>> TRIGGER   Julian · Aegis self-maintenance prompt
   FRAGMENT  [voice memo, 2044]   (the original Julian's voice)
   "Leo, it's me. I'm outside the hall. I can hear you playing
    through the wall. Take as long as you want. I'll wait."

   [KEEP]       RS +10 (core)
   [CALIBRATE]  RS -5
   (no hazard marker, no timer)

IF CALIBRATE   (fragment deleted)
JULIAN   plays the twelve bars. They stop on the first chord of
         bar twelve.
         -> GAP LINE, Day 27, the last lesson (proposed):
            LEO     You used to wait outside the hall. You don't
                    remember the—
            JULIAN  Tell me.
         -> Day 30, The Golden Path: Julian says the memo's words at
            the columbarium gate without knowing whose they were.
            Only Leo knows.

IF KEEP   (fragment kept)
JULIAN   Take as long as you want.
         Leo turns round. Julian watches relief, then shame, cross
         his face.
         -> Day 30, The Golden Path: Julian knows whose words he is
            choosing to say at the gate.
```

The fragment is a record, not the family's version, and it is true. The twelve bars are Julian's own: the original never played.

## Example script: Julian, Day 3

```
SCENE    Act I / Julian / The Front, appeal desk and waiting area,
         Day 3, 15:00
         Two seats down, Maya loops: "Somebody ring Rhea. She's on
         shift." Rhea is in a seat across the waiting area. A
         security guard leans by the lift.
CUE      CLERK  The review was completed this morning at 08:14.
                The flag is final.

>> TRIGGER   Julian · Aegis self-maintenance prompt
   FRAGMENT  [family interview: Leo]   (Leo's voice)
   "He hated hospitals. In waiting rooms he'd hold my hand and
    pretend it was for me."

   Before the prompt can be answered, Julian's hand has closed on the
   wrist of the woman beside him. The reflex is his. It is on the
   critical path, and no flag gates it.
MAYA     stops looping. She turns his wrist over, two fingers on it,
         lips moving, counting to fifteen. There is nothing to count.
MAYA     You're all right, love.
JULIAN   tells her, not Leo, that he is frightened.

   [KEEP]       RS +5
                /!\ HAZARD: Aegis security in sight
   [CALIBRATE]  RS -5
   (8s, timeout = CALIBRATE)

IF CALIBRATE   (fragment deleted; the grab already happened)
JULIAN   lets go. The fragment erases itself. Nobody looks up.
         -> GAP LINE, Day 29, 21:00, the same waiting area (proposed).
            Leo holds his hand out across the armrest.
            LEO     You always— You don't remember the—
            JULIAN  No.

IF KEEP   (fragment kept; hazard glitch)
JULIAN   freezes, mid-breath, his hand still round her wrist. The
         guard straightens. -> PTL +5
         -> Day 29, 21:00, the same waiting area (proposed): Julian
            takes Leo's hand before the escort comes, and knows
            whose habit it was.
```

The same minute plays again from Rhea's chair: Maya's lips counting to fifteen on a wrist with nothing in it, and Rhea looking away before fifteen.

## Example script: Maya, in Rhea's scene

```
SCENE    Act II / Rhea / Rhea's flat, Day 5, 3 a.m.
CUE      Rhea rubs her jaw over the licence arrears. Two line items:
         Mobile line (Mum): $12.90/month. Niche lease (Mum):
         auto-renewed.

MAYA     You've read that letter four times. Is it the licence?
RHEA     It's fine. Go back to standby.
MAYA     You're doing the thing with your jaw. You did that when
         you were six and had the fever—

>> TRIGGER   Maya · Rhea's licensee app
   FRAGMENT  [family interview: Rhea]   (Rhea's voice)
   "She did a double shift the night I had a fever. Came home
    at six with her badge still on and sat on the floor by my
    bed till I woke up. She never said she was tired."

   [KEEP]       RHEA  Stay with it. Tell me what you remember.   RS +5
   [CALIBRATE]  RHEA  Mum. Look at me. Count the cupboard doors. RS -5
   (no hazard marker, no timer)

IF CALIBRATE   (fragment deleted)
MAYA     Six doors. (flat) Your account is two months in arrears.
         Options: an extra shift, a loan, or the stock in the bag.
         -> Day 8, the drug bag: the third option has already been
            said aloud (proposed)
         -> GAP LINE, Days 17-21, Rhea shivering after a soaked
            shift (proposed; if FMS Frayed has her signed off
            sick by then, it moves to the Day 23 platform):
            RHEA    You sat on the floor by my bed all night. With
                    your badge on.
            MAYA    Did I? (beat) I don't think I was there.

IF KEEP   (fragment kept)
MAYA     I sat on the floor. My back was killing me. (beat)
         Don't take anything from that ambulance, love. I didn't do
         double shifts so you could lose your badge.
         -> opens Rhea's line "Then help me find another way"
```

The fragment comes from Rhea's own onboarding interview: "She never said she was tired." Keeping it, Maya says what the interview left out. Writers should use this often: it is where the survivors' version in the lattice becomes visible, and where Maya starts to step out of it.

## Example: Maya's goodbye

```
SCENE    Return Night / Rhea / Clinic port, bay 2, Day 29, 22:35
         (bands fixed at 20:00; Maya's form turned to face Rhea at
         22:30; Rhea's phone on her knee, open on the thread)

>> TRIGGER   Maya
   no timer · no hazard marker · no Calibrate

RHEA     Stay with it, Mum. Tell me what you remember.
MAYA     (one line per kept fragment, a gap per deleted one; this run:)
         I held that woman's head in your ambulance,     Day 2, kept
         and I knew what time she was last well.
         I counted a man's pulse twice.                  Day 23, kept
         He hasn't got one.
         There was a night you had a fever.              Day 5, deleted
         I don't think I was there.
         That one I kept myself.                         the Refusal
         Face feels funny. Don't fuss. Finish your
         shift, love. I'll—                              [no source]

   Rhea, one of three:
   [SAY IT]     "I said I'd ring you after. I didn't ring."
   [TYPE IT]    "didn't ring" under her 22:10 reply, unsent
   [HER HAND]   take her hand

MAYA     I know, love.
         Her thumb rests on Rhea's phone, over the word Delivered.
         -> 22:40: the bleed ends; the port logs Echo in crisis · bay 2
```

## Related

- [[Resonance Score]]
- [[Echoes]]
- [[Julian]]
- [[Maya]]
- [[Rhea]]
- [[Public Threat Level]]
- [[Financial and Mental Stability]]
- [[Corporate Defiance]]
- [[Scene - Rhea Meets Vance]]
- [[Julian Hacking Puzzles|The Night Desk]]
- [[The Climax]]
- [[Themes]]
- [[Story]]
- [[Canon]]
