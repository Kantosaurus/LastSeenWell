import Image, { type StaticImageData } from "next/image";
import type { CSSProperties, ReactNode } from "react";

import pro_phone from "@/assets/insp/pro_phone.jpg";
import flo_approved from "@/assets/insp/flo_approved.jpg";
import n02_stamp from "@/assets/insp/n02_stamp.jpg";
import ch21_supply from "@/assets/insp/ch21_supply.jpg";
import ch11_tag from "@/assets/insp/ch11_tag.jpg";
import ch01_piano from "@/assets/insp/ch01_piano.jpg";
import ch01_notice from "@/assets/insp/ch01_notice.jpg";
import ch21_cradle from "@/assets/insp/ch21_cradle.jpg";
import e00_voiddeck from "@/assets/insp/e00_voiddeck.jpg";
import ch02_burner from "@/assets/insp/ch02_burner.jpg";
import ch20_getai from "@/assets/insp/ch20_getai.jpg";
import { SHOTS } from "../shots";
import { inline, load } from "./md";

/*
  Part 05, Inspiration: Details variation 05 "Reading room" (details-variations/insp-everwonder-champ/05), the calmest
  of its five combinations. Full width, after Part 04; its own index is its contents.
  - Please Call Me Champ (pleasecallmechamp.com/about, rebuilt in reference-champ.*): the services block (#ab-se) for
    every section. A small numbered index is pinned at the left beside large statements staggered in Champ's five-step
    pattern; a statement and its index entry light up once the statement's top passes the middle of the screen, and
    clicking an index entry scrolls its statement into place.
  - EverWonder Studio (everwonder.studio, rebuilt in reference-everwonder.*): a reading or a session shows only its
    heading until it is active, then opens the lines under it; and the readings sit over a clip layer that crossfades
    to the active reading's clip and turns the block dark while a clip shows.
  world.css lays it out (.ins); motion.tsx moves it (inspiration()). Every word of inspiration.md is here, unedited: the
  view's mkinsp.py rules are ported below, so the page reads the file at build time as the view's content.js did. Links
  out stay the site's LinkPreview (inline()). The clips are the home page's six (shots.ts), so their alt text is the
  gallery's. Not in the view: a few stills from the game under each of Other influences' four paragraphs, showing where
  each influence landed, and the line about the project page that the old Part 06 carried after its intro.
*/

type Still = { img: StaticImageData; alt: string; caption: string };

/* Other influences, by the title of the paragraph each set goes under. Stills from the game only, fresh files in
   src/assets/insp/ (frames of the trailer's clean clips, Saved/Trailer/clips, and of the QA captures in
   production/qa/evidence). Alts say only what is in the frame; captions give the line each answers, in the
   paragraph's own words. */
const STILLS: Record<string, Still[]> = {
  "Games.": [
    { img: pro_phone, caption: "The prologue is played as Rhea’s mother.",
      alt: "A phone held up in a dim bathroom at 21:52, a message to Rhea (work) sent: “face feels funny… don’t fuss… finish your shift, love, I’ll”" },
    { img: flo_approved, caption: "Aegis’s paperwork: the Approve-all screen.",
      alt: "Dr E. Vance’s Wednesday Fidelity review batch, rows 26 to 40 stamped APPROVED, with an Approve all (40) button" },
    { img: n02_stamp, caption: "The moral weight in a stamp.",
      alt: "The Night Desk at booth 14, clip 6 of 40, stamped INCONSISTENT in red over the family’s interview" },
    { img: ch21_supply, caption: "A company-owned body that needs a chemical stabiliser.",
      alt: "Julian and another man at a dispenser on a bare wall, its line in subtitles: “Unit 27: supply concluded.”" },
  ],
  "Fiction and film.": [
    { img: ch11_tag, caption: "The survivors write the ghost, and a source tag says who wrote each part.",
      alt: "An Aegis self-maintenance prompt over a corridor: a memory tagged [family interview: Rhea], with Keep and Calibrate below" },
    { img: ch01_piano, caption: "Echoes grow things that were in none of the survivors.",
      alt: "Julian at an upright piano in Leo’s flat, Leo standing beside him" },
  ],
  "Grief technology.": [
    { img: ch01_notice, caption: "Aegis turns the same wish into a monthly licence.",
      alt: "Julian in Leo’s kitchen as an Aegis Biotech notice reads: “Licensee notice. Unit status: flagged, pending review. Fidelity 28.”" },
    { img: ch21_cradle, caption: "A final hour with the Echo, sold as “a second goodbye”.",
      alt: "Julian seated in a round cradle lit amber, alone in a dark room" },
  ],
  "Jacinto and the Seventh Month.": [
    { img: e00_voiddeck, caption: "Rented flats over void decks, where wakes are held.",
      alt: "A woman and a man under a void deck at night, its pillars, a bench and a bin beyond" },
    { img: ch02_burner, caption: "A metal burner takes paper offerings.",
      alt: "Julian walking up to neighbours gathered round a metal burner between a void deck’s pillars" },
    { img: ch20_getai, caption: "Getai in estate car parks, with the front row left empty for the dead.",
      alt: "A getai in an estate car park at night: a singer on a pink stage over rows of red plastic chairs" },
  ],
};
// From 1024px a statement with stills is 41.3275vw wide (world.css's stagger), two stills to a row; a lone last still
// takes the row. Below that the statements run the page's width, two to a row from 640px, one below.
const SIZES = ["(min-width: 1024px) 20vw, (min-width: 640px) 46vw, 100vw", "(min-width: 1024px) 41vw, 100vw"];

