# Subtitles

> **Status**: Designed — pending design review
> **Author**: user + Claude (game-designer)
> **Last Updated**: 2026-11-08
> **Last Verified**: 2026-11-08
> **Implements Pillar**: Small Hands; Meaningful Player Agency

## Summary

Subtitles puts spoken words on screen: who is speaking, what they say, and, if the
player asks for it, the few sounds the story turns on. It is the one place every
line is drawn, so a line looks the same before recorded voice exists and after,
and it stays quiet: light text low on the frame, moved out of the way when a face
or the black glass fills that part of it.

> **Quick reference** — Layer: `Presentation` · Priority: `Vertical Slice` · Key deps: `Dialogue & Choices, Menus & Settings (provisional), Camera, Audio (provisional)`

## Overview

Until recorded voice exists, every word anyone says in *Last Seen Well* is read,
not heard, so the text on screen is the dialogue. This system draws it. When a
line starts, the speaker's name appears with the words under it, at most two rows,
low and centred, in the same pale, shadowed type as the prologue's title card. It
stays as long as Dialogue & Choices says the line lasts and then fades. Text that
does not fit in two rows, because the player chose bigger text or a translation
runs long, is split into pages at the nearest sentence or clause. When a close-up
puts a face, a reflection or the phone's black glass in the lower third, the shot
says so and the text moves to the top of the frame instead. A player who cannot
hear can turn on sound captions: a handful of authored descriptions such as
*[the phone hits the tiles]*, never a caption for every sound. Text size and a
background box are offered in the settings. Every string is a translation key.

## Detailed Design

### Core Rules

**What it draws**

