# Dialogue & Choices

> **Status**: Designed — pending design review
> **Author**: user + Claude (game-designer)
> **Last Updated**: 2026-11-08
> **Last Verified**: 2026-11-08
> **Implements Pillar**: Meaningful Player Agency; High-Stakes Moral Grayness; Intertwined Fates

## Summary

Dialogue & Choices shows who is speaking and what they say, offers the player two
to four things to say or do, and records the one she confirms in Game State.
Until recorded voice exists, every line is text on screen and every mouth stays
at rest. Silence is always an answer: when a timed choice runs out she says
nothing, and the next scene hears that too.

> **Quick reference** — Layer: `Feature` · Priority: `MVP` · Key deps: `Game State & Flags, Chapter & Scene Flow, Character Performance, Input`

## Overview

People in *Last Seen Well* talk, and the player answers for the one she is
playing. This system runs those conversations. It shows each line with the
speaker's name, turns heads toward whoever is speaking, and at the moments that
matter puts two to four answers on screen. The player highlights one and
confirms it, with a press, or with a three-second hold when the answer is heavy
(approving the batch at 08:14, opening the door to Vance). The answer is written
to Game State the instant it is confirmed, so later lines in the same scene can
hear it, and so can later chapters, through the Synergy Mechanic. Nothing on
screen says which answer is right, nothing shows a score, and an answer may be
to say nothing. Most choices wait as long as the player needs. Only in danger
does a choice run on a timer, and when it runs out she says nothing, which is
itself the answer. In the MVP the system carries three moments: a word to the
man at the bus stop in the prologue, Vance approving or deferring the batch at
08:14, and Rhea answering Maya at 07:40, where Maya's line already depends on
what Vance did.

## Detailed Design

### Core Rules

**Content**

1. **A conversation is an ordered list of nodes.** Each conversation has an id,
   a kind (Rule 2) and a list of participants (character ids). Its nodes are:

   | Node | Fields |
   |------|--------|
   | **Line** | Speaker; Addressee (optional); Text; Off (speaker not in view); Clip (optional tell clip); ShowIf |
   | **Choice** | Id; Options (2–4 authored); Confirm (Press or Hold); Timed (bool) and TimeoutOption; Surface (Lines or World); ShowIf |
   | **Option** | Label; Kind (Line, Act or Silence); ShowIf; Writes (one change set); Then (nodes played after commit); GoTo (optional) |
   | **Label** | A name that a GoTo can jump to |

   `ShowIf` is a list of Game State conditions, all of which must hold. A node
   whose `ShowIf` fails is passed over. A `GoTo` may only name a label *later*
   in the same conversation, so every conversation ends.

2. **There are two kinds of conversation.**
   - **Spoken** conversations request Choice mode at their first node and hold
     it to their last. She stops walking while she talks; Choose and Use are
     live. At the end Dialogue requests back the mode it found (in Play) or the
     mode the Choice beat names (Rule 3).
   - **Ambient** conversations are lines only: a thank-you, a line inside a
     scripted sequence. They request no mode, and the player keeps her body.
     An Ambient conversation that contains a Choice fails validation.

3. **Three things start a conversation, and one runs at a time.**
   - Chapter & Scene Flow starts a **Choice beat** by conversation id and names
     the mode to return to (provisional; see Open Questions). Dialogue reports
     *Committed* when the conversation ends, after every choice in it has been
     recorded. A Choice beat is for a decision the chapter stops for.
   - Exploration & Interaction starts an **in-Play** Spoken conversation when
     Use is pressed on a person or thing whose data names one (the man at the
     bus stop). It is not a beat (Chapter & Scene Flow Rule 4).
   - Scripted Sequences, Ambient NPC Behaviour or Exploration may start an
     **Ambient** conversation.
   - A start request while a conversation runs is refused and logged, except
     that a Choice beat preempts whatever is running (Edge Cases).

**Lines**

4. **A line is text until Voice, and a face that listens.**
   - The line area shows the speaker's name, then the text. The POV character's
     own lines carry her name too. An *Off* line shows the name and sets no
     look-at.
   - A line stays for `LineTime` (Formula 1), then the area is empty for
     `LineGap`, then the next node runs. In a Spoken conversation, Use
     *pressed* after `LineSkipGuard` ends the current line early. There is no
     going back to an earlier line.
   - On each line Dialogue sets Character Performance's **Speaker** look-at
     target: the speaker looks at the addressee (the POV character if none is
     named), and every other participant looks at the speaker. The targets
     clear when the conversation ends.
   - Mouths stay at rest (Character Performance Rule 18). Framing that favours
     the listener's face belongs to Scripted Sequences and Camera. Dialogue asks
     for no camera shot in the MVP.
   - A line may name a tell clip, which starts on the speaker as the line
     begins. Which clip plays is chosen by the line's `ShowIf` on story state,
     never by a number (Character Performance Rule 20).

