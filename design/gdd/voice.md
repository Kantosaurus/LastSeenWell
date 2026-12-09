# Voice

> **Status**: Designed — pending /design-review
> **Author**: user + Claude (audio-director)
> **Last Updated**: 2026-11-08
> **Last Verified**: 2026-11-08
> **Implements Pillar**: Small Hands; Intertwined Fates; High-Stakes Moral Grayness

## Summary

Voice puts recorded performances under the spoken lines Dialogue & Choices
already writes, one actor per role, at Full Vision. Until then, and wherever a
recording is missing or out of date, a conversation stays text, so the game is
complete without Voice and every phase of it ships.

> **Revised 2026-11-10 (user): temporary AI voices.** Until actors record, lines are voiced with preset AI
> voices (Higgsfield, ElevenLabs engine; cast in `Scripts/voice_cast.json`, made by `Scripts/voice_lines.py`).
> This suspends "no text-to-speech" and "one actor per role" for the temporary phase only. A clip is keyed by
> FNV-1a of "SPEAKER|text", so a changed line has no clip and plays as text (Rule 12 in spirit). Playback is per
> line for now; the all-or-nothing conversation rule and the ambience duck are not built yet. Pilot: Chapter 2.

> **Quick reference** — Layer: `Presentation` · Priority: `Full Vision` · Key deps: `Dialogue & Choices, Subtitles, Audio, Character Performance`

## Overview

In the MVP nobody in *Last Seen Well* makes a sound when they talk. Lines are
text, mouths stay at rest and the camera watches the listener. Voice is what
changes that, late and on purpose. Each speaking role gets one actor, who
records the exact lines in the game's data, quietly, with no melodrama. When
every line of a conversation has a matching recording, the conversation plays
voiced. The speaker's mouth moves, the room's ambience dips under the voice,
and the subtitle shows the same words. If even one line is missing, the whole
conversation plays as text, as it did in the MVP, so the player never hears
three voiced lines and then reads a fourth. Some things are never voiced: the
message at 21:52, anything else on a phone or screen, and the POV characters'
thoughts, which do not exist (Canon: no POV has an inner voice). The game speaks
through objects first. Voice is for people talking in a room.

## Detailed Design

### Core Rules

**What is voiced**

1. **Voice covers Dialogue lines and nothing else.**
   - Voiced: every Line node and every committed Line option in Spoken and
     Ambient conversations (Dialogue Rules 1–2). A recording inside the world,
     such as *[voice memo, 2044]*, Agnes's Advance Continuity recording or
     Kessler through a drone's speaker, is a Dialogue line with a Source tag
     (Subtitles Rule 2) and is voiced like any other.
   - Never voiced: phone text, including the 21:52 message, which is never read
     aloud; title cards; Aegis screen strings (*Batch approved. Thank you,
     Ethan.*); option labels before commit; Act and Silence options. There is no
     narrator, no inner voice, no text-to-speech, and no bark outside Dialogue.
   - Voice records no breaths, efforts or reactions of its own. If Audio needs a
     sound from a cast member, Audio adds it to that actor's session list. The
     stroke has no voice sound at all (Audio Rule 9).

2. **The conversation is the unit.** A conversation is **Voiced** only if every
   Line node and Line option in it, on every `ShowIf` path, has a Recorded clip
   (Rule 12). Otherwise the whole conversation plays as text, exactly as in the
   MVP. The Voiced flag is computed by validation, never authored. A mix of voice
   and text in one conversation happens only through the runtime backstop in
   Edge Cases.

3. **Silence stays silent.** *Say nothing*, and a timer's end that commits it,
   plays no clip, no breath and no sigh. `SilenceHold` is room tone and faces
   (Dialogue). Act options play no voice. Their sound, if any, is Audio's.

4. **She speaks the words the player chose.** When a Line option commits, its
   label is spoken in the POV character's voice after `CommitHold`, as a line
   with its own line key (Rule 10). The recording matches the label word for
   word (Dialogue Rule 7: a Line label is "the exact words she will say"). This
   is a provisional request to Dialogue: a committed Line option emits *line
   started* and *line ended* like a Line node.

**Cast and performance**

5. **One actor per role, and every speaking role is voiced at Full Vision.**
   - Principal roles (most lines): Rhea, Julian, Vance, Maya, Leo and Kessler.
     Supporting roles: Claire Doyle, Priya, Faizal, Agnes Vance, Wren, Mrs Tan,
     and anyone the scripts add.
   - A role keeps its actor for the whole game. A supporting actor may voice two
     roles ("doubling") only if the two never speak in the same chapter.
   - The cast is data: each character's record names an actor id and the
     `Spine` and `Full` phases (Rule 17) name which conversations are voiced.

