import type { Metadata } from "next";
import Image from "next/image";
import type { CSSProperties, ReactNode } from "react";

import rhea from "@/assets/rhea.jpg";
import julian from "@/assets/julian.jpg";
import vance from "@/assets/vance.jpg";
import city from "@/assets/story/01.jpg";
import prologue from "@/assets/g_02_halfway.jpg";
import playDesk from "@/assets/play_desk.jpg";
import playBatch from "@/assets/play_batch.jpg";
import poster from "@/assets/poster.jpg";
import { itemTitle, wrap } from "../site";
import { Md, inline, load, type Section } from "./md";

export const metadata: Metadata = {
  title: "Characters & world",
  description:
    "Jacinto, a city that rents out copies of its dead: its rules, Rhea, Julian and Vance, the whole story with spoilers folded, how it plays, the ideas behind it and where they came from.",
};

const parts = [
  ["world", "Jacinto"],
  ["characters", "Three lives"],
  ["story", "The story"],
  ["play", "How it plays"],
  ["ideas", "What it asks"],
  ["inspiration", "Inspiration"],
  ["poster", "The poster"],
  ["glossary", "Glossary"],
] as const;

/** Long-form reading measure, shared by every block of copy. */
const prose = "max-w-[68ch] text-[17px] leading-[1.7] text-paper/75 md:text-lg";
const sectionTitle = `${itemTitle} text-paper md:text-3xl`;
const delay = (i: number) => ({ "--i": i }) as CSSProperties;

export default function World() {
  const [premise, ...lives] = load("lives").sections;
  const world = load("jacinto");
  const story = load("story");
  const play = load("play");
  const ideas = load("ideas");
  const inspiration = load("inspiration");
  const people = load("people").intro;
  const glossary = load("glossary")
    .intro.split("\n")
    .map((l) => l.match(/^- \*\*(.+?)\*\*: (.*)$/))
    .filter((m) => m !== null);
  const cast = [
    { img: rhea, role: "the paramedic", alt: "Rhea, the paramedic" },
    { img: julian, role: "the Echo", alt: "Julian, the Echo" },
    { img: vance, role: "the architect", alt: "Dr Ethan Vance, the architect" },
  ].map((c, i) => ({ ...c, ...lives[i] }));

  return (
    <>
      <header className={`${wrap} pt-36 pb-20 md:pt-44 md:pb-28`}>
        <p className="rise text-lg text-ember">Characters &amp; world</p>
        <h1 className="rise mt-3 font-display text-[clamp(3.5rem,10vw,9rem)] uppercase leading-[0.86]" style={delay(1)}>
          Jacinto
        </h1>
        <div className={`rise mt-8 ${prose} md:text-xl`} style={delay(2)}>
          <Md src={premise.body} />
        </div>
      </header>

      <div className={`${wrap} grid gap-14 pb-32 md:pb-44 lg:grid-cols-[200px_minmax(0,1fr)] lg:gap-20`}>
        <nav aria-label="On this page" className="lg:sticky lg:top-28 lg:self-start">
          <ol className="flex flex-wrap gap-x-6 gap-y-2.5 text-[15px] lg:grid lg:gap-3">
            {parts.map(([id, label], i) => (
              <li key={id}>
                <a href={`#${id}`} className="flex gap-3 text-paper/70 transition-colors hover:text-paper">
                  <span className="tabular-nums text-ember/80">{String(i + 1).padStart(2, "0")}</span>
                  {label}
                </a>
              </li>
            ))}
          </ol>
        </nav>

        <div className="min-w-0">
          <Part n={1}>
            <Figure img={city} alt="Tower blocks lit at night" caption="Board flats at night. Stock photography until the game’s own captures are ready." />
            <Sections list={world.sections} />
          </Part>

          <Part n={2}>
            <div className="mt-12 grid gap-14 md:grid-cols-3 md:gap-8">
              {cast.map((c) => (
                <figure key={c.id} id={c.id} className="reveal scroll-mt-24">
                  <Image src={c.img} alt={c.alt} placeholder="blur" sizes="(min-width: 1024px) 22vw, (min-width: 768px) 30vw, 100vw" className="aspect-[4/5] w-full rounded-[2px] object-cover" />
                  <figcaption className="mt-5">
                    <h3 className={sectionTitle}>{c.title}</h3>
                    <p className="mt-1.5 text-paper/60">{c.role}</p>
                    <div className="leading-relaxed text-paper/75 [&>p]:mt-3">
                      <Md src={c.body} />
                    </div>
                  </figcaption>
                </figure>
              ))}
            </div>
            <h3 id="people" className={`mt-24 scroll-mt-24 ${sectionTitle}`}>The people around them</h3>
            <div className="grid gap-x-10 leading-relaxed text-paper/75 sm:grid-cols-2 [&>p]:mt-6 [&>p]:border-t [&>p]:border-paper/15 [&>p]:pt-4">
              <Md src={people} />
            </div>
          </Part>

          <Part n={3}>
            <Figure img={prologue} alt="Rhea’s mother at the bathroom mirror, her phone open on a message to Rhea" caption="The prologue, 21:52." />
            <section className={`mt-16 ${prose}`}>
              <h3 className={sectionTitle}>How it starts</h3>
              <Md src={story.intro} />
              <p className="mt-10 text-base text-paper/60">The rest tells the whole story, endings included. Each part opens only when you choose.</p>
            </section>
            <Sections list={story.sections} />
          </Part>

          <Part n={4}>
            <div className={`mt-8 ${prose}`}>
              <Md src={play.intro} />
            </div>
            <div className="mt-14 grid gap-6 sm:grid-cols-2">
              <Figure img={playDesk} alt="The Night Desk: a clip beside its reference, with CONSISTENT and INCONSISTENT stamps" caption="The Night Desk." flush />
              <Figure img={playBatch} alt="The Wednesday batch: forty rows and an Approve all button" caption="The Wednesday batch." flush />
            </div>
            <Sections list={play.sections} />
          </Part>

          <Part n={5}>
            <blockquote className="reveal mt-12 max-w-[20ch] pb-1 font-serif text-[clamp(2.2rem,5vw,4.25rem)] italic leading-[1.05] tracking-[-0.02em]">
              “Whose version of the dead do we keep alive?”
            </blockquote>
            <div className={`mt-10 ${prose}`}>
              <Md src={ideas.intro} />
            </div>
            <Sections list={ideas.sections} />
          </Part>

          <Part n={6}>
            <div className={`mt-8 ${prose}`}>
              <Md src={inspiration.intro} />
              <p className="mt-5">
                The course side, with the futures cone and six course lenses, is on{" "}
                <a href="/project/" className="underline decoration-paper/30 underline-offset-4 hover:decoration-ember">
                  the project page
                </a>
                .
              </p>
            </div>
            <Sections list={inspiration.sections} />
          </Part>

          <Part n={7}>
            <div className="mt-12 grid gap-10 md:grid-cols-[minmax(0,5fr)_minmax(0,4fr)] md:gap-12">
              <a href={poster.src} className="reveal block">
                <Image
                  src={poster}
                  alt="The Last Seen Well A3 poster: Rhea above the cast, with how it plays, the futures cone and a QR code to this site"
                  placeholder="blur"
                  sizes="(min-width: 1024px) 40vw, 100vw"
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

          <Part n={8}>
            <dl className="mt-10 grid gap-x-10 sm:grid-cols-2">
              {glossary.map(([, term, def]) => (
                <div key={term} className="border-t border-paper/15 py-3.5">
                  <dt className="font-semibold text-paper">{inline(term)}</dt>
                  <dd className="mt-1 leading-relaxed text-paper/70">{inline(def)}</dd>
                </div>
              ))}
            </dl>
          </Part>
        </div>
      </div>
    </>
  );
}

