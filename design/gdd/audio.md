# Audio

> **Status**: Designed — pending /design-review
> **Author**: user + Claude (audio-director)
> **Last Updated**: 2026-11-08
> **Last Verified**: 2026-11-08
> **Implements Pillar**: Small Hands; Meaningful Player Agency

## Summary

Audio decides what the player hears in every room. Each room has one sound you could point at and a quiet bed under it, and the small sounds of her hands sit on top. At 21:52 the room carries on as if nothing were wrong. A quiet piano score sits under each voice's chapters, and there is no sting anywhere. The mix fades with the curtain, and Menus & Settings gets three volume channels.

> **Quick reference** — Layer: `Presentation` · Priority: `Vertical Slice` · Key deps: `Chapter & Scene Flow, Exploration & Interaction`

## Overview

The game is quiet on purpose, and Audio is how that quiet is designed. Every
location has one **practical** sound with a visible source: the bus shelter's
fluorescent tube, the fridge, the running bath, the booth's air handler. Under it
sits a low bed of what is outside or through a wall. Her actions make small, close
sounds: footsteps, the kettle's switch, a tap on glass, the thud of a stamp. Music
plays only when someone in the scene makes it, and no sound says a choice
mattered. Sound fades with the picture, and a menu pauses the world. At 21:52 the
bath keeps running while her phone's ticks slow, the phone falls once, and nobody
comes. The player sets three volumes, and story sounds are captioned.

## Detailed Design

### Core Rules

**Rooms**

