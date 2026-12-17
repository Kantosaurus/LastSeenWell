# Phone UI

> **Status**: Designed — pending design review
> **Author**: user + Claude (game-designer, UI systems; with ux-designer and ui-programmer in mind)
> **Last Updated**: 2026-11-08
> **Last Verified**: 2026-11-08
> **Implements Pillar**: Small Hands; Intertwined Fates

## Summary

Phone UI draws the game's one recurring object: a handheld phone screen, held in
frame or lying on the floor, showing a message thread, a chat list, an Aegis app
panel, or black glass. It is a view only: whoever owns the moment (the stroke,
the nightly draft, a Resonance Trigger) tells it what is on the screen each
frame, and it draws that, rounded, legible and frozen under pause.

> **Quick reference** — Layer: `Presentation` · Priority: `MVP` · Key deps: `Scripted Sequences, Small-Hands Interactions, Reflections & Black Glass`

## Overview

The phone is where the game keeps its story. At 21:52 Rhea's mother's message
types itself, slows, slips, misses the suggestions twice and sends; the phone
falls; on the floor its screen dims to black and shows her face and the bath.
Later the same phone language returns: Rhea types a line under her 22:10 reply
every night and holds backspace until it is gone, Julian and Rhea answer Aegis's
prompts on app panels, and the title screen and every ending close on Rhea's chat
list. Phone UI is the drawing of that screen. It is drawn over the view, sized to
read at 1080p, with a rounded screen and nothing outside its outline. It never
reads keys, never keeps time of its own, and never decides what happens: the
system that owns the moment hands it a description of the screen, and it draws
exactly that. The MVP needs one screen, the message thread at 21:52, plus black
glass. The draft, chat list and app panels reuse the same parts later.

## Detailed Design

### Core Rules

1. **One phone, one screen at a time.** Phone UI draws a handset with one screen
   on it, plus a light level and optional black glass over any screen.

   | Screen | Shows | Driven by | Tier |
   |--------|-------|-----------|------|
   | **Thread** | Status bar (authored time), header (avatar initial, contact name), message bubbles with a day stamp and a status label (*Sent* / *Delivered* / *Read* + authored time), compose field with caret, predictive bar, keyboard | Scripted Sequences (the stroke, Watch); Small-Hands Interactions (`type_draft`, Typing) | **MVP** (stroke); Vertical Slice (draft) |
   | **Black glass** | The screen fully dark, with the glass still drawn mirrored on it | The current driver; still from Reflections & Black Glass | **MVP** |
   | **Chat list** | Rows: contact, last line, status label | Menus & Settings (title backdrop, still); later the endings | Vertical Slice |
   | **App panel** | Aegis chrome: tag line, fragment text, two options side by side, hazard marker, timer rule, erase, override flash | Resonance Triggers (licensee app on Rhea's phone; self-maintenance app on Julian's) | Vertical Slice (licensee); Alpha (self-maintenance) |

2. **A view, not a director.** Phone UI draws a **screen state** handed to it
   each frame by exactly one **driver**. It owns no clock, no stage machine, no
   story timing and no random numbers. The driver says what is typed, which tap
   just landed, when the label shows and how bright the screen is; Phone UI
   decides only where things sit and how they look.
   *Retrofit:* `SPhone` today runs the stroke's stages on its own timer and
   holds `FPhoneTiming`. The stage machine, the timings, the slip positions and
   the jitter seed move to the stroke's director (Scripted Sequences Rules 6 and
   14). `SPhone` keeps its drawing. This answers Scripted Sequences Open
   Question 4.
3. **Time is the driver's, so pause freezes it.** Every animation Phone UI draws
   (caret blink, key flash, tap ripple, bubble rise, the drop out of frame, the
   glass fade) is a function of a clock value and event ages that the driver
   supplies, measured on the game clock (the sequence clock in Watch). While the
   Menu overlay is open the driver's clock stops, so the phone freezes on the
   exact frame, caret included. On Resume it carries on with no catch-up.
   *Retrofit:* the Slate active timer and its real-time delta are removed
   (Menus & Settings Rule on the game clock; Scripted Sequences Rule 6).
4. **Drawn over the view, in one of three placements.** The phone is a
   screen-space overlay, never a widget on the 3D phone.
   - **Held:** upright in the right third of a landscape view, low, as if in her
     hand below the camera (Formulas 1–2).
   - **Floor:** centred, as seen from above when it lies face up.
   - **Hidden:** nothing drawn.

   **Dropping** is Held sliding down out of frame (Formula 2) for the time the
   driver gives (`PhoneSlideOut`, Scripted Sequences), then Hidden. Every other
   change of placement is a cut. The 3D phone in the world carries the screen's
   light (Scripted Sequences, Reflections) and no readable content.
