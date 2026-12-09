# Game Concept: Last Seen Well

*Created: 2026-11-08*
*Status: Draft*

> **Source design.** The detailed design lives outside this repo, in the owner's
> vault at `~/Documents/SUTD/WorldBuilding/gameplan/` (hub: `Project Resonance.md`;
> rules: `Canon.md`; treatment: `Story.md`; original GDD: `source/Resonance GDD v0.md`).
> This document condenses it for the studio pipeline. Where the two disagree, the
> vault's `Canon.md` wins until a GDD here supersedes it.

---

## Elevator Pitch

> It's a cinematic narrative where you play three people through one month and one
> storm night: an Echo who wants to live, a paramedic keeping her dead mother's
> copy alive, and the scientist ordered to delete them all. Every choice you make
> as one of them rewrites what the others can do.

---

## Core Identity

| Aspect | Detail |
| ---- | ---- |
| **Genre** | Interactive narrative / cinematic adventure (multi-POV, branching) |
| **Platform** | PC (Steam / Epic) |
| **Target Audience** | Story-driven narrative players (see Target Player Profile) |
| **Player Count** | Single-player |
| **Session Length** | 30–60 min (one chapter) |
| **Monetization** | Premium (assumed; not yet decided) |
| **Estimated Scope** | Large (36–48 months, solo) |
| **Comparable Titles** | *Detroit: Become Human*, *Before Your Eyes*, *Papers, Please* |

---

## Core Fantasy

You hold three lives that keep colliding, and you are the reason they collide. A
copy of a dead man wants to live past the version his husband ordered. A daughter
keeps her mother's Echo alive and keeps the secret of the night her mother died.
The man who built the system finds out what he has been deleting. The promise is
not power: it is being the only one who sees all three sides of a grief, and
having to choose anyway.

---

## Unique Hook

**Like *Detroit: Become Human*, and also every choice you make as one person shows
up in another person's home as an object changing state, not on a flowchart.**
One mug instead of two after a purge. A door lamp gone red after a loud heist.
The machines here do not break from orders; they drift from the dead person the
family described, and the system punishes them for it. The question is not
whether machines deserve freedom, but who owns a grief.

---

## Player Experience Analysis (MDA Framework)

### Target Aesthetics (What the player FEELS)

| Aesthetic | Priority | How We Deliver It |
| ---- | ---- | ---- |
| **Narrative** (drama, story arc) | 1 | Three intersecting arcs over 30 days, one climax on the clock, five endings |
| **Fantasy** (make-believe, role-playing) | 2 | Inhabiting three opposed people; the player is each of them in turn |
| **Discovery** (exploration, secrets) | 3 | Finding what each Echo learned that its records never held; hidden crossings between chapters |
| **Sensation** (sensory pleasure) | 4 | MetaHuman faces in close-up, practical light, reflections (see Visual Identity Anchor) |
| **Expression** (self-expression, creativity) | 5 | Typed drafts and choices in the player's own phrasing, within authored bounds |
| **Challenge** (obstacle course, mastery) | N/A | Deliberately absent: the difficulty is moral, not mechanical |
| **Fellowship** (social connection) | N/A | Single-player |
| **Submission** (relaxation, comfort zone) | N/A | Not a comfort game |

### Key Dynamics (Emergent player behaviors)

- Players will notice objects in one character's home changing after another character's chapter, and start asking "what did I do?" before the game tells them.
- Players will hesitate before *Keep* or *Calibrate*, because neither is correct.
- Players will replay to see a choice from the other side, not to get a "better" ending.
- Players will read the Echoes' tells (habits the records never had) as evidence of personhood, because no meter tells them.

### Core Mechanics (Systems we build)