1. **One presenter draws every spoken line.** In the MVP, Dialogue & Choices'
   line area draws lines. At Vertical Slice, Subtitles takes that area over with
   the same look (Dialogue's Interactions table: "Takes over drawing the line
   area"), and from then on nothing else draws a spoken line. Dialogue keeps the
   option column, the hold fill and the timer rule. Text on the phone's screen is
   diegetic and belongs to Phone UI. Title cards belong to Scripted Sequences.
   Neither is a subtitle.

2. **A line is a speaker label above at most two rows of text.**
   - The label is the speaker's display name (a text key in character data),
     smaller and dimmer than the text. When the line carries a **Source** tag
     (phone, radio, recording: a provisional Dialogue line field), the label is
     the localised format `{Name} ({Source})`, for example "Maya (recording)"
     (vault: Julian's clips are "captioned with speaker and source tag").
   - The POV character's own lines carry her name (Dialogue Rule 4). *Off* lines
     show the name like any other line. For a player who cannot hear, the label
     is how she knows someone out of view is talking.
   - The text is the line's display text, unchanged. There are no portraits, no
     colour per character, and no typewriter reveal: text appears whole.

3. **Unvoiced lines always show.** Before Voice, every line is unvoiced, so there
   is no Subtitles on/off setting at all. When Voice arrives (Full Vision), a
   *Subtitles* setting appears, default On, and it governs voiced lines only. A
   line without a clip always shows, whatever the setting. Captions have their
   own setting (Rule 10).

**Time**

4. **Dialogue owns how long; Subtitles owns how it looks.** On *line started*
   the label and first page fade in over `FadeTime`. On *line ended* they fade
   out over `FadeTime`, inside Dialogue's `LineGap`. Subtitles never lengthens or
   shortens a line on its own; the one exception is a skip (Rule 6).

5. **Long text wraps, then pages.** A row holds `RowCapacity` characters
   (Formula 1). Rows wrap at word spaces. If the text needs more than two rows,
   it is split into pages at the break points of Formula 2. Every page repeats
   the label. Pages 1 to N−1 each last their `PageTime` (Formula 3); page N lasts
   until *line ended*, so pages never drift from Dialogue's clock. The text swaps
   in place; the label does not move.

6. **Use skips a page, not a line.** In a Spoken conversation, Dialogue passes a
   Use *pressed* that arrives after `LineSkipGuard` to Subtitles. If pages remain,
   the next page shows at once, its `PageTime` starts then, and the guard
   restarts. On the last page, the press ends the line as Dialogue's Rule 4
   already says. A skip can never jump past unread words. (Provisional change to
   Dialogue Rule 4; see Open Questions.) Ambient lines are not skipped (Dialogue
   Edge Cases), so nothing is passed.

7. **Writers split; the validator warns.** At load, any line whose source-language
   text pages at `TextScale` 1.0 is a warning naming the line: split it into two
   lines. Pages at larger text sizes or in longer translations are expected and
   are not warnings.

**Where**

8. **Low by default; a shot can send it high.** There are two zones, both inside
   the title-safe area: **Low** (lower third, centred; the default) and **High**
   (a band at the top, centred).
   - Every authored shot carries a `SubtitleZone` in its shot data, default Low.
     The shot's author sets High when a face, a reflection or the phone's black
     glass sits in the lower third (Visual Identity Anchor: "show the face in a
     reflection"; Character Performance Rule 18: the listener's face is favoured
     while a line is on screen).
   - The follow camera is always Low.
   - A UI surface that covers the lower third while it is up (Phone UI held to
     the face) requests High for as long as it is shown.
   - The zone changes only on a cut (Camera's `ViewCut`), at the start of a blend
     to a shot (the target shot's zone), or when a surface appears or goes. It
     never slides while a shot plays.
   - "Never over a face in a close-up" is guaranteed by authoring and checked by
     a screenshot per shot, not computed at run time.

**Look**

9. **Quiet by default, boxed on request.** Text is light grey (`TextLuminance`)
   with a faint shadow and no box; the label is smaller (`NameScale`) and dimmer
   (`NameLuminance`) and sits above. This is Dialogue's line-area spec, unchanged.
   With *Background* On, one dark box (black at `BoxOpacity`) sits behind the
   whole stack (caption row, label and text), sized to the text, never
   full-width.

**Captions**

10. **Captions are authored, few and opt-in.**
    - A caption is a text key attached to one story sound by that sound's owner
      (Audio; a scripted sequence's sounds go through Audio too). It shows when
      the sound starts, while the *Sound captions* setting is On (default Off).
    - A sound earns a caption only if the story turns on it, a character reacts
      to it, or it is out of view. Ordinary footsteps, doors and room tone get
      none. Music gets none unless it is story (vault: the hum shows as notation).
    - A caption describes the sound, never its meaning: *[the phone hits the
      tiles]*, never *[she collapses]*. It is lower case, in square brackets, at
      `CaptionLuminance`, on its own row above the label.
    - One caption shows at a time and the newest replaces the last. It lasts
      `CaptionTime` (Formula 4) from the sound's start. A sustained sound is
      captioned once, when it starts; its stopping is a separate caption only if
      one is authored.
    - Proposed MVP-scene set (content belongs to Audio and the writer):
      *[the bath running]* when she turns the bath tap in the playable evening,
      and *[the phone hits the tiles]* at the slump.

11. **Watch sequences change nothing on screen.** In Watch only Pause is live
    (Input Rule 4), so no line can be skipped, but lines and captions show
    exactly as elsewhere. The stroke at 21:52 has no speech; its one proposed
    caption is the phone landing, drawn in the zone of whichever shot holds it
    (the floor shot over the black glass is High). When Scripted Sequences shows
    a **title card**, the caption row clears at once and new captions are dropped
    until the card ends. Nothing is drawn over "The seventh month.".

12. **The menu hides and freezes.** While Menu is open, the line area and caption
    row are hidden and every timer here is frozen, as Dialogue is Frozen. On
    close, the same page and caption return with the time they had left. Setting
    changes apply from the next line or caption; the current one keeps its
    layout. Menus shows a live sample line for size and background (provisional
    request).

**Settings, text and data**

13. **Subtitles hands these settings to Menus & Settings (provisional) and
    Accessibility grows them.**

    | Setting | Values | Default | Notes |
    |---------|--------|---------|-------|
    | Text size (`TextScale`) | 100 / 125 / 150 / 200% | 100% | Lines, labels and captions; 200% per the vault's Tracker rule |
    | Background | Off / On | Off | One box behind the stack |
    | Background opacity (`BoxOpacity`) | 40–90% | 60% | Shown only when Background is On |
    | Sound captions | Off / On | Off | Rule 10 |
    | Reading speed | Dialogue's `LineScale` | 1.0 | One setting times lines, pages and captions |
    | Subtitles | Off / On | On | Appears only with Voice; voiced lines only (Rule 3) |

    Accessibility (Alpha) owns anything further: a dyslexia-friendly font (vault:
    Julian's puzzles), colour choices, and whether one text-size setting also
    scales options, the phone and menus.

14. **No literal strings, and every value is data.** Line text, speaker names,
    Source tags, captions and the `{Name} ({Source})` format are text keys
    resolved in the current language when shown. Subtitles never builds a
    sentence from fragments. `RowMaxChars` is set per language. All numbers in
    this GDD are in the Subtitles settings data; caption keys live on sounds
    (Audio's data); zones live on shots (shot data).

**Voice** (specified now; built at Full Vision)

15. **A voiced line shows for the clip or the reading time, whichever is longer.**
    When a line has a clip, its duration is `VoicedLineTime` (Formula 5), so the
    reading-speed setting still protects a slow reader once audio exists.
    Dialogue uses this as the line's duration (provisional request; it replaces
    Dialogue's note that the clip's length replaces `LineTime`). Subtitle text
    matches the recording word for word; a subtitle is never a summary. Pages
    split a voiced line's time by characters, which roughly follows the speech.

### States and Transitions

The line channel and the caption channel run independently; the two overlays
apply to both.

| State | Entered when | Shows | Leaves to |
|-------|--------------|-------|-----------|
| **Empty** | Boot; a fade-out ends; a chapter unloads | Nothing | FadingIn, on *line started* |
| **FadingIn** | *Line started* | Label and page 1, opacity 0 → 1 over `FadeTime` | Showing |
| **Showing (page k of N)** | Fade-in ends; a page advances | Label and page k | Page k+1 after `PageTime` or a skip; FadingOut on *line ended* |
| **FadingOut** | *Line ended* | Opacity 1 → 0 over `FadeTime` | Empty |
| **Caption** (caption channel) | A caption is posted with captions On and no title card | The caption row | Empty after `CaptionTime`; Caption, replaced, when a newer one arrives |
| **Hidden** (overlay) | Menu opens | Nothing; timers frozen | The state underneath, unchanged, when Menu closes |
| **Card** (overlay) | Scripted Sequences starts a title card | No caption row; incoming captions dropped | The state underneath when the card ends |

### Interactions with Other Systems

| System | Reads from Subtitles | Gives to Subtitles | Interface owner |
|--------|----------------------|--------------------|-----------------|
| Dialogue & Choices | Skip result: *page shown* or *line done* (provisional) | *Line started* (line id, speaker id, text key, Source tag (provisional), duration, voiced or not) and *line ended*; Use *pressed* skip requests (provisional) | Dialogue (events, timing); Subtitles (look, paging) |
| Menus & Settings | — | `TextScale`, Background, `BoxOpacity`, Sound captions; later Subtitles on/off; Menu open and close | Menus (UI); Subtitles (meaning) |
| Camera | — | `ViewCut`; blend start and target shot | Camera |
| Scripted Sequences | — | `SubtitleZone` per shot (shot data); title card start and end | Scripted Sequences |
| Audio | — | Caption posts: a caption key when a captioned sound starts | Audio (which sounds); Subtitles (look) |
| Phone UI | — | A High-zone request while it covers the lower third | Phone UI |
| Chapter & Scene Flow | — | Chapter unload (clears both channels) | Chapter Flow |
| Voice (Full Vision) | — | Clip presence and length per line id | Voice |
| Accessibility (Alpha) | The settings in Rule 13 | Font and further options | Accessibility |
| Input | — | Nothing: Subtitles shows no glyphs and no "press to continue" | — |
| Character Performance | — | Nothing directly; Rule 18 (no lip-sync before Voice) is why text carries every line | — |

## Formulas

Every value marked `data file` lives in the Subtitles settings data. `LineBase`,
`LinePerChar`, `LineMin`, `LineMax` and `LineScale` are Dialogue's (Dialogue
Formula 1) and are read, never duplicated.

**1. The RowCapacity formula is defined as:**

`RowCapacity = floor(RowMaxChars / TextScale)`

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| RowMaxChars | int | default 42 (English); safe 32–48 | data file (per language) | Characters per row at 100%; 42 is the common broadcast and streaming ceiling for one subtitle row |
| TextScale | float | 1.0, 1.25, 1.5 or 2.0 | data file (player setting) | Text size |

**Output Range:** 16–48 characters. A character budget, not a measured width, so
the same text pages the same way on every machine; the box is sized so that
`RowMaxChars` of the reference font fit at 100%.
**Example:** 42 at 100%; floor(33.6) = 33 at 125%; 28 at 150%; 21 at 200%.

**2. The BreakTarget formula is defined as:**

`BreakTarget_k = Chars × k / N, for k = 1 … N−1, starting from N = ceil(Chars / (2 × RowCapacity))`

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| Chars | int | ≥ 1 | calculated | Characters in the displayed text, spaces included |
| RowCapacity | int | 16–48 | calculated | Formula 1 |
| N | int | ≥ 1 | calculated | Page count |
| BreakWindow | int | default 10; safe 6–16 | data file | How far from a target a better break may be |

At each target, break at the sentence end (`. ? ! …`) nearest the target within
± `BreakWindow` characters; failing that, a clause mark (`, ; : —`); failing that,
the nearest word space (on a tie, the earlier one). The space at a break is
dropped. If any page then needs more than two rows, N rises by 1 and the targets
are recomputed. A word longer than `RowCapacity` is broken at the capacity.
**Output Range:** break positions inside the text; N ≥ 1 (N = 1 means no paging).
**Example:** Julian's "Same place. Don't show me. I want to get there myself."
has 54 characters. At 100%, 54 ≤ 84 and it wraps to two rows: one page. At 200%,
N = ceil(54 / 42) = 2 and the target is 27. The sentence end after "me." (26) is
within 17–37, so page 1 is "Same place. Don't show me." (26) and page 2 is
"I want to get there myself." (27). Each wraps to two rows of at most 21.

**3. The PageTime formula is defined as:**

`PageTime_i = LineDuration × PageChars_i / Σ PageChars`

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| LineDuration | float | 1.5–36 s (Dialogue's output range) | input | The duration Dialogue sent with *line started* |
| PageChars_i | int | ≥ 1 | calculated | Characters on page i |
| Σ PageChars | int | ≥ 1 | calculated | Characters on all pages (dropped break spaces excluded) |

**Output Range:** 0 < PageTime ≤ LineDuration; the pages sum to `LineDuration`.
Applies to pages 1 to N−1; page N ends with *line ended*. A line pages only when
it is longer than 2 × `RowCapacity`, so at defaults no page gets less than about
1.6 s.
**Example:** the 54-character line has `LineTime` 1.2 + 0.05 × 54 = 3.9 s. Page 1
shows for 3.9 × 26 / 53 = 1.91 s; page 2 for the remaining 1.99 s.

**4. The CaptionTime formula is defined as:**

`CaptionTime = clamp(LineBase + LinePerChar × Chars, LineMin, LineMax) × LineScale`

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| Chars | int | ≥ 1 | calculated | Characters in the caption, brackets included |
| LineBase, LinePerChar, LineMin, LineMax | float | Dialogue's defaults 1.2 s, 0.05 s, 1.5 s, 8.0 s | data file (Dialogue's) | A caption reads at the same speed as a line |
| LineScale | float | 0.5–3.0 | data file (player setting) | Reading speed |

**Output Range:** 1.5–8.0 s at defaults. Counted from the sound's start, not its
end.
**Example:** *[the phone hits the tiles]* has 26 characters: 1.2 + 0.05 × 26 =
2.5 s; at `LineScale` 1.5 it is 3.75 s. *[the bath running]* (18) gives 2.1 s.

**5. The VoicedLineTime formula is defined as** (Full Vision; provisional):

`VoicedLineTime = max(ClipLength + VoiceTail, Chars × LinePerChar × LineScale)`

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| ClipLength | float | > 0 s | input (Voice) | The recorded line's length |
| VoiceTail | float | default 0.3 s; safe 0.1–0.6 | data file | Text stays a moment after the voice stops |
| Chars | int | ≥ 1 | calculated | Characters in the displayed text |
| LinePerChar, LineScale | float | as Dialogue | data file | Pure reading time; no `LineBase`, since the voice already draws the eye |

**Output Range:** ≥ 0.4 s; at default reading speed the clip governs, at slow
reading speeds the text does.
**Example:** "Has somebody taken Mrs Doyle's phone in?" (40 characters) with a 2.6 s
clip: max(2.9, 2.0) = 2.9 s. At `LineScale` 2.0: max(2.9, 4.0) = 4.0 s.

**6. The TextHeight formula is defined as:**

`TextHeight = BaseTextHeight × TextScale × ViewportHeight / 1080`

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| BaseTextHeight | float | default 36 px; safe 30–44 | data file | Cap-to-descender height at 1080p and 100%, for a desk-distance PC screen (UX spec confirms) |
| TextScale | float | 1.0–2.0 | data file (player setting) | Text size |
| ViewportHeight | int | ≥ 720 px | input | The game's render height |

**Output Range:** 24–176 px across the safe ranges and 720p–2160p. The label is
`TextHeight × NameScale`.
**Example:** 1080p at 100%: 36 px. 1440p at 150%: 36 × 1.5 × 1440 / 1080 = 72 px.

**Other values in the Subtitles settings data** (no formula):

| Value | Default | Safe range | Purpose |
|-------|---------|-----------|---------|
| FadeTime | 0.15 s | 0.1–0.25, and ≤ Dialogue's `LineGap` | Line and caption fade in and out |
| NameScale | 0.8 | 0.7–0.9 | Label size relative to text |
| TextLuminance | 0.85 | 0.75–0.95 | Line text grey |
| NameLuminance, CaptionLuminance | 0.6 | 0.5–0.7 | Label and caption grey |
| BoxOpacity | 0.6 | 0.4–0.9 | Background box, when On |

## Edge Cases

**Lines and pages**

- **If *line ended* arrives before the fade-in completes**: the fade-out starts
  from the current opacity and takes the matching share of `FadeTime`.
- **If *line started* arrives while the previous line is still fading out**: the
  old line is removed that frame and the new one fades in.
- **If a line's text is empty**: nothing is drawn, a warning names the line, and
  Dialogue's duration still runs.
- **If a speaker id has no display name**: the label row is left out and an error
  names the speaker; the text still shows.
- **If Use is pressed on page k of N while the skip guard is still running**: it
  is ignored, as in Dialogue.
- **If `TextScale` is 200% and a long translated line needs many pages**: it pages
  per Formula 2; if any page would get under 1.0 s, the validator warns for that
  language at load.
- **If a single word is longer than `RowCapacity`**: it is broken at the capacity
  without a hyphen, and the validator warns.

**Placement**

- **If a cut to a High shot happens mid-line**: the stack moves to High on the cut
  frame, with no animation; the cut hides the jump.
- **If a blend to a shot starts**: the target shot's zone applies from the blend's
  first frame.
- **If Phone UI requests High while the current shot is Low**: High wins until
  the phone goes; then the shot's zone applies again.
- **If a shot has no `SubtitleZone`**: it is Low, and a warning names the shot.

**Captions**

- **If a caption is posted with Sound captions Off**: it is dropped, not queued.
- **If Sound captions is turned on mid-scene**: only sounds that start afterwards
  are captioned.
- **If a caption is posted while another shows**: the newer one replaces it and
  its own `CaptionTime` starts.
- **If a caption and a line show together**: the caption row sits above the label
  and both run their own timers.
- **If a caption is posted during a title card**: it is dropped.
- **If a line starts during a title card**: it shows, since speech is never
  dropped, and a warning names the line (a content error).

**Menu, chapters and text**

- **If Menu opens mid-page or mid-caption**: both hide; on close they return with
  the same time left. 20 s in Menu with 1.0 s left still leaves 1.0 s.
- **If a setting changes in Menu mid-line**: the current line keeps its layout;
  the next line and caption use the new value.
- **If a chapter unloads mid-line**: both channels clear at once, without a fade.
- **If a text key is missing in the current language**: the source-language text
  shows and a warning names the key. If it is missing there too, nothing shows
  and an error names it. A raw key is never drawn.
- **If `FadeTime` is set above Dialogue's `LineGap`**: it is clamped to `LineGap`
  at load and a warning is logged.

**Voice (Full Vision)**

- **If a line is voiced and Subtitles is Off**: it is not drawn; the label is not
  drawn either.
- **If a line is expected to be voiced but its clip is missing**: it is treated as
  unvoiced: `LineTime`, always shown, and a warning names the line.

## Dependencies

**Upstream (this system needs):**

| System | Hard/Soft | What it needs | Status |
|--------|-----------|---------------|--------|
| Dialogue & Choices | Hard | *Line started* and *ended* with speaker, text key, duration; the Source tag and skip hand-off (**provisional** changes) | Designed |
| Menus & Settings | Soft | The settings in Rule 13; Menu open and close; a live sample (**provisional**: designed in parallel) | In design |
| Camera | Soft | `ViewCut`; blend start and target | Designed |
| Scripted Sequences | Soft | `SubtitleZone` on shots; title card start and end (**provisional**) | Not designed |
| Audio | Soft | Caption keys on story sounds, posted on start (**provisional**) | Not designed |
| Phone UI | Soft | A High-zone request while it covers the lower third (**provisional**) | Not designed |
| Chapter & Scene Flow | Soft | Chapter unload | Designed |

**Downstream (depends on this system):**

| System | Hard/Soft | What it needs |
|--------|-----------|---------------|
| Voice | Hard | The presenter for voiced lines; `VoicedLineTime`; the Subtitles setting |
| Accessibility | Hard | Rule 13's settings to extend; captions |
| Menus & Settings | Soft | The settings list, defaults and meanings |

**Bidirectional check against the systems index.** Row 20 lists only Dialogue &
Choices, which agrees with Dialogue's GDD (Subtitles: Hard). Missing edges:
Menus & Settings ↔ Subtitles (Soft), Audio → Subtitles (captions, Soft), Camera
and Scripted Sequences → Subtitles (zones, title cards, Soft), Phone UI →
Subtitles (Soft). Voice → Subtitles and Accessibility → Subtitles are present.
Input's GDD lists Subtitles as reading `ActiveDevice`; Subtitles shows no glyphs,
so that edge can be dropped.

## Visual/Audio Requirements

- **Type.** One clean sans with open counters, light grey on the frame with a
  soft shadow, like the title card: words sit on the scene like light on black
  glass. No outlines, no colour per speaker, no italics except where the writer
  marks them.
- **Stack**, top to bottom: caption row, label, one or two text rows; centred;
  left edges are not aligned per row.
- **Background box.** Black at `BoxOpacity`, small padding, square corners, behind
  the whole stack.
- **High zone** mirrors Low: the same stack, near the top of the title-safe area.
- **Audio.** None of its own. Subtitles makes no sound on a line, a page or a
  caption.

## Game Feel

- Lines fade in and out over `FadeTime`; nothing pops, nothing types itself. A
  typewriter reveal would echo the stroke's self-typing message and cost reading
  time, so text appears whole.
- Pages swap in place with no fade, so a page turn reads as the same voice going
  on.
- The stack only moves on a cut, where a jump is invisible. It never drifts.
- With the box Off, a line should feel like part of the image, not a layer over
  it.

## UI Requirements

- The stack stays inside the title-safe area in both zones, at every text size,
  and never exceeds caption row + label + two rows.
- Readable at 1080p from a desk at 100% (Formula 6); contrast with the box Off is
  checked on the brightest Vertical Slice frame, and the box exists for when it
  fails a player.
- No glyphs, prompts or "continue" markers.
- The Menus settings screen shows a live sample line for text size and
  background.

> **📌 UX Flag — Subtitles**: The stack, both zones, the box and the settings
> sample need a screen spec before the Vertical Slice build. Run the UX design pass for
> `design/ux/subtitles.md`, merged with or replacing the line-area part of
> `design/ux/dialogue-and-choices.md`, and record the contrast target in
> `design/accessibility-requirements.md`.

## Cross-References

| Referenced document | What this GDD uses | Status |
|---------------------|--------------------|--------|
| `design/gdd/dialogue-and-choices.md` | Line events; Rule 4 (lines, skip); Formula 1 (`LineTime`, `LineScale`); `LineGap`, `LineSkipGuard`; Frozen; line-area spec | Designed |
| `design/gdd/input.md` | Watch (Rule 4); `ActiveDevice` (Rule 10), not needed here | Designed |
| `design/gdd/character-performance.md` | Rule 18: no lip-sync before Voice; listener favoured | Designed |
| `design/gdd/camera.md` | `ViewCut`; shot hand-over (Rules 8, 9) | Designed |
| `design/gdd/game-concept.md` | Visual Identity Anchor (Black Glass); MVP item 1; pillars | Approved concept |
| `design/gdd/systems-index.md` | Row 20; dependency map | Living |
| `design/quick-specs/prologue-stroke-sequence-2026-11-08.md` | Slump, phone on the tiles, floor shot, title card | Quick spec |
| `docs/engine-reference/unreal/modules/ui.md`, `modules/audio.md` | UMG and Common UI exist; "Audio Subtitles is Beta" in 5.8; no API asserted | Reference |
| Vault `design/Julian Hacking Puzzles.md`: Accessibility | Speaker and source tag; the hum as notation; text size, dyslexia font | Owner's vault |
| Vault `mechanics/Symbiosis Tracker.md`: Accessibility | Text scaling to 200%; tones "always captioned" | Owner's vault |
| Vault `Jacinto.md` | Conversations mix English, Mandarin, Malay, Tamil and slang | Owner's vault |

## Acceptance Criteria

Automated tests live in `Source/LastSeenWell/Private/Tests/Subtitles/`, with
injected Dialogue events, shot and caption events, an injected clock, injected
settings and an injected language.

1. [Auto] **GIVEN** a running conversation **WHEN** a line starts **THEN** the
   presenter holds its label and text and no other widget draws line text; the
   options still come from Dialogue. (Rule 1)
2. [Auto] **GIVEN** a Maya line with Source "recording" **THEN** the label is
   "Maya (recording)" from the format key; **GIVEN** an *Off* line **THEN** the
   name shows. (Rule 2)
3. [Auto] **GIVEN** a build without Voice **THEN** the settings data has no
   Subtitles toggle; **GIVEN** Voice, Subtitles Off **THEN** a voiced line is not
   drawn and an unvoiced line is. (Rules 3, 13)
4. [Auto] **GIVEN** a line started at 0 s with duration 3.2 s **THEN** it is fully
   opaque at 0.15 s, starts fading at 3.2 s and is gone at 3.35 s. (Rule 4)
5. [Auto] **GIVEN** "Same place. Don't show me. I want to get there myself."
   **THEN** at 100% it is one page of two rows; at 200% it is two pages split
   after "me.", page 1 lasting 1.91 s ± 0.01 and page 2 ending with the line.
   (Rule 5; Formulas 1, 2, 3)
6. [Auto] **GIVEN** page 1 of 2 after the skip guard **WHEN** Use is pressed
   **THEN** page 2 shows and the line has not ended; **WHEN** Use is pressed on
   page 2 after the guard **THEN** Dialogue receives *line done*. (Rule 6)
7. [Auto] **GIVEN** a 90-character source line **WHEN** loaded **THEN** one
   warning names it; a 54-character line gives none. (Rule 7)
8. [Auto] **GIVEN** a line in Low **WHEN** a cut to a High shot occurs **THEN** the
   stack is High on that frame; **WHEN** Phone UI requests High under a Low shot
   **THEN** High holds until it is released. (Rule 8)
9. [Manual] **GIVEN** every Vertical Slice shot that shows a line or caption,
   including the floor shot over the black glass **THEN** a retained screenshot
   in `production/qa/evidence/` shows no text over a face, a reflection of a face
   or the phone's glass. (Rule 8)
10. [Manual] **GIVEN** the brightest Vertical Slice frame with a line **THEN**
    screenshots with Background Off and On (60%) are retained and the UX
    spec's contrast target is met with the box On. (Rule 9)
11. [Auto] **GIVEN** Sound captions Off **WHEN** *[the phone hits the tiles]* is
    posted **THEN** nothing shows; **GIVEN** On **THEN** it shows for 2.5 s, and
    a newer caption posted at 1.0 s replaces it. (Rule 10; Formula 4)
12. [Auto] **GIVEN** Watch mode and an Ambient line **WHEN** Use is pressed
    **THEN** the line is not shortened; **WHEN** a title card starts **THEN** the
    caption row clears and a caption posted during it is dropped. (Rule 11)
13. [Auto] **GIVEN** a page with 1.0 s left **WHEN** Menu is open for 20 s **THEN**
    nothing is drawn meanwhile and 1.0 s remains on close; **WHEN** `TextScale`
    changes in that Menu **THEN** the current line's pages are unchanged and the
    next line uses the new size. (Rule 12)
14. [Auto] **GIVEN** fresh settings **THEN** text size is 100%, Background Off,
    opacity 60% and Sound captions Off. (Rule 13)
15. [Auto] **GIVEN** a test language with one key missing **WHEN** that line shows
    **THEN** the source text appears and one warning names the key; with the key
    missing everywhere, nothing is drawn. (Rule 14)
16. [Manual] **GIVEN** the Subtitles source **WHEN** reviewed **THEN** it contains
    no literal player-facing string. (Rule 14)
17. [Auto] **GIVEN** a 40-character voiced line with a 2.6 s clip **THEN** its
    duration is 2.9 s at `LineScale` 1.0 and 4.0 s at 2.0. (Rule 15; Formula 5)
18. [Auto] **GIVEN** 1440p at 150% **THEN** text height is 72 px and the label
    57.6 px. (Formula 6)
19. [Manual] **GIVEN** five playtesters through the prologue evening and the
    07:40 kitchen at default settings **WHEN** asked afterwards **THEN** at least
    four say they read every line without rushing, and none reports text over a
    face.
20. [Manual] **GIVEN** a tester playing the prologue muted with Sound captions On
    **WHEN** asked what happened to the phone **THEN** they say it fell to the
    floor.

## Open Questions

| # | Question | Owner | Resolve by |
|---|----------|-------|------------|
| 1 | MAJOR — confirmed 2026-11-08 (user accepted the pick): one presenter: Subtitles takes over Dialogue's line area at Vertical Slice, unvoiced lines always show, and an on/off setting exists only once Voice does (picked), vs two presenters: Dialogue's always-on line area plus a separate optional subtitle layer. | User + ux-designer | Before Vertical Slice UI build |
| 2 | MAJOR — confirmed 2026-11-08 (user accepted the pick): sound captions are authored for story sounds only and opt-in, default Off (picked), vs closed captions for every sound effect, or none until Accessibility. The vault proposes Tracker tones "always captioned"; under this pick they follow the setting. | User + audio-director | Before Audio's GDD |
| 3 | MAJOR — confirmed 2026-11-08 (user accepted the pick): a voiced line lasts max(clip + tail, reading time) so the reading-speed setting still works with Voice (picked), vs the clip's length alone (Dialogue's current note). | User + Voice designer | Before Voice is scoped |
| 4 | MAJOR — confirmed 2026-11-08 (user accepted the pick): placement by an authored per-shot zone (Low/High), checked by screenshot (picked), vs run-time face avoidance from projected head bounds. | User + lead-programmer | Before Vertical Slice shots are authored |
| 5 | Dialogue changes requested: a Source tag on Line nodes; Use skips a page before it ends a line (Rule 4); `VoicedLineTime` replaces "clip length". | Dialogue owner | Next Dialogue revision |
| 6 | Build the presenter on UMG or Common UI, or on the engine's Audio Subtitles (5.8, Beta) → becomes an ADR. NOT SOURCEABLE — the Audio Subtitles API is not covered by `docs/engine-reference/unreal/modules/audio.md` (named only). | lead-programmer | Before Vertical Slice build |
| 7 | Text keys and per-language data (string tables, culture switching) → becomes an ADR. NOT SOURCEABLE — localisation APIs are not covered by `docs/engine-reference/unreal/modules/ui.md` (it shows only `FText::FromString`). | lead-programmer | Before Vertical Slice build |
| 8 | Built prologue code draws player-facing text from literal strings: "Sent 21:52" (`SPhone.cpp:319`) and "The seventh month." (`SPhone.cpp:418`). They are not subtitles, but Rule 14's no-literal rule should apply to them too. | Phone UI and Scripted Sequences owners | Vertical Slice |
| 9 | Code-switching (vault `Jacinto.md`): is a phrase in Malay, Mandarin or Tamil subtitled as authored, translated, or translated with a tag such as *(in Malay)*? A writing convention, not a system feature. | narrative-director + writer | Before Act I dialogue is written |
| 10 | Per-language reading speed: `LinePerChar` is Dialogue's single value; CJK languages need their own, as `RowMaxChars` has. | Dialogue owner + localisation | Before the first translation |
| 11 | The prologue's caption set beyond the two proposed (*[the bath running]*, *[the phone hits the tiles]*): the kettle, the pet, the bus? | audio-director + writer | Audio's GDD |
| 12 | Does one text-size setting also scale options, the phone and menus? | Accessibility designer | Alpha |
| 13 | Menus & Settings: offer text size and Sound captions on the first launch, before the prologue, so a player who needs them never meets the first line without them? | Menus designer | Menus' GDD |
| 14 | Systems index edges to add: Menus & Settings ↔ Subtitles; Audio, Camera, Scripted Sequences, Phone UI → Subtitles (Soft). Input → Subtitles can go. | Producer | Next systems-index update |