5. **It reads no input.** In Watch only Pause is live (Input Rule 4), so Phone UI
   needs no swallowing. In Typing the driver reads Advance and Erase. The one
   exception is the app panel: the system that owns the choice passes a pointer
   position and Phone UI answers which option, if any, lies under it (the whole
   option box is the hit area). Phone UI shows no prompt or button glyph: the
   on-screen keyboard is the phone's own, not a control hint.
   *Retrofit:* `SPhone::OnKeyDown`, `OnMouseButtonDown`, `SupportsKeyboardFocus`
   and `PrologueDirector`'s UI-only input mode and focus are removed (Scripted
   Sequences Rule 5).
6. **Typing looks the same whoever's hand it is.** The compose field shows the
   first *n* graphemes of the authored line, plus a wrong letter if the driver
   names one, with the caret after the last. The field grows upward one line at
   a time up to `ComposeMaxLines`. When the field is empty it shows the
   placeholder and the Send button is grey; otherwise blue. The predictive bar's
   middle slot shows the current word of the authored line in grey (the phone
   has seen these words before). When a grapheme is added, the key carrying it
   lights for `KeyFlashTime` (Formula 7), so the thumb and the text agree.
   - **Watch (the stroke):** Scripted Sequences supplies *n*, the slip letter and
     the time of each change. Nothing the player presses shows.
   - **Typing (the draft, Vertical Slice):** Small-Hands supplies the line, *n*
     and whether Erase is held. The key lit is the authored letter's, never the
     key the player pressed (Input Rule 7). While Erase is held, the delete key
     stays lit and graphemes vanish from the end at Small-Hands' rate.
7. **The mis-taps and the send.** At the end of the line the bar shows the
   driver's three suggestion keys (*be · call · ring*). The driver supplies each
   tap's index and age; Phone UI places it from layout data and draws a fading
   ripple (Formula 5).
   - Tap 0 lands beside *call*, tap 1 beside *be*: each point lies outside every
     suggestion word's measured box. No ripple ever sits on a word.
   - Tap 2 lands on Send. On the driver's *sent*, the compose field empties, the
     line becomes a blue bubble above it that rises into place (Formula 6), with
     the day stamp above it. The status label appears under the bubble when the
     driver says so (`SentLabelDelay`). All times on the phone are authored text,
     never the device clock.
8. **Dim, then black glass.** The driver supplies `ScreenLight` (1 lit to 0
   black; Scripted Sequences Formula 5). Phone UI darkens the whole handset
   shape, not just the screen (Formula 3): a dark layer the same shape as the
   screen leaves bright fringes at the corners. At light 0 the driver may supply
   a glass still with its reflectance, tint and age (Reflections & Black Glass
   Formula 4). Phone UI draws it mirrored left to right, inset from the screen
   edge by `GlassInset`, with the concentric corner radius (Formula 4). With no
   still, the screen is plain black glass.
9. **Rounded screen; nothing outside it.** The screen is a rounded rectangle.
   Every element on it (bars, field, bubbles, keyboard, ripples, glass) lies
   inside that outline. An element that reaches a screen corner takes the
   concentric radius for its inset there (Formula 4); the keyboard's bottom
   corners take the screen's. No square corner is ever visible past the screen
   edge (the playtest bug of 2026-11-08, fixed in quick spec rule 8).
10. **No literal strings.** Every word the phone shows is a text key in the
    screen state's data: contact names, the placeholder (*Text Message*), the
    day stamp, the status labels, the suggestions, the keyboard's word keys
    (*123*, *space*, *return*), the message and draft lines, and app-panel text.
    Times are authored strings passed as arguments (*Sent {Time}*). The letter
    rows of the keyboard are layout data, not words. How text keys are stored
    and localised becomes an ADR, shared with Subtitles (Open Question 6).
    *Retrofit:* `Message`, `Suggestions`, *21:52*, *Rhea (work) ›*, *Text
    Message*, *Today 21:52*, *Sent 21:52*, *123*, *space* and *return* leave
    `SPhone.cpp` (Subtitles Open Question 8).
11. **Readable at 1080p.** At a 1920×1080 view, every line of story text (the
    message, bubbles, the draft, contact name, status label, status-bar time,
    app-panel fragment and options) renders at or above `MinStoryTextSize`
    (Formula 8). Keyboard letters and decorative glyphs are exempt.
    *Retrofit:* the built small font (10 phone units) gives 12.2 at 1080p, below
    the floor. The contact name, day stamp and status label move to 12.
