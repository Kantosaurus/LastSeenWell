---
tags:
  - worldbuilding
  - gameplan
  - mechanic
type: mechanic
---
# Symbiosis Tracker

[[Project Resonance|← GDD]] · [[The Synergy Mechanic]] · [[Narrative Architecture]] · [[Endings Matrix]] · [[Canon]]

Key: **[GDD]** = from [[Resonance GDD v0]]. Unmarked = [[Canon]] or [[Story]]. (proposed) = new in this note, open to change.

> A persistent UI element during chapter select screens that maps how choices in one character's chapter dynamically open or close physical pathways, dialogue options, or security levels in the subsequent character's chapter. **[GDD]**

The Tracker is the visible face of [[The Synergy Mechanic]] and of the GDD's cross-influences, Rules A–C. Its job is to make the player feel the web: the key-room door they forced as [[Julian]] is the reason Vance's lab door lamp is red, and the badge [[Dr Ethan Vance|Vance]] left on the pantry counter is the reason Julian walked in quietly. It shows each consequence as an **object whose state changes** between chapters (D57): a lamp, a mug, a form in a pocket. There are no bars, no band words and no numbers. The only date on it is the page of the tear-off calendar, the game's only countdown.

PTL, FMS, CD and RS run underneath (D51). They never appear on the Tracker, as a number, a bar or a word.

## When it appears

- **Between chapters**, as the chapter select screen. Chapter order is fixed: twenty-two chapters and a prologue, and when two POVs share an hour, the one that holds the bomb plays first ([[Story]]). The next chapter is highlighted. The prologue, "21:52", has no lane, so the Tracker first appears after Chapter 1 (proposed).
- **After each chapter**, the screen opens on a short resolve beat. Each object the chapter touched changes on screen, one at a time: the lamp flicks from green to red; the lanyard goes into the wash. Then a summary line: "Two things changed."
- **From the pause menu**, read-only (proposed). "Persistent" in the GDD is read as always reachable, not always on screen.
- **After an ending**, a last shelf shows every object in its final state (proposed). Then the title screen, which is [[Rhea]]'s chat list.

## What it shows

| Element | Shows |
|---|---|
| Lanes | One per POV: Julian 🤖, Rhea 🚑, Vance 🧪 |
| Columns | Sections in story order: [[Act I - The Inciting Incident\|Act I]] (Days 1–3, Chapters 1–5), [[Act II - The Intersection\|Act II]] (Days 4–14, Chapters 6–11), [[The Tipping Point]] (Days 15–16, Chapters 12–13), [[Act III - The Convergence\|Act III]] (Days 16–28, Chapters 14–20), [[The Climax]] (Day 29, 20:00–23:05, Chapter 21) |
| Nodes | Chapters, numbered. A braided chapter has a node in each lane it uses: Chapter 5 (Julian, Rhea), 12 (Vance, then Julian), 14 (all three), 16 (Julian, then Vance), 18 (Rhea, then Julian). The Climax is one node where the three lanes meet |
| Edges | Crossings, drawn from the source chapter to the chapter they land in. Each edge carries one object |
| Edge category | Path (physical route), Dialogue (option) or Security (level): the three GDD categories **[GDD]** |
| The tear-off calendar | Today's page of the Seventh Month. Always on screen |
| The shelf | Every object met so far, drawn small in its current state |

[[Maya]] and [[Leo]] get no lanes. Their consequences are objects: the second mug, Maya's PRF, the reset form, the Farewell card, the passenger seat.

## The objects