1. **The Synergy Mechanic.** Rules A–C: one character's actions change the paths, dialogue and security in the next character's chapter (vault: `mechanics/The Synergy Mechanic.md`).
2. **The Symbiosis Tracker.** The chapter-select map, showing each crossing as an object changing state, never as a bar (vault: `mechanics/Symbiosis Tracker.md`).
3. **Resonance Triggers.** *Keep* or *Calibrate* on Aegis's own prompts; *Calibrate* deletes the fragment from the live lattice (vault: `mechanics/Resonance Triggers.md`).
4. **Hidden metrics in bands.** Public Threat Level (Julian), Financial and Mental Stability (Rhea), Corporate Defiance (Vance) and the Echoes' Resonance Score, fixed in broad bands at 20:00 on Day 29; they decide which options exist on Return Night, never which ending plays.
5. **Small-hands interactions.** Typing (the 21:52 message, the nightly draft), the stamp's press-and-hold, counting a pulse, pouring a mug: the game's verbs.

---

## Player Motivation Profile

### Primary Psychological Needs Served

| Need | How This Game Satisfies It | Strength |
| ---- | ---- | ---- |
| **Autonomy** (freedom, meaningful choice) | Three keystones the player can name (*The Badge*, *Clean Hands*, *The Door*), ten flags, up to nine acted choices on Return Night | Core |
| **Competence** (mastery, skill growth) | Understanding, not skill: reading tells, tracing a consequence back to its cause | Minimal (by design) |
| **Relatedness** (connection, belonging) | Maya, Leo, the second mug; the player's choices land on people they know | Core |

### Player Type Appeal (Bartle Taxonomy)

- [x] **Explorers** (discovery, understanding systems, finding secrets) — How: hidden crossings between chapters, Echo tells, what Maya learned from black glass
- [x] **Achievers** (goal completion, collection, progression) — How: secondary; replaying for all five endings and every crossing
- [ ] **Socializers** (relationships, cooperation, community) — How: not served (single-player); community discussion of endings is a side effect, not a design goal
- [ ] **Killers/Competitors** (domination, PvP, leaderboards) — How: not served

### Flow State Design