12. **The title card is not the phone's.** `SPhone`'s *Title* stage leaves Phone
    UI. The black and *The seventh month.* become Chapter & Scene Flow's curtain
    and card, as chapter data (Flow Open Question 3).
13. **Layers and the subtitle zone.** Phone UI draws above the world and below
    Subtitles, Flow's curtain and card, and the Menu overlay. While a shown
    placement covers any of the lower third of the view (both do at 16:9), Phone
    UI requests the High subtitle zone, and releases it on Hidden (Subtitles
    Rule 8).
14. **What is on the phone is data.** Each phone is described by data: owner,
    contacts, threads (each bubble's text key, side and status), the status-bar
    time, and the style (colours, radii, fonts). The prologue's is the mother's
    phone: one thread with *Rhea (work)*, empty before the send. Where this data
    lives becomes an ADR (Open Question 9).

### States and Transitions

Placement and light are independent: a Floor phone can be lit, dimming or glass.

| Placement from | To | Trigger | Requested by |
|----------------|----|---------|--------------|
| Hidden | Held / Floor | `Show(driver, placement)` | the driver |
| Held | Dropping | The driver's *drop* | Scripted Sequences (Slump) |
| Dropping | Hidden | Drop age ≥ `PhoneSlideOut` | this system |
| Held / Floor / Hidden | Floor / Held | A cut the driver requests | the driver (stroke: Dimming start) |
| any | Hidden | `Hide()`, or chapter unload | the driver; Chapter & Scene Flow |
| (any, frozen) | (same) | Menu overlay open: the driver's clock stops | Menus & Settings (via the clock) |

| Light | Condition | Drawn |
|-------|-----------|-------|
| Lit | `ScreenLight` = 1 | The screen as is |
| Dimming | 0 < `ScreenLight` < 1 | Darkness layer (Formula 3) |
| Black | `ScreenLight` = 0, no still | Plain black glass |
| Glass | `ScreenLight` = 0, still supplied | Black, then the still fading in (Reflections Formula 4) |

### Interactions with Other Systems

| System | Reads from Phone UI | Gives to Phone UI | Interface owner |
|--------|---------------------|-------------------|-----------------|
| Scripted Sequences | The glass rectangle size (for the capture's aspect) | The stroke's screen state each frame: placement, clock, typed count, slip letter, key age, tap index and age, sent and label flags, `ScreenLight`, drop age, the glass still | Scripted Sequences (drive); Phone UI (drawing) |
| Small-Hands Interactions | — | The authored line, typed length, Erase held, key age (`type_draft`) | Small-Hands (text, length); Phone UI (field) |
| Reflections & Black Glass | `RectW × RectH` of the glass (328 × 728 phone units) | The still, `GlassBrightness`, tint, time since capture | Reflections (image, level); Phone UI (clip, mirror) |
| Resonance Triggers | Option under a pointer position | Panel content: tag, text, options, marker, timer fraction, erase progress, override flash | Resonance Triggers (content); Phone UI (look) |
| Menus & Settings | The chat-list still for the backdrop | Which chat-list state; the Menu overlay stops the driver's clock | Menus & Settings (request); Phone UI (render) |
| Subtitles | A High-zone request while shown over the lower third | — | Subtitles |
| Chapter & Scene Flow | — | Chapter unload (Hidden); the card above the phone | Chapter & Scene Flow |
| Input | — | Nothing used in the MVP (`ActiveDevice` is listed by Input for Phone UI; no glyph is drawn) | Input |

## Formulas

All lengths are in **phone units** unless marked px. The handset is
`PhoneW × PhoneH` = 360 × 760 (constant layout); the screen is inset
`ScreenInset` 10 with radius `ScreenRadius` 38; the body radius is 46. Style
values live in the phone's style data (Rule 14).

**1. The PhoneScale formula is defined as:**

`PhoneScale = min(H_view × HeldHeightFrac / PhoneH, W_view × HeldWidthFrac / PhoneW)`

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| W_view, H_view | float | ≥ 0 px | input | The view's size |
| HeldHeightFrac | float | default 0.86; safe 0.70–0.95 | data file | Share of the view's height the handset fills |
| HeldWidthFrac | float | default 0.90; safe 0.50–0.95 | data file | Width cap for narrow windows |
| PhoneW, PhoneH | float | 360, 760 | constant | Handset size in phone units |

**Output Range:** 0 upward; at 16:9 it is set by height. Used for Held and Floor.
**Example:** 1920×1080: min(928.8 / 760, 1728 / 360) = min(1.2221, 4.8) = 1.2221,
so the handset is 440 × 929 px. 1280×720: 0.8147 (293 × 619 px). 400×1080:
min(1.2221, 1.0) = 1.0.

**2. The PhoneOrigin formula is defined as:**

`Held: X = min(W_view × HeldCentreX − w / 2, W_view − w − W_view × HeldMarginX), Y = (H_view − h) × HeldBiasY ; Floor: X = (W_view − w) / 2, Y = (H_view − h) / 2 ; Dropping: X = X_held, Y = Y_held + T² × (H_view − Y_held + DropOvershoot), T = min(a / PhoneSlideOut, 1)`

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| w, h | float | px | calculated | `PhoneW × PhoneScale`, `PhoneH × PhoneScale` |
| HeldCentreX | float | default 0.72; safe 0.60–0.80 | data file | Where the handset's centre sits across the view |
| HeldMarginX | float | default 0.04; safe 0.02–0.08 | data file | Right margin when the window is narrow |
| HeldBiasY | float | default 0.65; safe 0.50–0.80 | data file | How low it sits (0.5 = centred) |
| a | float | ≥ 0 s | input (driver) | Time since *drop* |
| PhoneSlideOut | float | default 0.4 s; safe 0.2–1.0 | data file (Scripted Sequences) | Length of the drop |
| DropOvershoot | float | 10 px | constant | Ends fully past the bottom edge |

**Output Range:** the top-left corner in px. Held stays inside the view; Dropping
ends at Y = H_view + 10 (off screen). T² is an ease-in: it falls, it is not slid.
**Example:** 1920×1080 Held: X = min(1382.4 − 220.0, 1920 − 440 − 76.8) = 1162.4;
Y = 151.2 × 0.65 = 98.3. Floor: (740.0, 75.6). Dropping at a = 0.2 s: T = 0.5,
Y = 98.3 + 0.25 × 991.7 = 346.2; at a ≥ 0.4 s, Y = 1090.

**3. The Darkness formula is defined as:**

`Darkness = 1 − clamp(ScreenLight, 0, 1)`

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| ScreenLight | float | 0–1 | input (driver; Scripted Sequences Formula 5) | 1 lit, 0 black |

**Output Range:** 0–1, the alpha of a near-black layer (0.004, 0.004, 0.006) in the
handset's body shape.
**Example:** Dimming at 0.75 s with defaults: ScreenLight = 1 − 0.65 × 0.5 = 0.675,
Darkness 0.325. At 4.2 s: ScreenLight = 0.35 × 0.5 = 0.175, Darkness 0.825. Glass: 1.

**4. The ConcentricRadius formula is defined as:**

`R_inner = max(0, ScreenRadius − (Inset_inner − ScreenInset))`

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| ScreenRadius | float | default 38; safe 24–48 | data file | Screen corner radius |
| ScreenInset | float | default 10; safe 6–16 | data file | Screen inset from the body edge |
| Inset_inner | float | ≥ ScreenInset | data file / layout | An element's inset from the body edge at that corner |
| GlassInset | float | default 16; safe 10–24 | data file | The glass still's inset |

**Output Range:** 0 to `ScreenRadius`. The glass rectangle is
`(PhoneW − 2 × GlassInset) × (PhoneH − 2 × GlassInset)`, given to Reflections.
**Example:** glass: 38 − (16 − 10) = 32, on a 328 × 728 rectangle (as built).
Keyboard bottom edge: 38 − (10 − 10) = 38. An element inset 50 needs 0, but it
never reaches a corner region.

**5. The TapRipple formula is defined as:**

`R(a) = lerp(RippleR0, RippleR1, a / RippleLife) ; Alpha(a) = RippleAlpha × (1 − a / RippleLife)`, drawn while `a ≤ RippleLife`

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| a | float | ≥ 0 s | input (driver) | Age of the tap |
| RippleR0, RippleR1 | float | default 14, 24; safe 8–20, 16–36 | data file | Start and end radius |
| RippleLife | float | default 0.6 s; safe 0.3–1.0 | data file | How long a ripple shows |
| RippleAlpha | float | default 0.35; safe 0.2–0.6 | data file | Start opacity of the grey (0.2, 0.2, 0.25) disc |

**Output Range:** R 14–24, alpha 0.35–0.
**Example:** a = 0.3 s: R = 19, alpha 0.175. a = 0.61 s: not drawn.

**6. The BubbleRise formula is defined as:**

`Rise(t) = BubbleRiseDist × (1 − min(t / BubbleRiseTime, 1))`

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| t | float | ≥ 0 s | input (driver) | Time since *sent* |
| BubbleRiseDist | float | default 12; safe 0–24 | data file | Start offset below the resting place |
| BubbleRiseTime | float | default 0.2 s; safe 0.1–0.5 | data file | Rise length |

**Output Range:** 0–12 units below rest.
**Example:** t = 0.1 s: 6 units low; t ≥ 0.2 s: at rest.

**7. The CaretAndKey formula is defined as:**

`CaretOn = frac(Clock / CaretPeriod) < CaretOnFraction ; KeyLit = KeyAge < KeyFlashTime`

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| Clock | float | ≥ 0 s | input (driver, game clock) | Stops under the Menu overlay |
| CaretPeriod | float | default 1.0 s; safe 0.8–1.4 | data file | One blink cycle |
| CaretOnFraction | float | default 0.55; safe 0.4–0.7 | data file | Visible part of the cycle |
| KeyAge | float | ≥ 0 s | input (driver) | Time since the last grapheme was added |
| KeyFlashTime | float | default 0.15 s; safe 0.08–0.3 | data file | How long the key stays lit |

**Output Range:** booleans. The caret is drawn only before *sent*.
**Example:** Clock 12.3 s: frac 0.3 < 0.55, caret on; 12.7 s: off. KeyAge 0.10 s:
lit; 0.20 s: not.

**8. The StoryTextSize formula is defined as:**

`StoryTextSize = FontSize × PhoneScale`, which must be `≥ MinStoryTextSize` at 1920×1080

**Variables:**
| Variable | Type | Range | Source | Description |
|----------|------|-------|--------|-------------|
| FontSize | float | phone units | data file (style) | Body 15; small labels 12 (retrofit from 10); status time 12 bold |
| PhoneScale | float | Formula 1 | calculated | 1.2221 at 1080p |
| MinStoryTextSize | float | default 14; safe 12–18 | data file | Floor for story text, in Slate font size units after scaling |

**Output Range:** ≥ 14 for story text at 1080p.
**Example:** body 15 × 1.2221 = 18.3 (passes); built small 10 × 1.2221 = 12.2
(fails); retrofit 12 × 1.2221 = 14.7 (passes). At 720p body is 12.2 (Edge Cases).

## Edge Cases

- **If no driver has called `Show`**: the phone is Hidden and nothing is drawn.
- **If a second driver calls `Show` while one is shown**: the call is refused, the
  first driver keeps the phone, and one error is logged. No MVP beat does this.
- **If the view is 0 px wide or high (minimised)**: `PhoneScale` is 0 and nothing
  is drawn; no division by zero is performed (Formula 1 divides only by constants).
- **If the window is narrower than 16:9**: Formula 1 shrinks the phone to the
  width cap and Formula 2's margin keeps it inside the view (400×1080: scale 1.0,
  X = 24).
- **If the view is below 1080 rows**: the phone scales down with it and story
  text may fall under `MinStoryTextSize` (720p body 12.2). Accepted for the MVP,
  whose target is 1080p; a phone text-size option belongs to Accessibility (Open
  Question 12).
- **If the view is resized while shown**: placement is recomputed on the next
  frame; ages and the clock are untouched, so no animation restarts.
- **If the typed count is above the line's grapheme count or below 0**: it is
  clamped to the range and one error is logged.
- **If the authored line is empty**: the placeholder shows, Send is grey, no caret
  moves.
- **If the draft wraps past `ComposeMaxLines` (default 5; safe 3–8)**: only the
  last `ComposeMaxLines` lines show, the earlier ones scroll up out of the field.
  The prologue message is 3 lines.
- **If the driver names a slip letter that is not on the keyboard**: it shows in
  the field and no key lights.
- **If a tap index other than 0, 1 or 2 arrives**: no ripple is drawn and one
  error is logged.
- **If a tap point from layout data falls inside a suggestion word's box**: the
  layout is invalid; the automated check (AC 7) fails the build of that data.
- **If a text key has no entry**: shipping builds draw nothing for it; other
  builds draw the key's id; one error per key is logged.
- **If `ScreenLight` is 0 and no glass still is supplied** (capture actor missing,
  Reflections Edge Cases): plain black glass, nothing else.
- **If the still's aspect differs from the glass rectangle**: it is stretched to
  the rectangle; Reflections' `AspectTolerance` (3%) keeps that invisible.
- **If the Menu overlay opens mid-ripple, mid-drop or mid-dim**: the frame holds
  exactly, caret included, and continues on Resume with no catch-up (Rule 3).
- **If the window loses focus**: Menus opens the overlay, so the same freeze.
- **If the chapter unloads while the phone is shown**: it goes Hidden on that
  frame and its subtitle zone request is released.
- **If a pointer query falls between or outside app options**: the answer is
  "none".
- **If a style value loads outside its safe range**: it is clamped into the range
  and one error is logged (as Scripted Sequences Rule 14).

## Dependencies

**Upstream (this system depends on):**

| System | Type | What it needs | Status |
|--------|------|---------------|--------|
| Scripted Sequences | Hard | The stroke's screen state each frame (Interactions) | Designed; this GDD settles its Open Question 4 |
| Small-Hands Interactions | Hard | Authored line, typed length, Erase held (`type_draft`, VS) | Designed |
| Reflections & Black Glass | Hard | Glass still, reflectance, tint, time since capture | Designed |
| Chapter & Scene Flow | Soft | Chapter unload; the card drawn above the phone | Designed |
| Menus & Settings | Soft | The Menu overlay stops the driver's clock | Designed |
| Input | Soft | Watch makes input swallowing unnecessary; `ActiveDevice` unused | Designed |

**Downstream (depend on this system):**

| System | Type | What it needs |
|--------|------|---------------|
| Resonance Triggers | Hard | Both Aegis app panels and pointer hits (VS, Alpha) |
| Menus & Settings | Soft | Chat-list still for the title backdrop (VS; without it, black) |
| Subtitles | Soft | High-zone request while the phone covers the lower third |

**Bidirectional check against the systems index.** Row 16 lists Small-Hands,
Reflections and Scripted Sequences upstream: all present. **Missing edges:**
Phone UI → Resonance Triggers (Hard; that GDD's Open Question 13 also asks for
it), Phone UI → Menus & Settings (Soft; its Open Question list names row 18),
Phone UI → Subtitles (Soft), and Chapter & Scene Flow → Phone UI and Menus &
Settings → Phone UI (Soft). The index calls Phone UI a leaf node; with Resonance
Triggers depending on it, it is not.

## Visual/Audio Requirements

- **Black Glass anchor.** The phone screen is a practical light and the only
  saturated colour in its frame: white screen, blue outgoing bubble and Send,
  dark grey body (sRGB 12, 12, 14). The 3D phone's light follows `ScreenLight`.
- **Shape.** Body radius 46, screen radius 38, glass radius 32, keyboard bottom
  corners 38. Every corner inside the screen is concentric (Formula 4); nothing
  square shows outside the screen outline.
- **Black glass.** Mirrored left to right, inset 16, at Reflections' brightness
  and tint (1.00, 1.06, 1.25), fading in over 0.3 s. Her face and the bath, and
  nobody else (Reflections' cast rule).
- **Thread look as built.** Status bar with authored time and signal/battery
  marks; header with grey avatar and initial; grey incoming and blue outgoing
  bubbles; status label small and grey under the last outgoing bubble; QWERTY
  keyboard with a grey predictive bar split in three; home indicator.
- **App panel.** Aegis chrome, small and clinical, per Resonance Triggers: tag
  dimmer and smaller above, fragment below, two equal options, grey hazard
  triangle, a thin shortening rule and no digits.
- **No chrome around the phone.** No frame, vignette, prompt or cursor.
- **Audio: none of its own.** Taps, the send and the buzz are cues from the
  driver's events (Scripted Sequences → Audio, Vertical Slice). The stroke is
  silent on the phone.

## Game Feel

- Every grapheme appears on the frame the driver adds it, and its key lights for
  0.15 s: the thumb and the text agree within one frame.
- The stroke slows by the driver's timings alone; Phone UI adds no easing to the
  letters, so a hitch never smooths over her failing hand.
- The two missed taps are plainly near the words and plainly not on them: a
  ripple beside *call*, then beside *be*. The player reads "she is trying".
- The drop is an ease-in (T²): it falls out of her hand, it does not slide away.
- The screen dims in two steps, as a real phone does, then goes black on one
  frame before the glass fades in.
- Pause holds the exact frame. Nothing on the phone moves under the menu.

## UI Requirements

- One reusable phone overlay with four screens (Rule 1); MVP builds Thread and
  Black glass only, and the later screens reuse its handset, bars and light.
- Held and Floor placements (Formulas 1–2), recomputed on resize.
- Story text ≥ `MinStoryTextSize` at 1080p (Formula 8); verified by retained
  screenshots.
- All strings from text keys (Rule 10); no device clock anywhere.
- App panel: whole option box is the pointer hit area; the confirm glyph and
  focus are Dialogue & Choices' and Resonance Triggers' (Input Rule 10), drawn
  outside the phone.
- No prompts or glyphs on the phone itself.

> **📌 UX Flag — Phone UI**: The thread, chat list and app panel need a screen
> spec (layout in phone units, text sizes, colours, the miss points) before the
> Vertical Slice draft and licensee app are built. Run the UX design pass for
> `design/ux/phone.md`, sharing the app panel with `design/ux/aegis-prompt.md`.

## Cross-References

| Referenced document | What this GDD uses | Status |
|---------------------|--------------------|--------|
| `design/gdd/scripted-sequences.md` | The stroke's stages, Rules 5, 6, 13, 14; Formula 5 (ScreenLight); `PhoneSlideOut`, `SentLabelDelay`; Open Question 4 | Designed |
| `design/gdd/small-hands-interactions.md` | Rules 10–11 (typing, Erase), Formula 4 (`EraseRate` 10/s), `type_draft` (VS) | Designed |
| `design/gdd/reflections-and-black-glass.md` | Rules 6–8; Formulas 4 (ShownReflection) and 5 (glass rect 328 × 728) | Designed |
| `design/gdd/chapter-and-scene-flow.md` | The card leaves `SPhone`; curtain above the phone | Designed |
| `design/gdd/menus-and-settings.md` | Game clock and the freeze; Rule 5 (chat-list backdrop) | Designed |
| `design/gdd/resonance-triggers.md` | Rule 2 (two apps on Phone UI); panel look; Open Question 2 | Designed |
| `design/gdd/subtitles.md` | Rule 8 (High zone); Open Questions 7–8 (text keys, literal strings) | Designed |
| `design/gdd/input.md` | Rules 4, 7, 10 | In Design |
| `design/gdd/game-concept.md` | Pillars, Black Glass anchor, MVP item 1 | Approved concept |
| `design/quick-specs/prologue-stroke-sequence-2026-11-08.md` | Stages, miss order, rounded glass (rule 8), playtest bugs | Written |
| `Source/LastSeenWell/SPhone.{h,cpp}` | Handset 360 × 760, radii, fonts, colours, miss points, ripple, rise, caret, dim, glass draw | Built; retrofit in Rules 2, 3, 5, 10, 11, 12 |
| Vault `Canon.md`, `Story.md`, `narrative/Act I - The Inciting Incident.md` | The 22:00 drafts, black glass with Maya, chat-list endings, title screen | Owner's vault |

## Acceptance Criteria

Automated tests live in `Source/LastSeenWell/Private/Tests/PhoneUI/`, feeding
screen states and clock values directly (no world, no device).

1. [Auto] **GIVEN** a Thread state and a 1920×1080 view **WHEN** the phone is
   shown **THEN** exactly one screen is drawn and the placement is Held. (Rule 1)
2. [Auto] **GIVEN** the same screen state fed twice with the same clock **WHEN**
   both are laid out **THEN** the draw lists are identical; and Phone UI exposes
   no timer, stage or random source. (Rule 2)
3. [Auto] **GIVEN** a stroke driver mid-typing **WHEN** the Menu overlay is open
   for 5 s and closed **THEN** the typed count, caret state and ripple age on
   Resume equal those at pause. (Rule 3)
4. [Auto] **GIVEN** a 1920×1080 view **THEN** Held origin is (1162.4, 98.3) ±0.5
   px and size 440 × 929; Floor origin (740.0, 75.6); Dropping at a = 0.2 s has
   Y = 346.2 and at a = 0.4 s Y = 1090, then Hidden. (Rule 4; Formulas 1–2)
5. [Auto] **GIVEN** the stroke in Watch **WHEN** keys, mouse buttons and mouse
   movement are injected **THEN** Phone UI handles none of them and the drawn
   state is unchanged. (Rule 5)
6. [Auto] **GIVEN** typed count n **THEN** the field shows the first n graphemes
   (plus the slip letter if named), and with KeyAge 0.10 s the authored letter's
   key is lit and at 0.20 s it is not; **GIVEN** Typing with Erase held **THEN**
   the delete key is lit. (Rule 6; Formula 7)
7. [Auto] **GIVEN** the prologue layout **THEN** tap points 0 and 1 lie outside
   every suggestion word's measured box and tap point 2 lies inside Send.
   (Rule 7)
8. [Auto] **GIVEN** *sent* at t = 0.1 s **THEN** the bubble is 6 units below rest;
   at t = 0.2 s it is at rest; the status label is absent until the driver's flag.
   (Rule 7; Formula 6)
9. [Auto] **GIVEN** ScreenLight 0.675 **THEN** the darkness layer's alpha is 0.325
   and its shape is the body, not the screen. (Rule 8; Formula 3)
10. [Auto] **GIVEN** a glass still **THEN** it is drawn mirrored on a 328 × 728
    rectangle at inset 16 with radius 32; **GIVEN** none **THEN** plain black.
    (Rule 8; Formula 4)
11. [Manual] **GIVEN** the stroke at 1920×1080 **WHEN** `06_glass` is captured
    **THEN** no pixel of the still or of any screen element lies outside the
    rounded screen outline (inspect all four corners at 400%). Screenshot
    retained in `production/qa/evidence/`. (Rule 9)
12. [Auto] **GIVEN** `SPhone.cpp` and the phone's data **WHEN** scanned **THEN**
    no player-visible literal string is drawn; every word resolves through a
    text key. (Rule 10)
13. [Auto] **GIVEN** 1920×1080 **THEN** every story-text style yields
    FontSize × 1.2221 ≥ 14 (body 18.3, small 14.7). (Rule 11; Formula 8)
14. [Manual] **GIVEN** screenshots `02_halfway` and `05_sent` at 1920×1080
    **THEN** a tester at 60 cm from a 24" monitor reads the message and *Sent
    21:52* aloud without error. Retained in `production/qa/evidence/`. (Rule 11)
15. [Auto] **GIVEN** the stroke's Glass stage ends **THEN** Phone UI draws no
    title card; the card comes from Flow. (Rule 12)
16. [Auto] **GIVEN** the phone Held at 16:9 **THEN** a High subtitle-zone request
    is active, and it is released on the frame the phone goes Hidden. (Rule 13)
17. [Auto] **GIVEN** a ripple at a = 0.3 s **THEN** R = 19 and alpha 0.175; at
    0.61 s it is not drawn; **GIVEN** Clock 12.3 s **THEN** the caret is on, and at
    12.7 s off. (Formulas 5, 7)
18. [Manual] **GIVEN** a fresh run with no input **WHEN** the stroke plays
    **THEN** screenshots `01_open` to `06_glass` match the quick spec's acceptance
    list and the placement, dim and glass look the same as before the retrofit
    (side-by-side with the pre-retrofit set). (Rules 2, 14)

## Open Questions

| # | Question | Owner | Resolve by |
|---|----------|-------|------------|
| 1 | **MAJOR — confirmed 2026-11-08 (user accepted the pick):** Phone UI is a pure view that draws a driver-supplied screen state each frame; the stroke's stage machine and timings move to its director. Alternative: `SPhone` keeps its stage machine, stepped by the sequence clock instead of a Slate timer (smaller retrofit, but story timing stays split across two owners). | User + ui-programmer | Before the prologue retrofit story |
| 2 | **MAJOR — confirmed 2026-11-08 (user accepted the pick):** every phone screen is a screen-space overlay (Held or Floor), and the 3D phone carries light only. Alternative: a world-space widget on the 3D phone (one object in mirror and world, but text filtered and small at 1080p, and the rounded clip moves into a material). | User + art-director | Before the VS draft build |
| 3 | The built small labels (10 units) read at 12.2 at 1080p; this GDD raises story labels to 12. Confirm against the look of the built prologue. | ux-designer | Before the prologue retrofit story |
| 4 | NOT SOURCEABLE — whether Slate in 5.8 can clip child draw elements to a rounded rectangle (rather than matching brush radii, as built) is not covered by `docs/engine-reference/unreal/modules/ui.md`. → becomes an ADR if a clip is needed. | ui-programmer | Before the VS chat list |
| 5 | NOT SOURCEABLE — how Slate font size units map to pixels is not covered by `docs/engine-reference/unreal/modules/ui.md`; Formula 8 is stated in scaled font units and checked by screenshot (AC 14). | ui-programmer | Before the prologue retrofit story |
| 6 | Text keys and localisation (string tables, argument formatting for *Sent {Time}*) → becomes an ADR, shared with Subtitles Open Question 7. | lead-programmer | Before Vertical Slice build |
| 7 | Colours (`Ink`, `Grey`, `Blue`, `KeyboardBg`, `SpecialKey`, body) are hardcoded in `SPhone.cpp`; they move to style data. `FPhoneTiming::GlassBrightness` 0.08 is removed; Reflections' 0.14 rules (its Open Question 10). | art-director | The art bible |
| 8 | The title backdrop is "the chat list in black glass": at what light level, and does the glass carry a reflection? | ux-designer + art-director | Before VS menus build |
| 9 | Where a phone's data (contacts, threads, style) lives: a data asset per phone, or with the sequence data. → becomes an ADR (joins Scripted Sequences Open Question 3). | technical-director | Before the prologue retrofit story |
| 10 | Should the mirror show the 3D phone's screen content (mirrored, unreadable) or light only? Light only is this GDD's default. | art-director | The art bible |
| 11 | Reflections' Interactions row says Phone UI gives "the moment the screen is fully black". Under Rule 2 that moment is Scripted Sequences' Glass stage start; Reflections' row should name Scripted Sequences. | game-designer | Next Reflections revision |
| 12 | A phone text-size option for low resolutions and low vision. | Accessibility owner | Alpha |
