# Systems Index: Last Seen Well

> **Status**: Draft
> **Created**: 2026-11-08
> **Last Updated**: 2026-11-08
> **Source Concept**: design/gdd/game-concept.md

---

## Overview

All 22 GDDs drafted 2026-11-08 (pending /design-review); open MAJOR decisions are listed in each GDD's Open Questions.

*Last Seen Well* is a third-person narrative adventure with no combat and no fail
state. Its mechanical scope is small verbs done with the hands, choices that cross
from one POV's chapter into the next, and a presentation built on faces and
reflections. The core loop is: look closely, act with your hands, choose, then see
the choice land in someone else's home. Every system serves one of the four
pillars: *Intertwined Fates*, *High-Stakes Moral Grayness*, *Meaningful Player
Agency* and *Small Hands*. Systems that would bring in meters, skill or combat are
excluded by the anti-pillars.

**Game State & Flags.** This is the single store for chapter flags, the ten
keystone flags and the four metric bands. Every system that remembers a choice
writes to it, and every system that reacts to one reads from it. It is the contract
that keeps Synergy, Chapter Flow, Resonance Triggers and the Bands from depending
on each other directly. It is a bottleneck with six dependents.

**Input.** This holds the Enhanced Input mappings for movement, look, interaction
and the small-hands verbs. It also has a mode switch that hands control to a
scripted sequence and swallows player input; the prologue's phone already does
this with Esc passed through. It has five dependents.

**Character Performance.** This covers MetaHuman faces and bodies: idle acting,
look-at, the prologue's droop, and hands posed for the verbs. It is the
highest-risk system, because the prologue's droop was hand-keyed on the face
control rig and seven hours of performance cannot be.

**Reflections & Black Glass.** This is the Visual Identity Anchor: the mirror and
the dark phone screen, both as scene captures. Planar reflection did not render
with Lumen reflections off. The prologue's mirror and glass capture already work
and are retrofitted into a GDD.

**Camera.** This is the third-person follow camera used while exploring. It also
handles the hand-over to and from the authored cameras of a scripted sequence (the
mirror shot, the floor shot). It depends on Input for look.

**Chapter & Scene Flow.** This loads one POV chapter, runs its beats in order, and
hands off to the next chapter or the title card. Flow from the prologue evening
into the stroke sequence is its first use. It is a bottleneck with seven
dependents.

**Exploration & Interaction.** This is walking in third person, noticing things,
and using them with context interactions: giving food, the kettle, the pet's bowl,
the bath taps. It reports "interaction done" as an event and keeps no state of its
own; Game State records what matters. The prologue evening uses it first.

**Small-Hands Interactions.** These are the game's verbs: typing (which plays
itself in the prologue), pressing and holding the stamp, counting a pulse and
pouring a mug. They serve Pillar 4, *Small Hands*: every action is small, physical
and about someone.

**Ambient NPC Behaviour.** This covers people and animals who share a space
without being in a conversation. The first are the homeless man at the bus stop
and the pet in the flat. They idle, look at the player, and react when helped. It
has no pathfinding beyond short walks.

**Scripted Sequences.** These are authored beats that take control away from the
player, driven by Sequencer and a director actor. The first is the stroke: the
self-typing message, the slump, the phone on the floor and the title card.
`PrologueDirector` and the quick spec `design/quick-specs/prologue-stroke-sequence-2026-11-08.md`
are retrofitted into its GDD.

**Dialogue & Choices.** This covers lines, choices and timed choices. It is in the
MVP so the four MVP scenes can carry spoken choices, such as answering Maya and
approving the batch at 08:14. The text is shown on screen until Voice exists.

**Synergy Mechanic.** Rules A–C: one POV's acts change the paths, dialogue and
security in the next POV's chapter (vault: `mechanics/The Synergy Mechanic.md`).
It carries the MVP's core hypothesis, that one crossing makes players feel "my
last chapter did this to them". This serves Pillar 1, *Intertwined Fates*.

**Save/Load.** This saves the flag store at chapter boundaries. It is not in the
MVP because the four MVP scenes play in one sitting. How branching state is saved
needs an ADR in `/create-architecture`.

