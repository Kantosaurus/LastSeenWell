import Image, { type StaticImageData } from "next/image";
import type { CSSProperties, ReactNode } from "react";

import office from "@/assets/story/02.jpg";
import getai from "@/assets/story/03.jpg";
import phoneOnFloor from "@/assets/screens/02.jpg";
import kitchen from "@/assets/screens/06.jpg";
import julianInFlat from "@/assets/still_leo.jpg";
import home from "@/assets/g_Ch01_12_line.jpg";
import message from "@/assets/g_Ch11_05_phone.jpg";
import desk from "@/assets/play_desk.jpg";
import halfway from "@/assets/g_02_halfway.jpg";
import flagged from "@/assets/play_flagged.jpg";
import letter from "@/assets/still_aegis.jpg";
import mirror from "@/assets/g_e05m_mirror.jpg";
import { wrap } from "../site";
import { inline, load, type Section } from "./md";

/*
  Part 01, Jacinto: Details variation "06 Mix of 01 and 02" (details-variations/jacinto-santalarch-indigo-ledger/06),
  from Santalarch, Indigo Laboratory and Ledger. Full width, so it sits outside the contents sidebar's grid.
  From Indigo: the title screen with the topics dropping in, the centred city with photos at its edges, Julian pinned
  under a panel in the other theme. From Santalarch: the crosshair, Aegis's sticky word with its rules sliding in, the
  door into the Seventh Month. From Ledger: the Echo stage, framed layers, scrambling titles and leads coming into focus.
  world.css lays it out (.jx); motion.tsx moves it. Every paragraph of jacinto.md is here, unedited.
*/

type Nodes = ReactNode[];
type Point = { label: Nodes; body: Nodes[] };
type Topic = { title: string; id: string; intro: Nodes[]; points: Point[]; layers: Point[] };

/** A section's paragraphs: "**Label.** text" starts a point, later plain paragraphs join it, "- **X**: text" rows are layers. */
function parse({ title, id, body }: Section): Topic {
  const t: Topic = { title, id, intro: [], points: [], layers: [] };
  for (const p of body.split(/\n\s*\n/).map((s) => s.trim()).filter(Boolean)) {
    if (p.startsWith("- ")) {
      for (const m of p.matchAll(/^- \*\*(.+?)\*\*: (.*)$/gm)) t.layers.push({ label: inline(m[1]), body: [inline(m[2])] });
      continue;
    }
    const m = p.match(/^\*\*(.+?)\*\*([\s\S]*)$/);
    // "**How one is made.** After…" drops its label from the text; "**The Aegis building** is…" keeps the sentence whole.
    if (m) t.points.push({ label: inline(m[1].replace(/\.$/, "")), body: [inline(m[1].endsWith(".") ? m[2].trim() : p)] });
    else if (t.points.length) t.points[t.points.length - 1].body.push(inline(p));
    else t.intro.push(inline(p));
  }
  return t;
}

/** Stills for the seven Echo terms, in the order the terms run. */
const echoStills: [StaticImageData, string][] = [
  [home, "Julian at home in Leo’s kitchen"],
  [message, "A message open on a phone"],
  [desk, "The night-shift review screen, with Consistent and Inconsistent stamps"],
  [halfway, "A message half typed on a phone"],
  [flagged, "Julian in Leo’s flat as his licence notice arrives: flagged, pending review, Fidelity 28"],
  [letter, "Julian reading a letter from Aegis"],
  [mirror, "A figure in a dark bathroom mirror"],
];

const pad2 = (n: number) => String(n).padStart(2, "0");
const Ps = ({ list }: { list: Nodes[] }) => list.map((p, i) => <p key={i} className="p">{p}</p>);

/** Indigo's bracket label, brackets in ember. */
function Br({ children, className = "", hidden }: { children: ReactNode; className?: string; hidden?: boolean }) {
  return (
    <p className={`br ${className}`} aria-hidden={hidden || undefined}>
      <span className="br-l" aria-hidden="true">[</span>
      <span className="br-m">{children}</span>
      <span className="br-r" aria-hidden="true">]</span>
    </p>
  );
}

/** Ledger's label: an ember square, then the words. */
function Lab({ children }: { children: ReactNode }) {
  return (
    <h4 className="lab">
      <i className="dot" aria-hidden="true" />
      <span>{children}</span>
    </h4>
  );
}

/** One of Aegis's rules in the sliding column: number, label, dash, text. */
function Rule({ n, point }: { n: number; point: Point }) {
  return (
    <>
      <p className="num" aria-hidden="true">{pad2(n)}</p>
      <Lab>{point.label}</Lab>
      <span className="dash" aria-hidden="true" />
      <Ps list={point.body} />
    </>
  );
}

/** Santalarch's title-left, text-right block; the first paragraph comes into focus, the title scrambles in. */
function Block({ t, n, className = "", aside }: { t: Topic; n: number; className?: string; aside?: ReactNode }) {
  return (
    <section id={t.id} className={`desc ${className}`}>
      <div className="d-title">
        <p className="part-n">{pad2(n)}</p>
        <h3 className="t-big glitch">{t.title}</h3>
        {aside}
      </div>
      <div className="d-body">
        <Ps list={t.intro} />
      </div>
    </section>
  );
}

