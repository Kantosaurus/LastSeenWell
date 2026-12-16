import Image, { type StaticImageData } from "next/image";
import type { CSSProperties, ReactNode } from "react";

import prologue from "@/assets/g_02_halfway.jpg";
import pro_mistap from "@/assets/screens/01.jpg";
import pro_floor from "@/assets/screens/02.jpg";
import ch04_12 from "@/assets/screens/04.jpg";
import ch01_00 from "@/assets/lives/ch01_00_card.jpg";
import ch03_19 from "@/assets/lives/ch03_19_choice.jpg";
import ch04_01 from "@/assets/lives/ch04_01_use.jpg";
import ch04_05 from "@/assets/lives/ch04_05_choice.jpg";
import pro_open from "@/assets/story/pro_open.jpg";
import ch01_04 from "@/assets/story/ch01_04.jpg";
import ch01_05 from "@/assets/story/ch01_05.jpg";
import ch03_02 from "@/assets/story/ch03_02.jpg";
import ch03_07 from "@/assets/story/ch03_07.jpg";
import ch03_16 from "@/assets/story/ch03_16.jpg";
import ch03_22 from "@/assets/story/ch03_22.jpg";
import ch04_02 from "@/assets/story/ch04_02.jpg";
import ch22_02 from "@/assets/story/ch22_02.jpg";
import n07_pantry_hum from "@/assets/story/n07_pantry_hum.jpg";
import ch08_05_kiosk from "@/assets/story/ch08_05_kiosk.jpg";
import ch09b_12_lanyard from "@/assets/story/ch09b_12_lanyard.jpg";
import ch13_16_doit from "@/assets/story/ch13_16_doit.jpg";
import ch12_01_badge from "@/assets/story/ch12_01_badge.jpg";
import ch12_10_keyroom from "@/assets/story/ch12_10_keyroom.jpg";
import vo_storm_radio from "@/assets/story/vo_storm_radio.jpg";
import ch16_15_bench from "@/assets/story/ch16_15_bench.jpg";
import ch20_10_burner from "@/assets/story/ch20_10_burner.jpg";
import ch21_12_form from "@/assets/story/ch21_12_form.jpg";
import ch21_05_prepared from "@/assets/story/ch21_05_prepared.jpg";
import ch21_04_b1 from "@/assets/story/ch21_04_b1.jpg";
import ch13_03_door from "@/assets/story/ch13_03_door.jpg";
import ch15_17_keel from "@/assets/story/ch15_17_keel.jpg";
import ch22r_08_phone from "@/assets/story/ch22r_08_phone.jpg";
import ch12_13_rig from "@/assets/story/ch12_13_rig.jpg";
import ch22r_07_mug from "@/assets/story/ch22r_07_mug.jpg";
import ch21_19_door from "@/assets/story/ch21_19_door.jpg";
import ch21_23_core from "@/assets/story/ch21_23_core.jpg";
import ch21_22_sit from "@/assets/story/ch21_22_sit.jpg";
import ch14_07_notice from "@/assets/story/ch14_07_notice.jpg";
import ch05_15_wall from "@/assets/story/ch05_15_wall.jpg";
import ch10b_14_dryrun from "@/assets/story/ch10b_14_dryrun.jpg";
import ch22t_09_drawer from "@/assets/story/ch22t_09_drawer.jpg";
import ch08_07_agnes from "@/assets/story/ch08_07_agnes.jpg";
import ch22t_08_phone from "@/assets/story/ch22t_08_phone.jpg";
import ch21_02_car from "@/assets/story/ch21_02_car.jpg";
import ch17_06_mediation from "@/assets/story/ch17_06_mediation.jpg";
import ch15_13_choice from "@/assets/story/ch15_13_choice.jpg";
import ch21_11_clinic from "@/assets/story/ch21_11_clinic.jpg";
import ch22_09_phone from "@/assets/story/ch22_09_phone.jpg";
import vo_bath_rhea from "@/assets/story/vo_bath_rhea.jpg";
import ch18_10_down from "@/assets/story/ch18_10_down.jpg";
import ch16_13_agnes from "@/assets/story/ch16_13_agnes.jpg";
import ch18_10_maya from "@/assets/story/ch18_10_maya.jpg";
import ch14_12_booked from "@/assets/story/ch14_12_booked.jpg";
import ch21_17_kessler from "@/assets/story/ch21_17_kessler.jpg";
import ch06_16_claire from "@/assets/story/ch06_16_claire.jpg";
import { inline, load } from "./md";