**Resonance Triggers.** These are *Keep* or *Calibrate* on Aegis's own prompts;
*Calibrate* deletes the fragment from the live lattice (vault:
`mechanics/Resonance Triggers.md`). The Vertical Slice has one trigger. It serves
Pillar 2, *High-Stakes Moral Grayness*, because neither answer is correct.

**Hidden Metric Bands.** These are PTL, FMS, CD and RS, fixed in broad bands at
20:00 on Day 29. They decide which options exist on Return Night, never which
ending plays. They are in Alpha because the MVP uses one flag, not bands.

**Phone UI.** This is the diegetic phone: the 21:52 message, the nightly draft and
the black glass. The prologue's `SPhone` is its first build.

**Symbiosis Tracker.** This is the chapter-select map, where each crossing shows as
an object changing state and never as a bar (vault: `mechanics/Symbiosis Tracker.md`).
The MVP version shows the mug change. It is what keeps Pillar 3, *Meaningful
Player Agency*, alive while the metrics stay hidden.

**Menus & Settings.** These are the title, pause and settings screens.

**Audio.** This covers ambience, SFX and music per scene and per interaction.
Quiet is part of the prologue's tone, so it is designed with the scene, not added
afterwards.

**Subtitles.** This is on-screen text for spoken lines, with speaker names.

**Voice.** This is recorded voice for six to eight characters. There is no budget
or plan for it yet (concept: Scope Risks).

**Accessibility.** This covers alternatives to press-and-hold and timed choices,
text size and subtitle options, and the reduced motion the stroke sequence may
need.

---

## Systems Enumeration