5. **Nothing varies at random.** There are no random line variants or shuffled
   options. The same Game State always gives the same lines in the same order,
   as the store itself is deterministic (Game State Rule 14).

**Choices**

6. **A choice offers two to four options, filtered by state.**
   - Writers author two to four options. An option whose `ShowIf` fails is not
     shown: in the MVP a closed option is hidden, never greyed.
   - If filtering leaves **one** option, it is shown alone and the player
     confirms it: a moment with one way out, like the Approve-all screen on
     Day 3. If that one option is Silence, it commits at once without being
     shown. If filtering leaves **none**, the choice is passed over and a data
     error is logged.
   - Options appear in authored order. Writers put a Silence option last.

7. **Nothing marks a right answer.**
   - Every option looks the same: no colour, icon, number, consequence hint,
     or "she will remember that" notice, before or after the commit.
   - **No option is highlighted when the options appear.** A default highlight
     is a nudge, and a press carried over from skipping a line could confirm
     it.
   - A **Line** option's label is the exact words she will say. An **Act**
     option is a short action in italics (*Take her hand.*). A **Silence**
     option is written as an act (*Say nothing.*). Labels stay within
     `LabelMaxChars`; a longer label fails validation.

8. **Choose highlights; Use confirms (Input Rule 8).** One Choose step moves the
   highlight one option. With nothing highlighted, a step down or right
   highlights the first option, and a step up or left the last. Steps stop at
   the ends; there is no wrap-around. Mouse hover highlights the option under
   the pointer, and a click confirms only that option. Use with nothing
   highlighted does nothing.

9. **Confirm is a press or a hold, set per choice.**
   - **Press** (the default): Use *pressed* on the highlighted option confirms
     it.
   - **Hold**: the player holds Use on the highlighted option until `HoldFill`
     (Formula 3) reaches 1. Releasing or cancelling earlier commits nothing,
     the fill drains, and the choice stays open: there is no fail. The
     highlight is locked while a hold is in progress.
   - Hold is for weight: every keystone said aloud, Approve all at 08:14, and
     later Sign, Authorise and the switch (vault: the press-and-hold gesture).
     Every option in a Hold choice is held, so the gesture never marks one
     option as the serious one.

10. **A commit is recorded first, then played, and never undone.**
    - On confirm, Dialogue writes the option's `Writes` to Game State as one
      change set, with itself as writer, before anything else happens. An
      option with no writes writes nothing: most stances set nothing (vault:
      "The player has to answer").
    - Then the option's `Then` nodes play, then its `GoTo` (if any), else the
      node after the choice.
    - Back is not live in Choice mode, and there is no rewind. A choice stands
      until the chapter is replayed.

11. **Silence is an answer.** When a Silence option commits, nobody speaks for
    `SilenceHold`. Faces stay alive (look-at and blinks), the room's sound
    carries on, and then the option's `Then` nodes play. It writes whatever its
    data says, like any other option.

**Timed choices** (specified now; first built at Vertical Slice)

12. **A timer exists only in danger.**
    - Only a choice marked `Timed` has a timer, and the vault allows it only
      where the scene is dangerous: an emergency call, Aegis security in sight
      (vault: "no timer except in danger"). The first is Act I's airway (R1).
    - A timed choice is never a keystone and never Hold. Validation rejects
      both.
    - It names one visible **TimeoutOption**. In a spoken choice this must be
      its Silence option, so every timed spoken choice offers *Say nothing*. A
      system that uses choices for something other than speech (Resonance
      Triggers) names its own.
    - The timer runs for `ChoiceTime` (Formula 2) from the moment the options
      have faded in. When it runs out, the TimeoutOption commits exactly as if
      the player had picked it: same writes, same `Then` nodes. Choosing
      nothing and picking *Say nothing* are the same answer.
    - The timer is frozen while Menu is open.
    - With `TimerScale` set to 0, timed choices wait like any other. Because
      the TimeoutOption is always on screen, turning timers off removes no
      outcome.

**State and scope**

13. **Within a scene, branching is state; across chapters, it is Synergy's.**
    - `ShowIf` may read `scene`, `state`, `flag`, `band` and `act` keys, never a
      raw metric (Game State Rule 9).
    - A scene's own memory is a `scene.<Chapter>.<Name>` key written by an
      option, such as Day 16's Lean counter, which changes Vance's later lines
      in the same kitchen. A write is readable on the frame it is made, so the
      next node already sees it.
    - A fact another chapter needs is a `state` or `flag` key in the option's
      `Writes`. What it means elsewhere belongs to the Synergy Mechanic. When a
      later conversation reads it through `ShowIf`, the crossing lands in
      dialogue: Maya's 07:40 line hears Vance's 08:14 approval.
    - Dialogue keeps nothing between conversations.