export function Jacinto() {
  const [city, echoes, aegis, chorus, seventh, secrets] = load("jacinto").sections.map(parse);
  const topics = [city, echoes, aegis, chorus, seventh];
  const [building, ...rules] = aegis.points;

  return (
    <section id="world" className="jx scroll-mt-24" data-progress-nav-anchor="">
      <div className="xl" aria-hidden="true" />

      <header className="ih">
        <div>
          <p className="part-n">01</p>
          <h2 className="t-giant">Jacinto</h2>
        </div>
        <nav className="ih-list" aria-label="Jacinto">
          {topics.map((t, i) => (
            <a key={t.id} href={`#${t.id}`}>
              <span>
                <span className="mono">{pad2(i + 1)}</span> {t.title}
              </span>
            </a>
          ))}
        </nav>
      </header>

      <section id={city.id} className="ii">
        <figure className="pic side side-l">
          <Image src={office} alt="Vance on the phone on the Aegis office floor" placeholder="blur" fill sizes="220px" />
        </figure>
        <figure className="pic side side-r">
          <Image src={kitchen} alt="A woman at her kitchen counter, a teapot beside her" placeholder="blur" fill sizes="220px" />
        </figure>
        <div className="ii-col">
          <Br>{city.title}</Br>
          <h3 className="t-big">{city.title}</h3>
          <Ps list={city.intro} />
        </div>
      </section>

      <section className="cv">
        <div className="cv-pin">
          <Image src={julianInFlat} alt="Julian, an Echo, standing in Leo’s flat" placeholder="blur" fill sizes="100vw" style={{ objectPosition: "38% 50%" }} />
          <Br className="cv-l on-photo" hidden>Echoes</Br>
          <Br className="cv-r on-photo" hidden>Aegis Biotech</Br>
        </div>
        <div className="cv-panel">
          <div className="cv-corners" aria-hidden="true">
            <Br>Echoes</Br>
            <Br>01–07</Br>
          </div>
          <div id={echoes.id} className="ii-col">
            <h3 className="t-big">{echoes.title}</h3>
            <Ps list={echoes.intro} />
          </div>
        </div>
      </section>

      <section className="lg" style={{ "--steps": echoes.points.length } as CSSProperties}>
        <div className="lg-stage">
          <ol className="lg-panels">
            {echoes.points.map((p, i) => (
              <li key={i} className="lp">
                <h4 className="lp-row">
                  <span className="lp-n">{pad2(i + 1)}</span>
                  <span className="lp-l">
                    <i className="dot" aria-hidden="true" />
                    <span>{p.label}</span>
                  </span>
                </h4>
                <div className="lp-body">
                  <div className="lp-frame frame">
                    <div className="lp-in">
                      <span className="dash" aria-hidden="true" />
                      <Ps list={p.body} />
                    </div>
                  </div>
                </div>
              </li>
            ))}
          </ol>
          <div className="lg-visual">
            {echoStills.map(([img, alt]) => (
              <Image key={img.src} src={img} alt={alt} fill sizes="45vw" />
            ))}
          </div>
          <ol className="lg-index" aria-hidden="true">
            {echoes.points.map((p, i) => (
              <li key={i}>
                <button type="button" tabIndex={-1}>
                  <span className="mono">{pad2(i + 1)}</span>
                  <span>{p.label}</span>
                </button>
              </li>
            ))}
          </ol>
        </div>
      </section>

      <section id={aegis.id} className="sl aegis-sl">
        <div className="sl-title">
          <h3 className="sl-big">{aegis.title}</h3>
          <Ps list={aegis.intro} />
        </div>
        <div className="sl-list">
          <div className="sl-w">
            <Rule n={1} point={building} />
          </div>
          {aegis.layers.map((l, i) => (
            <div key={i} className="sl-w">
              <div className="layer frame">
                <Rule n={i + 2} point={l} />
              </div>
            </div>
          ))}
          {rules.map((p, i) => (
            <div key={i} className="sl-w">
              <Rule n={i + 2 + aegis.layers.length} point={p} />
            </div>
          ))}
        </div>
      </section>

      <Block
        t={chorus}
        n={4}
        className="screen"
        aside={
          <figure className="pic">
            <Image src={phoneOnFloor} alt="Her phone on the bathroom floor, beside her knee" placeholder="blur" fill sizes="(min-width: 1024px) 30vw, 100vw" />
          </figure>
        }
      />

      <section className="door">
        <figure className="door-pin">
          <Image src={getai} alt="" placeholder="blur" fill sizes="100vw" />
          <Br className="door-l on-photo" hidden>The Seventh Month</Br>
          <Br className="door-r on-photo" hidden>Return Night</Br>
          <figcaption className="door-cap">A getai stage lit pink for the Seventh Month, rows of red plastic chairs in front.</figcaption>
        </figure>
      </section>

      <Block t={seventh} n={5} />

      <div className={`${wrap} sp-wrap`}>
        <details id={secrets.id} className="sp scroll-mt-24">
          <summary>
            <h3 className="t-mid">{inline(secrets.title.replace(/^Spoilers:\s*(.)/, (_, c: string) => c.toUpperCase()))}</h3>
            <span className="sp-s">
              <span className="sp-show">Spoilers · Show</span>
              <span className="sp-hide">Hide</span>
            </span>
          </summary>
          <div className="pts sp-body">
            {secrets.points.map((p, i) => (
              <div key={i} className="pt">
                <Lab>{p.label}</Lab>
                <span className="dash" aria-hidden="true" />
                <Ps list={p.body} />
              </div>
            ))}
          </div>
        </details>
      </div>
    </section>
  );
}