/*
  Part 03, The story: Details variation "reference-gkc" (details-variations/story-gkc-spyker), GKC Architecture &
  Design's About-page timeline (gkc.ca/en/about-us) rebuilt with the story. Full width, so it sits outside the contents
  sidebar's grid. Each moment is a full-screen tile of scattered stills and a short text block; on wide screens one
  sticky layer holds every tile's numeral, and scroll turns its characters over. The three spoiler rows each hold a
  timeline of their own: the acts, the endings (after an opening group tile) and the people.
  world.css lays it out (.gkc); motion.tsx moves it (story()). Every paragraph of story.md is here, unedited: the view's
  mkstory.py rules (which paragraph is a moment, act, ending or person; each stamp is the paragraph's own first time or
  day) and its still table are ported below, so the page reads story.md at build time as the view's content.js did.
*/

/* The view's stills by its own file names (mkstory.py, the X table). Those the site already had are the same pictures
   under their site names; the rest were copied into src/assets/story/.
   The spoiler rows' stills are frames from the game's own captures, so the rows are full without repeating a picture:
   none appears twice in Part 03 or anywhere else on the site, and each shows something its own paragraph tells. The
   file names say where each came from: the trailer's clips (Saved/Trailer/clips, cut to 1600x900) for n07_, vo_ and
   ch05_15, ch08_07, ch12_10, ch18_10, ch21_04, ch21_12, ch21_19 and ch22_09; ch20_10 from Saved/WebShots (4K);
   ch08_05 and ch21_05 from the aaa-polish run; ch22t_ from the one run that reached the Tragic Ending
   (realworld/2026-11-09/full3_last), whose cast were still mannequins, so those two keep only the phone; the rest
   from the dressed-cast run, production/qa/evidence/cast/2026-12-09/perf (1280x720, white-box sets). ch22r_ are that
   run's Radical Uprising. ch21_17_kessler keeps only the frame's left 40%, clear of its subtitle. */
const PIC = {
  pro_open, pro_mistap, pro_floor, ch01_00, ch01_04, ch01_05, ch03_02, ch03_07, ch03_19, ch04_05, ch04_12, ch04_01,
  ch03_22, ch03_16, ch04_02, n07_pantry_hum, ch08_05_kiosk, ch09b_12_lanyard, ch13_16_doit, ch12_01_badge,
  ch12_10_keyroom, vo_storm_radio, ch16_15_bench, ch20_10_burner, ch21_12_form, ch21_05_prepared, ch21_04_b1,
  ch22_02, ch13_03_door, ch15_17_keel, ch22r_08_phone, ch12_13_rig, ch22r_07_mug, ch21_19_door, ch21_23_core,
  ch21_22_sit, ch14_07_notice, ch05_15_wall, ch10b_14_dryrun, ch22t_09_drawer, ch08_07_agnes, ch22t_08_phone,
  ch21_02_car, ch17_06_mediation, ch15_13_choice, ch21_11_clinic, ch22_09_phone,
  vo_bath_rhea, ch18_10_down, ch16_13_agnes, ch18_10_maya, ch14_12_booked, ch21_17_kessler, ch06_16_claire,
} satisfies Record<string, StaticImageData>;
type Still = [keyof typeof PIC, string]; // a still and its alt text