14. **Keystones are named, untimed and held.**
    - *The Door* (Rhea, Day 16, 07:40) is a Choice beat: "Do it." writes
      `flag.Trusted = true`; "Get out of my flat." writes nothing. Confirm is
      Hold. The Lean counter changes lines and never sets the keystone.
    - *The Badge* and *Clean Hands* are done with the hands. Dialogue supplies
      their lines, and *Clean Hands*' opening choice (talk him down, lock him
      in the pantry, hold him down). The flags Badge and Lethal are set by the
      outcome of the Play beat through Chapter & Scene Flow, not by Dialogue.
    - Every keystone choice is untimed, uses Hold, and offers no silence that
      decides by default. Canon's "acknowledged within its act by a line or an
      object" is a content duty, not a system feature.

15. **Timings are data; words are content.** Every duration in this GDD is in
    the Dialogue settings data. Conversations are content files per chapter,
    owned by the writer. At load every conversation is checked: option counts
    of 2–4, known speakers and keys, `GoTo` forward only, Ambient without
    choices, timed choices with a visible TimeoutOption (Silence if spoken) and
    neither keystone nor Hold, label lengths, and no metric in `ShowIf`.

**The MVP's three moments**

| Moment | Starts as | Choice | Confirm | Writes | Reads |
|--------|-----------|--------|---------|--------|-------|
| Prologue evening: the man at the bus stop | In-Play, Use on him after the food; optional, not an exit condition | 2–3 options, one Silence | Press | Nothing | — |
| Vance, Day 10, 08:14, row 19 | Choice beat on the World surface (the Floor console) | *Approve all (40)* · *Defer* | Hold | Approve all: `state.MayaPurged = true` (provisional key). Defer: nothing; the typed reason follows as a Typing Play beat | — |
| Rhea, Day 11, 07:40, the kitchen | Choice beat after the mugs | Answering Maya: 2–3 options, one Silence, untimed | Press | Nothing (a stance) | Maya's lines `ShowIf state.MayaPurged` (one mug or two) |

The words are the writer's. This table fixes only the structure.

### States and Transitions

| State | Entered when | Live input | Leaves to |
|-------|--------------|------------|-----------|
| **Idle** | Boot; a conversation ends | — | Line or Choosing, when a conversation starts |
| **Line** | A Line node passes `ShowIf` | Use *pressed* (Spoken, after `LineSkipGuard`); Pause | The next node, after `LineTime` + `LineGap` |
| **Choosing** | A Choice node shows its options | Choose, pointer, Use *pressed*; Pause | Holding (Hold choice); Committing (Press confirm, or timeout) |
| **Holding** | Use *pressed* on the highlighted option of a Hold choice | Use *held*, *released*, *cancelled*; Pause | Committing at `HoldFill` = 1; Choosing on release or cancel |
| **Committing** | An option is confirmed or times out | None (one frame: the change set is written) | Silence, the option's `Then` nodes, its `GoTo`, or the next node |
| **Silence** | A Silence option commits | Pause | The option's `Then` nodes, after `SilenceHold` |
| **Ended** | The last node finishes, or the conversation is interrupted | — | Idle: the mode is handed back; *Committed* is reported for a Choice beat |
| **Frozen** (overlay) | Menu opens | None reaches Dialogue | The state underneath, unchanged, when Menu closes |

### Interactions with Other Systems