| Object | Where | Carries | States |
|---|---|---|---|
| The second mug | Rhea's kitchen, 07:40 | Maya's tea, which is drift; Rhea's state; Vance's row 19 and the retrieval | Poured away · one mug (purged, Day 11) · none (Priya's flat, Day 17) · left full and cold (FMS Frayed) · drunk ([[The Golden Path]]) |
| The reset form | Leo's flat, under the fruit bowl | The Day 1 letter's tick-box | Under the fruit bowl · burned at the void-deck burner on Day 28, in every run |
| The Farewell card | Leo's fridge | The booking: Day 29, 22:30, *Special requests: piano* | On the fridge from Day 2 |
| The passenger seat | Leo's car | Julian and Leo; the drive in rain | Empty · Julian's jacket · Julian in it (Day 29) |
| The drawer phone | Rhea's kitchen drawer | Her mother's line, still paid for | On charge · lights and goes dark ([[The Tragic Ending]]) |
| Maya's PRF | Maya | Maya's wishes | Blank · in her tunic pocket from Day 27 · turned to face Rhea at 22:30 |
| The lanyard | Leo's flat | Julian's Night Desk job, as reviewer 0412 | Collected Day 9 · in the wash, Day 13 |
| Vance's badge | The pantry counter, Day 15, 23:30 | Vance → Julian: the heist route (*The Badge*) | On the counter · taken home |
| The letter | Julian | The Day 1 flag letter; from Day 17, the key in its envelope | Number on the back (Day 21) · copied onto Rhea's glove (Day 23) |
| The tear-off calendar | Leo's flat | Julian's last dose; the Seventh Month | The only countdown |
| Vance's door lamp | Research wing | Julian → Vance (Lockdown); Rhea → Vance (Rule B); Kessler at his side (Watched) | Green · amber (Watched, or his terminal locked by Rhea's alert that day) · red (Lockdown, to Day 20) |
| Rhea's phone thread | Rhea | *Mum · 21:52*, and her reply | *Delivered*, unchanged until the ending |

An object joins the shelf the first time the player sees it in a chapter (proposed), so the badge does not appear until Day 15 and the PRF until Day 27. Crossings that land only on the night, such as Rule A's escort and drones, Rule B's routing of the 22:40 alert and Rule C's vault setting, are edges into the Climax and stay waiting (see Avoiding spoilers).

Rhea's phone thread is the last object in every run. Every ending closes on it, and the title screen is her chat list.

## Visual language

| Element | Look | Meaning |
|---|---|---|
| Played node | Filled, with its number | Done |
| Next node | Filled, with a focus outline | The chapter about to be played |
| Future node | Hollow, character, section and number only | Not reached. No title |
| Opened edge | Solid line, open-gate glyph, the object in its new state | The source choice made something available |
| Closed edge | Broken line with a cross, the object in its new state, old state struck through | The source choice removed something. It stays on screen so the player sees the loss |
| Waiting edge | Dotted line, the object as a grey outline with "?" | Not decided yet (see States) |
| Category glyph | Door (Path), speech mark (Dialogue), shield (Security) | Kind of consequence |
| Lane colour | One colour per character | Always paired with the lane label and icon. Never the only cue |

Edges take the source character's colour. A lane full of other characters' colours reads at a glance as "this chapter is shaped by someone else".

## Mock-up

Chapter select before Vance's part of Chapter 14, after a forced heist and Rhea's Hide.

```
 SYMBIOSIS TRACKER                                [ 16 ]  SEVENTH MONTH
 ======================================================================
            ACT I        ACT II        TIPPING PT   ACT III        CLIMAX
            d1-3         d4-14         d15-16       d16-28         d29

  JULIAN    (1)(2)(5)    (7)(9)        (12)         ( )( )( )( )----.
                                          \                          \
  RHEA      (3)(5)       (6)(11)       (13)\        ( )( )( )( )-----( )
                                            \                        /
  VANCE     (4)          (8)(10)       (12) '------>[14]( )( )------'

 ----------------------------------------------------------------------
 NEXT   VANCE  .  Act III  .  Chapter 14

 What changed on the way here
   ==X==  [Security]  DOOR LAMP       green > RED            from JULIAN

 Waiting on this chapter
   .....  [Path]      SECOND MUG      ?   depends on VANCE   to RHEA, Act III

 The shelf
   mug: poured away    form: under the fruit bowl    card: on the fridge
   seat: empty    lanyard: in the wash    badge: taken home    lamp: red
   drawer phone: on charge    thread: Delivered
 ----------------------------------------------------------------------
 (n) played    [n] next    ( ) ahead
 ----- opened    ==X== closed    ..... waiting

                                           [A] Play   [Y] Look closer
```