6. **An Echo has its original's voice.** An Echo is built from the dead person's
   voice records (Canon: the lattice), so the Echo and the person it copies share
   one actor. Julian's actor performs the *[voice memo, 2044]* fragment of the
   dead Julian. Maya's actor performs her original's records. Agnes's actor
   performs her own 2030–33 recording, younger and well.

7. **Restraint is the direction.** This is the voice side of Character
   Performance Rule 19 (*Underplay*), because the concept names melodrama as a
   design risk.
   - Every line carries an **Intensity** tag: *Murmur*, *Level* (the default)
     or *Raised*. There is no *Shout*. *Raised* is for the few lines the script
     marks, such as a call across a ward or a speaker on a drone.
   - No crying on cue, no gasps between words, no sobbing. Grief is held in the
     voice, not performed over it.
   - Echoes are not played as machines: no flatness, no robotic processing.
     Drift is written (Maya's loop: "Somebody ring Rhea. She's on shift."), not
     added as an effect.
   - Direction notes from the vault travel with the line: Maya reads obs "in her
     ward voice"; Vance's grammar "runs from the passive to 'I'"; Faizal says
     "abang".

8. **One voiced language, spoken as written.**
   - Voice is recorded once, in English, from the source text. Prose and
     in-world strings are UK English (Canon). Jacinto's code-switched words
     (*abang*, *teh tarik*, Mandarin, Malay and Tamil phrases) are performed as
     written and subtitled as written.
   - Actors speak in their own voices. Nobody puts on an accent. Casting looks
     for actors whose background fits the role, such as a Eurasian Rhea, a
     Chinese-Jacintoan Leo and a Malay Faizal (confirm with narrative-director).
   - Other languages get translated text (Subtitles Rule 14) over the English
     voice. Nothing is dubbed.

**The recording**

9. **Scripts come from the data, never from a copy.** Voice exports each
   actor's session script from Dialogue data: line key, speaker, addressee,
   text, Intensity, direction note, Source tag, and the line before it as
   context. Lines are listed in scene order, and the scene partner's lines are
   read in. The export also writes the text hash that Rule 12 checks, so a
   script can never drift from the game.

10. **Every line has a key that never changes.**
    - Every Line node and Line option carries an authored `LineId`, unique in
      its conversation, never reused and never derived from its position, so
      inserting a line renames nothing. This is a provisional Dialogue field
      (Dialogue names line ids in its Interactions table but not among the Line
      fields). It is the one part of Voice built in the MVP.
    - The line key is `<ConversationId>.<LineId>`. The master file is
      `vo_<conversationid>_<lineid>_<speakerid>.wav`, all lower case. The engine
      asset has the same stem, for example `vo_rhea0740kitchen_l012_maya`.
    - One line has one clip. There are no variant suffixes, because nothing
      varies at random (Dialogue Rule 5). Alternate takes stay in the session
      archive, outside the project.
    - A line whose text is identical to another line may name it in `SameAs`
      and use its clip. Maya's loop is the point here: the same words in the same
      breath each time. Validation checks that the two hashes are equal.

11. **The delivery spec.** This is Audio Rule 16's Voices row with the voice
    details added:

    | Property | Spec |
    |----------|------|
    | Format | WAV, 48 kHz, 24-bit, mono (Audio) |
    | Loudness | `LineTargetLufs` ±1 LU integrated per line (Formula 2); ≤ −3 dBTP (Audio) |
    | Edges | `HeadPad` and `TailPad` of the take's own room tone; no fades into silence (Formula 1) |
    | Noise floor | ≤ −60 dBFS in the pads |
    | Room | Dry and close. The same microphone and room for an actor in every session. No reverb, phone or radio treatment baked in. Audio places the room and the Source (Rule 13) |
    | Name | Rule 10 |

    Remote sessions from an actor's own booth are allowed if they meet this
    table.

12. **A clip matches its text and its actor, or it is not used.** On import,
    each clip is stamped with the hash of the source text it was read from and
    the actor id that read it. A line is **Recorded** when both still match the
    data. If the text changes, or the role is recast, the clip is **Stale**: it
    counts as missing (Rule 2), validation names it, and it plays again only
    after a new take. The subtitle is the recording word for word (Subtitles
    Rule 15).

**Playing a line**

13. **A line comes from a person or a device.** Each clip plays on Audio's
    Voices bus from its source in the scene (Audio: every voice comes from a
    source). That source is the speaker's head, or, for a Source-tagged line,
    the device: her phone, the drone's speaker, the Night Desk headset. Audio
    applies each Source's treatment and owns the attenuation. One dialogue clip
    plays at a time, because Dialogue runs one conversation at a time (Dialogue
    Rule 3). Every clip is `Protected` (Audio), so the sound budget never steals
    a line.

14. **How long a line lasts, and how it stops.**
    - Voice supplies `ClipLength` (Formula 1). Dialogue holds the line for
      `VoicedDuration` (Formula 3).
    - Use *pressed* after `LineSkipGuard` ends the line (Dialogue Rule 4). The
      clip fades over `SkipFade` and the next node runs.
    - When the Menu opens, the clip pauses with the Voices bus (Audio) and
      resumes from the same point when the Menu closes.
    - A Choice beat that preempts a voiced conversation stops its clip over
      `SkipFade`.

15. **The duck spans the conversation.** Audio Rule 12 ducks Ambience by
    −6 dB under any Voices sound in the room (Audio Formula 2). Voice asks that
    the trigger for a Voiced conversation be its **voiced span**, from its first
    clip's start to its last clip's end, so the room does not swell back up in
    every `LineGap` (0.25 s, shorter than the 0.8 s release). After *Say
    nothing*, the duck releases while the silence plays and the room comes
    back, which is what that silence is for. This is a provisional request to
    Audio. Phone sounds and the stroke stay unducked (Audio).

16. **The mouth moves with the voice, and nothing else does.**
    - On a voiced line whose speaker is in view, the speaker plays a **lip
      clip** that owns only the jaw and lips channel groups (Character
      Performance Rules 5 and 16). Look-at, blinks, brows and any tell clip keep
      their channels. While a line plays, the lip clip wins on the mouth over a
      tell clip (provisional, Character Performance).
    - Lip clips are solved from the recorded line (MAJOR, Open Questions 3).
      Their values are clamped to `ExpressionCeiling` (Character Performance
      Rule 19), and each one is keyed by its line key.
    - *Off* lines and Source lines need no lip clip.
    - If an in-view voiced line has no lip clip, Character Performance Rule 18
      still applies: the mouth stays at rest and the shot favours the listener.
      Generic jaw motion is never substituted.

**Phases**

17. **Voice arrives in four phases, and every phase ships.**

    | Phase | When | Voiced | Built |
    |-------|------|--------|-------|
    | **V0 Unvoiced** | MVP → Alpha | Nothing. Every line is text (Subtitles Rule 3) | The `LineId` field and the rule that ids never change. No Voices slider and no Subtitles toggle |
    | **V1 Pilot** | End of Vertical Slice | One MVP conversation, the 07:40 kitchen (Rhea and Maya), in a development build only | The whole pipeline once: script export, session, edit, loudness, import, lip solve, playback. It measures Formula 4's rates |
    | **V2 Spine** | Beta | Conversations tagged `Spine`: the MVP scenes, each keystone choice, each POV crossing, each ending | The Voices slider row and the Subtitles toggle appear (Menus & Settings; Subtitles Rule 3) |
    | **V3 Full** | Full Vision | Every Spoken and Ambient conversation | — |

    **Scope gate.** After the pilot, the producer and the user compare Formula
    4's estimate for V2 and V3 against the budget. If V3 is unaffordable, V2
    ships. If V2 is unaffordable, V0 ships: text-only is the designed baseline,
    not a degraded mode. A cut is always to a lower phase, never to fewer lines
    inside a conversation (Rule 2).

### States and Transitions

**Line content** (per line key, in data):

| State | Entered when | Plays as | Leaves to |
|-------|--------------|----------|-----------|
| **Unrecorded** | A `LineId` is authored | Text; its conversation is text | Recorded, on import with matching stamps |
| **Recorded** | The clip's text hash and actor id match the data | Voice, if its conversation is Voiced | Stale, when the text changes or the role is recast |
| **Stale** | The text or the actor no longer matches | Text; validation names the line | Recorded, on a new take |

**Playback** (one dialogue clip at a time):

| State | Entered when | Leaves to |
|-------|--------------|-----------|
| **Idle** | Boot; a clip ends or fades | Playing, on *line started* for a Recorded line in a Voiced conversation |
| **Playing** | The clip starts at its emitter | Idle at its end; Fading on skip, preempt or curtain; Paused when the Menu opens |
| **Paused** | The Menu opens (the Voices bus pauses) | Playing from the same sample when the Menu closes |
| **Fading** | Skip, preempt, or the curtain falls | Idle after `SkipFade`, or at full black for the curtain (Audio) |

### Interactions with Other Systems

| System | Reads from Voice | Gives to Voice | Interface owner |
|--------|------------------|----------------|-----------------|
| Dialogue & Choices | `ClipLength` and the Voiced flag per conversation; `VoicedDuration` | Line events (line key, speaker, Off, Source tag, Intensity); Line option commits; skip; preemption; `LineId` and `SameAs` fields | Dialogue (events, timing); Voice (clips) |
| Subtitles | Clip presence and `ClipLength` per line key | The Subtitles setting; `VoiceTail`; `VoicedLineTime` (Formula 5) | Subtitles |
| Audio | Clips to play, with their emitter, Source and Intensity; the voiced span's start and end | The Voices bus, the duck rule, `Protected`, Source treatments, curtain and Menu pauses, `VoiceRefLufs` | Audio (mix); Voice (lines) |
| Character Performance | Lip clips (jaw and lips groups) per line key | The clip contract (Rules 5, 16), `ExpressionCeiling`, Rule 18's fallback | Character Performance |
| Camera; Scripted Sequences | "This in-view line has no lip clip" | Listener framing (Character Performance Rule 18) | Camera; Scripted Sequences |
| Menus & Settings | Whether any Voiced conversation exists, which shows the Voices row | The Voices step | Menus (UI); Audio (gain) |
| Accessibility (Alpha) | Voices at 0 forces lines to draw (Edge Cases) | — | Accessibility |

## Formulas

Every value marked `data file` lives in the Voice settings data, never in code.
Loudness values Audio owns are marked so.

**1. The ClipLength formula is defined as:**

`ClipLength = HeadPad + SpokenLength + TailPad`

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| SpokenLength | float | > 0 s | calculated | From the first to the last word, measured on the edited take |
| HeadPad | float | default 0.10 s; safe 0.05–0.25 | data file | Room tone before the first word, so the line never clicks in |
| TailPad | float | default 0.15 s; safe 0.10–0.30 | data file | Room tone after the last word, so a breath can finish |

**Output Range:** ≥ 0.3 s at defaults. Validation warns above `ClipWarnLength`
(below): the writer splits the line, as Dialogue's `LineMax` asks.
**Example:** "Has somebody taken Mrs Doyle's phone in?" spoken in 2.35 s gives
0.10 + 2.35 + 0.15 = 2.60 s, the clip in Subtitles' Formula 5 example.

**2. The LineTargetLufs formula is defined as** (provisional with Audio):

`LineTargetLufs = VoiceRefLufs + IntensityOffset[Intensity]`

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| VoiceRefLufs | float | −24 LUFS | constant (Audio Rule 16) | The Voices row's per-line target |
| Intensity | enum | Murmur, Level, Raised | data file (per line) | Written by the writer, checked in session |
| IntensityOffset | float | Murmur −4 LU (safe −6 to −2); Level 0; Raised +3 LU (safe +2 to +4) | data file | A murmur stays quieter than speech instead of being raised to it |

**Output Range:** −28 to −21 LUFS at defaults, ±1 LU tolerance; true peak
≤ −3 dBTP always.
**Example:** Maya reading obs, *Level*: −24 LUFS. Rhea's "Mum.", *Murmur*:
−28 LUFS. Kessler through the drone, *Raised*: −21 LUFS before Audio's speaker
treatment.

**3. The VoicedDuration formula is defined as** (provisional with Dialogue and
Subtitles):

`VoicedDuration = VoicedLineTime if (SubtitlesOn or VoicesStep = 0), else ClipLength + VoiceTail`

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| VoicedLineTime | float | ≥ 0.4 s | calculated (Subtitles Formula 5) | `max(ClipLength + VoiceTail, Chars × LinePerChar × LineScale)` |
| ClipLength | float | > 0 s | calculated (Formula 1) | The imported clip |
| VoiceTail | float | default 0.3 s; safe 0.1–0.6 | data file (Subtitles) | A beat after the voice |
| SubtitlesOn | bool | — | input (player setting) | Subtitles Rule 3; default On |
| VoicesStep | int | 0–10 | input (player setting) | Audio's Voices slider |

**Output Range:** ≥ 0.4 s. With text hidden, reading time no longer governs, so
a slow reading speed does not leave an empty pause after each line.
**Example:** a 2.6 s clip on a 40-character line. Subtitles On at `LineScale`
2.0: max(2.9, 4.0) = 4.0 s. Subtitles Off: 2.6 + 0.3 = 2.9 s.

**4. The VoiceHours formula is defined as** (a planning estimate for the scope
gate, not a runtime value):

`VoiceHours = (SpokenWords / SpeechRate) × (StudioPerMin + PostPerMin)`

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| SpokenWords | int | ≥ 0 | calculated | Words in every Line node and Line option of the phase's conversations, `SameAs` lines counted once |
| SpeechRate | float | default 140 wpm; safe 110–170 | data file (measured in V1) | Restrained delivery with its pauses |
| StudioPerMin | float | default 0.25 h; safe 0.1–0.5 | data file (measured in V1) | Session hours per finished minute, retakes included |
| PostPerMin | float | default 0.5 h; safe 0.25–1.0 | data file (measured in V1) | Edit, loudness, import, lip solve and its review, per finished minute |

**Output Range:** hours of work. Money is hours × rates, which the producer
owns. The defaults are estimates until the pilot replaces them.
**Example:** an assumed 6,000-word Spine gives 6,000 / 140 = 42.9 min, × 0.75 =
32 h. An assumed 20,000-word Full script gives 142.9 min × 0.75 = 107 h.

**Other values in the Voice settings data** (no formula):

| Value | Default | Safe range | Purpose |
|-------|---------|-----------|---------|
| SkipFade | 0.08 s | 0.03–0.20 | Fade on a skipped or preempted clip; short enough to feel like a cut, long enough not to click |
| ClipWarnLength | 12 s | 8–15 | Validation warns on a longer clip |

## Edge Cases

- **If any line on any path of a conversation is Unrecorded or Stale**: the
  whole conversation plays as text, `LineTime` per line, and validation lists
  every missing line key.
- **If a Voiced conversation's clip fails to load at runtime**: that line plays
  as unvoiced (Subtitles Edge Cases: `LineTime`, always shown, a warning names
  the line), and the rest of the conversation stays voiced. This is the only
  case where voice and text mix.
- **If Voices is set to 0**: voiced lines are drawn whatever the Subtitles
  setting says, and they last `VoicedLineTime`, so no line passes unheard and
  unread.
- **If Subtitles is Off and Voices is above 0**: voiced lines are not drawn
  (Subtitles Edge Cases) and last `ClipLength + VoiceTail`. Unvoiced lines,
  including a whole text conversation, still draw (Subtitles Rule 3).
- **If the text language is not English**: the voice stays English and the
  subtitles show the translation. Subtitles keeps its On default, and Voice
  never forces it.
- **If a timed choice times out**: it commits *Say nothing*, with no clip (Rule
  3).
- **If filtering leaves one Line option**: it is shown, confirmed and spoken
  like any other (Dialogue Rule 6).
- **If the curtain falls while a clip plays**: the clip fades with the Voices
  bus and stops at full black. It never carries into the next scene (Audio
  Rule 5).
- **If two roles that share an actor speak in the same chapter**: validation
  fails and names both roles and the chapter.
- **If a role is recast**: every clip with the old actor id goes Stale, and that
  role's conversations play as text until they are re-recorded.
- **If a clip is longer than `ClipWarnLength`**: validation warns, and the line
  still plays.
- **If an in-view voiced line has no lip clip**: the mouth stays at rest, a
  warning names the line, and Camera or Scripted Sequences favour the listener
  where the shot allows. Nothing generic is substituted.
- **If a lip clip would push the jaw past `ExpressionCeiling`**: the value is
  clamped on import.
- **If a Source line's device is not in the scene**: the clip plays non-spatial
  on the Voices bus with the Source's treatment, and a warning names the line.
- **If a `SameAs` target's text no longer matches**: the line is Stale (Rule
  12).