// The four opening paragraphs, each a moment (mkstory.py's WHEN, STAMP and STILLS). "when" is the paragraph's own
// opening words and "stamp" its time; both are checked against story.md below, as mkstory.py asserts them.
const MOMENTS: { when: string; stamp: string; stills: Still[] }[] = [
  { when: "The prologue", stamp: "21:52", stills: [
    ["pro_open", "Rhea’s mother in the bathroom mirror, holding her phone out in both hands"],
    ["pro_mistap", "Her face in the mirror, one side slipping, the phone still lit"],
    ["pro_floor", "The phone on the bathroom floor beside her hand"]] },
  { when: "Day 1", stamp: "Day 1", stills: [
    ["ch01_00", "Julian at the piano in Leo’s flat, Leo standing beside him"],
    ["ch01_04", "Leo at the door of the flat, his back to the room"],
    ["ch01_05", "Leo in his mustard sweater, by a framed print"]] },
  { when: "Day 2, 22:00", stamp: "22:00", stills: [
    ["ch03_02", "Rhea in the ambulance cab at night, the dashboard screen lit"],
    ["ch03_07", "Irene Doyle on her kitchen floor, Rhea and Maya standing over her"],
    ["ch03_19", "Maya in the cab beside Rhea, the street dark through the windscreen"]] },
  { when: "Day 3, 08:14", stamp: "08:14", stills: [
    ["ch04_05", "Vance at a desk on the Floor, a monitor of rows in front of him"],
    ["ch04_12", "Vance on the Floor, rows of desks behind him"],
    ["ch04_01", "Vance in his flat before work, his back to the camera"]] },
];

// Each act's stills, keyed by the start of its name; an act takes the longest key it starts with ("Act III" over "Act I").
const ACT_STILLS: Record<string, Still[]> = {
  "Act I": [["ch03_22", "Rhea’s kitchen in the morning: Rhea at the table, Maya by the door"],
    ["ch03_16", "Maya in the cab at night, Rhea in the dark foreground"],
    ["ch04_02", "A laptop open on Vance’s desk, his shoulder dark at the edge of the frame"]],
  "Act II": [
    ["n07_pantry_hum", "The pantry at night, Julian by the counter, Vance turned to him: “What’s that you’re humming?”"],
    ["ch08_05_kiosk", "A kiosk at St Anne’s: “Advance Continuity Plan.”"],
    ["ch09b_12_lanyard", "Leo facing Julian in the flat: “You’re working for them?”"]],
  "The Tipping Point": [
    ["ch13_16_doit", "Vance in Rhea’s kitchen facing her, and her answers from “Do it.” to “Get out of my flat.”"],
    ["ch12_01_badge", "Vance in the pantry at night, his badge on the counter: “Lock up for me?”"],
    ["ch12_10_keyroom", "Julian in the key room among black cabinets"]],
  "Act III": [
    ["vo_storm_radio", "Leo in his kitchen as the radio gives a storm warning"],
    ["ch16_15_bench", "Julian, Vance and Agnes by a bench outside St Anne’s: “That was me.”"],
    ["ch20_10_burner", "Leo at the void-deck burner at night, Julian in the foreground"]],
  "Return Night": [
    ["ch21_12_form", "The clinic, Rhea between two men, and Maya’s form: “Persons present: Rhea (22:10)”"],
    ["ch21_05_prepared", "Julian alone in a bare room: “Your loved one will be taken through to be prepared.”"],
    ["ch21_04_b1", "Vance at the screens in control room B1, a file lit blue on the desk"]],
};
/* Each ending's own stills, keyed by its title. With the dressed cast only Radical Uprising (ch22r_) and the Golden
   Path (its gate; its other Day Thirty frames are elsewhere on the site) were played to Day Thirty, so the rest show
   the Return Night frames each ending turns on. The Compliant Reset has no capture at all: its stills are the Notice,
   the backups and the RESTORE slot it comes from. The Tragic Ending's one run had mannequins for a cast, so its phone
   and drawer are kept without them. */
