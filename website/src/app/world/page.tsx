import type { Metadata } from "next";
import Image from "next/image";
import type { ReactNode } from "react";

import city from "@/assets/story/01.jpg";
import poster from "@/assets/poster.jpg";
import { wrap } from "../site";
import { Md, inline, load } from "./md";
import { Jacinto } from "./jacinto";
import { Lives } from "./lives";
import { Story } from "./story";
import { Asks } from "./asks";
import { Inspiration } from "./inspiration";
import { WorldMotion } from "./motion";
import "./world.css";

export const metadata: Metadata = {
  title: "Characters & world",
  description:
    "Jacinto, a city that rents out copies of its dead: its rules, Rhea, Julian and Vance, the whole story with spoilers folded, the ideas behind it and where they came from.",
};

const parts = [
  ["world", "Jacinto"],
  ["characters", "Three lives"],
  ["story", "The story"],
  ["ideas", "What it asks"],
  ["inspiration", "Inspiration"],
  ["poster", "The poster"],
  ["glossary", "Glossary"],
] as const;

/** The premise as a spec sheet (S-2K's specification rows). */
const facts = [
  ["Setting", "Jacinto, an island city-state"],
  ["When", "The late 2040s"],
  ["Story", "Thirty days, the Seventh Month"],
  ["You play", "A paramedic, an Echo and an engineer"],
  ["Title", "A box on the patient report form"],
] as const;

/** Long-form reading measure, shared by every block of copy. */
const prose = "max-w-[68ch] text-[17px] leading-[1.7] text-paper/75 md:text-lg";

export default function World() {
  const [premise] = load("lives").sections;
  const glossary = load("glossary")
    .intro.split("\n")
    .map((l) => l.match(/^- \*\*(.+?)\*\*: (.*)$/))
    .filter((m) => m !== null);

  return (
    <>
      {/* Details variation 06 (details-variations/world-zypsy-s2k): S-2K's heading, facts and contents indicator,
          Zypsy's sidebar article and colour scroll. world.css lays it out, motion.tsx moves it. */}
      <header id="top" className={`wh ${wrap} pt-36 md:pt-44`} data-progress-nav-anchor="">
        <div className="wh-top">
          <p className="wh-kicker">Characters &amp; world</p>
          <p className="wh-gear">
            <span className="wh-tri" aria-hidden="true" />
            Seven parts
          </p>
        </div>
        <h1 className="wt">
          <span className="wt-wrap">
            <span className="wt-l wt-2" aria-hidden="true">Jacinto</span>
            <span className="wt-l wt-1" aria-hidden="true">Jacinto</span>
            <span className="wt-l wt-0">Jacinto</span>
          </span>
        </h1>
        <div className="wi">
          <div className="ws">
            {facts.map(([label, value]) => (
              <div key={label} className="ws-row w-line">
                <p className="ws-label w-soft" data-scramble="">{label}</p>
                <p className="ws-value text-paper" data-scramble="">{value}</p>
              </div>
            ))}
          </div>
          <div className="wi-lead">
            <Md src={premise.body} />
          </div>
        </div>
        <figure className="whero">
          <Image src={city} alt="Julian on a void deck at night, Leo by the metal burner beyond" placeholder="blur" priority sizes="(min-width: 1400px) 1320px, 100vw" className="w-full rounded-[2px] object-cover" />
          <figcaption className="mt-3 text-sm text-paper/60">The void deck at night, Chapter 20.</figcaption>
        </figure>
      </header>

      {/* Parts 01 to 05 run full width (jacinto.tsx, lives.tsx, story.tsx, asks.tsx, inspiration.tsx); Part 04's rail
          and Part 05's index are their own contents. The contents sidebar sits beside Parts 06 and 07. */}
      <Jacinto />
      <Lives />
      <Story />
      <Asks />
      <Inspiration />

      <WithContents>
          <Part n={6}>
            <div className="mt-12 grid gap-10 md:grid-cols-[minmax(0,5fr)_minmax(0,4fr)] md:gap-12">
              <a href={poster.src} className="reveal block">
                <Image
                  src={poster}
                  alt="The Last Seen Well A3 poster: Rhea above the cast, with how it plays, the futures cone and a QR code to this site"
                  placeholder="blur"
                  sizes="(min-width: 992px) 380px, 100vw"
                  className="w-full rounded-[2px]"
                />
              </a>
              <div className={`${prose} md:self-end`}>
                <p>
                  The A3 poster for 02.180DH Worldbuilding, December 2026. Rhea is the key art, with the cast below her: Julian, Vance, Leo, Dana Kessler, Claire Doyle and
                  Maya.
                </p>
                <p className="mt-5">
                  Down the left, three in-game frames explain how it plays: the Night Desk, Julian’s Fidelity 28 notice and the morning batch. The futures cone places
                  Jacinto in the 2040s, and the QR code leads here.
                </p>
                <p className="mt-5 text-base text-paper/60">Select the poster to open it full size.</p>
              </div>
            </div>
          </Part>

          <Part n={7}>
            <dl className="mt-10 grid gap-x-10 sm:grid-cols-2">
              {glossary.map(([, term, def]) => (
                <div key={term} className="border-t border-paper/15 py-3.5">
                  <dt className="font-semibold text-paper">{inline(term)}</dt>
                  <dd className="mt-1 leading-relaxed text-paper/70">{inline(def)}</dd>
                </div>
              ))}
            </dl>
          </Part>
      </WithContents>
      <WorldMotion />
    </>
  );
}

/** One stretch of the article beside the contents sidebar. data-swap runs the colour scroll over it; motion.tsx moves
    each list's indicator to the part crossing mid-screen. */
function WithContents({ children }: { children: ReactNode }) {
  return (
    <section className="pt-24 pb-32 md:pb-44" data-swap="">
      <div className={`we ${wrap}`}>
        <aside className="wside">
          <nav aria-label="On this page">
            <div className="wr-list" data-progress-nav-list="">
              <div className="wr-btn is--before" data-progress-nav-target="#top" />
              {parts.map(([id, label], i) => (
                <a key={id} href={`#${id}`} className="wr-btn w-soft" data-progress-nav-target={`#${id}`}>
                  <span className="wr-n">{String(i + 1).padStart(2, "0")}</span>
                  {label}
                </a>
              ))}
              <div className="wr-ind" aria-hidden="true" />
            </div>
          </nav>
        </aside>
        <div className="min-w-0">{children}</div>
      </div>
    </section>
  );
}

/** One numbered part of the page; its id and title come from the contents list. */
function Part({ n, children }: { n: number; children: ReactNode }) {
  const [id, title] = parts[n - 1];
  return (
    <section id={id} className="mt-28 scroll-mt-24 first:mt-0" data-progress-nav-anchor="">
      <p className="font-mono text-[13px] leading-none tabular-nums text-ember">{String(n).padStart(2, "0")}</p>
      <h2 className="mt-3 font-display text-[clamp(2.75rem,5vw,4.5rem)] uppercase leading-[0.9]">{title}</h2>
      {children}
    </section>
  );
}
