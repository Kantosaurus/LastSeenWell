import Image, { type StaticImageData } from "next/image";
import type { CSSProperties, ReactNode } from "react";

import mirror from "@/assets/g_02_halfway.jpg";
import message from "@/assets/g_Ch11_05_phone.jpg";
import flagged from "@/assets/play_flagged.jpg";
import desk from "@/assets/play_desk.jpg";
import batch from "@/assets/play_batch.jpg";
import rhea from "@/assets/rhea.jpg";
import julian from "@/assets/julian.jpg";
import vance from "@/assets/vance.jpg";
import piano from "@/assets/asks/ch01_00.jpg";
import ch02_02 from "@/assets/story/ch02_02.jpg";
import ch03_21 from "@/assets/story/ch03_21.jpg";
import getai from "@/assets/story/ch20_01.jpg";
import ch22_03 from "@/assets/story/ch22_03.jpg";
import ch22_05 from "@/assets/story/ch22_05.jpg";
import ch22_08 from "@/assets/story/ch22_08.jpg";
import { inline, load } from "./md";

/*
  Part 05, What it asks: Details variation 04 "Rail as index" (details-variations/asks-sons-monument/04), Sons &
  Daughters' opening and items inside Monument's body. Full width, so it sits between the two halves of the contents
  sidebar; its own rail is its index.
  1. S&D's opening: the part's title fitted edge to edge as a wordmark, then a pinned stage where a narrow crop of the
     prologue's mirror still opens to full bleed while the question and the first intro line leave. The rest of the
     intro follows in S&D's narrow column.
  2. Monument's body: a rail whose fill follows the reader through the six arguments, one tick per argument, and each
     section a box with a sticky vertical title beside a hairline that grows as it is read. In the boxes, S&D's items:
     centred serif headlines over a narrow column, with S&D's image grids.
  3. The site's spoiler row, shut until it is opened; its stills load only then.
  world.css lays it out (.ask); motion.tsx moves it (asks()). Every paragraph of ideas.md is here, unedited: the view's
  mkasks.py rules (intro, the six arguments, Three answers, What it leaves open, the spoiler) and its still table are
  ported below, so the page reads ideas.md at build time as the view's content.js did. The view's stills are the site's
  own files where they are the same picture; its piano still is in src/assets/asks/ because the site's copy
  (lives/ch01_00_card.jpg) is 900px wide and here it fills a box over 1100px wide.
*/

/** The site's pull quote for this part. It is not in ideas.md. */
const QUESTION = "“Whose version of the dead do we keep alive?”";

type Still = [StaticImageData, string]; // a still and its alt text

// mkasks.py's still table. Alts describe only what is visible, as the site words them.
const MIRROR: Still = [mirror, "Rhea’s mother at the bathroom mirror, her phone open on a message to Rhea"];
// One entry per argument, in order; the Night Desk pair goes with Small complicities.
const ARGUE_STILLS: Still[][] = [
  [[ch02_02, "Leo at the Front’s counter under its screens, Julian beside him"]],
  [[piano, "Julian at the piano in Leo’s flat, Leo standing beside him"]],
  [[flagged, "Julian in Leo’s flat as his licence notice arrives: flagged, pending review, Fidelity 28"]],
  [[ch03_21, "Rhea’s kitchen in the morning: two mugs on the table, Maya by the window"]],
  [[desk, "The Night Desk: a clip beside its reference, with CONSISTENT and INCONSISTENT stamps"],
    [batch, "The Wednesday batch: forty rows and an Approve all button"]],
  [[message, "Rhea in the ambulance cab, her phone open on her mother’s message from 21:52"]],
];
const WHO: Record<string, Still> = {
  Rhea: [rhea, "Rhea, the paramedic"], Julian: [julian, "Julian, the Echo"], Vance: [vance, "Dr Ethan Vance, the architect"],
};
const OPEN: Still = [getai, "The getai in the estate car park: a pink stage and rows of red chairs"];
// The spoiler's own stills. They are in the shut <details>, so they neither show nor load before it opens.
const SPOILER_STILLS: Still[] = [
  [ch22_08, "Rhea and Maya in Rhea’s kitchen on Day Thirty"],
  [ch22_03, "Julian at the piano, Leo behind him"],
  [ch22_05, "Vance on a bench beside his mother at St Anne’s"],
];

