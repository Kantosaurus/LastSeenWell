Last Seen Well is a story game about one month in Jacinto, played as three people. Julian is an Echo, a copy of Leo's dead husband, and his last dose of stabiliser is running out. Rhea is a paramedic who keeps her dead mother's Echo, Maya. Vance is the scientist who approves the deletions. A prologue, played as Rhea's mother on the night of her stroke, comes first. Then 22 chapters take turns in a fixed order: about seven hours, at 30 to 60 minutes a chapter.

You walk in third person and act with your hands: pour tea, press a stamp, count a pulse. In typing scenes any key types the next letter of a line that is already written, and holding Backspace takes it away. In the prologue the message types itself.

At the moments that matter you get two to four answers. Nothing marks one as right, and silence can be one of them. A timer runs only in danger, and timers can be lengthened or switched off. The heaviest choices need a three-second hold. There is no rewind and no fail state.

<!-- Sources: design/gdd/game-concept.md (Elevator Pitch, Core Identity, Flow State Design); design/gdd/chapter-and-scene-flow.md (Overview, Core Rules 1, 12); design/gdd/exploration-and-interaction.md (Overview); design/gdd/small-hands-interactions.md (Overview, Core Rules 10, 11); design/gdd/dialogue-and-choices.md (Overview, Core Rules 6, 7, 9, 10, 12); design/quick-specs/prologue-stroke-sequence-2026-11-08.md; gameplan/Canon.md (Setting); website/src/app/page.tsx (controls note); website/src/app/plays.tsx -->

## Fidelity, Keep and Calibrate

An Echo is built from a dead person's records and from what the family said at interview. Aegis measures how closely it still matches the family's version of the dead, and calls it Fidelity. It appears only on Aegis paper and screens: Julian's letter on Day 1 reads "Fidelity 28". At 50 or below an Echo is due a memory purge. At 30 or below it is flagged, and its stabiliser stops.

When a conversation touches something the dead person knew, a memory comes up on an Aegis phone app, tagged with its source: *[family interview: Leo]*, *[voice memo, 2044]*. Keep lets the memory stay, and the Echo answers from it. Calibrate deletes it, and you watch the text erase. For Julian you choose as Julian. For Maya you choose as Rhea, coaching her mother.

Keep is safe unless a warning names a danger, such as "On a call". Then a timer runs, keeping makes the Echo glitch in front of people, and if time runs out Aegis calibrates. A deleted memory returns later as a gap: someone reaches for it, and it is not there.

<!-- Sources: gameplan/Canon.md (Naming; Echoes; Fidelity and the Anomaly Protocol; Resonance Triggers); gameplan/mechanics/Resonance Triggers.md (Source tags, Presentation, Timer, Effects, Gap lines, Hazard markers); gameplan/mechanics/Resonance Score.md (Fidelity: what Aegis sees); design/gdd/resonance-triggers.md (Overview, Core Rules 2, 4, 6, 7, 9, 10); website/src/app/world/page.tsx (Fidelity entry) -->

## The Night Desk

Through Wren, a sacked Aegis interviewer whose stall fronts for the Chorus, Julian takes a temp job on the Night Desk: a booth on the Floor of the Aegis building, as reviewer 0412.

Each clip arrives beside its reference, what the family gave at onboarding. You stamp it CONSISTENT or INCONSISTENT with a three-second hold. A wife laughs at a joke; her husband's interview says she never did. An exact match will take only CONSISTENT. A clip with no reference takes neither: *No reference available*.

There is no puzzle and nothing to fail. But each INCONSISTENT stamp becomes a row in Vance's Wednesday batch. The first shift ends at 08:14, and you then play Vance approving what your stamps built. Stamping one clip takes as long as approving forty rows.

<!-- Sources: gameplan/design/Julian Hacking Puzzles.md (What it has to respect, Getting the job, The booth, The stamp, The heist); gameplan/Canon.md (Naming; Characters); gameplan/Story.md (Chapter 7, Chapter 9); design/gdd/small-hands-interactions.md (Core Rules 1, 12); design/gdd/synergy-mechanic.md (Core Rule 13) -->

