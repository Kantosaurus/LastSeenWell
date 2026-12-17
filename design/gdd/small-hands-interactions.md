# Small-Hands Interactions

> **Status**: Designed — pending design review
> **Author**: user + Claude (game-designer)
> **Last Updated**: 2026-11-08
> **Last Verified**: 2026-11-08
> **Implements Pillar**: Small Hands; Intertwined Fates

## Summary

Small-Hands Interactions are the game's verbs: giving the food, pouring the tea,
feeding the pet, stamping a clip, pouring the second mug away, typing a draft and
holding backspace, counting a pulse. Each is a held press on an intimate object,
and the object itself shows how far along she is: never a bar, never a number.

> **Quick reference** — Layer: `Feature` · Priority: `MVP` · Key deps: `Input, Exploration & Interaction, Character Performance`

## Overview

When the player uses something that needs her hands (the kettle, the stamp, the
man at the bus stop), Exploration hands the moment to this system. She takes the
thing up, and the player then **holds** the Use key to do it: the kettle tips and
the mug fills, the stamp goes down, the bag goes out until the man's hand closes
on it. Let go early and the motion stops or eases back; press Back and she puts
the thing down, with nothing lost but the moment. When the act completes, the
system tells Exploration once, and the fact it stands for (the food was given,
the clip was stamped INCONSISTENT) is recorded by the beat that offered it.
Typing is the one verb that is not a hold: each key types the next letter of an
authored line, and holding Backspace takes it away again. There is no failing, no
timing window and no score: only how long she keeps her hand there.

## Detailed Design

### Core Rules

1. **The verb set is closed, and every verb is one of three kinds.** A *Commit*
   verb completes when a hold reaches full (Formula 1). A *Pour* verb moves a
   level in an object while held (Formula 3). A *Type* verb runs in Typing mode
   (Rules 10–11). A new verb is a data row of one of these kinds, never a new
   kind or a new key.

   | Verb id | Kind | First use | Prop, hand | Hold | Completes when | Tier |
   |---------|------|-----------|------------|------|----------------|------|
   | `give` | Commit | Prologue, the man at the bus stop | food bag, right | `GiveHoldTime` 1.5 s | the man's hand closes on the bag | MVP |
   | `make_tea` | Pour (fill) | Prologue, the kettle | kettle, right | to `PourTarget` 0.85 | the mug is filled | MVP |
   | `feed` | Pour (fill) | Prologue, the pet's bowl | food bag, right | to 1.0 | the bowl is full | MVP |
   | `stamp` | Commit | ch09, booth 14 | the stamp, right fist | `HoldConfirmTime` 3.0 s | the stamp bottoms on the pad | MVP |
   | `pour_away` | Pour (empty) | ch11, 07:40, the sink | the second mug, right, by the handle | to 0 | the mug is empty | MVP |
   | `type_draft` | Type | Rhea, 22:00 | phone in the left hand, right thumb | Advance; Erase held | the field is empty again after typing | Vertical Slice |
   | `count_pulse` | Commit | a patient's wrist (Open Questions 9) | two fingers of the right hand, no prop | `PulseCountTime` 15 s | fifteen seconds counted | Vertical Slice |

   Each row lives in the verb data file: id, kind, prop and grip, hand, the hold
   time or pour values, and three clips (take-up, done, put-down). The **Outcome**
   is not here: it is on the Exploration interactable row that names the verb, so
   one `stamp` verb serves every stamp on the desk.

   **Not verbs.** Running the bath stays an Exploration *Act* (both taps, about
   2.5 s): one press, nothing to hold, and the evening must reach the bath edge
   briskly. Putting the kettle on is an Act too (Rule 13). In the prologue's
   stroke the message types *itself* in Watch; that is Scripted Sequences and
   Phone UI, not `type_draft`. *Approve all* at 08:14, and later Sign and
   Authorise, are Dialogue & Choices Hold choices, not verbs.

2. **A verb starts from Exploration, never by itself.** On `InteractionStarted`
   with a verb id, Small-Hands requests Hands (or Typing for a Type verb), then
   plays the take-up clip: she lifts the kettle, closes her fist on the stamp,
   takes the bag from her coat. Character Performance attaches the prop to the
   named hand under its contact rule. During take-up, Use and Back are ignored.
   One verb runs at a time.