const ENDINGS: Record<string, Still[]> = {
  "The Golden Path": [
    ["ch22_02", "Leo and Julian at a gate in the afternoon"],
    ["ch13_03_door", "Vance at Rhea’s door, seen past her shoulder"],
    ["ch15_17_keel", "Vance at his lab bench, the screen reading “KEEL · ready”"]],
  "Radical Uprising": [
    ["ch22r_08_phone", "Rhea in her kitchen, Maya’s text on her phone: “You can stop pouring it away.”"],
    ["ch12_13_rig", "A key-room cabinet and the choice for the relay: “Leave it” or “Pull it”"],
    ["ch22r_07_mug", "Rhea alone at her kitchen table"]],
  "The Melancholic Ending": [
    ["ch21_19_door", "Rhea with Maya on the clinic’s port, drones at the glass: “Hold the door”"],
    ["ch21_23_core", "Leo standing alone: “Core overload. Containment offline.”"],
    ["ch21_22_sit", "Julian standing in a warm-lit room, Leo beside him"]],
  "The Compliant Reset": [
    ["ch14_07_notice", "Vance at his console, and edits to the Notice: “Memories formed after onboarding will not be kept.”"],
    ["ch05_15_wall", "A wall of black backup cabinets: “mother · Jacinto · onboarding”"],
    ["ch10b_14_dryrun", "An empty lab bench: “Dry run · Slot 1 · RESTORE”"]],
  "The Tragic Ending": [
    ["ch22t_09_drawer", "An old phone lit on a cabinet: “Mum · 1 new message”"],
    ["ch08_07_agnes", "Agnes by the piano at St Anne’s"],
    ["ch22t_08_phone", "Rhea’s phone: her mother’s message, and under it “I read it at ten past ten.” Delivered"]],
};
// The endings' opening tile shows its intro's own beats: Rhea's confession to Claire, the choices made on Return Night
// and before it, and the phone an ending closes on with no name on screen (the Golden Path's).
const ENDING_STILLS: Still[] = [
  ["ch21_02_car", "The car at night, and Julian’s replies: “I wasn’t in the car.”, “He’d have forgiven you.”"],
  ["ch17_06_mediation", "Claire in the mediation room as Rhea says, “I read my mother’s last message at ten past ten”"],
  ["ch15_13_choice", "Vance on the dark Floor: “Five o’clock. An evening for Keel.”"],
  ["ch21_11_clinic", "Rhea alone in the clinic by the port"],
  ["ch22_09_phone", "Rhea’s phone: Maya’s “Home.”, read at 07:41"],
];
// One portrait per person in "where they end up".
const WHO: Record<string, Still> = {
  Rhea: ["vo_bath_rhea", "Rhea in her kitchen"],
  Julian: ["ch18_10_down", "Julian sitting on the floor of a concourse"],
  Vance: ["ch16_13_agnes", "Vance at St Anne’s, his mother Agnes beside him"],
  Maya: ["ch18_10_maya", "Maya kneeling by Julian on the concourse floor"],
  Leo: ["ch14_12_booked", "Leo in the flat: “We’re booked.”"],
  "Dana Kessler": ["ch21_17_kessler", "Dana Kessler in control room B1"],
  "Claire Doyle": ["ch06_16_claire", "Claire at the wake: “I thought it was the pan lid.”"],
};

// Where the subject sits across each 16:9 still, as object-position x for the square (56% of the width) and portrait
// (42%) crops; unlisted stills sit centred. The landscape slot is 8:5 and keeps nearly the whole frame. A crop with a
// subtitle keeps all of it or none (ch12_13_rig and the group's 0% squares keep the choices at the frame's left).
const X: Partial<Record<keyof typeof PIC, string>> = {
  pro_mistap: "23%", pro_floor: "33%", ch01_04: "50%", ch01_05: "36%", ch03_07: "15%", ch03_19: "67%", ch04_12: "50%",
  ch04_01: "41%", ch03_16: "68%", ch04_02: "75%", ch12_01_badge: "25%", ch12_10_keyroom: "85%", ch20_10_burner: "65%",
  ch21_04_b1: "60%", ch13_03_door: "70%", ch15_17_keel: "40%", ch12_13_rig: "0%", ch22r_07_mug: "35%",
  ch21_23_core: "60%", ch21_22_sit: "40%", ch21_02_car: "0%", ch15_13_choice: "0%", ch22_09_phone: "90%",
};
const PEOPLE_X: Record<string, string> = { Rhea: "100%", Vance: "65%", Maya: "60%", Leo: "60%", "Claire Doyle": "45%" };

const VARIANTS = ["-alpha", "-beta", "-gamma"]; // GKC rotates its tiles through these three photo layouts
// A slot's width is 1/8 (square, portrait) or 3/8 (landscape) of the grid from 1000px, twice that below. A 16:9 still
// covering a square is drawn 1.78 times the slot's width, a 3:4 portrait 2.37 times, an 8:5 landscape 1.11 times.
const SIZES = {
  square: "(min-width: 1000px) 22vw, 44vw",
  portrait: "(min-width: 1000px) 30vw, 60vw",
  landscape: "(min-width: 1000px) 42vw, 56vw",
};