## Dependencies

**Upstream** (Voice needs these):

| System | Type | What Voice needs | Status |
|--------|------|------------------|--------|
| Dialogue & Choices | Hard | Line events; `LineId` and `SameAs` fields; Intensity and direction-note fields; a committed Line option emitted as a line; `VoicedDuration` used as the line's duration | Designed; fields **provisional** |
| Subtitles | Hard | One presenter; `VoicedLineTime`; the Subtitles setting, appearing only with Voice | Designed |
| Audio | Hard | The Voices bus and slider, the duck (spanning a conversation: **provisional**), `Protected`, Source treatments, `VoiceRefLufs` and Intensity offsets (**provisional**) | Designed in parallel; **provisional** |
| Character Performance | Soft | The clip contract for lip clips; `ExpressionCeiling`; Rule 18 as the fallback | Designed |
| Menus & Settings | Soft | The Voices row and the Language row, each hidden until it applies | Designed |
| Camera; Scripted Sequences | Soft | Listener framing for in-view lines without a lip clip | Designed / not read |

**Downstream** (these read Voice):

| System | Type | What it reads |
|--------|------|---------------|
| Subtitles | Hard | Clip presence and `ClipLength` per line key |
| Dialogue & Choices | Hard | `ClipLength`, the Voiced flag |
| Character Performance | Soft | Lip clips |
| Accessibility | Soft | The Voices-at-0 rule |