3. **Use to take up, hold Use to do.** The press that started the verb is spent
   on taking up: Input ignores a key held across a mode change until its next
   key-down (Input Rule 5). So every verb is two gestures, a press and then a
   hold, and that is the intent: the first press is *she reaches*, the hold is
   *she does it*. After take-up the verb is **Ready**. The first time a verb id is
   Ready in a playthrough, the prompt shows the Use glyph marked *hold* and one
   word ("Pour", "Give", "Stamp"); it hides on the first *held* and does not
   return for that verb id.
4. **The motion starts on key-down.** Small-Hands reads Use *pressed* to start
   the motion at once (the kettle begins to tip), *held* for the duration, and
   *released* or *cancelled* to stop. A tap shorter than `HoldThreshold` moves
   the object a little and eases back: the screen teaches "hold this" without
   words, as Dialogue's hold fill does.
5. **Commit verbs fill, and only full counts.** While Use is down, `HoldProgress`
   (Formula 1) rises from where it was. It drives one physical thing: the stamp's
   press depth, how far her arm holds the bag out, how settled her fingers are on
   the wrist. At 1 the verb completes. Released before 1, progress drains
   (Formula 2) and the object eases back; nothing is recorded. A new press
   resumes from the drained value.
6. **Pour verbs move a level, and the level stays.** While Use is down, the
   vessel tips and the level moves (Formula 3). On release the vessel comes
   upright and the level stays where it is. The level belongs to the object for
   the rest of the scene: put the kettle down at half and the mug stays half
   full; come back and pour the rest. At `PourTarget` the vessel rights itself on
   its own and the verb completes. Nothing can overfill or spill: there is no
   wrong amount.
7. **Completion reports once.** At completion the done clip plays (the stamp
   lifts, the kettle goes back on its base, the mug is rinsed and set on the
   rack), then the put-down. Small-Hands reports *completed* to Exploration
   exactly once and requests Explore. Exploration hands the row's Outcome to
   Chapter & Scene Flow, which applies it to Game State (Game State Rule 6).
   **Small-Hands writes nothing to Game State itself.**
8. **Back puts it down.** Back in Ready, or during a hold (Input then reports
   the hold *cancelled*), plays the put-down clip, reports *cancelled* once and
   requests Explore. Nothing is recorded and the interactable stays available.
   Commit progress is lost; a Pour level is kept (Rule 6). In Typing, Back is
   right mouse or face-right only (Q types).
9. **Interruptions.**
   - **Watch** (a sequence takes over): the verb reports *cancelled* on the same
     frame, nothing is recorded, and the prop is placed at its rest point on the
     cut. In the MVP no sequence can start during a verb; this is the safe
     default.
   - **Menu** (overlay): Input cancels a hold in progress. Small-Hands treats it
     as a release (Commit drains, Pour stops), the world freezes, and on Resume
     the verb is Ready. A paused hold never counts (vault accessibility rule).
   - **Hold-to-toggle** (Accessibility): Input delivers *held* durations as if
     the key were down. Nothing here changes.
10. **Typing: any key types the next authored letter.** In Typing the phone is
    in her left hand and her right thumb types (Character Performance Rule 11).
    Each Advance adds the next grapheme of the authored line, plus any spaces
    that follow it, so every press makes a letter. Which key was pressed never
    matters. When the line is complete, Advance does nothing. If letters have
    been erased, Advance retypes the authored line from the current length: the
    same words come back. Phone UI draws the field.
11. **Erase: hold Backspace and it goes.** Erase removes graphemes from the end
    (Formula 4): one on key-down, then a steady run. Releasing stops it. The
    `type_draft` verb completes when the field becomes empty by Erase after at
    least one letter was typed: the player decides how much of the line she
    writes before she takes it back. Back leaves the draft in the field for the
    rest of the scene and records nothing. There is no Send in the MVP or the
    Vertical Slice drafts (vault: "Rhea holds backspace").
12. **The stamp: two stamps, chosen by looking.** On the booth desk sit two
    stamps, CONSISTENT and INCONSISTENT, each its own Exploration interactable
    with its own Outcome. Julian is seated; Look moves his focus between them,
    and Use takes up the one he is looking at. The booth screen shows the clip,
    the reference and both labels. Per fragment the data says which stamps can
    take (vault *The Night Desk*):
    - an exact match to its record (M-0419): only CONSISTENT is offered;
    - no reference ("She's not finished."): neither is offered, and the screen
      reads *No reference available*;
    - otherwise both.

    A stamp that cannot take is not offered (its AvailableIf excludes it): no
    focus, no prompt, and its label on the screen is greyed with its shape and
    text kept (vault: shape and text as well as colour). The stamp's hold is
    `HoldConfirmTime`, the same three seconds as *Approve all*: stamping one
    clip takes as long as approving forty. The Outcome for the three carried
    fragments is `state.NightDesk.Stamp.<Laugh|RowSix|Unit27>` = Consistent or
    Inconsistent (Synergy Mechanic); routine fragments write
    `scene.NightDesk.Stamp.<f>`. A stamp moves no metric.