- **Onboarding curve**: The prologue teaches the only rule by doing it: any key types the next letter. Nothing else is explained; each later verb is taught in the scene that needs it.
- **Difficulty scaling**: None. Pressure rises through the clock (Julian's last dose; Return Night) and through what each choice costs, not through difficulty.
- **Feedback clarity**: Consequences appear as objects in the Symbiosis Tracker and as changed dialogue in the next chapter, within one rotation.
- **Recovery from failure**: There is no fail state to retry. Choices stand; the player replays a chapter or the game to see another path.

---

## Core Loop

### Moment-to-Moment (30 seconds)

Look closely and act with your hands: type a draft and hold backspace, stamp a clip,
count a pulse, answer Maya, choose a line (sometimes on a timer). It satisfies
because every action is small, physical and about someone, and the feedback is a
face, a reflection or a mug, never a number.

### Short-Term (5-15 minutes)

One scene, one decision. Explore a space in third person, examine what tells you
who someone is, then choose. A Resonance Trigger is the sharpest form. The pull
to continue is "what did that just do to her?"

### Session-Level (30-120 minutes)

One chapter as one POV, ending on a hand-off. The chapter-select map shows objects
changing state in the other characters' homes. Natural stop: the end of a chapter.
Reason to return: seeing your choice land in someone else's chapter.

### Long-Term Progression

Thirty in-world days build toward Return Night (Day 29): up to nine acted choices
on the clock, then one of five endings. The player works toward the night with
the options their bands allow. The game is done when Rhea's phone shows its last
message, or nothing.

### Retention Hooks

- **Curiosity**: What the other POV did with your choice; what Maya knows; what the mother's message would have said.
- **Investment**: Three people the player has been, and one Echo the player has kept or calibrated.
- **Social**: Comparing endings and crossings with other players (side effect, not designed for).
- **Mastery**: Not a hook by design; replay is for understanding, not skill.

---

## Game Pillars

### Pillar 1: Intertwined Fates

A choice made as one character must show up in another's chapter, visibly, within
one rotation.

*Design test*: If we're debating a choice that only affects its own chapter, this
pillar says we cut it or connect it to someone else.

### Pillar 2: High-Stakes Moral Grayness

Every option costs someone the player cares about, and Aegis has a real argument.

*Design test*: If one option is clearly right, this pillar says we make the other
hurt less or the right one cost more.

### Pillar 3: Meaningful Player Agency

By the end, the player knows which choices brought them there.

*Design test*: If we're debating a hidden consequence or a traceable one, this
pillar says we choose traceable, shown through objects, not meters.

### Pillar 4: Small Hands

The game speaks through small physical actions on intimate things: phones, mugs,
stamps, pulses.

*Design test*: If we're debating a cutscene or a slower interactive beat, this
pillar says we choose the interactive beat.

> Pillars 3 and 4 pull against each other on purpose: traceable consequences want
> clarity, small hands want restraint.

### Anti-Pillars (What This Game Is NOT)

- **NOT a flowchart**: No on-screen branch map. It would turn Intertwined Fates into bookkeeping.
- **NOT a meter game**: No visible PTL, FMS, CD or Fidelity bars. They would turn moral grayness into optimisation.
- **NOT an uprising story**: Nobody marches or wins rights. That is *Detroit*'s question, not ours (who owns a grief).
- **NOT a skill challenge**: No fail-and-retry action. It would break Small Hands and turn the night into a test.
- **NOT a ranked ending**: Endings are never named or graded on screen.

---

## Visual Identity Anchor: Black Glass

*Proposed in /brainstorm (art-director gate skipped in lean review mode); seeds `/art-bible`.*

**Visual rule**: Each scene is lit by one practical source, and the truth is seen in a reflection.

- **Practical light only.** Phones, fluorescent strips, a windscreen, a hawker centre's tubes.
  *Design test*: if a light has no source in the room, cut it.
- **Reflections carry the reveal.** The bathroom mirror, the phone's black glass, the night windscreen.
  *Design test*: show the face in a reflection before showing it directly.
- **Close and unflattering on faces.** MetaHuman close-ups, no beauty lighting.
  *Design test*: frame tighter rather than wider.

**Colour philosophy**: Cold green-white interiors against warm skin; phone and
terminal screens are the only saturated colour in the frame.

---

## Inspiration and References

| Reference | What We Take From It | What We Do Differently | Why It Matters |
| ---- | ---- | ---- | ---- |
| *Detroit: Become Human* | Three playable POVs whose stories intersect; Detroit-style pacing (explore, examine, dialogue choices, some timed) | No flowchart; machines drift from a dead person's memory rather than break from orders; no uprising | Validates the audience for intersecting-POV android narrative |
| *Papers, Please* | The stamp as complicity: a bureaucratic verb with human cost | The stamp feeds another POV's chapter (Julian stamps, Vance approves) | Validates that a mundane verb can carry moral weight |
| *Before Your Eyes* | Intimate, bodily interaction carrying grief | Typing and holding rather than blinking; the unfinished message as the spine | Validates Small Hands as an emotional mechanic |
| *Her Story* | Story assembled from records and clips | Records are the family's version of the dead, and the gap is the point | Validates evidence-reading as play |

**Non-game inspirations**: The course readings the vault's `world/Themes.md` runs
the concept against: Dunne and Raby (calibrated misfit), Benjamin (aura and
aestheticised politics), Peters (the clock as power), Nardi (the rules are the
world), Curtis (the leaderless network), and *A Dark Room* as procedural rhetoric.

---

## Target Player Profile

| Attribute | Detail |
| ---- | ---- |
| **Age range** | 18-35 (assumed) |
| **Gaming experience** | Mid-core |
| **Time availability** | 30-60 minute evening sessions; a chapter per sitting |
| **Platform preference** | PC (Steam / Epic) |
| **Current games they play** | *Detroit: Become Human*, *Life is Strange*, *Before Your Eyes* |
| **What they're looking for** | A narrative where their choices visibly matter to other people, about grief rather than action |
| **What would turn them away** | Visible meters and ranked endings; action-heavy failure states; melodrama |

---

## Technical Considerations

| Consideration | Assessment |
| ---- | ---- |
| **Recommended Engine** | Unreal Engine 5.8 (decided; configured by `/setup-engine`): MetaHuman faces in close-up, Sequencer, Lumen |
| **Key Technical Challenges** | MetaHuman cost (cloud rig and textures per character; 8 GB VRAM on the dev GPU); facial performance without capture; mirror reflections of skinned meshes; branching state across 22 chapters |
| **Art Style** | 3D realistic |
| **Art Pipeline Complexity** | High (custom 3D, MetaHumans) |
| **Audio Needs** | Moderate, voice-heavy (spoken dialogue for 6-8 characters) |
| **Networking** | None |
| **Content Volume** | 22 chapters and a prologue (~7 hours); 6-8 MetaHumans; ~15 locations; 5 endings |
| **Procedural Systems** | None |

---

## Risks and Open Questions

### Design Risks

- Hidden metrics may make players feel no agency (Pillar 3 vs the anti-meter rule). The Symbiosis Tracker's objects have to carry it.
- Rotating POVs may feel like whiplash, or make players resent leaving a character mid-scene.
- The subject (a parent's death, a stroke) can tip into melodrama without restraint.

### Technical Risks

- MetaHuman pipeline cost: each character needs a cloud rig and textures; the editor already hit memory limits on a 31 GB machine.
- Facial performance: the prologue's droop is hand-keyed on the face control rig; 7 hours of performance cannot be.
- Mirror and phone-glass reflections of skinned meshes depend on planar reflection or scene capture, not Lumen.
- Branching state across 22 chapters (flags, bands, ten keystone flags) needs a save model designed early.

### Market Risks

- Constant comparison with *Detroit: Become Human*.
- Narrative adventure is a niche; a first game has no audience to launch to.

### Scope Risks

- Seven hours of authored MetaHuman scenes is far beyond one developer.
- Voice acting for 6-8 characters has no budget or plan yet.

### Open Questions

- Do players feel agency when the metrics are hidden? Answer with the MVP playtest: can players say what caused the one mug?
- What is the facial performance pipeline? Evaluate MetaHuman Animator (installed with the engine) with a phone or webcam before Act I.
- How is branching state saved and loaded? Answer in `/create-architecture` with an ADR.
- The vault's `Open Questions.md` lists the story-level decisions still pending.

---

## MVP Definition

**Core hypothesis**: A choice made as one character, landing visibly in another
character's home, makes players feel "my last chapter did this to them."

**Required for MVP**:
1. **Prologue "21:52"**: the message types itself; the droop; she slumps; the black glass; the title card (see `design/quick-specs/prologue-stroke-sequence-2026-11-08.md`).
2. **Julian, the Night Desk**: one shift stamping clips CONSISTENT or INCONSISTENT.
3. **Vance, 08:14**: approve the batch the stamps built.
4. **Rhea, 07:40**: the kitchen, two mugs or one.
5. **Symbiosis Tracker (minimal)**: the chapter-select map shows the mug change state.

**Explicitly NOT in MVP** (defer to later):
- Return Night, the climax chain and the endings selector
- The metric bands (PTL, FMS, CD, RS) beyond one flag
- Resonance Triggers beyond a single one
- Voice acting, exteriors of Jacinto, and more MetaHumans than the four scenes need

### Scope Tiers (if budget/time shrinks)

| Tier | Content | Features | Timeline |
| ---- | ---- | ---- | ---- |
| **MVP** | Prologue + Night Desk + 08:14 + 07:40 kitchen | One crossing, minimal tracker | 3-4 months |
| **Vertical Slice** | Act I complete (Days 1-3, prologue and Chapters 1-5) | Synergy Rules A-C, tracker, one Resonance Trigger | 9-12 months |
| **Alpha** | All 22 chapters, placeholder art and audio | All systems, metrics in bands, selector, rough | 24-30 months |
| **Full Vision** | Complete content, five endings | All features, polished, voiced | 36-48 months |

---

## Next Steps

- [x] Fill in CLAUDE.md technology stack based on engine choice (`/setup-engine`)
- [ ] `/art-bible`: visual identity from the Black Glass anchor (standard: needed once visual-asset stories exist)
- [ ] `/design-review design/gdd/game-concept.md`: check the concept is complete
- [ ] `creative-director` agent: refine the pillars
- [ ] `/map-systems`: decompose into systems and their dependencies
- [ ] `/design-system [system]`: one GDD per system, retrofitting from the vault notes
- [ ] `/create-architecture`, then `/architecture-decision` per required ADR
- [ ] `/architecture-review`, then `/gate-check`