**Bidirectional check against the systems index.** The index gives Voice
Dialogue & Choices and Subtitles, and Subtitles and Dialogue both list Voice
back. Missing from the index: **Voice → Audio** (Hard; Audio's GDD already
flags it), **Voice ↔ Character Performance** (Soft; lip clips), and **Voice →
Menus & Settings** (Soft; the Voices row).

## Visual/Audio Requirements

**Audio.**
- **The voice palette.** Dry, close and unhurried, as if the player were in the
  room. Audio places it in the room. There is no music under speech beyond
  what Audio already plays. A Source line sounds like its device, such as a
  phone's narrow band or a drone's small, hard speaker.
- **Never in the mix.** No voice processing for Echoes, no reverb tails for
  drama, and no voice in the stroke.

**Visual.** Lip clips only (Rule 16). No speaker portraits, waveforms or
"speaking" icons.

**Pillar fit.**
- **Small Hands.** Voice holds back so objects keep speaking. The 21:52 message
  is never read aloud: the player reads it on the glass. Silence is silent.
- **Intertwined Fates.** One voice per role across every POV, and an Echo with
  its original's voice. That is how a crossing is *heard*: Maya's voice in
  Rhea's kitchen and again in a record on Vance's screen.
- **High-Stakes Moral Grayness.** Vance and Kessler are directed at *Level*,
  with no villain colouring, so Aegis's argument sounds like a person's.
