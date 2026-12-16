import Image, { type StaticImageData } from "next/image";
import type { CSSProperties } from "react";

import rhea from "@/assets/rhea.jpg";
import julian from "@/assets/julian.jpg";
import vance from "@/assets/vance.jpg";
import night from "@/assets/story/01.jpg";
import piano from "@/assets/lives/ch01_00_card.jpg";
import atWindow from "@/assets/lives/ch01_02_line.jpg";
import leo from "@/assets/lives/ch02_05_line.jpg";
import staircase from "@/assets/lives/ch03_05_use.jpg";
import stretcher from "@/assets/lives/ch03_10_line.jpg";
import cab from "@/assets/lives/ch03_19_choice.jpg";
import bookshelves from "@/assets/lives/ch04_01_use.jpg";
import office from "@/assets/lives/ch04_05_choice.jpg";
import { inline, load } from "./md";

/*
  Part 02, Three lives: Details variation "06 Collage, then stills" (details-variations/lives-ink-aust-orior/06),
  from INK Games and Michael Aust. Full width, so it sits outside the contents sidebar's grid.
  1. The collage, from INK Games: the kicker, the three names and the premise sentence that names their roles, with
     eight game stills round them.
  2. Michael Aust's split header once per lead (studio portrait, huge name, role and full text, the list of the three
     names), with that lead's stills drifting round the text; then the people around them.
  world.css lays it out (.lv); motion.tsx moves it, reading what it needs from the data-* on each still. The leads'
  paragraphs from lives.md and every paragraph of people.md are here, unedited; of lives.md's premise, which the
  page's heading shows whole, only the sentence naming the three roles. The view's studio portraits are the cast
  portraits already in src/assets (the same pictures), and its night still is the page's hero picture.
*/

type Slot = {
  position: number[];
  tabletPosition?: number[];
  deskPosition?: number[];
  size: number;
  tabletSize?: number;
  deskSize?: number;
  radius: number;
  speed: number;
};

// INK's eight slot presets, copied as they are (bb32 lines 1072-1142). position is the phone slot, tabletPosition
// and deskPosition the 768px and 1024px ones: [x, y, z] from the frame's centre in fractions of its width and
// height, y up. size is the width as a fraction of the frame's; a missing tablet value falls back to the phone one.
// The panels use the same slots for their stills' sizes, radii and speeds, but place them in their own free space.
const SLOTS: Slot[] = [
  { position: [0.1, 0.47, 0], tabletPosition: [0.4, 0.4, 0], deskPosition: [0.23, 0.4, 0],
    size: 0.25, tabletSize: 0.2, deskSize: 0.15, radius: 1, speed: 1.18 },
  { position: [0.35, 0.35, -0.5], tabletPosition: [0.1, 0.3, -0.5], deskPosition: [0.42, 0.15, -0.5],
    size: 0.2, tabletSize: 0.15, deskSize: 0.1, radius: 2, speed: 0.82 },
  { position: [0.42, -0.28, -0.3], tabletPosition: [0.45, -0.25, -0.3], deskPosition: [0.47, -0.15, -0.3],
    size: 0.24, tabletSize: 0.18, deskSize: 0.14, radius: 1.05, speed: 1 },
  { position: [-0.42, -0.4, 0], tabletPosition: [0.12, -0.4, 0], deskPosition: [0.3, -0.4, 0],
    size: 0.2, tabletSize: 0.19, deskSize: 0.15, radius: 1, speed: 1.2 },
  { position: [0.2, -0.48, 0], tabletPosition: [-0.3, -0.48, 0], deskPosition: [-0.22, -0.48, 0],
    size: 0.22, deskSize: 0.15, radius: 1, speed: 1.17 },
  { position: [-0.3, -0.3, -0.5], tabletPosition: [-0.3, -0.25, -0.5], deskPosition: [-0.42, -0.28, -0.5],
    size: 0.18, tabletSize: 0.14, deskSize: 0.1, radius: 2, speed: 0.8 },
  { position: [-0.2, 0.3, -0.3], tabletPosition: [-0.42, 0.25, -0.3], deskPosition: [-0.47, 0.15, -0.3],
    size: 0.24, tabletSize: 0.22, deskSize: 0.14, radius: 1.05, speed: 1.05 },
  { position: [-0.35, 0.42, 0], tabletPosition: [-0.15, 0.42, 0], deskPosition: [-0.25, 0.45, 0],
    size: 0.18, deskSize: 0.13, radius: 1.1, speed: 0.7 },
];