| # | System Name | Category | Priority | Status | Design Doc | Depends On |
|---|-------------|----------|----------|--------|------------|------------|
| 1 | Game State & Flags (inferred) | Core | MVP | Designed | design/gdd/game-state-and-flags.md | — |
| 2 | Input (inferred) | Core | MVP | Designed | design/gdd/input.md | — |
| 3 | Character Performance (inferred) | Narrative | MVP | Designed | design/gdd/character-performance.md | — |
| 4 | Reflections & Black Glass (inferred) | Core | MVP | Designed | design/gdd/reflections-and-black-glass.md | Camera (soft), Character Performance (soft) |
| 5 | Camera (inferred) | Core | MVP | Designed | design/gdd/camera.md | Input |
| 6 | Chapter & Scene Flow (inferred) | Core | MVP | Designed | design/gdd/chapter-and-scene-flow.md | Game State & Flags, Input |
| 7 | Exploration & Interaction | Gameplay | MVP | Designed | design/gdd/exploration-and-interaction.md | Input, Camera, Game State & Flags, Chapter & Scene Flow, Character Performance (soft) |
| 8 | Small-Hands Interactions | Gameplay | MVP | Designed | design/gdd/small-hands-interactions.md | Input, Exploration & Interaction, Character Performance, Dialogue & Choices (soft), Game State & Flags (soft), Ambient NPC Behaviour (soft), Camera (soft) |
| 9 | Ambient NPC Behaviour (inferred) | Gameplay | MVP | Designed | design/gdd/ambient-npc-behaviour.md | Exploration & Interaction, Character Performance, Small-Hands Interactions, Chapter & Scene Flow, Game State & Flags (soft), Dialogue & Choices (soft), Scripted Sequences (soft) |
| 10 | Scripted Sequences (inferred) | Narrative | MVP | Designed | design/gdd/scripted-sequences.md | Input, Camera, Chapter & Scene Flow, Character Performance, Reflections & Black Glass, Exploration & Interaction (soft) |
| 11 | Dialogue & Choices (inferred) | Narrative | MVP | Designed | design/gdd/dialogue-and-choices.md | Game State & Flags, Chapter & Scene Flow, Character Performance, Input, Exploration & Interaction (soft), Scripted Sequences (soft), Ambient NPC Behaviour (soft), Camera (soft) |
| 12 | Synergy Mechanic | Gameplay | MVP | Designed | design/gdd/synergy-mechanic.md | Game State & Flags, Chapter & Scene Flow, Dialogue & Choices (soft), Small-Hands Interactions (soft), Exploration & Interaction (soft) |
| 13 | Save/Load (inferred) | Persistence | Vertical Slice | Designed | design/gdd/save-load.md | Game State & Flags, Chapter & Scene Flow |
| 14 | Resonance Triggers | Gameplay | Vertical Slice | Designed | design/gdd/resonance-triggers.md | Dialogue & Choices, Game State & Flags, Phone UI, Character Performance, Chapter & Scene Flow (soft), Audio (soft), Menus & Settings (soft) |
| 15 | Hidden Metric Bands | Progression | Alpha | Designed | design/gdd/hidden-metric-bands.md | Game State & Flags, Synergy Mechanic, Resonance Triggers (soft) |
| 16 | Phone UI | UI | MVP | Designed | design/gdd/phone-ui.md | Scripted Sequences, Small-Hands Interactions, Reflections & Black Glass, Chapter & Scene Flow (soft), Menus & Settings (soft), Input (soft) |
| 17 | Symbiosis Tracker | UI | MVP | Designed | design/gdd/symbiosis-tracker.md | Synergy Mechanic, Chapter & Scene Flow, Input, Menus & Settings (soft), Audio (soft), Accessibility (soft) |
| 18 | Menus & Settings (inferred) | UI | Vertical Slice | Designed | design/gdd/menus-and-settings.md | Input, Save/Load, Chapter & Scene Flow, Phone UI (soft) |
| 19 | Audio (inferred) | Audio | Vertical Slice | Designed | design/gdd/audio.md | Chapter & Scene Flow (soft), Exploration & Interaction (soft), Character Performance (soft), Camera (soft), Input (soft), Dialogue & Choices (soft), Scripted Sequences (soft), Small-Hands Interactions (soft), Phone UI (soft) |
| 20 | Subtitles (inferred) | UI | Vertical Slice | Designed | design/gdd/subtitles.md | Dialogue & Choices, Menus & Settings (soft), Camera (soft), Scripted Sequences (soft), Audio (soft), Phone UI (soft), Chapter & Scene Flow (soft) |
| 21 | Voice (inferred) | Audio | Full Vision | Designed | design/gdd/voice.md | Dialogue & Choices, Subtitles, Audio, Character Performance (soft), Menus & Settings (soft), Camera (soft), Scripted Sequences (soft) |
| 22 | Accessibility (inferred) | Meta | Alpha | Designed | design/gdd/accessibility.md | Input, Small-Hands Interactions, Menus & Settings, Subtitles, Dialogue & Choices, Resonance Triggers (soft), Camera (soft), Audio (soft), Exploration & Interaction (soft), Character Performance (soft), Chapter & Scene Flow (soft), Phone UI (soft), Symbiosis Tracker (soft), Scripted Sequences (soft) |
| 23 | Return Night (ending selector) | Narrative | Alpha | Not Started | — | Hidden Metric Bands, Game State & Flags, Chapter & Scene Flow, Dialogue & Choices, Synergy Mechanic, Resonance Triggers |

Depends On is taken from each GDD's upstream table (2026-11-08). An entry without "(soft)" is Hard.

---

## Categories

| Category | Description | Systems here |
|----------|-------------|--------------|
| **Core** | Foundation systems everything depends on | Game State & Flags, Input, Reflections & Black Glass, Camera, Chapter & Scene Flow |
| **Gameplay** | What the player does | Exploration & Interaction, Small-Hands Interactions, Ambient NPC Behaviour, Synergy Mechanic, Resonance Triggers |
| **Progression** | How the story's state accumulates | Hidden Metric Bands |
| **Persistence** | Save state and continuity | Save/Load |
| **UI** | Player-facing displays | Phone UI, Symbiosis Tracker, Menus & Settings, Subtitles |
| **Audio** | Sound | Audio, Voice |
| **Narrative** | Story delivery | Character Performance, Scripted Sequences, Dialogue & Choices |
| **Meta** | Outside the core loop | Accessibility |

There is no Economy category: the game has no currency, loot or crafting (anti-pillar).