- **Meaningful Player Agency.** Hearing her say the chosen words makes a choice
  the player's own. Voice adds nothing to tracing consequences (that is the
  Tracker's objects), and should not.

## Game Feel

A voiced line starts with no pre-roll and stops on a skip in `SkipFade`, so
voice never makes the player wait for it. The ambience dip is held across a
conversation and lifts in a silence. Restraint is measured in the pilot: if
playtesters describe a scene as more theatrical voiced than as text, the
direction is wrong, not the scene.

## UI Requirements

None of its own. The Voices slider row (Menus & Settings, Audio) and the
Subtitles toggle (Subtitles) appear at V2, under their owners' designs.

## Cross-References

| Referenced document | What this GDD uses | Status |
|---------------------|--------------------|--------|
| `design/gdd/dialogue-and-choices.md` | Line and Option nodes; Rules 2–7; `LineTime`, `LineSkipGuard`, `LineGap`, `SilenceHold`, `CommitHold`; "Voice: line ids → clip length" | Designed |
| `design/gdd/subtitles.md` | Rules 2, 3, 14, 15; Formula 5 `VoicedLineTime`; Voice edge cases; Open Question 3 | Designed |
| `design/gdd/audio.md` | Rules 5, 9, 11, 12, 16; the Voices bus and slider; Formula 2 (duck); `Protected` | Designed (parallel) |
| `design/gdd/character-performance.md` | Rules 5, 16–19; Open Question 5 (MetaHuman Animator not sourceable) | Designed |
| `design/gdd/menus-and-settings.md` | The Voice row hidden until voiced lines exist; the Language row | Designed |
| `design/gdd/game-concept.md` | Audio Needs "voice-heavy, 6-8 characters"; Scope Risks; MVP excludes voice; Full Vision "voiced" | Approved concept |
| `design/gdd/systems-index.md` | Row 21; the Voice paragraph; Presentation layer | Draft |
| Vault `Canon.md` | No inner voice; UK English; character table; source tags; Echo lattice from voice records | Owner's vault |
| Vault `Jacinto.md`; `narrative/Act I - The Inciting Incident.md` | Code-switching; Maya's ward voice; *[voice memo, 2044]* | Owner's vault |
| `docs/engine-reference/unreal/modules/audio.md` | Sound Class hierarchy with Dialogue; Sound Mix push and pop for ducking; Concurrency; "Audio Subtitles is Beta" (5.8). No lip-sync or localised-audio API covered | Reference |