1. **Every location has one practical sound and a quiet bed.** This is the audio
   half of Black Glass's "one practical source". The practical is a sound with a
   source the player could point at. The bed is what is outside the room or
   through a wall. A room may also have a few spot details that play now and then.
   The bed is never louder than the practical, and no room is silent while the
   picture is up. Each location's sound set is data in the location's data file
   (Chapter & Scene Flow), never code.

   MVP sound sets (proposed; the sound-designer's event list expands each):

   | Location | Practical | Bed | Spot details |
   |----------|-----------|-----|--------------|
   | BusStop, night, after rain | The shelter's fluorescent tube | Distant traffic hiss on wet roads, night insects | A car passing on wet tarmac; the bus pulling away (in `pro.bus`) |
   | Flat (hall, kitchen) | The fridge hum | A neighbour's television through the wall; the lift, far off | The fridge compressor clicking off |
   | Bathroom | The bath, once running | The flat, faint through the door | — |
   | Night Desk, the Floor | The booth's air handler | Fluorescent strips; a far equipment hum | Faizal's footsteps on his round |
   | 08:14, Vance's floor | The air conditioning | An office before it fills: a lift chime, distant keys | — |
   | 07:40 kitchen | The kettle, while Maya uses it | Morning traffic, birds | The pours (Rule 8) |

2. **Everything in a chapter is heard from the world.** Rooms, her body, her
   phone, recordings and voices all come from a source in the scene. The only
   non-diegetic sounds are on the Interface bus: menus, the Tracker, and Dialogue
   & Choices' highlight tick and confirm. They stay small and short.

3. **A quiet score, and no sting anywhere.** *(Revised 2026-11-09 by the user:
   Open Questions 3.)* Each voice has one sparse solo piano piece that loops low
   under its chapters: Julian, Vance and Rhea. The title, the Symbiosis Tracker and
   the endings (Ch22) share a fourth piece. The pieces are listed in
   `docs/third-party-assets.md`. The score lies under the room. It rides the
   curtain (Rule 5): it falls with every curtain, so **cards still play in
   silence**, and it rises with the lift. It never starts, stops, swells or ducks
   on a choice, keystone, crossing, save or chapter end. The prologue's 21:52 keeps
   no score, because the room carries on as if nothing were wrong (Open Questions
   1). Music the scene makes still plays from the scene: Julian's hum at 02:40,
   the twelve bars on a piano, the wedding song on a radio, Maya's loop among the
   recordings. A chapter that holds such music sets its score to none, so the two
   never play together. The twelve bars always stop on the first chord of bar
   twelve (vault `Canon.md`); Audio never fades, ducks or cuts them before it. No
   sound marks a choice, keystone, crossing, save or chapter end (Dialogue &
   Choices, Synergy and Save/Load ask the same): a "this mattered" sound is a
   right-answer marker (Pillar 2).

4. **The listener is her.** The listener's position is always the POV
   character's head. In Explore, its orientation is the view's, so turning the
   camera turns the room. In Watch, its orientation is her head's, so a cut to
   the mirror shot or `FloorCam` never flips the bath from left to right. Camera
   publishes the view pose, and Character Performance supplies the head.

5. **The mix follows the curtain.** Every game bus fades with the curtain's fall
   and rises with its lift, over the durations Chapter & Scene Flow publishes:
   `CurtainOut` 1.0 s (2.5 s for the prologue), `CurtainIn` 1.5 s, `CutOut`
   0.6 s and `CutIn` 0.8 s. The curve is Formula 1. Audio owns no transition
   duration of its own, so the two can never disagree. At full black, the old
   location's sounds stop. The new location's set starts at gain 0 on `ChapterReady`
   (or on the swap, for a cut) and rises with the lift. **The card plays in silence.**
   The Interface bus never fades with the curtain.

**Her hands**

6. **Sounds come from actions, never from prompts.** Footsteps (one walk set per
   surface: wet pavement, vinyl, tile; she never runs at `WalkSpeed` 110 cm/s)
   and Act sounds come from clip notifies, verb sounds from Small-Hands step
   events, and other people's and animals' sounds from their own clips. Focus,
   the prompt and Use on nothing are silent (Exploration Rule 10). Repeated
   one-shots vary by Formula 4.

   Provisional MVP event list (owners' GDDs may rename events; Audio keeps the
   sounds):

   | Event (owner) | Sound |
   |---------------|-------|
   | `give` step (Small-Hands) | A plastic bag passing hand to hand |
   | `make_tea`: kettle on, boiling, kettle off, pour (Small-Hands) | Switch click; a boil that rises and settles (diegetic, not a progress cue); click off; water into a mug |
   | `feed` (Small-Hands, or an Act) | Dry food into a bowl; the pet eating, from its clip (Ambient NPC) |
   | Bath taps Act notify | Two taps squeak open; water starts and becomes the bath loop |
   | Phone: character typed, character deleted, tap, sent (Phone UI; Scripted Sequences at 21:52) | A soft key tick; a separate delete tick; a dull tap on glass; a short, ordinary send sound |
   | Stamp committed (Small-Hands, Night Desk) | One dry thud |
   | Approve all committed (Dialogue & Choices, World surface) | One muted click |
   | Choice highlight, confirm (Dialogue & Choices) | Soft tick; muted confirm (Interface bus) |

7. **A hold is silent until it commits.** The stamp, Approve all and every other
   press-and-hold make no sound during the hold: no rising tone and no loop. A
   sound that fills up would be a meter. The hold plays one sound on commit and
   nothing at all if released early.
8. **The 07:40 kettle pours what Maya pours.** Synergy asks the room to carry
   the crossing without marking it (Synergy: No crossing sting). Each pour in
   Maya's clip cues one pour sound. *Two* has two pours and *One* has one. Audio
   reads no state, because the count lives in the scene.

**21:52**

9. **The stroke is heard as an ordinary room.** Nothing in the mix changes
   because she is ill: the bath runs at one level, nothing is filtered, and
   nothing is added. The only change is her phone's ticks spacing out. Input has
   already taken the player's hands; the room not noticing is the scene, and it
   sets up the black glass's *nobody else*. Stages follow the quick spec:

   | Stage | She hears | Never there |
   |-------|-----------|-------------|
   | Bath (Play, before) | The bath running at the taps; small tiled room; the flat faint through the door | — |
   | Typing | One key tick per character, close, from the phone. The spacing *is* the slowdown (`TypeInterval` stretching to `TypeSlowdown`×). A slip is a tick, then a delete tick 0.5 s later. At each "…", only the bath | Heartbeat, tinnitus, breath swell, low-pass |
   | Suggest | Two dull taps on glass that the phone does not answer; the third tap, then the phone's short send sound | Error buzz, wrong-answer tone |
   | Sent | Nothing new: *Sent 21:52* is silent | — |
   | Slump | Cloth sliding on the enamel rim; the phone lands once on tile (Formula 5); her body settles on tile, soft and heavy (Formula 5) | Any sound from her voice (gasp, groan, word); an impact boom; slow motion |
   | Dimming, Glass | Hard cut: the bath heard from the floor, closer and lower, because the listener is her head (Rule 4). For the 7 s glass hold, only the bath | A knock, a ringtone, footsteps: nobody comes |
   | Curtain (2.5 s) | The bath fades with the picture (Formula 1) | — |
   | Card | Silence | Music, a tone, a drone |

10. **The fall is timed from the slump, not from animation guesses.** Character
    Performance gives the slump start and `PhoneDropDelay`. Audio places the
    phone's landing and the body's settle by Formula 5.

**Mix**

11. **Six buses, two under the player's sliders.**

    | Bus | Channel | Contents | Fades with curtain | Pauses with Menu |
    |-----|---------|----------|-------------------|------------------|
    | Ambience | World | Practicals, beds, spot details | Yes | Yes |
    | SFX | World | Footsteps, Acts, verbs, objects, the slump | Yes | Yes |
    | Phone | World | Her phone's ticks, taps and send. Non-spatial and close: the phone is in her hand | Yes | Yes |
    | Voices | Voices | Spoken lines (Voice, later), Night Desk recordings, the hum, the twelve bars in any form, the wedding song | Yes | Yes |
    | Interface | Master only | Menus, the Tracker, the choice tick and confirm | No | No |
    | Master | Master | All of the above | — | — |

    Music that carries the story sits on Voices, not on a music slider. A player
    who lowers World to hear speech still hears the hum stop.

12. **Ducking is rare, and the deepest duck wins.** Active ducks are not summed;
    each bus takes the deepest one acting on it (Formula 2).

    | Trigger | Ducks | Depth | Attack | Release |
    |---------|-------|-------|--------|---------|
    | Any Voices sound in the room (a line, the hum) | Ambience | −6 dB | 0.15 s | 0.8 s |
    | A recording played through Julian's headphones (booth) | Ambience, SFX | −14 dB | 0.10 s | 0.5 s |

    Phone sounds never duck anything. Nothing ducks during the stroke (Rule 9).
    The twelve bars are never ducked (Rule 3).
13. **The Menu overlay pauses the world.** When Menu opens (Pause, or the window
    losing focus: Input), every game bus fades out over `MenuFade` and pauses in
    place. On Resume, everything continues from where it stopped and fades back
    in over `MenuFade`. Interface plays throughout. No looping sound restarts
    from the beginning, and no one-shot is lost or doubled.
14. **Three volume channels: Master, World and Voices.** Audio defines the
    channels and their mapping (Formula 3). Menus & Settings shows them, stores
    the values in its settings store (Save/Load Rule 12) and gives them to Audio
    at boot and on every change. All three default to 100%. There is no Music
    slider until a score exists (Rule 3): an empty slider teaches the player
    nothing.
15. **Loudness and asset specs.**

    Sources are WAV, 48 kHz, 24-bit, mono unless stated.

    | Category | As delivered |
    |----------|--------------|
    | Ambience loops | −32 to −28 LUFS integrated; ≤ −6 dBTP; seamless, ≥ 30 s; beds stereo |
    | SFX one-shots | Peaks −12 to −6 dBFS (loudest: the phone landing, the stamp) |
    | Phone | Peaks −24 to −18 dBFS |
    | Voices, recordings | −24 LUFS ±1 per line; ≤ −3 dBTP |
    | Interface | Peaks ≤ −24 dBFS |

    **The game mix** measures −23 LUFS ±2 integrated over a full chapter capture
    at default volumes, true peak ≤ −1 dBTP. This leaves room for a quiet game
    played on headphones. Names follow `[category]_[context]_[name]_[variant]`,
    for example `amb_pro_bathroom_bath_running_loop.wav`,
    `sfx_pro_phone_key_tick_01.wav` and `sfx_pro_body_settle_tile_01.wav`.
16. **Story sounds are protected from culling.** Data marks them `Protected`:
    the stroke's ticks, taps, send and landings; the bath during `pro.stroke`;
    recordings; the hum; every Voices line. Over `MaxVoices`, unprotected sounds
    drop first, quietest first. UE 5.8 turns `au.EnableRelativeRenderCostVoiceLimit`
    on by default, "so fewer sounds may play under the same voice count"
    (`modules/audio.md`); Audio Insights checks every MVP location (AC 16).
17. **Every sound that carries story has a caption.** Its data names a caption
    key, and Subtitles shows it when captions are on. The MVP list:
    *[water running]*, *[typing]*, *[phone falls]*, *[humming; it stops]* (the
    vault's notation display replaces it on the Night Desk) and *[recording
    plays]*. Footsteps, rooms and Interface sounds are not captioned. A caption
    never names a feeling. Nothing in the game requires hearing.
18. **It is built on Linux and shipped on Windows.** UE 5.8 makes WASAPI the
    default Windows backend ("No changes are required on the developers end").
    The dev box is Linux, so the Windows build's mix is verified on Windows
    hardware before Vertical Slice sign-off (Open Questions 6).

**Later tiers, not built:** recorded Voice lines, the radio (Day 13), Return
Night's piano, rain on a windscreen, a mono downmix (Accessibility, Alpha) and any
title or ending music.

**Retrofit:** nothing in `Source/LastSeenWell` plays sound. `SPhone`'s character,
delete, tap and send moments and `PrologueDirector`'s slump start become the
stroke's cues, arriving through Scripted Sequences.

### States and Transitions

The mix has five states. Ducks (Rule 12) act only in Room and Rising.

| State | World and Voices buses | Interface | Enters when | Leaves to |
|-------|------------------------|-----------|-------------|-----------|
| Silent | Gain 0; no location set playing | Live | Boot; curtain or cut fully down; Failed | Rising, when a lift starts |
| Rising | Formula 1, rising | Live | A curtain or cut lift starts | Room, when the lift ends |
| Room | Full gain × ducks × sliders | Live | The lift ends | Falling (a fall starts); Paused (Menu) |
| Falling | Formula 1, falling | Live | A curtain or cut fall starts | Silent, at full black (old set stops) |
| Paused | Faded out over `MenuFade`, then paused in place | Live | The Menu overlay opens, from any state | The state it came from, fading in over `MenuFade` |

### Interactions with Other Systems

| System | Reads from Audio | Gives to Audio | Interface owner |
|--------|------------------|----------------|-----------------|
| Chapter & Scene Flow | — | Curtain and cut fall and lift, with durations; `ChapterReady`; the active location's sound set (location data) | Chapter & Scene Flow (events); Audio (the mix) |
| Exploration & Interaction | — | `InteractionStarted`, `Done`, `Cancelled`; her locomotion speed | Exploration (events) |
| Character Performance | — | Clip notifies (footsteps, Acts, NPC clips); the slump start; `PhoneDropDelay`; her head pose | Character Performance |
| Camera | — | The view pose (listener orientation in Explore) | Camera |
| Input | — | The active mode (Menu overlay open or closed) | Input |
| Scripted Sequences (provisional) | — | Stage events of the stroke (typed, deleted, tap, sent, slump, cut to floor) | Scripted Sequences |
| Small-Hands Interactions (provisional) | — | Verb step events (kettle on, boil, off, pour; bowl; give; stamp committed) | Small-Hands |
| Phone UI (provisional) | — | Phone events outside sequences (typed, deleted, tap, sent) | Phone UI |
| Dialogue & Choices | — | Highlight change; confirm; Approve all committed; line start and end (ducks) | Dialogue & Choices (events); Audio (sounds) |
| Menus & Settings (provisional) | The channel list and the mapping (Formula 3) | The three stored values, at boot and on change | Audio (channels); Menus & Settings (UI, store) |
| Subtitles (provisional) | Caption key on each captioned sound start | — | Audio (keys); Subtitles (display) |
| Voice (provisional) | The Voices bus and its duck | Lines to play | Audio (bus); Voice (lines) |

## Formulas

Every value marked `data file` lives in the Audio settings data, or in a
location's sound set. A value loaded outside its safe range is clamped into it
and one error is logged.

**1. The CurtainGain formula is defined as:**

`CurtainGain = (1 − p) ^ FadeCurve`

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| p | float | 0–1 | calculated (Chapter & Scene Flow events) | Cover: elapsed / duration in a fall, 1 − elapsed / duration in a lift, over the published duration (`MenuFade` for Menu) |
| FadeCurve | float | default 2.0; safe 1.0–3.0 | data file | 1 is a linear amplitude fade. 2 makes loudness fall about as fast as the picture darkens |
| MenuFade | float | default 0.15 s; safe 0.05–0.5 | data file | Fade out and in for the Menu overlay only |

**Output Range:** 0–1, applied to every game bus. It is exactly 0 at full black
and exactly 1 when the picture is clear.
**Example:** the prologue's 2.5 s fall, 1.25 s in: p = 0.5, gain = 0.25
(−12 dB). At 2.25 s, p = 0.9, gain = 0.01 (−40 dB). The bus stop to flat cut lift
(0.8 s), 0.4 s in: p = 0.5, gain = 0.25.

**2. The DuckDb formula is defined as:**

`DuckDb = DuckDepthDb × min(1, t_on / DuckAttack)` while the trigger plays; after it ends, `DuckDb = DuckDb_end × max(0, 1 − t_off / DuckRelease)`. A bus takes the most negative `DuckDb` among its active ducks.

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| DuckDepthDb | float | room voice −6 dB (safe −12 to −3); headphones −14 dB (safe −20 to −8) | data file | How far the ducked bus drops |
| DuckAttack | float | 0.15 s / 0.10 s; safe 0.05–0.5 | data file | Time to full depth |
| DuckRelease | float | 0.8 s / 0.5 s; safe 0.2–2.0 | data file | Time back to 0 dB |
| t_on, t_off | float | ≥ 0 s | input (clock) | Since the trigger started; since it ended |
| DuckDb_end | float | DuckDepthDb–0 | calculated | Depth when the trigger ended (a short trigger may not reach full depth) |

**Output Range:** DuckDepthDb to 0 dB. It is never deeper than the deepest
active rule, because ducks are not summed.
**Example:** the hum in the pantry: at t_on = 0.075 s Ambience is at −3 dB; from
0.15 s it is at −6 dB. When the hum stops, at t_off = 0.4 s it is at −3 dB, and
at 0.8 s it is at 0 dB. If a headphone recording starts during a room line,
Ambience goes to −14 dB, not −20.

**3. The SliderGain formula is defined as:**

`SliderGain(v) = 0 if v = 0, else 10 ^ (SliderRangeDb × (v − 1) / 20)`; a bus's gain is `SliderGain(Master) × SliderGain(channel) × CurtainGain × 10 ^ (DuckDb / 20)`

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| v | float | 0–1 | input (Menus & Settings' stored value) | Slider position; default 1.0 for all three channels |
| SliderRangeDb | float | default 40 dB; safe 30–60 | data file | Range from the slider's lowest step above 0 to full |

**Output Range:** 0, or 10^(−SliderRangeDb/20) to 1. A dB-linear slider, so equal
steps sound like equal changes.
**Example:** World at v = 0.5 gives −20 dB, a gain of 0.1. With Master at 1.0, the
curtain clear and Ambience ducked −6 dB, the bed plays at 0.1 × 0.5 = 0.05
(−26 dB).

**4. The Variation formula is defined as:**

`Pitch = 1 + U(−PitchJitter, +PitchJitter)`; `GainDb = U(−VolumeJitterDb, 0)`; `Variant = U{variants except the last played}`

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| PitchJitter | float | footsteps 0.03, phone ticks 0.02, others 0; safe 0–0.06 | data file (per sound) | Pitch spread as a ratio (0.03 is about ±0.5 semitone) |
| VolumeJitterDb | float | footsteps 2.0, ticks 1.0, others 0; safe 0–4 | data file (per sound) | Gain spread, downward only |
| variants | int | ≥ 1 | data file (per sound) | Recorded takes; footsteps 6 per surface, ticks 4 |
| U | — | — | input (random stream; seeded in tests) | Uniform draw |

**Output Range:** pitch 0.94–1.06, gain −4 to 0 dB at the safe limits. With one
variant, it repeats (nothing to exclude).
**Example:** a tile footstep draws pitch 1.012, gain −0.7 dB, and variant 4 of 6
(after variant 2). The next step may be any variant but 4.

**5. The StrokeLanding formula is defined as:**

`PhoneLandAt = t_slump + PhoneDropDelay + PhoneFallTime`; `BodySettleAt = t_slump + SlumpDuration × BodySettleFraction`

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| t_slump | float | ≥ 0 s | input (Scripted Sequences' slump start) | Start of the slump stage |
| PhoneDropDelay | float | default 0.35 s; safe 0.2–0.8 | data file (Character Performance) | Her grip fails |
| PhoneFallTime | float | default 0.30 s; safe 0.2–0.5 | data file | Drop from her seated hand to the tiles (about 0.45 m) |
| SlumpDuration | float | default 2.5 s; safe 1.5–4 | data file (quick spec, Character Performance) | Length of the fall |
| BodySettleFraction | float | default 0.80; safe 0.6–0.95 | data file | When in the fall her weight reaches the tiles |

**Output Range:** the phone lands 0.4–1.3 s after the slump starts, and her body
settles 0.9–3.8 s after it. The phone always lands first at the defaults; the
safe ranges allow the reverse (Edge Cases).
**Example:** slump at 31.0 s: the phone lands at 31.0 + 0.35 + 0.30 = **31.65 s**,
and her body settles at 31.0 + 2.5 × 0.8 = **33.0 s**.

## Edge Cases

**Curtain and Menu**

- **If the curtain falls while a one-shot is playing (a kettle pour)**: the sound
  fades with the bus and is stopped at full black. It never plays into the next
  location.
- **If Menu opens during the stroke**: every game bus fades out over `MenuFade`
  and pauses. Scripted Sequences freezes its clock, so Formula 5's times move
  with it. On Resume, the bath continues from the same point and the next tick
  plays on schedule. No tick is lost or doubled.
- **If Menu opens while the curtain is down or the card is showing**: there is
  nothing to pause. The Interface bus plays alone, and the card stays silent.
- **If the window loses focus**: the same as Menu opening (Input).
- **If a fall starts while a lift is still running (a very short beat)**: p
  continues from its current value, so the gain never jumps.

**Rooms and events**

- **If a location has no sound set**: the room is silent while it is up, one error
  is logged, and no other location's set is borrowed.
- **If a footstep lands on a surface with no mapping**: the location's default
  surface plays, and one warning is logged per surface per session.
- **If an Act is cut off by Watch** (Exploration Rule 15): sounds already started
  play out, and later notifies in the clip do not fire. In the MVP, the taps Act
  cannot be cut off, because `pro.stroke` starts only after the sit.
- **If typing ticks arrive faster than a tick is long** (`TypeInterval` 0.05 s
  with −40% jitter is 0.03 s): the tick's concurrency limit of 2 stops the
  oldest, so the ticks never pile up.
- **If a dev start skips beats** (`-Beat=pro.bath`): the location's set starts at
  `ChapterReady`; skipped Acts' sounds never play (Open Questions 9).
- **If the watchdog ends the stroke early**: the curtain falls as usual. Every
  stroke sound fades with it and stops at full black. A landing scheduled after
  the fall starts never plays.
- **If `BodySettleAt` comes before `PhoneLandAt`** (safe ranges allow it): both
  play at their own times. Neither waits for the other.

**Mix and platform**

- **If protected sounds alone exceed `MaxVoices`**: all of them still play, and
  one error is logged per location.
- **If the player sets Voices to 0**: recordings, the hum and lines are
  inaudible. Their captions still show if captions are on, and the hum still
  stops the scene where it stops.
- **If Menus & Settings does not exist yet (MVP)**: all channels are 1.0. No value
  is read from disk.
- **If a stored value is outside 0–1**: it is clamped and one warning is logged.

## Dependencies

**Upstream (Audio depends on):**

| System | Hard / Soft | What it needs | Status |
|--------|-------------|---------------|--------|
| Chapter & Scene Flow | Soft | Curtain and cut events with durations; `ChapterReady`; sound sets | Designed |
| Exploration & Interaction; Character Performance; Camera; Input; Dialogue & Choices | Soft | Events, notifies, poses and modes (Interactions table) | Designed |
| Scripted Sequences; Small-Hands Interactions; Phone UI | Soft | Stage, verb and phone events | **Provisional**: no GDD yet |

Every upstream is Soft. Without an event, that sound simply does not play. No
system waits on Audio, and nothing in the game depends on hearing.

**Downstream (depend on Audio):** none has a GDD yet, so each is **provisional**.

| System | Hard / Soft | What it needs |
|--------|-------------|---------------|
| Menus & Settings | Soft | The three channels, their defaults and Formula 3; a set-value call |
| Subtitles | Soft | A caption key with every captioned sound's start (non-speech captions) |
| Voice | Hard | The Voices bus, its duck rule and the `Protected` flag |

**Bidirectional check against `systems-index.md`:**

- **Present:** row 19's Exploration & Interaction and Chapter & Scene Flow; both
  GDDs list Audio as a Soft dependent.
- **Missing upstream (all Soft):** Camera, Character Performance, Dialogue &
  Choices (each GDD already names Audio), Input, Scripted Sequences, Small-Hands
  Interactions, Phone UI.
- **Missing downstream:** Menus & Settings (row 18), Subtitles (row 20) and Voice
  (row 21) → Audio. No layer changes.

## Visual/Audio Requirements

The brief to the sound-designer, who expands it into an event list:

- **21:52 first:** the bath close and from floor level; a phone's key tick,
  delete tick, glass tap and send; the phone landing on tile; cloth on enamel; a
  body settling on tile, with no sweetener.
- **One practical per room** (Rule 1), its source in frame or a few steps away
  (art-director).
- **Footsteps:** a tired, heel-light walk, six takes per surface.
- **Close hands:** phone and hand sounds sit closer and drier than the room;
  Night Desk recordings are non-spatial and centred, as through headphones.
- **No sweeteners:** no whooshes on cuts, no risers into the card, no sub-bass on
  the fall, no reward chime. Visual: none of its own.

## UI Requirements

None of its own. The volume sliders are Menus & Settings' screen; Audio supplies
the three channels and their mapping (Rule 14), and Subtitles draws the captions.

## Cross-References

| Referenced document | What this GDD uses | Status |
|---------------------|--------------------|--------|
| `game-concept.md` (GDDs are under `design/gdd/`) | Pillars, anti-pillars, Black Glass, MVP | Approved |
| `systems-index.md` | Row 19 | Edges missing |
| `chapter-and-scene-flow.md` | Curtain and cut durations, `ChapterReady`, silent card | Designed |
| `exploration-and-interaction.md` | Three events, `WalkSpeed`, silent prompt | Designed |
| `character-performance.md` | Slump start, `PhoneDropDelay`, `SlumpDuration` | Designed |
| `camera.md`, `input.md` | View pose; Menu overlay | Designed |
| `dialogue-and-choices.md`, `synergy-mechanic.md`, `save-load.md` | No stings; tick and confirm; the pours; settings store | Designed |
| `design/quick-specs/prologue-stroke-sequence-2026-11-08.md` | Stroke stages and knobs | Approved |
| `docs/engine-reference/unreal/modules/audio.md`, `breaking-changes.md` | 5.8 voice limit, WASAPI, submix sends, Audio Insights, Audio Subtitles (Beta) | Verified 2026-10-17 |
| Vault `Canon.md`, `narrative/Act I…`, `design/Julian Hacking Puzzles.md` | The twelve bars, the hum, the clips | Owner's vault |

## Acceptance Criteria

1. [Manual] **GIVEN** each MVP location **WHEN** it is entered with no input for
   30 s **THEN** its practical is audible, the bed is quieter than the practical
   (Audio Insights), and the room is never silent. (Rule 1)
2. [Manual] **GIVEN** a full MVP playthrough **WHEN** every choice, stamp,
   Approve all and chapter end occurs **THEN** no sound plays except the
   listed commit sounds, and no music plays outside a scene source. (Rules 2, 3)
3. [Auto] **GIVEN** the twelve bars playing with a voice duck and a curtain fall
   requested before the chord **WHEN** the mix updates **THEN** the twelve bars'
   gain is unchanged until the chord. (Rule 3)
4. [Auto] **GIVEN** Explore with the view yawed 90° from her facing, then Watch
   **WHEN** the listener is read **THEN** the position equals her head in both;
   the orientation equals the view in Explore and her head in Watch. (Rule 4)
5. [Auto] **GIVEN** injected curtain events (fall 2.5 s) **WHEN** 1.25 s and
   2.25 s elapse **THEN** game bus gain is 0.25 ± 0.01 and 0.01 ± 0.005, and 0 at
   full black. Interface stays at 1. (Rule 5, Formula 1)
6. [Auto] **GIVEN** focus gained, the prompt shown, and Use pressed with no focus
   **WHEN** the frames run **THEN** no sound is requested. (Rule 6)
7. [Auto] **GIVEN** a stamp hold released at 50%, then one held to commit
   **WHEN** both run **THEN** the first requests no sound, and the second requests
   exactly one, on the commit frame. (Rule 7)
8. [Manual] **GIVEN** the 07:40 kitchen in state *Two*, then *One* **WHEN** Maya
   makes tea **THEN** two pours are heard, then one, with no other difference in
   the mix. (Rule 8)
9. [Manual] **GIVEN** the prologue from `pro.bath` **WHEN** the stroke plays with no
   input **THEN** the bath's level does not change (Audio Insights ± 0.5 dB) until
   the curtain, no filter is active, no voice sound plays, and the card is silent.
   Retain an Audio Insights screenshot and a capture in `production/qa/evidence/`.
   (Rule 9)
10. [Auto] **GIVEN** an injected slump start at 31.0 s at the defaults **WHEN** the
    sequence runs **THEN** the phone landing is requested at 31.65 ± 0.02 s and the
    body settle at 33.0 ± 0.02 s. (Rule 10, Formula 5)
11. [Auto] **GIVEN** the bus table **WHEN** each bus's routing is read **THEN** it
    matches Rule 11: only Ambience, SFX and Phone follow World; only Voices
    follows Voices; Interface follows Master only. (Rule 11)
12. [Auto] **GIVEN** a room line (−6 dB) and a headphone recording (−14 dB) active
    on Ambience **WHEN** the mix updates **THEN** Ambience is at −14 dB, not −20;
    at t_on 0.075 s of the room duck alone it is at −3 ± 0.1 dB. (Rule 12,
    Formula 2)
13. [Auto] **GIVEN** the bath loop at 12.40 s and a tick scheduled **WHEN** Menu
    opens for 20 s and closes **THEN** game buses reach 0 within `MenuFade`, the
    loop resumes at 12.40 ± 0.05 s, and exactly one tick plays. (Rule 13)
14. [Auto] **GIVEN** stored values Master 1.0, World 0.5 **WHEN** applied **THEN**
    the World channel gain is 0.10 ± 0.005. At v = 0 it is exactly 0. (Rule 14,
    Formula 3)
15. [Manual] **GIVEN** a capture of the prologue and of the Night Desk slice at
    default volumes **WHEN** measured **THEN** integrated loudness is −23 ± 2 LUFS
    and true peak ≤ −1 dBTP. Retain the meter screenshot. (Rule 15)
16. [Manual] **GIVEN** Audio Insights open in each MVP location and through the
    stroke **WHEN** played through **THEN** no `Protected` sound is culled, and
    active voices stay under `MaxVoices`. (Rule 16)
17. [Auto] **GIVEN** captions on **WHEN** the phone landing plays **THEN** caption
    key *[phone falls]* is published once; a footstep publishes none. (Rule 17)
18. [Manual] **GIVEN** a Windows build on Windows hardware (WASAPI) **WHEN** the
    prologue plays **THEN** criteria 9 and 15 hold as on Linux. (Rule 18)
19. [Auto] **GIVEN** a seeded stream and 6 footstep variants **WHEN** 100 steps
    play **THEN** no variant repeats back to back, pitch stays in 0.97–1.03, and
    gain stays in −2–0 dB. (Formula 4)

## Open Questions

| # | Question | Owner | Resolve by |
|---|----------|-------|------------|
| 1 | **MAJOR — confirmed 2026-11-08 (user accepted the pick):** 21:52 stays an objective room: the bath unchanged, only the ticks thinning (Rule 9). Alternative: a slow low-pass and level drop following the typed fraction; more legible, closer to melodrama. | user / creative-director | Before the stroke's sound pass |
| 2 | **MAJOR — confirmed 2026-11-08 (user accepted the pick):** the listener is her head (Rule 4). Alternative: the camera view; more cinematic per shot, but the room jumps on every cut. | user / audio-director | Before the first sound is placed |
| 3 | **MAJOR — revised 2026-11-09 (user):** a quiet piano score inside chapters, one piece per voice, plus a title, Tracker and ending piece (Rule 3). This replaces the 2026-11-08 pick of "no score in chapters". It keeps the no-sting rule: the score rides the curtain only and never reacts to a choice. Open: which scene-music chapters set their score to none once diegetic music exists. | user / creative-director | Resolved; scene-music chapters at their sound pass |
| 4 | **MAJOR — confirmed 2026-11-08 (user accepted the pick):** the 21:52 sound (Rules 9–10) is built with the prologue at MVP; the rest stays Vertical Slice as indexed. Alternative: all at Vertical Slice, the MVP stroke in temp sound or silence. | user / producer | Before MVP sprint planning |
| 5 | Buses, ducks and the Menu pause as Sound Classes and Sound Mixes or as submixes; beds and variation as MetaSounds or Sound Cues → becomes an ADR. **NOT SOURCEABLE** — MetaSound API specifics beyond play and `Set*Parameter` are not covered by `docs/engine-reference/unreal/modules/audio.md`. | technical-director | Before Vertical Slice audio stories |
| 6 | **NOT SOURCEABLE** — the UE 5.8 Linux audio backend, and WASAPI's behaviour on device change, are not covered by `modules/audio.md` or `breaking-changes.md`. Verify on Windows hardware (Rule 18). | technical-director | Vertical Slice sign-off |
| 7 | Keep `au.EnableRelativeRenderCostVoiceLimit` on (the 5.8 default) and size `MaxVoices` (default 32, safe 16–64) with Audio Insights, or turn it off? → ADR. **NOT SOURCEABLE** — what the relative render cost weighs is not covered beyond the one line in `modules/audio.md`. | technical-director | First Audio Insights pass |
| 8 | 5.8: attenuation submix sends once implicitly disabled by `bEnableSubmixSends` may now be audible (`modules/audio.md`); check each attenuation asset. | sound-designer | First reverb pass |
| 9 | Should the bath loop follow a scene state (the visible water), so a dev start or restart at `pro.bath` has water sound? Today it starts from the taps notify only. | audio-director / Scripted Sequences designer | Scripted Sequences GDD |
| 10 | Do Night Desk recordings carry recording artefacts (band limit, room) or play clean? This decides how "made" the dead's voices sound. | sound-designer / narrative-director | Night Desk content pass |
| 11 | Should non-speech captions use the engine's Audio Subtitles (Beta in 5.8) or the Subtitles system's own display? → ADR with the Subtitles GDD. | technical-director / ux-designer | Subtitles GDD |
| 12 | What is the pet? It sets the bowl and eating sounds (Exploration Open Questions 8). What does Jacinto sound like at night (insects, electric buses)? | user / narrative-director | Before the Flat and BusStop blockouts |