---

## Priority Tiers

| Tier | Definition | Target Milestone | Design Urgency |
|------|------------|------------------|----------------|
| **MVP** | The prologue, Night Desk, 08:14 and 07:40 kitchen, one crossing, minimal tracker | First playable prototype (3-4 months) | Design FIRST |
| **Vertical Slice** | Act I complete (Days 1-3, prologue and Chapters 1-5), one Resonance Trigger | Vertical slice (9-12 months) | Design SECOND |
| **Alpha** | All 22 chapters rough, metrics in bands | Alpha (24-30 months) | Design THIRD |
| **Full Vision** | Complete content, five endings, voiced | Release (36-48 months) | Design as needed |

**Why MVP holds 14 systems.** The four MVP scenes need a playable POV (Input,
Camera, Exploration & Interaction), the verbs (Small-Hands Interactions), people
in the space (Character Performance, Ambient NPC Behaviour), spoken choices
(Dialogue & Choices), the prologue's set pieces (Scripted Sequences, Phone UI,
Reflections & Black Glass), and the crossing that tests the core hypothesis (Game
State & Flags, Chapter & Scene Flow, Synergy Mechanic, Symbiosis Tracker). Phone UI,
Scripted Sequences and Reflections & Black Glass already have prologue code.

> TD-SYSTEM-BOUNDARY, PR-SCOPE and CD-SYSTEMS were skipped: review mode is Lean.

---

## Dependency Map

Recomputed 2026-11-08 from the 22 GDDs' upstream tables. **Layers follow Hard
edges only:** a system sits one layer above its highest Hard upstream. Soft edges
do not order layers, because each GDD says what it does when a Soft upstream is
absent; they are what forms the cycles under Circular Dependencies.

### Layer 0: Foundation (no Hard upstream)