/* ---------- mkinsp.py's rules ---------- */

const blocks = (s: string) => s.trim().split(/\n\s*\n/).map((b) => b.trim()).filter(Boolean);
/** "**Lead.** rest" → its title, in its own words and punctuation, and the rest. */
const lead = (b: string) => {
  const m = b.match(/^\*\*(.+?)\*\*\s*([\s\S]*)$/);
  if (!m) throw new Error(`inspiration.md: expected a "**Lead.**" paragraph, found "${b.slice(0, 60)}"`);
  return { title: m[1], text: m[2] };
};
// The head of a reading: author, the work (perhaps linked), anything after it, then the year in brackets.
const HEAD = /^\*\*(.+?), (\[(?:\*[^*]+\*|"[^"]+")\]\([^)\s]+\)|\*[^*]+\*|"[^"]+")(.*?)\(([^)]*?\d{4})\)\.\*\*$/;
// An index entry is itself a link, so the title it repeats loses its own link there; the statement keeps it.
const plain = (s: string) => s.replace(/\[([^\]]+)\]\([^)\s]+\)/g, "$1");
const LINK = /\[([^\]]+)\]\(([^)\s]+)\)/g;

function parse() {
  const { intro, sections } = load("inspiration");
  const body = (title: string) => {
    const s = sections.find((x) => x.title === title);
    if (!s) throw new Error(`inspiration.md has no "## ${title}"`);
    return s.body;
  };
  const readings = blocks(body("The readings")).map((b) => {
    const lines = b.split("\n").map((l) => l.trim());
    const [head, idea, gave] = lines;
    const m = head.match(HEAD);
    if (!m || lines.length !== 3) throw new Error(`inspiration.md: a reading is not head, idea, gave: "${head}"`);
    const [, author, work, extra, year] = m;
    // "What it gave the game:" set as a lead-in, as the world items' "In the game:" already is
    const [, lead = "", rest = gave] = gave.match(/^([^:<]+:)\s*([\s\S]*)$/) ?? [];
    return { author, work, extra: extra.replace(/^[ ,]+|[ ,]+$/g, ""), year, idea, gave: { lead, rest } };
  });
  const split = (s: string) => {
    const bs = blocks(s);
    return { intro: bs.filter((b) => !b.startsWith("**")), items: bs.filter((b) => b.startsWith("**")).map(lead) };
  };
  const [worldIntro, ...groups] = body("In the real world").split(/^### /m);
  const world = {
    intro: blocks(worldIntro),
    groups: groups.map((g) => {
      const [title, ...rest] = g.split("\n");
      const items: { title: string; text: string; inGame: string; sources: string[] }[] = [];
      for (const l of rest.map((x) => x.trim()).filter(Boolean)) {
        const cur = items[items.length - 1];
        if (l.startsWith("**")) items.push({ ...lead(l), inGame: "", sources: [] });
        else if (cur && l.startsWith("*In the game:*")) cur.inGame = l;
        else if (cur && l.startsWith("Sources:")) cur.sources = [...l.matchAll(LINK)].map((s) => s[0]);
        else throw new Error(`inspiration.md: unexpected line in ${title}: "${l.slice(0, 60)}"`);
      }
      return { title: title.trim(), items };
    }),
  };
  return {
    intro: blocks(intro),
    readings,
    sessions: blocks(body("The sessions")).map(lead),
    influences: split(body("Other influences")),
    world,
    changed: split(body("How it changed")),
  };
}

/* ---------- The services block ---------- */

const P = { id: "inspiration", n: "05", title: "Inspiration" };
const sid = (key: string) => `${P.id}-${key}`;
// Champ's "(1)" marks. The lists are <ol>, so the number is already in the markup's meaning.
const Mark = ({ i }: { i: number }) => <span className="n" aria-hidden="true">({i + 1})</span>;

type Item = { head?: ReactNode; body: ReactNode; opens?: boolean; pics?: Still[] };

/** One row of #ab-se: the index column, pinned while its statements pass, and the statements, staggered. `rows` are
    [href, label]; `items` marks an index of this block's own statements (clicking one scrolls to it), as against a
    contents list. A body that opens sits in a box EverWonder's tween can open. */
function Services({ id, className, heading, rows, ofItems, lead, items = [], before, as: Tag = "section" }: {
  id: string; className?: string; heading: ReactNode; rows?: [string, ReactNode][]; ofItems?: boolean;
  lead?: string[]; items?: Item[]; before?: ReactNode; as?: "section" | "div";
}) {
  return (
    <Tag className={className ? `se ${className}` : "se"} id={Tag === "section" ? id : undefined}
      aria-labelledby={Tag === "section" ? `${id}-h` : undefined}>
      {before}
      <div className="se-ti">
        <div className="se-ti-in">
          {heading}
          {rows && (
            <ol className={ofItems ? "se-ix se-ix-items" : "se-ix"}>
              {rows.map(([href, label], i) => (
                <li key={href}>
                  <a href={href} data-to={ofItems ? "st" : undefined}>
                    <Mark i={i} /> <span>{label}</span>
                  </a>
                </li>
              ))}
            </ol>
          )}
        </div>
      </div>
      <ol className="se-de">
        {lead && (
          <li className="st st-lead">
            {lead.map((p, i) => <p key={i} className="st-t">{inline(p)}</p>)}
          </li>
        )}
        {items.map((it, i) => (
          <li key={i} id={`${id}-${i + 1}`} className={["st", it.opens && "st-x", it.pics && "st-p"].filter(Boolean).join(" ")}>
            <Mark i={i} />
            <div className="st-b">
              {it.head}
              {it.opens ? <div className="st-o"><div className="st-oi">{it.body}</div></div> : it.body}
              {it.pics && <Pics list={it.pics} />}
            </div>
          </li>
        ))}
      </ol>
    </Tag>
  );
}

const Label = ({ as: H, id, children }: { as: "h3" | "h4"; id: string; children: ReactNode }) =>
  <H className="se-h" id={`${id}-h`}>{children}</H>;
const statement = (H: "h4" | "h5", title: string, text: string, extra?: ReactNode): Item => ({
  head: <H className="st-h">{inline(title)}</H>,
  body: <><p className="st-t">{inline(text)}</p>{extra}</>,
});

/** The stills under an influence. motion.tsx opens them the first time their statement lights. */
function Pics({ list }: { list: Still[] }) {
  return (
    <div className="ip">
      {list.map((s, i) => {
        const wide = i === list.length - 1 && list.length % 2 === 1;
        return (
          <figure key={s.img.src} className={wide ? "ip-fig ip-wide" : "ip-fig"} style={{ "--i": i } as CSSProperties}>
            <Image src={s.img} alt={s.alt} placeholder="blur" sizes={SIZES[wide ? 1 : 0]} />
            <figcaption>{s.caption}</figcaption>
          </figure>
        );
      })}
    </div>
  );
}

/** .capabilities_videos: the home page's clips stacked under a scrim, each a muted loop that fetches only its poster
    until motion.tsx plays it. The layer spans the readings block; its frame is held to the screen while the block
    passes, so a clip stays behind the readings and nowhere else. */
const Backdrop = () => (
  <div className="rd-bg">
    <div className="rd-bg-in">
      {SHOTS.map((s) => (
        <video key={s.video} className="rd-v" src={s.video} poster={s.still.src} preload="none" muted loop playsInline
          role="img" aria-label={s.alt} />
      ))}
      <div className="rd-scrim" />
    </div>
  </div>
);

export function Inspiration() {
  const { intro, readings, sessions, influences, world, changed } = parse();
  const titles = influences.items.map((it) => it.title);
  titles.forEach((t) => {
    if (!STILLS[t]) throw new Error(`inspiration.md's Other influences has "${t}", which has no stills`);
  });
  Object.keys(STILLS).forEach((t) => {
    if (!titles.includes(t)) throw new Error(`The stills for "${t}" have no paragraph in Other influences`);
  });
  const toc: [string, string][] = [
    ["readings", "The readings"], ["sessions", "The sessions"], ["influences", "Other influences"],
    ["world", "In the real world"], ["changed", "How it changed"],
  ];

  return (
    <section id={P.id} className="ins" aria-labelledby={`${P.id}-h`} data-progress-nav-anchor="">
      {/* The intro, with the part's contents as its index. The last statement is the site's, not the file's. */}
      <Services as="div" id={P.id}
        heading={<h2 className="se-h" id={`${P.id}-h`}><span className="se-pn">{P.n}</span> {P.title}</h2>}
        rows={toc.map(([key, title]) => [`#${sid(key)}`, title])}
        items={[
          ...intro.map((p) => ({ body: <p className="st-t">{inline(p)}</p> })),
          { body: (
            <p className="st-t">
              The course side, with the futures cone and six course lenses, is on{" "}
              <a href="/project/" className="underline decoration-paper/30 underline-offset-4 transition-colors hover:decoration-ember">
                the project page
              </a>
              .
            </p>
          ) },
        ]}
      />

      {/* The readings: EverWonder's heading and its three small lines (author, extra, year), then the idea as Champ's
          statement and what it gave the game. Everything under the heading opens when the row is active. */}
      <Services id={sid("readings")} className="rd" before={<Backdrop />}
        heading={<Label as="h3" id={sid("readings")}>The readings</Label>}
        ofItems rows={readings.map((r, i) => [`#${sid("readings")}-${i + 1}`, inline(plain(r.work))])}
        items={readings.map((r) => ({
          opens: true,
          head: <h4 className="ew-h">{inline(r.work)}</h4>,
          body: (
            <>
              <div className="ew-subs">
                <p>{inline(r.author)}</p>
                <p>{inline(r.extra)}</p>
                <p>{inline(r.year)}</p>
              </div>
              <p className="st-t">{inline(r.idea)}</p>
              <p className="row-gave">
                {r.gave.lead && <><span className="lead">{r.gave.lead}</span> </>}
                <span>{inline(r.gave.rest)}</span>
              </p>
            </>
          ),
        }))}
      />

      {/* The sessions: the same heading one size down, with the session's text as the lines that open under it. */}
      <Services id={sid("sessions")}
        heading={<Label as="h3" id={sid("sessions")}>The sessions</Label>}
        ofItems rows={sessions.map((s, i) => [`#${sid("sessions")}-${i + 1}`, inline(plain(s.title))])}
        items={sessions.map((s) => ({
          opens: true,
          head: <h4 className="ew-h ew-h-s">{inline(s.title)}</h4>,
          body: <p className="st-t">{inline(s.text)}</p>,
        }))}
      />

      <Services id={sid("influences")}
        heading={<Label as="h3" id={sid("influences")}>Other influences</Label>}
        ofItems rows={influences.items.map((it, i) => [`#${sid("influences")}-${i + 1}`, inline(plain(it.title))])}
        lead={influences.intro}
        items={influences.items.map((it) => ({ ...statement("h4", it.title, it.text), pics: STILLS[it.title] }))}
      />

      {/* In the real world: its label and intro with the four groups as contents, then a block per group. */}
      <Services id={sid("world")}
        heading={<Label as="h3" id={sid("world")}>In the real world</Label>}
        rows={world.groups.map((g, i) => [`#${sid("world")}-g${i + 1}`, inline(g.title)])}
        lead={world.intro}
      />
      {world.groups.map((g, n) => {
        const id = `${sid("world")}-g${n + 1}`;
        return (
          <Services key={id} id={id} className="se-grp"
            heading={<Label as="h4" id={id}>{inline(g.title)}</Label>}
            ofItems rows={g.items.map((it, i) => [`#${id}-${i + 1}`, inline(plain(it.title))])}
            items={g.items.map((it) => statement("h5", it.title, it.text, (
              <>
                <p className="row-game">{inline(it.inGame)}</p>
                <ul className="row-src">
                  {it.sources.map((s) => <li key={s}>{inline(s)}</li>)}
                </ul>
              </>
            )))}
          />
        );
      })}

      <Services id={sid("changed")}
        heading={<Label as="h3" id={sid("changed")}>How it changed</Label>}
        ofItems rows={changed.items.map((it, i) => [`#${sid("changed")}-${i + 1}`, inline(plain(it.title))])}
        lead={changed.intro}
        items={changed.items.map((it) => statement("h4", it.title, it.text))}
      />
    </section>
  );
}