13. **The prologue kitchen: tea while feeding the pet.** The kettle carries two
    rows. *Put the kettle on* is an Act (one press, she flicks the switch;
    Outcome `KettleOn`). *Make tea* is the `make_tea` Pour verb, available once
    `KettleOn` holds. The kettle boils `KettleBoilTime` after it was switched on
    (Formula 5), in which time she can feed the pet (`feed`, a Pour into the
    bowl). If she takes the kettle before it boils, she stands with her hand on
    the handle until it clicks off; the hold is offered only then. Outcomes
    `TeaMade` and `PetFed`, in either order (Exploration's prologue rows).
14. **The bus stop: the hold is the offer.** In `give` her held press is how
    long she holds the bag out. At `GiveReachAt` progress the man's hand comes up
    (Ambient NPC Behaviour); at 1 his grip closes on the frame hers opens
    (Character Performance's hand-off rule), in the hands shot Character
    Performance Rule 1 asks for. Let go before that and she draws the bag back a
    little. Outcome `scene.Prologue.FoodGiven`.
15. **07:40: the second mug.** In ch11 `pour_away` is offered only when there
    are two mugs and Maya has gone to open the curtains (vault: Rhea waits until
    she is unwatched). She tips it into the sink; the done clip rinses the mug so
    it looks drunk. With one mug (Vance purged row 19), there is nothing to pour
    and no row: the absence is the consequence (Synergy Mechanic).

### States and Transitions

| State | She | Live input | Exits to |
|-------|-----|------------|----------|
| Idle | Not in a verb | — | TakingUp on `InteractionStarted` (verb) |
| TakingUp | Take-up clip; prop attaching | Pause only | Ready (Type verbs: Typing) at clip end; PuttingDown on Watch |
| Ready | Prop in hand, still; Commit progress draining to 0 | Use, Back, Pause | Holding on Use *pressed*; PuttingDown on Back |
| Holding | The motion (tip, press, offer, count) | Use *held*/*released*/*cancelled*, Back, Pause | Completing at full or target; Ready on release or Menu |
| Typing | Phone up, thumb over the keys | Advance, Erase, Back, Pause | Completing when Erase empties a typed field; PuttingDown on Back |
| Completing | Done clip | Pause only | PuttingDown at clip end |
| PuttingDown | Put-down clip | Pause only | Idle, after one report (*completed* if it came from Completing, else *cancelled*) |

Watch from any state reports *cancelled* (unless Completing already reported
*completed*), snaps the prop to rest, and goes to Idle.

### Interactions with Other Systems

| System | Reads from Small-Hands | Gives to Small-Hands | Interface owner |
|--------|------------------------|----------------------|-----------------|
| Input | Requests for Hands / Typing; return to Explore | Use *pressed*/*held*/*released*/*cancelled*; Back; Advance; Erase (with durations) | Input (actions); Small-Hands (verb meaning) |
| Exploration & Interaction | One report per verb: *completed* or *cancelled* | `InteractionStarted` (verb id, interactable, About); the row's Outcome stays with Exploration | Exploration (the report call); Small-Hands (the verb) |
| Character Performance | Prop, grip, hand; `HoldProgress` as press depth / reach; look-at priority Hands | Grip poses, contact rule, the giver/receiver hand-off frame | Character Performance (grips); Small-Hands (timing) |
| Chapter & Scene Flow / Game State | — (Outcomes arrive via Exploration) | Facts that gate rows (`KettleOn`, Night Desk fragment) | Game State |
| Dialogue & Choices | — | `HoldConfirmTime`, `HoldDrainTime` (shared data) | Dialogue (the values) |
| Synergy Mechanic | Stamp facts, via the beat outcomes | — | Synergy |
| Ambient NPC Behaviour | `HoldProgress` of `give` (the man reaches); `feed` completion (the pet eats) | — | Ambient NPC (**provisional**) |
| Camera | Request for a verb's optional shot (the hands shot for `give`) | — | Camera (**provisional**) |
| Phone UI | The authored line, the typed length, Erase in progress | Draws the field and caret | Phone UI |
| Accessibility | — | Hold-to-toggle via Input | Accessibility |

## Formulas

Every value marked `data file` lives in the verb data, never in code. All
durations are real time from Input; the Menu overlay freezes them.

**1. The HoldProgress formula is defined as:**

`HoldProgress = clamp(P0 + D / VerbHoldTime, 0, 1)`

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| P0 | float | 0–1 | calculated | Progress at key-down: 0 on a first press, the drained value (Formula 2) on a re-press |
| D | float | ≥ 0 s | input | Use held duration from key-down (Input Formula 4); under hold-to-toggle, from the toggle press |
| VerbHoldTime | float | per verb | data file | `stamp`: `HoldConfirmTime`, default 3.0 s, safe 1.0–4.0 (shared with Dialogue; Approve all is held as long as one stamp). `give`: `GiveHoldTime`, default 1.5 s, safe 0.8–3.0 (long enough to be an offer, short enough not to be a test). `count_pulse`: `PulseCountTime`, default 15 s, safe 10–20 (the clinical fifteen-second count) |

**Output Range:** 0–1. At 1 the verb completes. `GiveReachAt` (data file:
default 0.5, safe 0.3–0.8) is the progress at which the man's hand starts to
come up.
**Example:** the stamp from 0, held 1.5 s: 0 + 1.5 / 3.0 = 0.5, the stamp
halfway down. Held to 3.0 s: 1.0, it takes.

**2. The HoldDrain formula is defined as:**

`HoldDrain = max(0, P_r − (t − t_r) / HoldDrainTime)`

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| P_r | float | 0–1 | calculated | HoldProgress at release (or at a Menu cancel) |
| t − t_r | float | ≥ 0 s | input | Time since release |
| HoldDrainTime | float | default 0.3 s; safe 0.1–0.6 | data file (Dialogue's) | A full hold eases back in this long |

**Output Range:** 0–P_r, falling to 0.
**Example:** the stamp released at 0.5; 0.09 s later it is at
0.5 − 0.09 / 0.3 = 0.2. Pressed again then, P0 = 0.2, so it needs
(1 − 0.2) × 3.0 = 2.4 s more.

**3. The PourLevel formula is defined as:**

`PourLevel = clamp(L0 + s × PourRate × max(0, D − PourLag), 0, 1)`

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| L0 | float | 0–1 | calculated | The object's level at key-down (kept from earlier pours this scene) |
| s | int | +1 or −1 | data file | +1 fills (`make_tea`, `feed`), −1 empties (`pour_away`) |
| PourRate | float | per object | data file | `make_tea` 0.25 /s (safe 0.15–0.5); `feed` 0.5 /s (safe 0.3–1.0); `pour_away` 0.35 /s (safe 0.2–0.6). Tea pours slowly from a full kettle; dry food rattles out fast |
| D | float | ≥ 0 s | input | Use held duration from key-down |
| PourLag | float | default 0.4 s; safe 0.2–0.8 | data file | The vessel tips before anything flows |
| PourTarget | float | `make_tea` 0.85; `feed` 1.0; `pour_away` 0.0 | data file | Completion level: a mug filled to a finger from the top |

**Output Range:** 0–1; the verb completes when the level reaches `PourTarget`
(≥ for s = +1, ≤ for s = −1). Time to complete from L0 is
`PourLag + |PourTarget − L0| / PourRate`.
**Example:** tea from an empty mug: 0.4 + 0.85 / 0.25 = 3.8 s. Released at
D = 2.0 s, the mug is at 0.25 × 1.6 = 0.40; the rest takes
0.4 + 0.45 / 0.25 = 2.2 s. The second mug from full: 0.4 + 1.0 / 0.35 ≈ 3.3 s.

**4. The ErasedChars formula is defined as:**

`ErasedChars = min(Len, 1 + floor(max(0, E − EraseRepeatDelay) × EraseRate))`

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| Len | int | 0–line length | calculated | Graphemes in the field at Erase key-down |
| E | float | ≥ 0 s | input | Erase held duration from key-down (Input Rule 7: no threshold) |
| EraseRepeatDelay | float | default 0.5 s; safe 0.3–0.8 | data file | The pause before the run starts, as on a real phone |
| EraseRate | float | default 10 graphemes/s; safe 5–20 | data file | Fast enough to feel like a decision, slow enough to watch the words go |

**Output Range:** 1–Len graphemes erased in this hold (0 if Len is 0).
**Example:** "I should have rung you back." (28 graphemes). At E = 0.2 s: 1.
At E = 1.0 s: 1 + floor(0.5 × 10) = 6. All 28 at E = 0.5 + 2.7 = 3.2 s.

**5. The KettleWait formula is defined as:**

`KettleWait = max(0, KettleBoilTime − (t − t_on))`

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| KettleBoilTime | float | default 15 s; safe 8–40 | data file | About as long as walking to the bowl and feeding the pet |
| t − t_on | float | ≥ 0 s | calculated | Game time since `KettleOn` was applied (frozen under Menu) |

**Output Range:** 0–KettleBoilTime seconds. At 0 the kettle clicks off and the
`make_tea` hold is offered.
**Example:** she switches it on, feeds the pet, and takes the kettle at 11 s:
she waits 15 − 11 = 4 s with her hand on the handle, then the click.

## Edge Cases

- **If Use is tapped (released before `HoldThreshold`)**: a Commit verb rises
  to D / VerbHoldTime and drains; a Pour verb moves nothing if D < `PourLag`,
  and the vessel tips and rights. Nothing is recorded.
- **If Use is held after a Commit verb completes**: further *held* events are
  ignored; the done clip plays; the key is ignored by Input after the return to
  Explore until its next key-down, so it cannot start another interaction.
- **If Use is held while a Pour reaches its target**: the vessel rights itself
  at the target; the level never passes it.
- **If Back is pressed during take-up or during the done clip**: ignored; the
  clip finishes. Back during Holding cancels the verb (Rule 8).
- **If the window loses focus or Menu opens mid-hold**: Input reports
  *cancelled*; treated as a release (Rule 9); on Resume the verb is Ready, and a
  Commit hold has drained to 0 (the drain ran before the freeze, or completes on
  the first resumed frame).
- **If she leaves a Pour object partly done and the chapter reloads or the game
  is loaded**: the level is scene-local and not saved; the object returns to the
  state its Game State facts imply (empty if the Outcome is unset, done if set).
- **If `make_tea` starts before the kettle boils**: she waits `KettleWait`; Back
  during the wait puts the kettle down and the boil continues.
- **If the pet is not at its bowl when `feed` completes**: the bowl stays full;
  the pet comes to it when Ambient NPC Behaviour next routes it. `PetFed` is set
  on completion, not on eating.
- **If the man at the bus stop is mid-idle when `give` reaches `GiveReachAt`**:
  his reach begins on that frame and must meet her hand within ContactTolerance
  at progress 1; if his reach clip is longer than the remaining hold, the
  completion waits for his grip (at most 0.5 s) rather than dropping the bag.
- **If both stamps are offered and the player stamps one**: both stop being
  offered (each row's AvailableIf is `Stamp_f = Unstamped`); a stamp cannot be
  changed.
- **If a fragment offers neither stamp ("She's not finished.")**: Small-Hands
  offers nothing; the fragment's beat must exit by another fact (Open
  Questions 4). Its stamp fact stays Unstamped.
- **If the player stamps before the clip has finished playing**: the stamp is
  allowed; what the booth does with the clip is the booth screen owner's
  (Open Questions 4).
- **If Advance is pressed when the line is complete**: nothing happens: no
  letter, no sound, no thumb tap.
- **If Erase is held on an empty field**: nothing happens; the verb does not
  complete unless at least one letter was typed in this verb.
- **If Advance is pressed while Erase is held**: the Advance is ignored until
  Erase is released (one action on the field at a time).
- **If a key bound to Erase or Pause is pressed in Typing**: it is never an
  Advance (Input Rule 1).
- **If a sequence starts while she holds a prop**: Rule 9; the prop snaps to its
  rest point on the cut, never left floating or attached to a hand in Watch.
- **If two verbs' interactables are both in focus range**: Exploration chooses
  one; Small-Hands never runs two verbs.
- **If a data row names a hold time or rate outside its safe range**: the data
  loads, the value is clamped to the safe range, and one warning is logged.
- **If a verb row names a prop with no grip for that character**: the verb is
  not offered and validation reports it (Character Performance's missing-grip
  rule applies).

## Dependencies

**Upstream (this system needs):**

| System | Hard/Soft | What it needs | Status |
|--------|-----------|---------------|--------|
| Input | Hard | Hands and Typing modes; Use *pressed*/*held*/*released*/*cancelled*; Back; Advance; Erase with durations; hold-to-toggle | Designed |
| Exploration & Interaction | Hard | `InteractionStarted` for Verb rows; the report call; Outcome carried on the row | Designed |
| Character Performance | Hard | Grips, hand per verb, the contact rule, the hand-off frame, look-at priority Hands | Designed |
| Dialogue & Choices | Soft | `HoldConfirmTime` and `HoldDrainTime` (shared data values) | Designed |
| Game State & Flags | Soft | Facts that gate rows (`KettleOn`, the fragment, two mugs) via Exploration's AvailableIf | Designed |
| Ambient NPC Behaviour | Soft | The man's reach and grip; the pet coming to the bowl; Maya leaving for the curtains | Not designed — **provisional** |
| Camera | Soft | A verb's optional shot (the hands shot for `give`) | Designed — shot request **provisional** |

**Downstream (needs this system):**

| System | Hard/Soft | What it needs |
|--------|-----------|---------------|
| Phone UI | Hard | The authored line, typed length, Erase in progress (Type verbs) |
| Accessibility | Soft | Holds that honour hold-to-toggle; a possible hold-time scale (Open Questions 7) |
| Synergy Mechanic | Soft | Stamp completions applied as `state.NightDesk.Stamp.*` |
| Chapter & Scene Flow | Soft | Verb completions that complete Play beats (no direct edge: via Game State) |

**Bidirectional check against the systems index.** The index gives Input,
Exploration & Interaction and Character Performance upstream, and Phone UI and
Accessibility downstream: all present here. Missing from the index: **Camera →
Small-Hands** (soft, the hands shot), **Ambient NPC Behaviour → Small-Hands**
(soft), and **Small-Hands → Synergy Mechanic** (Synergy's own table already lists
Small-Hands as a soft upstream).

## Visual/Audio Requirements

- **Props:** kettle with a visible water and steam state; a mug whose tea level
  can be shown at any value 0–1 (Open Questions 6); the pet's bowl with a food
  level; a paper food bag that rustles; two desk stamps of different shape with
  their word cut into the handle; an ink pad. Every prop needs take-up, done and
  put-down clips for its holder.
- **Faces and hands:** look-at priority Hands on the prop for the whole verb.
  The stamp's fist tightens with press depth. At 07:40 Rhea's face stays still
  and her eyes stay on the sink, not the window.
- **Sound, never a chime:** the pour's pitch rises as the mug fills; dry food
  rattles into the bowl; the kettle's rumble builds and clicks off; the stamp
  lands with a dull thunk on the pad (no click at full, the thunk *is* the
  confirmation); the bag's rustle and a quiet "ta" from the man; the phone's
  soft key ticks per letter and a quieter tick per erased letter; tea down a
  steel sink, then the tap. No UI sounds for progress, completion or cancel.

## Game Feel

- **Key-down to motion within 0.1 s** (Rule 4). The object must answer the
  finger before the player wonders whether it heard.
- **The object is the progress bar.** Tea level, stamp depth, the reach of her
  arm, the length of the draft. A tester asked "how far along were you?" should
  answer by pointing at the object.
- **Letting go is safe and soft.** A drain over 0.3 s, an upright vessel, a bag
  drawn back a few centimetres: never a snap, a buzz or a reset sound.
- **The stamp is the heaviest gesture in the MVP's hands.** Three seconds is
  long on purpose: the player has time to change their mind, and doesn't.
- **Typing has the rhythm of the player's own fingers**, but the words are
  hers. Erasing is faster than typing: it takes a second to undo what took
  thirty presses.

## UI Requirements

- The hold prompt (Rule 3): Exploration's prompt, anchored to the prop, showing
  the active device's Use glyph marked *hold* and one verb word; first time per
  verb id only. No ring, no bar, no percentage.
- The booth screen (ch09): clip, reference, and both stamp labels with shape,
  text and colour; a greyed state; *No reference available*. Owner to confirm
  (Open Questions 4).
- The draft field: drawn by Phone UI; Small-Hands supplies text and length.

> **📌 UX Flag — Small-Hands Interactions**: the hold prompt and the booth
> screen need a spec before the MVP build. Run the UX design pass for
> `design/ux/small-hands-interactions.md`, covering the first-time hold prompt
> on keyboard and gamepad and the greyed stamp state.

## Cross-References

| Referenced document | What this GDD uses | Status |
|---------------------|--------------------|--------|
| `design/gdd/input.md` | Rules 1, 5, 6, 7, 12; HeldDuration; HoldThreshold; Hands/Typing modes | Designed |
| `design/gdd/exploration-and-interaction.md` | Rules 11–13; prologue rows; Open Questions 4 and 7 (answered here) | Designed |
| `design/gdd/character-performance.md` | Rules 1, 10, 11; ContactTolerance 0.3 cm; the hand-off edge case | Designed |
| `design/gdd/dialogue-and-choices.md` | HoldConfirmTime 3.0 s, HoldDrainTime 0.3 s; Open Questions 2, 5, 7 | Designed |
| `design/gdd/synergy-mechanic.md` | `state.NightDesk.Stamp.*`; stamps become rows; the second mug | Designed |
| `design/gdd/chapter-and-scene-flow.md` | Play beats complete on facts; MVP running order | Designed |
| `design/gdd/game-concept.md` | Core Mechanics 5; Pillar 4; anti-pillars; MVP Definition | Approved concept |
| Vault `design/Julian Hacking Puzzles.md` (*The Night Desk*) | The stamp, greyed stamps, accessibility rules | Owner's vault |
| Vault `Canon.md`, `characters/Rhea.md`, `characters/Maya.md` | The drafts and backspace; the second mug at 07:40; the count | Owner's vault |
| Vault `mechanics/The Synergy Mechanic.md` | Effects shown as objects, never numbers | Owner's vault |

## Acceptance Criteria

Automated tests live in `Source/LastSeenWell/Private/Tests/SmallHands/`, with
injected Input events and an injected clock.

1. [Auto] **GIVEN** the verb data **WHEN** it loads **THEN** every row has kind
   Commit, Pour or Type, a prop or none, a hand, and its kind's values; a row
   with another kind fails validation. (Rule 1)
2. [Auto] **GIVEN** `InteractionStarted` with verb `give` **THEN** Hands is
   requested on that frame, and Use and Back events during take-up change
   nothing. (Rule 2)
3. [Auto] **GIVEN** Use held from Explore into the verb's start **WHEN** take-up
   ends with the key still down **THEN** HoldProgress stays 0 until a new
   key-down. (Rule 3)
4. [Auto] **GIVEN** Ready **WHEN** Use is pressed **THEN** the prop's motion
   value is above 0 within 0.1 s. (Rule 4)
5. [Auto] **GIVEN** `stamp`, HoldConfirmTime 3.0 **WHEN** Use is held 2.9 s and
   released **THEN** no *completed* report; **WHEN** held 3.0 s **THEN** exactly
   one *completed*. (Rule 5, Formula 1)
6. [Auto] **GIVEN** progress released at 0.5 **THEN** it reads 0.2 at
   +0.09 s and 0 at +0.15 s; a re-press at +0.09 s completes after 2.4 s.
   (Formula 2)
7. [Auto] **GIVEN** `make_tea` from 0 **WHEN** Use is held 2.0 s **THEN** the
   level is 0.40 ± 0.01; after Back and a new verb, the level is still 0.40 and
   completion takes 2.2 s. (Rule 6, Formula 3)
8. [Auto] **GIVEN** `pour_away` from 1.0 **THEN** it completes at 3.26 ± 0.02 s
   held and the level never passes 0. (Formula 3)
9. [Auto] **GIVEN** any verb completing **THEN** exactly one *completed* report,
   Explore is requested, and the verb itself wrote no Game State key. (Rule 7)
10. [Auto] **GIVEN** Holding **WHEN** Back is pressed **THEN** exactly one
    *cancelled*, nothing applied, the row still available. (Rule 8)
11. [Auto] **GIVEN** Holding **WHEN** Watch is requested **THEN** *cancelled*
    once and the prop is at its rest point that frame; **WHEN** Menu opens
    instead **THEN** progress drains as on release and no progress accrues
    while paused. (Rule 9)
12. [Auto] **GIVEN** Typing on the line "I'll ring." **WHEN** Advance fires four
    times with any keys **THEN** the field reads "I'll " (the space comes
    with the second "l"), and a fifth adds "r"; after the line is complete,
    Advance changes nothing.
    (Rule 10)
13. [Auto] **GIVEN** 28 graphemes typed **WHEN** Erase is held **THEN** 1 is
    erased at 0.2 s, 6 at 1.0 s, 28 at 3.2 s, and the verb completes once.
    (Rule 11, Formula 4)
14. [Auto] **GIVEN** fragment M-0419 **THEN** only the CONSISTENT stamp is
    offered; **GIVEN** "She's not finished." **THEN** neither; **GIVEN**
    Unit27 stamped INCONSISTENT **THEN** `state.NightDesk.Stamp.Unit27` =
    Inconsistent and neither stamp is offered again. (Rule 12)
15. [Auto] **GIVEN** `KettleOn` at t = 0 **WHEN** `make_tea` starts at 11 s
    **THEN** the hold is offered at 15 s and not before. (Rule 13, Formula 5)
16. [Auto] **GIVEN** `give` **WHEN** HoldProgress reaches 0.5 **THEN** the man's
    reach starts that frame; at 1 his grip closes the frame hers opens.
    (Rule 14)
17. [Auto] **GIVEN** ch11 with `state.Row19` = Purged **THEN** no `pour_away`
    row is offered; with Deferred, it is offered once Maya has left the
    kitchen. (Rule 15)
18. [Manual] **GIVEN** the playable evening and ch09–ch11 on keyboard, then
    gamepad **WHEN** a tester does every verb **THEN** no bar, ring, number or
    progress sound appears; retained screenshots of each verb mid-hold in
    `production/qa/evidence/`. (Game Feel)
19. [Manual] **GIVEN** five first-time players **WHEN** they meet the kettle
    **THEN** at least four hold Use within two attempts without being told, and
    asked "how far along were you?" point at the object. (Rules 3–4)

## Open Questions

| # | Question | Owner | Resolve by |
|---|----------|-------|------------|
| 1 | **MAJOR — confirmed 2026-11-08 (user accepted the pick):** the stamp is a Small-Hands Commit verb on two physical stamps, chosen by Look focus and held in Hands (picked: physical, diegetic, needs no Choose in Hands). The alternative is a Dialogue Hold choice on the booth screen (two options, Choose to highlight, Dialogue's fill), which reuses more but makes the stamp a menu. | User + ux-designer | Before the ch09 blockout |
| 2 | **MAJOR — confirmed 2026-11-08 (user accepted the pick):** the stamp uses the shared `HoldConfirmTime` (3.0 s), so one clip takes as long as Approve all (40) (picked). The alternative is a stamp-only hold (about 1.2 s) for a brisker twelve-clip shift. Both are one data value. | User + game-designer | ch09 playtest |
| 3 | **MAJOR — confirmed 2026-11-08 (user accepted the pick):** the kettle is two rows, *Put the kettle on* (Act, `KettleOn`) and `make_tea` (Pour, offered after `KettleBoilTime`), so she makes tea *while* feeding the pet (picked; answers Exploration Open Questions 7). The alternative is Exploration's single `make_tea` row, with tea and pet strictly one after the other. Needs Exploration's prologue rows updated. | User + Exploration owner | Before the prologue data is authored |
| 4 | Who owns the ch09 booth screen (clip playback, reference, greyed labels) and how does an unstampable fragment's beat exit (proposed: the clip's end sets `scene.NightDesk.ClipEnded.<f>`)? Dialogue Open Questions 7 asked whether Small-Hands owns the 08:14 Floor console: no, Small-Hands owns no screen; both surfaces go to UI with Dialogue. | Producer + ux-designer + Chapter & Scene Flow owner | Before the ch09 build |
| 5 | Input's interaction table gives Small-Hands Use *held* and *released* only; this design also reads *pressed* (Rule 4) and *cancelled* (Rules 8–9). Same conflict as Dialogue Open Questions 5. | Input owner | Next Input revision |
| 6 | How a liquid or food level is drawn at any value 0–1 (material parameter, morph or swapped meshes) → becomes an ADR with technical-artist. | technical-artist + lead-programmer | Before prop production |
| 7 | Should Accessibility scale `VerbHoldTime` (the 15 s pulse especially), or is hold-to-toggle enough? | Accessibility designer | Alpha |
| 8 | The vault says "a stamp moves no metric and sets no flag"; Synergy records the three carried stamps as `state.NightDesk.Stamp.*`. They agree in spirit (a fact read for rows, no metric); the vault wording should say "no flag the player sees". | User + narrative-director | MVP content lock |
| 9 | Which scene is the first player `count_pulse`? The vault's Day 3 count at the Front is Maya's (an NPC performance), and Rhea "looks away before fifteen". A Rhea patient call on Day 1–2 is the likely first use. | narrative-director | Vertical Slice |
| 10 | Is the second-mug pour required to exit ch11's kitchen beat (proposed), and which fact says Maya has gone to the curtains? | Chapter & Scene Flow owner + Ambient NPC designer | Before the ch11 build |
| 11 | The game concept's Expression aesthetic says drafts are "in the player's own phrasing, within authored bounds": a choice of draft line before typing (a Dialogue choice) is a Vertical Slice addition, not built here. | game-designer + narrative-director | Vertical Slice |
| 12 | What the pet is (Exploration Open Questions 8) sets the `feed` prop, bowl and pour rate. | User / narrative-director | Before the Flat blockout |