type Tile = { n: string; title?: string; paras: ReactNode[]; pics: ReactNode[]; variant?: string };

const paras = (s: string) => s.split(/\n\s*\n/).map((p) => p.trim()).filter(Boolean);
/** The first clock time a paragraph names, else its first "Day N", verbatim (mkstory.py's first_stamp). */
const firstStamp = (p: string) => (p.match(/\b\d{2}:\d{2}\b/) ?? p.match(/\bDay \d+\b/))?.[0] ?? "";

/** GKC's lazy image: a wire frame (border and diagonal) until the photo is loaded and in view (motion.tsx marks both). */
function Picture({ size, still, x, extra }: { size: keyof typeof SIZES; still?: Still; x?: string; extra?: string }) {
  if (!still) return null;
  return (
    <li className={`c-tile-timeline_picture -${size}${extra ? ` ${extra}` : ""}`}>
      <div className="c-image -overlay -lazy-load" data-wire="">
        <div className="c-image_inner">
          <div className="c-image_anim">
            <Image className="c-image_img" src={PIC[still[0]]} alt={still[1]} placeholder="blur" fill sizes={SIZES[size]} style={x ? { objectPosition: `${x} 50%` } : undefined} />
          </div>
        </div>
      </div>
    </li>
  );
}

/** A tile's own stills in GKC's three slots: the first, usually the scene, in the wide landscape slot; then the square
    and the portrait. A tile with fewer stills leaves the rest of its slots empty. */
const slots = ([a, b, c]: Still[]) => [
  <Picture key="s" size="square" still={b} x={b && X[b[0]]} />,
  <Picture key="p" size="portrait" still={c} x={c && X[c[0]]} />,
  <Picture key="l" size="landscape" still={a} />,
];

/** One GKC timeline: the tiles in a list, then the shared layer of numerals. The tile's own numeral is plain text
    (shown on narrow screens and read by screen readers); the shared layer splits it into characters, each reading
    its own --progress-N, which motion.tsx sets. */
function Timeline({ tiles, heading }: { tiles: Tile[]; heading?: string }) {
  return (
    <section className={`c-timeline${heading ? " -headed" : ""}`}>
      {heading && (
        <div className="c-timeline_header">
          <h3 className="gkc-h3 c-timeline_heading">{heading}</h3>
        </div>
      )}
      <ul className="c-timeline_list">
        {tiles.map((t, i) => (
          <li key={i} className="c-timeline_item" data-timeline="item">
            <article className={`c-tile-timeline ${t.variant ?? VARIANTS[i % 3]}`}>
              <div className="c-tile-timeline_inner">
                <div className="c-tile-timeline_data">
                  <p className="c-tile-timeline_year">
                    <span>{t.n}</span>
                  </p>
                  <ul className="c-tile-timeline_gallery">{t.pics}</ul>
                </div>
                <div className="c-tile-timeline_content">
                  {t.title && <h4 className="c-tile-timeline_title">{t.title}</h4>}
                  <div className="c-tile-timeline_description">
                    {t.paras.map((p, k) => (
                      <p key={k}>{p}</p>
                    ))}
                  </div>
                </div>
              </div>
            </article>
          </li>
        ))}
      </ul>
      <div className="c-timeline_years" aria-hidden="true">
        <div className="c-timeline_year_wrapper">
          {tiles.map((t, i) => (
            <span key={i} className="c-timeline_year" data-timeline="year">
              <span>
                {[...t.n].map((c, k) => (
                  <span key={k} className="c-timeline_year_char" style={{ "--progress": `var(--progress-${k}, 0)` } as CSSProperties}>
                    {c}
                  </span>
                ))}
              </span>
            </span>
          ))}
        </div>
      </div>
    </section>
  );
}