## The batch and the switch

Every Wednesday at 08:14 Vance reviews forty rows, each a relationship, a town and a Fidelity score. There is no button per row, only Approve all, held for three seconds. Opening a row first holds the clock and shows what that Echo did: Julian's logs the same twelve bars on the piano every night. For a targeted purge, Defer is a second hold with a typed reason.

On Day 16 Vance may change one sentence of the board's notice, and every version is true. Written plainly, it turns every Calibrate into Delete.

He also builds a patch, Keel, in sessions you place. A session can be caught, and you always see that coming: a red lamp on his lab door, or a locked login screen.

The switch is the deletion switch in control room B1. Its settings are RESTORE, ABSOLUTE, KEEL, the Targeted wipe, and step back. A dry-run view shows what each would delete, and a greyed slot gives its reason. Vance gets one setting, on Return Night: Day 29, Aegis's maintenance window.

<!-- Sources: gameplan/Canon.md (Naming; The Wednesday batch; The Notice; Commands; Keel; Return Night and the exemption; The switch at 23:00); gameplan/Story.md (Chapter 4, Chapter 10); gameplan/mechanics/Corporate Defiance.md (How the player reads it, Keel); design/gdd/dialogue-and-choices.md (Core Rule 9) -->

## Rhea's nights

Rhea works nights on a Civil Defence ambulance, and Maya rides along against policy. On a call every paramedic action works: the airway, obs, "When was she last seen well?". A memory that comes up on a call runs on a timer, and a glitch in front of a patient costs Rhea. On Day 11 Maya is barred from the ambulance.

Every night at 22:00 Rhea opens her mother's last message, with her own reply under it, marked *Delivered*. You type a line beneath, and Rhea holds Backspace until it is gone. At 07:40, after each night shift, Maya makes two mugs of tea. Rhea pours hers away.

After a shift Rhea writes a patient report form, the service's paper record of a call. One of its boxes, *Last seen well*, gives the game its name. After the Doyle call you choose what goes under *Persons present*: Maya's name, "equipment fault", or nothing. Aegis files it word for word, and it decides how Vance finds Maya.

When Rhea rings Aegis support after a glitch, the call can shield Vance that day or lock his terminal.

<!-- Sources: gameplan/Canon.md (Naming; The unfinished message; Characters; Rituals; The Doyle file); gameplan/Story.md (Chapter 3, Chapter 8, Chapter 11); gameplan/design/Scene - The Doyle Call.md (Beat 1, Beat 7); gameplan/mechanics/Financial and Mental Stability.md (What a "medical alert" is); gameplan/mechanics/Resonance Triggers.md (Hazard markers); design/gdd/small-hands-interactions.md (Core Rules 10, 11); design/gdd/synergy-mechanic.md (Core Rule 12) -->

## What your choices change

Four hidden tallies run under the story, never shown as a number, a bar or a word. You read them in the world:

- How dangerous people think Julian is: the news, Leo's car, the drones.
- Whether Rhea can keep paying for Maya and keep herself together: her work, the notices on her phone, a second mug left full and cold.
- How far Vance has turned against Aegis: the KEEL slot.
- How far each Echo has moved from its family's version: how they talk. Maya moves from her mother's "love" and "don't fuss" to opinions no file had.

At 20:00 on Return Night the tallies are fixed in broad bands. They decide which options exist that night and what each ending costs. They never pick the ending. A missing option shows why: a hand on a desk, drones at the glass.

Choices also cross between lives, landing in someone else's next chapter as an object: one mug on the counter instead of two. Between chapters a screen shows three small rooms, Leo's flat, Vance's desk and Rhea's kitchen, with a thread to the object that changed. It does not say how. You find out in the next chapter.