## Acceptance Criteria

Automation Specs live in `Source/LastSeenWell/Private/Tests/Voice/`, with
injected Dialogue events, settings and clock, and no audio device.

1. [Auto] **GIVEN** fixture data with a phone-text node, a title card, an Act
   option and a Line node **THEN** only the Line node is a voicing candidate in
   the session export. (Rule 1)
2. [Auto] **GIVEN** a conversation of 5 Recorded lines and one Unrecorded line
   behind a `ShowIf` **THEN** the conversation's Voiced flag is false, and all
   6 lines play with `LineTime` and no clip. (Rule 2)
3. [Auto] **GIVEN** a Voiced conversation **WHEN** *Say nothing* commits, by
   press or by timeout **THEN** no clip starts during `SilenceHold`. (Rule 3)
4. [Auto] **GIVEN** a Voiced conversation **WHEN** a Line option commits **THEN**
   *line started* fires with that option's line key `CommitHold` later, and its
   clip plays. (Rule 4)
5. [Auto] **GIVEN** cast data where two roles share an actor and both speak in
   one chapter **THEN** validation fails and names both roles and the chapter.
   (Rule 5)
6. [Manual] **GIVEN** the Julian actor's session **THEN** the *[voice memo,
   2044]* line is read by the same actor id as Julian's lines. Pass if the stamp
   shows it and a listener in the pilot playtest identifies the same voice.
   (Rule 6)