| System | Reads from Dialogue | Gives to Dialogue | Interface owner |
|--------|---------------------|-------------------|-----------------|
| Game State & Flags | Change sets, one per commit (writer: Dialogue & Choices) | Key reads for `ShowIf`, same frame | Game State (API); Dialogue (content) |
| Chapter & Scene Flow | *Committed* at the end of a Choice beat | Start a Choice beat by id, with a return mode | Chapter Flow (when); Dialogue (what) |
| Input | Choice mode requests and hand-backs | Choose steps, pointer hover and click, Use *pressed*/*held*/*released*/*cancelled*, `ActiveDevice` | Input |
| Character Performance | Speaker look-at targets; tell clips | — | Character Performance (how faces move) |
| Exploration & Interaction | — | Start an in-Play conversation on Use (provisional) | Exploration (when); Dialogue (what) |
| Scripted Sequences; Ambient NPC Behaviour | — | Start an Ambient conversation | The caller (when); Dialogue (what) |
| Camera | Nothing in the MVP; optional shot requests later | — | Camera |
| Menus & Settings; Accessibility | — | `LineScale`, `TimerScale` (player settings) | Menus (UI); Dialogue (meaning) |
| Subtitles (Vertical Slice) | Line started and ended: speaker, text, duration | Takes over drawing the line area | Dialogue (events); Subtitles (look) |
| Voice (Full Vision) | Line ids | Clip length, which replaces `LineTime` | Voice |
| Resonance Triggers (Vertical Slice) | The choice machinery: commit, timer, World surface | The prompt's options, writes and TimeoutOption | Resonance Triggers (rules); Dialogue (presentation, commit) |
| World surfaces (the Floor console; Phone UI later) | Highlight, `HoldFill`, timer fraction | Draws the options; reports pointer hits | The surface's owner |

## Formulas

Every value marked `data file` lives in the Dialogue settings data, never in
code.

**1. The LineTime formula is defined as:**

`LineTime = clamp(LineBase + LinePerChar × Chars, LineMin, LineMax) × LineScale`

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| Chars | int | ≥ 1 | calculated | Characters in the displayed text, spaces included |
| LineBase | float | default 1.2 s; safe 0.5–2.0 | data file | Time to find the line and the name |
| LinePerChar | float | default 0.05 s; safe 0.03–0.08 | data file | 20 characters a second, about 200 words a minute: unhurried reading |
| LineMin | float | default 1.5 s; safe 1.0–3.0 | data file | A one-word line still lands |
| LineMax | float | default 8.0 s; safe 5.0–12.0 | data file | Longer lines should be split by the writer; validation warns when the clamp bites |
| LineScale | float | default 1.0; safe 0.5–3.0 | data file (player setting) | Reading speed, set in Menus & Settings |

**Output Range:** 0.5–36 s across the safe ranges; 1.5–8.0 s at defaults.
Voice replaces it with the clip's length.
**Example:** "Has somebody taken Mrs Doyle's phone in?" has 40 characters:
1.2 + 0.05 × 40 = 3.2 s. At `LineScale` 1.5 it is 4.8 s. A 160-character line
gives 9.2, clamped to 8.0 s, and the validator warns.

**2. The ChoiceTime formula is defined as:**

`ChoiceTime = clamp(ChoiceBase + ChoicePerChar × OptionChars, ChoiceMin, ChoiceMax) × TimerScale`

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| OptionChars | int | ≥ 2 | calculated | Characters in all shown labels, the Silence label included |
| ChoiceBase | float | default 3.0 s; safe 2.0–5.0 | data file | Time to take in the situation |
| ChoicePerChar | float | default 0.04 s; safe 0.02–0.06 | data file | Reading the options, slightly faster than a line: they are short |
| ChoiceMin | float | default 5.0 s; safe 4.0–8.0 | data file | Pressure, never a reflex test (Anti-Pillar: not a skill challenge) |
| ChoiceMax | float | default 12.0 s; safe 8.0–20.0 | data file | Beyond this, danger stops feeling like danger |
| TimerScale | float | default 1.0; 0 (off) or 1.0–3.0 | data file (player setting) | Accessibility; 0 makes every timed choice untimed |

**Output Range:** 0 (untimed) or 4.0–60 s across the safe ranges; 5.0–12.0 s at
defaults. The timer counts real time while Choosing and not Frozen. The timer
rule's length is `1 − Elapsed / ChoiceTime`; timeout is the first frame on
which `Elapsed ≥ ChoiceTime`.
**Example:** three options of 22, 18 and 12 characters: OptionChars 52, so
3.0 + 0.04 × 52 = 5.08 s. At `TimerScale` 2.0 it is 10.16 s. Two options of 10
and 12 characters give 3.88, clamped to 5.0 s.

**3. The HoldFill formula is defined as:**

`HoldFill = clamp((t_now − t_down) / HoldConfirmTime, 0, 1)`

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| t_now, t_down | float | ≥ 0 s | input | Real time now, and of Use *pressed* on the highlighted option |
| HoldConfirmTime | float | default 3.0 s; safe 1.0–4.0 | data file | Vault: Approve all (40) "held for three seconds while it fills"; Sign uses the same three seconds |
| HoldDrainTime | float | default 0.3 s; safe 0.1–0.6 | data file | After a release, the fill falls at 1 / HoldDrainTime per second |

**Output Range:** 0–1. The option commits on the first frame it reads 1. Fill
counts from *pressed*, so Input's `HoldThreshold` (0.35 s) does not delay it,
and a tap shows a sliver that drains: the screen teaches "hold this".
**Example:** pressed at 10.00 s; at 11.50 s the fill is 0.5. Released then, it
reaches 0 at 11.65 s. Held to 13.00 s, it reads 1.0 and commits.

**Other values in the Dialogue settings data** (no formula):

| Value | Default | Safe range | Purpose |
|-------|---------|-----------|---------|
| LineGap | 0.25 s | 0–0.6 | Empty line area between lines |
| LineSkipGuard | 0.5 s | 0.2–1.0 | Use cannot end a line sooner than this |
| SilenceHold | 1.5 s | 0.8–3.0 | How long nobody speaks after *Say nothing* |
| OptionsInTime | 0.25 s | 0.1–0.5 | Options fade in; Use is ignored until they are in |
| CommitHold | 0.4 s | 0.2–0.8 | The chosen option stays alone before its response |
| LabelMaxChars | 60 | 40–80 | Validation limit for an option label |

## Edge Cases

**Starting and ending**

- **If a start request arrives while a conversation runs**: it is refused and
  logged, unless it is a Choice beat. A Choice beat ends the running in-Play or
  Ambient conversation at once (nothing more is written; writes already made
  stay) and starts.
- **If a Spoken in-Play conversation writes a fact that completes its Play beat,
  and the next beat is a Sequence**: the Sequence's Watch request ends the
  conversation at once. Unplayed lines are dropped and nothing more is written.
  Writers keep beat-completing writes on a conversation's last choice.
- **If a Choice beat names a conversation id that does not exist**: an error is
  logged and *Committed* is reported at once with nothing written, so the
  chapter never strands.
- **If a Choice beat names no return mode**: Dialogue requests no mode at the
  end, Choice stays active, and the next beat's owner replaces it on the same
  frame.
- **If every node in a conversation fails `ShowIf`**: it ends at once; a Choice
  beat reports *Committed* with nothing written.

**Lines**

- **If a line's speaker is not present in the location**: the line shows with
  the speaker's name as if *Off*, sets no look-at, and logs a warning.
- **If `LineScale` changes in Menu mid-line**: the current line keeps its time;
  the next line uses the new scale.
- **If Use is pressed during a line in an Ambient conversation**: it goes to
  Explore (using what she faces); the line is not shortened.
- **If Use is pressed during the last line before a choice**: the line ends;
  the options fade in, and since nothing is highlighted and Use is ignored
  during `OptionsInTime`, the press cannot confirm anything.

**Choices and holds**

- **If filtering leaves one option**: it is shown alone, untimed, and must be
  confirmed; if it is Silence, it commits without being shown.
- **If the pointer hovers one option while the keys highlight another**: the
  most recent input wins the highlight.
- **If the pointer leaves the highlighted option during a mouse hold**: the
  hold cancels and the fill drains; nothing commits.
- **If Menu opens, or the window loses focus, during a hold**: Input reports
  *cancelled*; the fill drains under the menu and the choice is open on return.
- **If Use is released on the frame the fill reaches 1**: the option commits;
  reaching 1 is tested before release.
- **If hold-to-toggle is on (Accessibility)**: the first press starts the fill
  and a second press before 1 cancels it (pending Input's Rule 12; see Open
  Questions).
- **If a keystone choice is reached when its flag is already true** (a replay
  preset): it plays normally; Game State ignores a repeat true.

**Timers**

- **If Menu is open when a timer would expire**: it cannot expire; it is frozen.
  Input's "timed choice expiring underneath" case never happens.
- **If the player confirms on the frame the timer runs out**: the player's
  confirm wins; it is processed before the timeout test.
- **If `TimerScale` changes during a timed choice**: on Menu close, the
  remaining time is the new `ChoiceTime` × the remaining fraction; at 0 the
  timer and its rule disappear.
- **If a Hold confirm is in progress on a timed choice**: impossible; timed
  Hold choices fail validation.

**Game State**

- **If Game State rejects a write in an option's change set** (wrong writer,
  undeclared key): Game State drops and logs it; the commit and its `Then`
  nodes still play.
- **If `ShowIf` names a raw metric**: validation fails at load; at run time
  Game State returns the default and logs (Game State Rule 9).
- **If two choices in one conversation write the same `scene` key**: both
  apply, in order; each commit is its own change set and its own cascade.

## Dependencies

**Upstream (this system needs):**

| System | Hard/Soft | What it needs | Status |
|--------|-----------|---------------|--------|
| Game State & Flags | Hard | Change sets with Dialogue as a content-runner writer; same-frame reads for `ShowIf` | Designed |
| Chapter & Scene Flow | Hard | Choice beats started by id; a return mode on start (**provisional**) | Designed |
| Character Performance | Hard | Speaker look-at, mouths at rest, tell clips | Designed |
| Input | Hard | Choice mode, Choose steps, pointer, Use *pressed*/*held*/*released*/*cancelled* | Designed |
| Exploration & Interaction | Soft | Starts in-Play conversations on Use (**provisional**) | Not designed |
| Scripted Sequences; Ambient NPC Behaviour | Soft | Start Ambient conversations (**provisional**) | Not designed |
| Camera | Soft | Optional shots; unused in the MVP | Designed |