**Look closer** opens the focused object in plain words, from the receiving character's side: "Someone forced the key-room door last night. Your lab is sealed until Day 20." It names the cause, never the number behind it.

## States

| State | When | Label |
|---|---|---|
| Opened | The source choice made a route, option or security level available | The object and what is now possible: "Vance's badge: on the counter" |
| Closed | The source choice removed it | The object, old state struck through: "Vance's door lamp: ~~green~~ red" |
| Waiting | The source chapter is unplayed, or the edge depends on a band that can still change | The object as an outline, and who can change it: "Second mug · depends on Vance" |

Edges resolve at fixed moments. Choice-driven edges resolve at the end of the source chapter. Band-driven edges, such as the lamp going amber on a day Rhea's alert locks Vance's terminal (Rule B), or the second mug left full and cold while Rhea is Frayed, resolve at the start of the receiving chapter; until then the waiting edge reads "Changes when the chapter starts". The bands are fixed at 20:00 on Day 29, so edges into the Climax resolve inside Chapter 21, never on the Tracker.

## Avoiding spoilers

- Future nodes show character, section and number, never chapter titles.
- Waiting edges show which object and who can change it. Never the outcome or the condition.
- Labels are objects in the world ("Vance's door lamp: red"), never system text ("PTL ≥ 30"), never band words ("Noticed") and never designer words such as "Resonance" (D50).
- No metric appears, as a number, a bar or a word. The player reads the metrics in the world: the news and the drones (PTL), Rhea's work status and the second mug (FMS), the lamp and the KEEL slot on Vance's dry-run view (CD), an Echo's tells (RS). See [[Canon]], Metrics.
- The Climax is a single merged node labelled "Night of Day 29". Edges into it stay waiting until Act III ends, so the Tracker never shows what the night will offer: who escorts Julian, where the 22:40 alert goes, what the 21:40 signature does, or whether KEEL is lit.
- The Farewell card shows only as a card on a fridge. Nothing on the Tracker says what the cradle can do; the five plants do that in the chapters.
- No screen names or ranks an ending, and the Tracker shows no count of endings. After an ending it shows the last shelf, and the title screen keeps the ending's last message.

## Accessibility

- **Never colour alone.** Every state has a line style, a glyph and a text label. Every object has a text name beside its drawing.
- **Colour-blind-safe lane palette.** Check it under protanopia, deuteranopia and tritanopia simulation. The lamp's three states also differ in shape (circle, triangle, square).
- **List view.** One toggle turns the Tracker into a table of rows: "From Julian, Chapter 12, to Vance, Chapter 14. Security. Closed. Vance's door lamp, green to red." This doubles as the screen-reader view.
- **Controller and keyboard.** D-pad or arrow keys move node to node and object to object, and focus opens the detail panel. No hover-only information.
- **Reduce motion.** The resolve beat becomes a static before/after of each object with the summary line. The next node stops pulsing.
- **Skippable resolve beat.** The summary line always shows, even when skipped.
- **Text scaling to 200%.** Labels wrap, never truncate.
- **Audio.** Distinct tones for opened and closed edges, always captioned (proposed).

## Proposed

- The Tracker first appearing after Chapter 1, with no lane for the prologue.
- Objects join the shelf when first seen; a final shelf after each ending.
- Read-only access from the pause menu.
- What puts Julian's jacket on the passenger seat.
- Chapter replay from the Tracker after a first ending, with a warning that replaying rewrites every later chapter.

## Related

- [[The Synergy Mechanic]]
- [[Narrative Architecture]]
- [[Canon]]
- [[Story]]
- [[Public Threat Level]]
- [[Financial and Mental Stability]]
- [[Corporate Defiance]]
- [[Resonance Score]]
- [[Endings Matrix]]