// The game's stills in INK's eight slots, the three leads round the text. INK's images are square, these are 16:9,
// so each is cropped square on its subject. They repeat the cast below, so they carry no alt text.
// 02 has the cab in slot 3 and the piano in slot 1. Here they trade places, so all three of Rhea's stills ride in the
// upper slots (0, 1, 6) and have scrolled off by the time her panel shows the same three below the collage; slot 3
// sits low, and the cab would otherwise be on screen twice across the join.
const COLLAGE: [StaticImageData, string][] = [
  [stretcher, "72%"], // Rhea: a patient on a stretcher
  [cab, "50%"], // Rhea: two women in a vehicle cab
  [bookshelves, "60%"], // Vance: in a room with bookshelves
  [piano, "62%"], // Julian: at a piano
  [night, "66%"], // Julian: outside at night
  [office, "18%"], // Vance: an office floor
  [staircase, "16%"], // Rhea: women by a staircase
  [leo, "84%"], // Julian: with Leo
];

// Each lead's portrait, role and alt text, as the view's content.js has them.
const CAST: Record<string, { img: StaticImageData; role: string; alt: string }> = {
  rhea: { img: rhea, role: "the paramedic", alt: "Rhea, the paramedic" },
  julian: { img: julian, role: "the Echo", alt: "Julian, the Echo" },
  vance: { img: vance, role: "the architect", alt: "Dr Ethan Vance, the architect" },
};
// Where each studio portrait sits in its column. The faces are in the upper third, clear of the names listed at the
// column's top; the stand-in Rhea's is left of centre, so a phone's narrow crop moves left to keep it.
const POS: Record<string, string> = { rhea: "35% 20%", julian: "50% 20%", vance: "50% 20%" };
// Each lead's stills: picture, the x position of its square crop (INK's 16:9 stills are cropped square on their
// subject; the crops INK used are kept), INK slot, zone ("a" above the text, "b" right of it), and where it rests in
// its share of the zone, across and down (0 to 1).
const LEAD_STILLS: Record<string, [StaticImageData, string, number, "a" | "b", number, number][]> = {
  rhea: [
    [stretcher, "72%", 0, "b", 0.3, 0.6], // a patient on a stretcher
    [staircase, "16%", 3, "b", 1, 1], // women by a staircase
    [cab, "50%", 1, "a", 0.55, 0.5], // two women in a vehicle cab
  ],
  julian: [
    [piano, "62%", 2, "b", 0.15, 0.7], // at the piano
    [leo, "84%", 4, "b", 1, 1], // with Leo
    [atWindow, "45%", 1, "a", 0.1, 0.15], // at a window
    [night, "66%", 7, "a", 0.85, 0.85], // outside at night
  ],
  vance: [
    [bookshelves, "60%", 0, "b", 1, 0.35], // a room with bookshelves
    [office, "18%", 6, "a", 0.3, 0.5], // an office floor
  ],
};

// A still is at most 0.25 × 0.8 of the screen's width on phones and 0.15 × 0.8 from 1024px.
const STILL_SIZES = "(min-width: 1024px) 12vw, 20vw";

/** A slot's phone, tablet and desk places as the CSS variables world.css reads; z from the desk depth, as INK's. */
function slotVars(s: Slot) {
  const tab = s.tabletPosition ?? s.position, desk = s.deskPosition ?? tab;
  const ts = s.tabletSize ?? s.size, ds = s.deskSize ?? ts;
  const vars = { x: s.position[0], y: s.position[1], s: s.size, tx: tab[0], ty: tab[1], ts, dx: desk[0], dy: desk[1], ds, r: s.radius };
  return { ...Object.fromEntries(Object.entries(vars).map(([k, v]) => [`--${k}`, String(v)])), "--z": String(Math.round((desk[2] + 1) * 6)) } as CSSProperties;
}