// Rendered widths. A box's content is the screen less the rail, the title and the gutters (about 320px from 1025px).
// From 1100px a pair takes 8 and 4 of the box's 16 columns, the spoiler's three 8, 4 and 6 of the part's, a portrait
// the middle 8 up to 32rem; below that each is the box's whole width.
const BOX = "(min-width: 1025px) calc(100vw - 20rem), 100vw";
const PAIR = ["(min-width: 1100px) 45vw, 100vw", "(min-width: 1100px) 22vw, 100vw"];
const TRIO = ["(min-width: 1100px) 48vw, 100vw", "(min-width: 1100px) 24vw, 100vw", "(min-width: 1100px) 36vw, 100vw"];
const PORTRAIT = "(min-width: 1100px) 32rem, 100vw";

const paras = (s: string) => s.split(/\n\s*\n/).map((p) => p.trim()).filter(Boolean);
/** A section's ### items: title and paragraphs (mkasks.py's subs). */
const subs = (body: string) =>
  body.split(/^### /m).slice(1).map((chunk) => {
    const [title, ...rest] = chunk.split("\n");
    return { title: title.trim(), paras: paras(rest.join("\n")) };
  });

function Pic({ still, sizes, style }: { still: Still; sizes: string; style?: CSSProperties }) {
  return <Image src={still[0]} alt={still[1]} placeholder="blur" fill sizes={sizes} style={style} />;
}

/** S&D's text-animate-on-enter block: motion.tsx splits every p and heading in it and reveals them together. */
function Anim({ className, children }: { className: string; children: ReactNode }) {
  return <div className={`sd-anim ${className}`}>{children}</div>;
}
const Column = ({ list }: { list: string[] }) => (
  <Anim className="sd-col">
    {list.map((p, i) => (
      <p key={i}>{inline(p)}</p>
    ))}
  </Anim>
);

/** The part's label and the wordmark. The stage keeps an invisible copy (ghost) so its lines sit under the real one. */
function Head({ ghost }: { ghost?: boolean }) {
  return (
    <div className="sd-head" aria-hidden={ghost || undefined}>
      <h2 className="sd-label" id={ghost ? undefined : "sd-h"}>
        <span className="sd-n">04</span> What it asks
      </h2>
      <p className="sd-word" aria-hidden="true">What it asks</p>
    </div>
  );
}

/** Monument's box: the title set vertically beside a hairline, the content to its right. */
function Group({ id, title, children }: { id: string; title: string; children: ReactNode }) {
  return (
    <section className="mr-group" id={id} aria-labelledby={`${id}-h`}>
      <div className="mr-left">
        <div className="mr-vt-hold">
          <h3 className="mr-vt" id={`${id}-h`}>{title}</h3>
        </div>
      </div>
      <div className="mr-right">{children}</div>
    </section>
  );
}