**Downstream (depends on this system):**

| System | Hard/Soft | What it needs |
|--------|-----------|---------------|
| Resonance Triggers | Hard | Choice commit, timer and World surface for *Keep* / *Calibrate* |
| Subtitles | Hard | Line started and ended events |
| Voice | Hard | Line ids; replaces `LineTime` |
| Accessibility | Soft | `TimerScale`, `LineScale`, hold-to-toggle on Hold choices |
| Menus & Settings | Soft | Exposes `LineScale` and `TimerScale` |
| Phone UI | Soft | Acts as a World surface for phone prompts |
| Synergy Mechanic | — (through Game State) | Reads the `state` and `flag` keys choices write; no direct edge |

**Bidirectional check against the systems index.** Row 11 lists Game State,
Chapter & Scene Flow and Character Performance; Input is **missing** (Input's
GDD already lists Dialogue). Accessibility's entry omits Dialogue & Choices,
though it covers timed choices. Exploration & Interaction → Dialogue (in-Play
starts) and Menus & Settings → Dialogue (settings) are also missing.

## Visual/Audio Requirements

- **Line area.** Lower third, centred, at most two lines of text. Text is light
  grey (0.85) with a faint shadow and no box, the styling of the prologue's
  title card, so words sit on the scene like light on black glass. The
  speaker's name sits above, smaller and dimmer (0.6). No portraits and no
  colour per character.