export function Lives() {
  const [premise, ...leads] = load("lives").sections;
  const cast = leads.map((s) => ({ ...s, ...CAST[s.id] }));
  const [a, b, c] = cast.map((l) => l.title);
  // The paragraph is the premise sentence that names the three roles. It repeats the page header's premise, as
  // INK's short paragraph restates the studio's pitch.
  const premiseLine = premise.body.split(/\n\s*\n/)[1].match(/[^.]*paramedic[^.]*\./)![0].trim();
  const people = load("people")
    .intro.split(/\n\s*\n/)
    .map((p) => p.match(/^\*\*(.+?)\.\*\* ([\s\S]*)$/))
    .filter((m) => m !== null);

  return (
    <section id="characters" className="lv" aria-labelledby="ink-h" data-progress-nav-anchor="">
      {/* The collage opens the part, as the title screen opens Jacinto. */}
      <header className="ink">
        <div className="ink-stage">
          <div className="ink-imgs" aria-hidden="true">
            {COLLAGE.map(([img, x], i) => (
              <div key={i} className="ink-img" style={slotVars(SLOTS[i])} data-speed={SLOTS[i].speed}>
                <Image src={img} alt="" placeholder="blur" fill sizes={STILL_SIZES} style={{ objectPosition: `${x} 50%` }} />
              </div>
            ))}
          </div>
          <div className="ink-col">
            <div className="ink-kick ink-rev">
              <span className="ink-sq" />
              <p className="ink-split">
                <span className="ink-n">02</span> Three lives
              </p>
            </div>
            {/* One text node per line, so SplitText measures the lines the <br>s make. */}
            <h2 className="ink-h ink-rev" id="ink-h">
              <span className="ink-skew ink-split">
                {`${a}, `}
                <br />
                {`${b} & `}
                <br />
                {`${c}.`}
              </span>
            </h2>
            <p className="ink-p ink-rev">
              <span className="ink-split">{premiseLine}</span>
            </p>
          </div>
        </div>
      </header>

      {/* One header per lead. The source's DOM order (name, then role and text) is kept: from 640px the column is
          flex column-reverse, so the name lands at the bottom. The stills' layer comes first, under everything. */}
      {cast.map((l) => (
        <section key={l.id} id={l.id} className="au" aria-labelledby={`${l.id}-name`}>
          <div className="au-stills" aria-hidden="true">
            {LEAD_STILLS[l.id].map(([img, x, slot, zone, fx, fy], i) => {
              const s = SLOTS[slot], ts = s.tabletSize ?? s.size;
              return (
                <div
                  key={i}
                  className="au-still"
                  style={{ "--r": String(s.radius) } as CSSProperties}
                  data-speed={s.speed}
                  data-size={`${s.size} ${ts} ${s.deskSize ?? ts}`}
                  data-zone={zone}
                  data-at={`${fx} ${fy}`}
                >
                  <Image src={img} alt="" placeholder="blur" fill sizes={STILL_SIZES} style={{ objectPosition: `${x} 50%` }} />
                </div>
              );
            })}
          </div>
          <div className="au-col">
            <h3 className="au-name" id={`${l.id}-name`}>
              <span className="au-name-in">{l.title}</span>
            </h3>
            <div className="au-intro">
              <p className="au-role">{l.role}</p>
              {l.body.split(/\n\s*\n/).map((p, i) => (
                <p key={i}>{inline(p)}</p>
              ))}
            </div>
          </div>
          <nav className="au-nav" aria-label="Three lives">
            <ul>
              {cast.map((o) => (
                <li key={o.id}>
                  <a href={`#${o.id}`} aria-current={o.id === l.id ? "true" : undefined}>
                    {o.title}
                  </a>
                </li>
              ))}
            </ul>
          </nav>
          <div className="au-pic">
            <div className="au-pic-ct">
              <Image src={l.img} alt={l.alt} placeholder="blur" fill sizes="(min-width: 640px) 52vw, 100vw" style={{ objectPosition: POS[l.id] }} />
            </div>
          </div>
          <div className="au-veil" aria-hidden="true" />
        </section>
      ))}

      <section className="au-people" aria-labelledby="people">
        <h3 className="t-big" id="people">The people around them</h3>
        <ul className="au-people-list">
          {people.map(([, name, text]) => (
            <li key={name}>
              <h4 className="t-mid">{name}</h4>
              <p>{inline(text)}</p>
            </li>
          ))}
        </ul>
      </section>
    </section>
  );
}