1. Game State & Flags: no upstream.
2. Input: no upstream.
3. Character Performance: no upstream.
4. Reflections & Black Glass: Soft only (Camera, Character Performance). Camera's GDD asks for a Hard edge wherever a mirror is visible in Explore; Reflections' GDD keeps it Soft (it reads the engine's final view).
5. Audio: Soft only (nine upstreams); a missing event means that sound does not play.

### Layer 1: Core

1. Camera: Input.
2. Chapter & Scene Flow: Game State & Flags, Input.

### Layer 2: Feature

1. Exploration & Interaction: Input, Camera, Game State & Flags, Chapter & Scene Flow.
2. Scripted Sequences: Input, Camera, Chapter & Scene Flow, Character Performance, Reflections & Black Glass.
3. Dialogue & Choices: Game State & Flags, Chapter & Scene Flow, Character Performance, Input.
4. Synergy Mechanic: Game State & Flags, Chapter & Scene Flow.
5. Save/Load: Game State & Flags, Chapter & Scene Flow.

### Layer 3

1. Small-Hands Interactions: Input, Exploration & Interaction, Character Performance.
2. Hidden Metric Bands: Game State & Flags, Synergy Mechanic.
3. Symbiosis Tracker: Synergy Mechanic, Chapter & Scene Flow, Input.
4. Menus & Settings: Input, Save/Load, Chapter & Scene Flow.
5. Subtitles: Dialogue & Choices.

### Layer 4

1. Ambient NPC Behaviour: Small-Hands Interactions, Exploration & Interaction, Character Performance, Chapter & Scene Flow.
2. Phone UI: Small-Hands Interactions, Scripted Sequences, Reflections & Black Glass.
3. Voice: Subtitles, Dialogue & Choices, Audio.
4. Accessibility: Small-Hands Interactions, Menus & Settings, Subtitles, Dialogue & Choices, Input.

### Layer 5

1. Resonance Triggers: Phone UI, Dialogue & Choices, Game State & Flags, Character Performance.

**Bottlenecks** (systems whose Depends On cell names them; 108 edges in all):

| System | Dependents | Hard | Soft |
|--------|-----------:|-----:|-----:|
| Chapter & Scene Flow | 13 | 8 | 5 |
| Input | 11 | 9 | 2 |
| Character Performance | 10 | 5 | 5 |
| Game State & Flags | 9 | 7 | 2 |
| Camera | 9 | 2 | 7 |
| Dialogue & Choices | 8 | 4 | 4 |
| Exploration & Interaction | 7 | 2 | 5 |
| Scripted Sequences | 7 | 1 | 6 |

A change to any of these ripples, so design them before their dependents. By Hard
dependents alone the order is Input (9), Chapter & Scene Flow (8), Game State &
Flags (7), Character Performance (5), Dialogue & Choices (4).

**Leaf nodes** (no system lists them upstream): Hidden Metric Bands and Voice.
Hidden Metric Bands' GDD (Open Question 4) says Dialogue & Choices and Chapter &
Scene Flow read it; neither of their upstream tables lists it yet. **Soft
dependents only:** Ambient NPC Behaviour, Resonance Triggers, Symbiosis Tracker and
Accessibility. Phone UI is no longer a leaf (Resonance Triggers → Phone UI is Hard).

---

## Recommended Design Order

| Order | System | Priority | Layer | Agent(s) | Est. Effort |
|-------|--------|----------|-------|----------|-------------|
| 1 | Input | MVP | Foundation | game-designer, ux-designer, gameplay-programmer | S |
| 2 | Camera | MVP | Core | game-designer, ux-designer, gameplay-programmer | S |
| 3 | Exploration & Interaction | MVP | Feature | game-designer, ux-designer, gameplay-programmer | M |
| 4 | Game State & Flags | MVP | Foundation | systems-designer, gameplay-programmer, engine-programmer | S |
| 5 | Chapter & Scene Flow | MVP | Core | systems-designer, gameplay-programmer | M |
| 6 | Character Performance | MVP | Foundation | game-designer, art-director, technical-artist | M |
| 7 | Reflections & Black Glass | MVP | Foundation | systems-designer, engine-programmer, technical-artist | S |
| 8 | Ambient NPC Behaviour | MVP | Feature | game-designer, ai-programmer | S |
| 9 | Small-Hands Interactions | MVP | Feature | game-designer, ux-designer, gameplay-programmer | M |
| 10 | Scripted Sequences | MVP | Feature | game-designer, narrative-director | M |
| 11 | Dialogue & Choices | MVP | Feature | game-designer, narrative-director, writer | M |
| 12 | Synergy Mechanic | MVP | Feature | game-designer, systems-designer, narrative-director | L |
| 13 | Phone UI | MVP | Presentation | game-designer, ux-designer, ui-programmer | S |
| 14 | Symbiosis Tracker | MVP | Presentation | game-designer, ux-designer, art-director | M |
| 15 | Save/Load | Vertical Slice | Feature | systems-designer, gameplay-programmer | S |
| 16 | Resonance Triggers | Vertical Slice | Feature | game-designer, narrative-director | M |
| 17 | Menus & Settings | Vertical Slice | Presentation | game-designer, ux-designer, ui-programmer | S |
| 18 | Audio | Vertical Slice | Presentation | game-designer, audio-director, sound-designer | M |
| 19 | Subtitles | Vertical Slice | Presentation | game-designer, ux-designer, accessibility-specialist | S |
| 20 | Hidden Metric Bands | Alpha | Feature | game-designer, systems-designer | M |
| 21 | Accessibility | Alpha | Polish | game-designer, accessibility-specialist, ux-designer | M |
| 22 | Voice | Full Vision | Presentation | game-designer, audio-director | M |

**Why this order.** Input, Camera and Exploration & Interaction come first because
the prologue evening, the next thing to build, needs exactly these three. Game State
& Flags and Chapter & Scene Flow follow, because the evening hands off into the
stroke sequence through them. Each system still comes after everything it
depends on.

---

## Circular Dependencies

- **No Hard cycle.** The Hard-edge graph is acyclic; the layers above are its order.
- **Four Soft cycles.** Each contains at least one Soft edge, so each side still works without the other:
  1. Small-Hands Interactions ↔ Ambient NPC Behaviour. Ambient → Small-Hands is Hard (the give, KettleOn, the feed fact); Small-Hands → Ambient is Soft (the man's reach, the pet at the bowl). Small-Hands is designed and built first.
  2. Dialogue & Choices ↔ Ambient NPC Behaviour (both Soft). Ambient may start Ambient conversations, but starts none in the MVP; Ambient reads speaker look-at and conversation end. With cycle 1 this also closes Small-Hands → Dialogue → Ambient → Small-Hands.
  3. Phone UI ↔ Menus & Settings (both Soft). Menus takes a chat-list still for the title backdrop (plain black without it); Phone UI's driver clock stops under the Menu overlay.
  4. Symbiosis Tracker ↔ Accessibility (both Soft, Alpha). The Tracker reads text scale, palette and list view; Accessibility asks the Tracker for them.
- **Still kept apart by Game State & Flags:** Synergy Mechanic and Chapter & Scene
  Flow; Resonance Triggers and Hidden Metric Bands (Bands reads Resonance Soft, and
  Resonance's GDD keeps no edge back).
- **Claimed only in a downstream table.** These are not edges until the reading GDD
  lists them upstream. Settle them in `/design-review`, because three would close
  Hard cycles:
  - Voice says Dialogue & Choices and Subtitles read it Hard (Voice ↔ Dialogue, Voice ↔ Subtitles);
  - Ambient says Exploration & Interaction relies on its keep-clear contract Hard (Exploration ↔ Ambient).
  - Soft claims: Dialogue & Choices, Chapter & Scene Flow, Phone UI and Resonance reading Hidden Metric Bands; Menus → Reflections (`MirrorResScale`); Audio → Ambient NPC; Character Performance and Accessibility → Voice; Phone UI → Dialogue (World surface).

---

## High-Risk Systems

| System | Risk Type | Risk Description | Mitigation |
|--------|-----------|-----------------|------------|
| Character Performance | Technical / Scope | Facial performance is hand-keyed on the control rig; 7 hours of it cannot be. Each MetaHuman also needs a cloud rig, textures, and VRAM on an 8 GB GPU. | Evaluate MetaHuman Animator with a phone or webcam before Act I. Cap the MetaHuman count per scene. |
| Synergy Mechanic | Design | Players may not trace a consequence back to its cause while the metrics are hidden (Pillar 3 vs the anti-meter rule). | MVP playtest question: "can players say what caused the one mug?" |
| Reflections & Black Glass | Technical | Scene captures cost GPU time on an 8 GB card. Planar reflection did not render with Lumen reflections off. | Keep scene captures, capture on demand rather than every frame (as the prologue's glass does), and profile in `/perf-profile`. |
| Game State & Flags / Save/Load | Technical | Branching state across 22 chapters (flags, bands, ten keystones). | Write an ADR in `/create-architecture` before the Vertical Slice. |
| Exploration & Interaction | Technical / Design | MetaHuman locomotion on the dev GPU. Interactions could become fetch quests (anti-pillar). | Prototype in the prologue evening first. Every interaction must be about someone. |

---

## Progress Tracker

| Metric | Count |
|--------|-------|
| Total systems identified | 23 |
| Design docs started | 22 |
| Design docs reviewed | 0 |
| Design docs approved | 0 |
| MVP systems designed | 14/14 |
| Vertical Slice systems designed | 5/5 |

---

## Next Steps

- [ ] Review and approve this systems enumeration
- [x] Design MVP-tier systems first (use `/design-system [system-name]`), starting with Input, Camera, then Exploration & Interaction (all 22 drafted 2026-11-08)
- [ ] Run `/design-review` on each completed GDD
- [ ] Settle the soft cycles and the downstream-only edges under Circular Dependencies (`/design-review`, then `/review-all-gdds`)
- [ ] Design Return Night (#23, Alpha; added 2026-11-08 by user decision): owns the ending selector that Hidden Metric Bands, Game State & Flags, Synergy Mechanic and Resonance Triggers name as unowned. Bands open options on Return Night; this system decides how the night plays out and which ending results.
- [ ] Run `/gate-check technical-setup` when MVP systems are designed
- [ ] Validate the highest-risk systems with `/vertical-slice` before committing to Production