- **Options.** A left-aligned column in the lower left, clear of the line area,
  in the same sans as the lines (revised 2026-11-09, user: "clean and
  minimalist"). Unhighlighted 0.62; highlighted 1.0 with a short rule before
  it. No numbers, icons or boxes; a faint gradient rises from the bottom edge
  behind them, as it does behind lines, so the white rooms never swallow them. One confirm glyph for the active
  device, reading "hold" on Hold choices.
- **Hold.** The highlighted option's rule fills left to right over
  `HoldConfirmTime`. On a World surface the surface draws its own fill (the
  Approve-all button fills). This is the gesture's progress, not a metric.
- **Timer.** One thin rule under the options that shortens toward its left end.
  No digits, no red, no ticking. The scene's danger carries the pressure.
- **Silence.** Nothing on screen: no "…" line.
- **Audio** (owned by Audio). A soft tick on a highlight change and a muted
  confirm. No sting after any choice, keystones included: a sound that says
  "this mattered" is a right-answer marker.

## Game Feel

- The highlight moves on the same frame as the input.
- Options fade in over `OptionsInTime`. On commit, the others fade over 0.2 s
  and the chosen option stays alone for `CommitHold`, so the player sees what
  she said before she hears the reply.
- Hold fill starts on key-down. At 1 the option settles with no flash or shake.
- Lines fade in and out over 0.15 s. Nothing pops.
- *Say nothing* is felt as time: `SilenceHold` of room tone and faces, long
  enough to be uncomfortable, short enough not to read as a bug.

## UI Requirements

- Line area, option column, hold fill and timer rule, inside the title-safe
  area, readable at 1080p from a desk (minimum text size set by the UX spec).
- Mouse hit area for an option is the full width of the column row.
- Confirm glyph follows `ActiveDevice` (Input Rule 10).
- Text size and a background-behind-text option arrive with Subtitles and
  Accessibility (Vertical Slice), on the same events.
- World surfaces draw options themselves but must show highlight, fill and
  timer in the same way.

> **📌 UX Flag — Dialogue & Choices**: The line area, option column, hold fill
> and timer rule need a screen spec before MVP build. Run the UX design pass for
> `design/ux/dialogue-and-choices.md`, including the 08:14 Floor console as a
> World surface.

## Cross-References

| Referenced document | What this GDD uses | Status |
|---------------------|--------------------|--------|
| `design/gdd/input.md` | Choice mode; Rule 8; ChooseStep; Use events; Rules 5, 9, 10, 12 | Designed |
| `design/gdd/game-state-and-flags.md` | Change sets; writer list; Rules 6, 9, 14; `state.MayaPurged` (provisional) | Designed |
| `design/gdd/chapter-and-scene-flow.md` | Choice beat; Rules 4, 6, 12, 13 | Designed |
| `design/gdd/character-performance.md` | Speaker look-at (Rule 8); no lip-sync (Rule 18); tells (Rule 20) | Designed |
| `design/gdd/camera.md` | Optional shots, unused in the MVP | Designed |
| `design/gdd/game-concept.md` | Core Loop ("choose a line, sometimes on a timer"); pillars; anti-pillars; MVP | Approved concept |
| Vault `Canon.md`: Keystones and flags | The three keystones, their POVs and flags | Owner's vault |
| Vault `mechanics/The Synergy Mechanic.md` | Rule 12 (row 19); writer rules 5, 6, 10 | Owner's vault |
| Vault `Story.md`: Chapter 4, Mechanics table, Night Desk | Approve all is a three-second hold; "no timer except in danger"; 07:40 the next morning | Owner's vault |
| Vault `narrative/Act I - The Inciting Incident.md`: Choices | "Say nothing" options; R1's short timer; stances that set nothing | Owner's vault |
| Vault `design/Scene - Rhea Meets Vance.md` | *The Door*, the Lean counter, no timer in a kitchen | Owner's vault |

## Acceptance Criteria

Automated tests live in `Source/LastSeenWell/Private/Tests/Dialogue/`, with
injected Input events, an injected clock and a test Game State.

1. [Auto] **GIVEN** a conversation whose `GoTo` names an earlier label **WHEN**
   it is loaded **THEN** validation fails with one error naming the node.
   (Rule 1)
2. [Auto] **GIVEN** an in-Play Spoken conversation started from Explore
   **WHEN** it runs and ends **THEN** Choice is requested on its first node and
   Explore is requested on its end; an Ambient conversation requests no mode.
   (Rule 2)
3. [Auto] **GIVEN** an Ambient conversation running **WHEN** a Choice beat
   starts **THEN** the Ambient one ends that frame and the Choice beat's first
   node runs; **WHEN** instead an in-Play start arrives **THEN** it is refused
   and logged. (Rule 3)
4. [Auto] **GIVEN** a line from Maya to Rhea with Vance present **WHEN** it
   starts **THEN** Maya's Speaker target is Rhea and Rhea's and Vance's are
   Maya; all clear at the end. (Rule 4)
5. [Manual] **GIVEN** an MVP line on screen **THEN** the speaker's name and text
   show in the line area and the speaker's mouth is at rest. Screenshot per MVP
   scene in `production/qa/evidence/`. (Rule 4)
6. [Auto] **GIVEN** the same Game State **WHEN** a conversation runs twice
   **THEN** the sequences of lines shown are identical. (Rule 5)
7. [Auto] **GIVEN** a choice of three options, one with a failing `ShowIf`
   **THEN** two are shown; **GIVEN** only a Silence option remains **THEN** it
   commits with nothing shown. (Rule 6)
8. [Auto] **GIVEN** options appearing **THEN** none is highlighted, and Use
   *pressed* changes nothing; **WHEN** Choose steps down once **THEN** the first
   option is highlighted. (Rules 7, 8)
9. [Auto] **GIVEN** the last option highlighted **WHEN** Choose steps down
   **THEN** the highlight stays. **WHEN** the pointer clicks outside every
   option **THEN** nothing commits. (Rule 8)
10. [Auto] **GIVEN** a Hold choice **WHEN** Use is held 2.9 s and released
    **THEN** nothing is written and the choice is still Choosing; **WHEN** held
    3.0 s **THEN** the option commits on that frame. (Rule 9, Formula 3)
11. [Auto] **GIVEN** an option writing `state.MayaPurged = true` **WHEN** it
    commits **THEN** Game State receives exactly one change set from Dialogue
    before the option's first `Then` line starts. (Rule 10)
12. [Auto] **GIVEN** a Silence option **WHEN** it commits **THEN** no line shows
    for `SilenceHold` (1.5 s), then its `Then` nodes play. (Rule 11)
13. [Auto] **GIVEN** a timed spoken choice **WHEN** no input arrives for
    `ChoiceTime` **THEN** its Silence option commits with the same writes as a
    manual pick of it. (Rule 12)
14. [Auto] **GIVEN** a timed choice with no Silence option, or a timed keystone,
    or a timed Hold choice **WHEN** loaded **THEN** validation fails. (Rules
    12, 15)
15. [Auto] **GIVEN** a timed choice with 3 s remaining **WHEN** Menu is open for
    20 s **THEN** on close 3 s still remain. **GIVEN** `TimerScale` 0 **THEN**
    it never times out. (Rule 12)
16. [Auto] **GIVEN** a choice that writes `scene.Day16.Lean +1` **WHEN** the
    next line's `ShowIf` requires Lean ≥ 1 **THEN** that line shows. (Rule 13)
17. [Auto] **GIVEN** a `ShowIf` reading `metric.RS.Maya` **WHEN** loaded
    **THEN** validation fails. (Rules 13, 15)
18. [Auto] **GIVEN** *The Door* data **THEN** it is untimed and Hold; **WHEN**
    "Do it." commits **THEN** `flag.Trusted` is true; **WHEN** the other option
    commits **THEN** no flag changes. (Rule 14)
19. [Auto] **GIVEN** 08:14 approved in one run and deferred in another **WHEN**
    the 07:40 conversation runs **THEN** Maya's purged-branch lines show only in
    the first. (MVP crossing, Rule 13)
20. [Auto] **GIVEN** a 40-character line **THEN** it shows for 3.2 s at
    `LineScale` 1.0 and 4.8 s at 1.5; a 160-character line shows 8.0 s and the
    validator warns. (Formula 1)
21. [Auto] **GIVEN** labels of 22, 18 and 12 characters **THEN** `ChoiceTime` is
    5.08 s; with 10 and 12 it is 5.0 s. (Formula 2)
22. [Auto] **GIVEN** Use pressed at 10.00 s **THEN** `HoldFill` is 0.5 at 11.50 s;
    released then, it is 0 at 11.65 s. (Formula 3)
23. [Manual] **GIVEN** five playtesters at the 07:40 kitchen **WHEN** asked
    afterwards which answer was "correct" **THEN** none names a screen cue
    (colour, sound, highlight) as the reason. (Rule 7)

## Open Questions

| # | Question | Owner | Resolve by |
|---|----------|-------|------------|
| 1 | MAJOR — confirmed 2026-11-08 (user accepted the pick): a timer's end commits a visible, authored option, which in speech is the *Say nothing* option every timed spoken choice must offer (picked), vs a hidden timeout outcome or a writer-designated spoken default. | User + narrative-director | Before Act I's R1 is written |
| 2 | MAJOR — confirmed 2026-11-08 (user accepted the pick): Dialogue owns heavy decisions with a per-choice Hold confirm (Approve all at 08:14, *The Door*; later Sign, Authorise, the switch) (picked), vs the hold being a Small-Hands verb with Chapter & Scene Flow recording the outcome. | User + lead-programmer | Before the 08:14 build |
| 3 | MAJOR — confirmed 2026-11-08 (user accepted the pick): before Voice, lines advance on reading time (Formula 1) and Use ends a line early (picked), vs the player pressing to advance every line. | User + writer | Before MVP scene authoring |
| 4 | MAJOR — confirmed 2026-11-08 (user accepted the pick): timed choices are specified now and built at Vertical Slice, since no MVP scene is dangerous (picked), vs building the timer in the MVP. | User + producer | MVP sprint planning |
| 5 | Input conflicts: Input's interaction table gives Dialogue only Use *pressed* (Hold choices also read *held*, *released*, *cancelled*); Input Rule 12 keeps Use press-only outside Hands under hold-to-toggle, which Hold choices need. | Input owner | Next Input revision |
| 6 | Chapter & Scene Flow: a Choice beat's start should carry a return mode (Rule 6 covers only Sequences), and *Committed* arrives at the conversation's end, not at the first commit. | Chapter Flow owner | Before MVP build |
| 7 | Who owns the 08:14 Floor console as a World surface? Provisional: Small-Hands Interactions, which owns opening the rows. | Producer + ux-designer | Before the 08:14 build |
| 8 | How the line area and options are built (UMG or Common UI; focus with Enhanced Input, unified in 5.8 per `VERSION.md`) → becomes an ADR. `docs/engine-reference/unreal/modules/ui.md` and `plugins/common-ui.md` were not consulted here; no engine API is asserted. | lead-programmer | Before MVP build |
| 9 | Conversation content format and writer tooling (data asset, table or text script) → becomes an ADR. | lead-programmer + writer | Before MVP scene authoring |
| 10 | Resonance Triggers' TimeoutOption under a hazard marker: *Keep* (the fragment plays out) or *Calibrate*? | Resonance Triggers designer | Vertical Slice |
| 11 | Locked options shown greyed with a diegetic reason (vault writer rule 6, for Return Night) are not in the MVP. Add as an option field at Alpha? | game-designer | Alpha |
| 12 | Systems index edges to add: Input → Dialogue (Hard); Dialogue → Accessibility; Exploration & Interaction ↔ Dialogue (Soft); Menus & Settings ↔ Dialogue (Soft). | Producer | Next systems-index update |