7. [Auto] **GIVEN** the Intensity enum **THEN** it has exactly Murmur, Level and
   Raised, and validation rejects any other value. [Manual] **GIVEN** the V1
   pilot recording **THEN** a narrative-director review notes no crying, gasps
   or Echo processing. (Rule 7)
8. [Auto] **GIVEN** the text language set to a non-English fixture **WHEN** a
   voiced line plays **THEN** the English clip plays and the subtitle text is
   the translated key. (Rule 8)
9. [Auto] **GIVEN** a conversation in data **WHEN** the session script is
   exported **THEN** each row carries line key, speaker, addressee, text,
   Intensity, direction note, Source tag, previous line and text hash, in scene
   order. (Rule 9)
10. [Auto] **GIVEN** a line inserted between two existing lines **THEN** no
    existing line key changes. **AND GIVEN** an imported asset whose name does
    not match `vo_<conversationid>_<lineid>_<speakerid>` **THEN** import fails.
    **AND GIVEN** a `SameAs` pair with different hashes **THEN** validation
    fails. (Rule 10)
11. [Auto] **GIVEN** an imported clip **THEN** it is 48 kHz mono, and its
    integrated loudness is within ±1 LU of `LineTargetLufs` with true peak
    ≤ −3 dBTP. (Rule 11, Formula 2)
12. [Auto] **GIVEN** a Recorded line **WHEN** its text changes by one character
    **THEN** it reads Stale, and its conversation's Voiced flag is false. **WHEN**
    the role's actor id changes **THEN** the same happens. (Rule 12)
13. [Auto] **GIVEN** a Source-tagged line with a phone emitter in the scene
    **THEN** the clip is requested on the Voices bus at the phone's position,
    flagged `Protected`. (Rule 13)
14. [Auto] **GIVEN** a playing clip **WHEN** Use is pressed after
    `LineSkipGuard` **THEN** the clip reaches silence within `SkipFade` and the
    next node starts. **WHEN** the Menu opens at 1.20 s and closes **THEN**
    playback resumes at 1.20 s ±1 frame. (Rule 14)
15. [Auto] **GIVEN** a Voiced conversation of 3 lines with `LineGap` 0.25 s
    **THEN** one duck trigger is active from the first clip's start to the last
    clip's end, and none ends between lines. (Rule 15)
16. [Manual] **GIVEN** an in-view voiced line in the pilot **THEN** the
    speaker's jaw and lips move with the words, and her brows and blinks are
    unchanged from the unvoiced take. A retained screenshot pair goes in
    `production/qa/evidence/`. [Auto] **GIVEN** an in-view voiced line with no
    lip clip **THEN** no mouth channel changes, and a warning names the line.
    (Rule 16)