<!-- Sources: gameplan/Canon.md (Metrics; Bands; Symbiosis Tracker; The chain); gameplan/Story.md (Systems that survive); gameplan/mechanics/Public Threat Level.md, Financial and Mental Stability.md, Corporate Defiance.md, Resonance Score.md (Tells); gameplan/mechanics/The Synergy Mechanic.md (The domino principle); design/gdd/hidden-metric-bands.md (Overview); design/gdd/synergy-mechanic.md (Overview); design/gdd/symbiosis-tracker.md (Overview, Core Rules 2, 5, 6) -->

## Two scenes up close

### The Doyle Call

Day 2, 23:30: a stroke call. Maya kneels to hold Irene Doyle's airway, as she did for thirty years, and her own memory bleeds. Her thumb types on her empty palm, and she loops: "Somebody ring Rhea. She's on shift." This happens in every run. You choose whether Rhea takes the airway or steadies Maya. In the ambulance Maya's memory comes up under a timer, her mother's teaching: "Stroke: ask when last seen well. Never when found."

When Irene's breathing changes, the clinical actions stop. The only input left is holding compressions, which changes nothing. Rhea calls time of death at 00:19. Maya keeps going, then asks for Irene's phone so Aegis can have her home "in six months". Rhea tells the daughter, "Your mum has died."

The actions work until the arrest, so you learn the job works. Then the hold is the same gesture as Vance's Approve all: your hand is on the thing, and it is already decided. An Echo and three people meet the same death in one small space. Maya reaches for the phone. The humans reach for the hand.

### Rhea Meets Vance

Day 16, 07:40. Vance knocks on Rhea's door, and his first line depends on what Julian did that night. He asks to scan Maya, and his reader is the only number in the scene. His question about feeling unwell sets off a memory, which Maya speaks before any prompt. There is no warning and no timer, because a kitchen is not dangerous, so Keep is safe. The question is what Rhea lets him see.

Then he lays the Doyle file on the table, the daughter's complaint with Rhea's form inside, and offers to steady Maya under his own name. Rhea trusts him or shuts the door. Hiding Maya is not the wrong answer: it costs Rhea, but it is not a mark against her. The memory comes before the offer, so you decide about Vance straight after seeing what he saw. The knock lands at 07:40, the minute Rhea came home and found her mother. The scene never says so.

<!-- Sources: gameplan/design/Scene - The Doyle Call.md (At a glance, Beats 1 to 5, Two ways of losing someone, Design notes); gameplan/design/Scene - Rhea Meets Vance.md (At a glance, Entry state, Beats 1 to 4, Exits, Design notes); gameplan/Canon.md (Irene Doyle; Rituals); gameplan/Story.md (Chapter 3); design/gdd/resonance-triggers.md (Core Rule 17) -->

## Spoilers: how the systems pay off

- The memory in Rhea's kitchen is her mother's last message. Nobody gave it to Aegis. Maya rebuilt it from reading Rhea's phone in the night windscreen, so it carries the tag *[no source]*. Calibrate cannot delete it. Maya knows, and has kept quiet so that Rhea never had to read it alone.
- No choice saves Irene Doyle: it is a bleed.
- After the key theft, Return Night becomes a restore of every Echo to its onboarding backup. RESTORE brings back every deleted memory and loses what the Echoes grew. ABSOLUTE deletes every Echo and backup. KEEL lifts the stabiliser lock and stops the comparing, but it grows only from Maya's *[no source]* memory, and it strips her of everything the family gave.
- Maya's goodbye is built from the memories you kept, with a gap for each one deleted. In every run Rhea confesses that she read her mother's message.
- There are five endings. No screen names or ranks them, and each closes on Rhea's phone.

<!-- Sources: gameplan/Canon.md (The unfinished message; Irene Doyle; Commands; Keel; Return Night and the exemption; Resonance Triggers; Endings; Naming); gameplan/mechanics/Resonance Triggers.md (The fragment with no source, Maya's goodbye); gameplan/design/Scene - The Doyle Call.md (The fixed fact) -->