/** One numbered part of the page; its id and title come from the contents list. */
function Part({ n, children }: { n: number; children: ReactNode }) {
  const [id, title] = parts[n - 1];
  return (
    <section id={id} className="mt-28 scroll-mt-24 border-t border-paper/15 pt-8 first:mt-0 md:mt-40">
      <p className="tabular-nums text-ember">{String(n).padStart(2, "0")}</p>
      <h2 className="mt-3 font-display text-[clamp(2.75rem,6vw,5rem)] uppercase leading-[0.9]">{title}</h2>
      {children}
    </section>
  );
}

function Figure({ img, alt, caption, flush }: { img: typeof city; alt: string; caption: string; flush?: boolean }) {
  return (
    <figure className={`reveal ${flush ? "" : "mt-12"}`}>
      <Image src={img} alt={alt} placeholder="blur" sizes="(min-width: 1024px) 70vw, 100vw" className="aspect-video w-full rounded-[2px] object-cover" />
      <figcaption className="mt-3 text-sm text-paper/60">{caption}</figcaption>
    </figure>
  );
}

/** A file's ## sections. Those titled "Spoilers: …" are folded shut until opened. */
function Sections({ list }: { list: Section[] }) {
  return list.map((s) =>
    s.title.startsWith("Spoilers") ? (
      <details key={s.id} id={s.id} className={`group mt-16 scroll-mt-24 border-y border-ember/40 ${prose}`}>
        <summary className="flex cursor-pointer list-none items-baseline justify-between gap-6 py-5 [&::-webkit-details-marker]:hidden">
          <h3 className={sectionTitle}>{s.title.replace(/^Spoilers:\s*/, "")}</h3>
          <span className="shrink-0 text-[15px] text-ember">
            <span className="group-open:hidden">Spoilers · Show</span>
            <span className="hidden group-open:inline">Hide</span>
          </span>
        </summary>
        <div className="pb-10">
          <Md src={s.body} />
        </div>
      </details>
    ) : (
      <section key={s.id} id={s.id} className={`mt-16 scroll-mt-24 ${prose}`}>
        <h3 className={sectionTitle}>{s.title}</h3>
        <Md src={s.body} />
      </section>
    ),
  );
}