export function Asks() {
  const { intro, sections } = load("ideas");
  // mkasks.py finds each section by its title; a renamed heading in ideas.md stops the build here, not on the page.
  const section = (title: string) => {
    const s = sections.find((x) => x.title === title);
    if (!s) throw new Error(`ideas.md has no "## ${title}"`);
    return s;
  };
  const argues = section("What the story argues"), answers = section("Three answers");
  const open = section("What it leaves open"), spoil = section("Spoilers: what the twists mean");
  const lines = paras(intro);
  const args = subs(argues.body), who = subs(answers.body);
  if (args.length !== ARGUE_STILLS.length) throw new Error(`ideas.md has ${args.length} arguments; the still table has ${ARGUE_STILLS.length}`);
  who.forEach((a) => {
    if (!WHO[a.title]) throw new Error(`ideas.md's Three answers has "${a.title}", who has no portrait`);
  });

  return (
    <section id="ideas" className="ask" aria-labelledby="sd-h" data-progress-nav-anchor="">
      {/* S&D's opening: the label and wordmark, the 250svh track with its pinned stage, the caption under it */}
      <div className="sd-hero">
        <Head />
        <div className="sd-wrap">
          <div className="sd-stage">
            <Head ghost />
            <p className="sd-upper">{QUESTION}</p>
            <p className="sd-lower">{inline(lines[0])}</p>
            <span className="sd-arrow" aria-hidden="true">
              <svg viewBox="0 0 10 24">
                <path d="M5 1v21M1.5 18.5 5 22l3.5-3.5" />
              </svg>
            </span>
            {/* The view's crop: 33% across, so the slit (motion.tsx's FOCUS) falls between her face and the phone */}
            <figure className="sd-pic">
              <Pic still={MIRROR} sizes="100vw" style={{ objectPosition: "33% 50%" }} />
            </figure>
          </div>
        </div>
        <p className="sd-cap">{MIRROR[1]}</p>
      </div>
      <div className="sd-intro sd-grid">
        <Column list={lines.slice(1)} />
      </div>

      {/* Monument's body: the rail, then the boxes and the spoiler row */}
      <div className="mb">
        {/* The rail has no logo and no menu here: a tick for each argument. It says nothing a reader needs, so it is
            hidden from screen readers, as Monument's is. */}
        <div className="mrail" aria-hidden="true">
          <div className="mrail-bar">
            {args.map((_, i) => (
              <i key={i} className="mrail-tick" style={{ "--at": String((i + 0.5) / args.length) } as CSSProperties} />
            ))}
          </div>
        </div>
        <div className="mr">
          <Group id={argues.id} title={argues.title}>
            {args.map((a, i) => (
              <article key={i} className="sd-item sd-grid">
                <Anim className="sd-centred">
                  <h4 className="sd-h">{inline(a.title)}</h4>
                </Anim>
                <Column list={a.paras} />
                {ARGUE_STILLS[i].length > 1 ? (
                  <div className="sd-pics sd-pair sd-grid">
                    {ARGUE_STILLS[i].map((s, k) => (
                      <figure key={k} className="sd-wipe">
                        <Pic still={s} sizes={PAIR[k]} />
                      </figure>
                    ))}
                  </div>
                ) : (
                  <figure className="sd-open">
                    <Pic still={ARGUE_STILLS[i][0]} sizes={BOX} />
                  </figure>
                )}
              </article>
            ))}
          </Group>

          <Group id={answers.id} title={answers.title}>
            {who.map((a) => (
              <article key={a.title} className="sd-item sd-grid">
                <Anim className="sd-centred">
                  <h4 className="sd-h">{inline(a.title)}</h4>
                </Anim>
                <figure className="sd-wipe sd-portrait">
                  <Pic still={WHO[a.title]} sizes={PORTRAIT} />
                </figure>
                <Column list={a.paras} />
              </article>
            ))}
          </Group>

          <Group id={open.id} title={open.title}>
            <div className="sd-item sd-grid">
              <Column list={paras(open.body)} />
            </div>
            <figure className="sd-open sd-bleed">
              <Pic still={OPEN} sizes={BOX} />
            </figure>
            <div className="sd-grid">
              <Anim className="sd-centred">
                <p className="sd-say">{QUESTION}</p>
              </Anim>
            </div>
          </Group>

          {/* The site's spoiler row, worded as the rest of the page words it. The id is md.tsx's slug of the heading,
              as before, so links to it still land. */}
          <details className="sd-spoil" id={spoil.id}>
            <summary>
              <h3 className="sd-sp-t">{spoil.title.replace(/^Spoilers:\s*/, "")}</h3>
              <span className="sd-sp-s">
                <span className="sd-show">Spoilers · Show</span>
                <span className="sd-hide">Hide</span>
              </span>
            </summary>
            <div className="sd-sp-body">
              <div className="sd-grid">
                <Column list={paras(spoil.body)} />
              </div>
              <div className="sd-pics sd-trio sd-grid">
                {SPOILER_STILLS.map((s, k) => (
                  <figure key={k} className="sd-wipe">
                    <Pic still={s} sizes={TRIO[k]} />
                  </figure>
                ))}
              </div>
            </div>
          </details>
        </div>
      </div>
    </section>
  );
}
