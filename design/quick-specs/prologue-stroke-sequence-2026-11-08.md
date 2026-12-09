# Quick Design Spec: Prologue stroke sequence — auto-typing, misses, slump

**Type**: Addition
**System**: Prologue "21:52" (`PrologueDirector`, `SPhone`, `LS_Droop`)
**GDD Reference**: `design/gdd/game-concept.md` — MVP Definition item 1; vault `narrative/Act I - The Inciting Incident.md`, scene 1 "21:52"
**Date**: 2026-11-08

## Change Summary

The message types itself, the misses and the send play out on their own, then she
slumps off the bath edge; the phone lands face up, its screen dims to black glass,
and the title card follows. Also fixes the floating phone and the glass image's
square corners.

## Motivation

Owner playtest, 2026-11-08: the player did not know what to type; after "I'll"
nothing seemed to happen (the three taps were undiscoverable); the phone floated
away from her hand; the glass image's corners spilled past the screen. With the
playable evening coming first (separate `/design-system` work), losing control here
is the beat itself: her hand stops answering.

## Design Delta

Current design says (vault, `narrative/Act I - The Inciting Incident.md`, scene 1):

> Any key types the next letter … After "I'll" the predictive bar offers *be · call · ring*, and the player's taps land beside the words, never on them.

This spec changes that to: **player input does nothing during the stroke sequence.**
The typing, the misses and the send happen by themselves.

## New Rules / Values

States, in order: Typing → Suggest → Sent → **Slump** → Dimming → Glass → Title.

1. **Typing:** one character every `TypeInterval` (±40% random per character); the
   interval stretches linearly to `TypeSlowdown`× by the last character. Each "…"
   adds `EllipsisPause`. `SlipCount` times, a neighbouring key is typed, then
   deleted 0.5 s later. Her droop follows the typed fraction, as now.
2. **Suggest:** after "I'll", wait `MissDelay`; a tap lands beside "call"; after
   another `MissDelay`, beside "be"; after a third `MissDelay`, on Send.
3. **Sent:** the bubble appears; *Sent 21:52* 0.8 s later.
4. **Slump** (`SlumpDelay` after the send): the on-screen phone slides down out of
   frame over 0.4 s (she has dropped it). In the mirror shot she slides off the bath
   rim to the floor over `SlumpDuration`. The 3D phone leaves her hand and comes to
   rest face up on the tiles beside the bath.
5. **Dimming → Glass:** hard cut to a camera looking down at the phone on the floor.
   The on-screen phone returns, showing the sent thread, and dims in the existing two
   steps. The black glass shows her face on the floor and the bath, captured from
   the phone.
6. **Title:** unchanged.
7. **Phone in hand:** during Typing and Suggest the 3D phone is attached to her
   left hand bone and stays on her palm in every shot.
8. **Rounded glass:** the glass image is drawn with the screen's 38-unit corner
   radius, mirrored; nothing is drawn outside the screen outline.
9. **Knobs** are editable properties on `PrologueDirector` in the level, not
   hardcoded in `SPhone`:

| Knob | Default | Range | Affects |
|---|---|---|---|
| `TypeInterval` | 0.11 s | 0.05–0.25 | typing speed |
| `TypeSlowdown` | 2.2× | 1–3 | how much her hand fails by the end |
| `EllipsisPause` | 0.9 s | 0–2 | hesitation at each "…" |
| `SlipCount` | 2 | 0–4 | wrong letters typed and deleted |
| `MissDelay` | 1.0 s | 0.5–2 | time between taps |
| `SlumpDelay` | 2.0 s | 1–4 | send → slump |
| `SlumpDuration` | 2.5 s | 1.5–4 | how long the fall takes |
| `GlassBrightness` | 0.08 | 0.04–0.2 | how dark the black glass is |

## Affected Systems

| System | Impact | Action Required |
|---|---|---|
| `SPhone` (C++) | auto-typing, slips, auto taps, phone-drop slide, rounded mirrored glass | code change |
| `PrologueDirector` (C++) | owns the knobs, attaches the phone, plays the slump, cuts to the floor camera | code change |
| `LS_Droop` / new `LS_Slump` | slump keys on the body rig; the phone's resting place | keyframes |
| Prologue level | floor camera; glass capture moved to the floor phone | script |
| Self-playing test (`-PrologueAutoPlay`) | stops pressing keys; only takes screenshots (adds `05b_slump`) | code change |

## Acceptance Criteria

- [ ] With no input at all, the prologue runs from the first frame to the title card.
- [ ] Keys and clicks during the sequence change nothing.
- [ ] The message appears letter by letter, slows down, pauses at each "…", and shows 2 typed-and-deleted slips.
- [ ] Two tap ripples land beside the suggestions, the third on Send, then *Sent 21:52*.
- [ ] Screenshots 01–05: the 3D phone sits in her left hand in the mirror.
- [ ] After the slump she is on the floor and the phone lies face up beside the bath.
- [ ] The black glass shows her face and the bath, with nothing outside the rounded screen.
- [ ] No regression: the droop still follows the typed fraction; the title card appears.

## GDD Update Required?

Yes:
- `design/gdd/game-concept.md`, MVP Definition item 1: "the mother types the message"
  → "the message types itself".
- The owner's vault note `narrative/Act I - The Inciting Incident.md` says the player
  types; it is outside this repo and is the owner's to update.