export function Story() {
  const { intro, sections } = load("story");
  const [story, endings, people] = sections.map((s) => {
    const [lead, ...subs] = s.body.split(/^### /m);
    return {
      ...s,
      lead: paras(lead),
      items: subs.map((sub) => {
        const [title, ...body] = sub.split("\n");
        return { title: title.trim(), paras: paras(body.join("\n")) };
      }),
    };
  });

  // The moments: when is the title, the stamp takes the year's slot. GKC's bold subtitle has no counterpart here.
  const moments: Tile[] = paras(intro).map((p, i) => {
    const m = MOMENTS[i];
    if (!p.replace(/\*/g, "").startsWith(m.when) || !p.includes(m.stamp)) throw new Error(`story.md moment ${i} no longer opens "${m.when}" or names ${m.stamp}`);
    return { n: m.stamp, title: m.when, paras: [inline(p)], pics: slots(m.stills) };
  });

  // The acts carry the chronology on. Each act's numeral is its span ("Days 1 to 3"), so the title is its name: name
  // and span together are the act's full title.
  const acts: Tile[] = story.items.map((a) => {
    const [, name, span] = a.title.match(/^(.+?) \((Days? [\d ]+(?:to|and) \d+|Day \d+)\)$/) ?? [a.title, a.title, ""];
    const key = Object.keys(ACT_STILLS).filter((k) => name.startsWith(k)).sort((p, q) => q.length - p.length)[0];
    return { n: span, title: name, paras: a.paras.map(inline), pics: slots(ACT_STILLS[key] ?? []) };
  });

  /* The five endings are not a sequence, so they open on a tile of their own: the intro and its five stills, with no
     numeral. Then one tile per ending, its numeral the time on Return Night its paragraph turns on, and its own three
     stills. The opening tile takes alpha's three slots plus two that clear them. */
  const g = ENDING_STILLS;
  const endingTiles: Tile[] = [
    { n: "", paras: endings.lead.map(inline), variant: "-alpha -group", pics: [
      <Picture key="s" size="square" still={g[2]} x={X[g[2][0]]} />,
      <Picture key="p" size="portrait" still={g[4]} x={X[g[4][0]]} />,
      <Picture key="l" size="landscape" still={g[1]} />,
      <Picture key="l2" size="landscape" still={g[3]} extra="-second" />,
      <Picture key="s2" size="square" still={g[0]} x={X[g[0][0]]} extra="-second" />,
    ] },
    ...endings.items.map((e) => ({
      n: firstStamp(e.paras[0]), title: e.title, paras: e.paras.map(inline), pics: slots(ENDINGS[e.title] ?? []),
    })),
  ];

  // Where they end up: one bold-named paragraph per person; the name takes the numeral's slot behind their portrait.
  const peopleTiles: Tile[] = people.lead.map((p) => {
    const [, name, text] = p.match(/^\*\*(.+?)\.\*\*\s*([\s\S]*)$/)!;
    return { n: name, title: name, paras: [inline(text)], pics: [<Picture key="p" size="portrait" still={WHO[name]} x={PEOPLE_X[name]} />] };
  });

  // The site's spoiler rows: shut until the reader opens them, the label in ember. The ids are the old ones (md.tsx's
  // slug of the "Spoilers: …" heading), so links to them still land.
  const rows: [typeof story, Tile[]][] = [[story, acts], [endings, endingTiles], [people, peopleTiles]];

  return (
    <section id="story" className="gkc" aria-labelledby="gkc-h" data-progress-nav-anchor="">
      <header className="gkc-head">
        <p className="part-n">03</p>
        <h2 className="gkc-title" id="gkc-h">The story</h2>
        <figure className="gkc-fig">
          <Image src={prologue} alt="Rhea’s mother at the bathroom mirror, her phone open on a message to Rhea" placeholder="blur" sizes="(min-width: 720px) 680px, 100vw" />
          <figcaption>The prologue, 21:52.</figcaption>
        </figure>
      </header>
      <Timeline tiles={moments} heading="How it starts" />
      <p className="gkc-note">The rest tells the whole story, endings included. Each part opens only when you choose.</p>
      <div className="sps">
        {rows.map(([s, tiles]) => (
          <details key={s.id} className="sp" id={s.id}>
            <summary>
              <h3 className="gkc-h3 sp-t">{s.title.replace(/^Spoilers:\s*/, "")}</h3>
              <span className="sp-s">
                <span className="sp-show">Spoilers · Show</span>
                <span className="sp-hide">Hide</span>
              </span>
            </summary>
            <div className="sp-body">
              <Timeline tiles={tiles} />
            </div>
          </details>
        ))}
      </div>
    </section>
  );
}