17. [Auto] **GIVEN** V0 data with no Recorded lines **THEN** the settings data
    shows neither the Voices row nor the Subtitles toggle, and no clip is
    requested in any MVP scene. (Rule 17)
18. [Auto] **GIVEN** a take with 2.35 s of speech and default pads **THEN**
    `ClipLength` = 2.60 s ±0.01. (Formula 1)
19. [Auto] **GIVEN** a 40-character line with a 2.6 s clip and `LineScale` 2.0
    **THEN** `VoicedDuration` = 4.0 s with Subtitles On, 2.9 s with Subtitles
    Off, and 4.0 s with Subtitles Off and Voices at 0. (Formula 3)
20. [Auto] **GIVEN** fixture conversations totalling 6,000 words, with one
    `SameAs` line of 7 words **THEN** `SpokenWords` = 6,000 − 7 and
    `VoiceHours` is computed from the data-file rates. [Manual] **GIVEN** the V1
    pilot log **THEN** `SpeechRate`, `StudioPerMin` and `PostPerMin` are
    replaced with measured values before the scope gate. (Formula 4)

## Open Questions

| # | Question | Owner | Resolve by |
|---|----------|-------|------------|
| 1 | MAJOR — confirmed 2026-11-08 (user accepted the pick): the conversation is the voicing unit, delivered in phases V0 Unvoiced → V1 Pilot → V2 Spine → V3 Full, with any lower phase shippable (picked), vs voicing key lines only inside scenes, or voicing the whole game or nothing. | User + producer | Before the V1 pilot |
| 2 | MAJOR — confirmed 2026-11-08 (user accepted the pick): every speaking role is voiced, about 12 roles on 6 principal actors plus a small doubled supporting pool (picked), vs voicing only the 6–8 principals the concept names, which under Rule 2 leaves every scene with a supporting speaker as text (the Night Desk with Faizal, for one). This conflicts with the concept's "6-8 characters". | User + narrative-director | Before casting |
| 3 | MAJOR — confirmed 2026-11-08 (user accepted the pick): voice is recorded alone (remote-capable), with lip clips solved from the audio (picked), vs voice and face captured together in one take, which gives finer acting but needs every actor on a capture rig. NOT SOURCEABLE — MetaHuman Animator's audio-driven solve (whether 5.8 has it, Linux editor support, output) is not covered by `docs/engine-reference/unreal/` (modules/audio.md, animation.md). | technical-artist + audio-director | V1 pilot |
| 4 | MAJOR — confirmed 2026-11-08 (user accepted the pick): one voiced language (English as written, code-switching kept) with translated subtitles (picked), vs dubbing each shipped language. | User + producer | Before V2 |
| 5 | Dialogue changes requested: `LineId`, `SameAs`, Intensity and direction-note fields on Line nodes and Line options; a committed Line option emits *line started* and *line ended*; the line's duration is `VoicedDuration` (Formula 3), which replaces "clip length replaces `LineTime`". | Dialogue owner | Next Dialogue revision (`LineId` before MVP scene authoring) |
| 6 | Audio changes requested: Intensity offsets around −24 LUFS (Audio Rule 16 says a flat −24 ±1); the duck trigger as a Voiced conversation's span; the list of Source treatments (phone, drone speaker, headset, recording). | audio-director (Audio GDD) | Audio revision |
| 7 | Character Performance changes requested: Rule 18 gains "until a line is voiced with a lip clip"; a lip clip wins on the mouth over a tell clip while a line plays. | Character Performance owner | Before V1 |
| 8 | How clips are found by line key (asset naming lookup or a data table), and whether Source treatment is a submix effect or per-clip → becomes an ADR. `modules/audio.md` documents Sound Classes (Dialogue), Sound Mix push and pop, and Concurrency, but not dialogue-specific assets or localised audio. | lead-programmer | Before V1 |
| 9 | Casting direction: Jacinto English in the actors' own voices, cast to background. Should a cultural consultant review the code-switched lines and the Eurasian, Chinese-Jacintoan and Malay roles? | narrative-director | Before casting |
| 10 | Who owns the `Spine` list, and does it include the prologue man's optional conversation? | narrative-director + producer | Before V2 |
| 11 | Systems index edges to add: Voice → Audio (Hard), Voice ↔ Character Performance (Soft), Voice → Menus & Settings (Soft). Menus & Settings lists the volume channels as Music, Effects and Voice; Audio lists them as World and Voices. They need reconciling, though Voice reads Audio's. | Producer | Next systems-index update |
