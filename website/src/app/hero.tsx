"use client";

import { useEffect, useRef, useState } from "react";
import Image, { type StaticImageData } from "next/image";
import { ArrowDown, ArrowRight } from "@phosphor-icons/react";
import { gsap } from "gsap";
import { CustomEase } from "gsap/CustomEase";
import { MorphSVGPlugin } from "gsap/MorphSVGPlugin";
import { ScrollTrigger } from "gsap/ScrollTrigger";

import keyart from "@/assets/keyart.jpg";
import gHalfway from "@/assets/g_02_halfway.jpg";
import gMirror from "@/assets/g_e05m_mirror.jpg";
import gGlass from "@/assets/g_06_glass.jpg";
import gPhone from "@/assets/g_Ch11_05_phone.jpg";
import gKitchen from "@/assets/g_Ch01_12_line.jpg";
import gVance from "@/assets/g_Ch04_13_choice.jpg";

import { btn } from "./site";
import "./hero.css";

/* The home hero, Details variation 06 "Mark into window"; the layout and the order of events are described
   in hero.css. Server-rendered as the full-screen hero (what no-JS and reduced-motion visitors keep); the
   effect below plays the opening once per page load, then ties the window to the scroll. */

const TITLE = "Last Seen Well";
const QUESTION = "How long would you keep paying for your mother?";
const PREMISE = "A story-driven game set in a city that rents out copies of its dead. Three lives. One month.";
const FACTS = ["Free", "Linux x86-64", "Released 9 December 2026", "By Ainsley Woo"];
const STATS = [
  ["How long", "A prologue and 22 chapters"],
  ["When", "Thirty days that end in a storm"],
];
/** The photos the window cuts through as it closes, between the key art at both ends. */
const STILLS = [gHalfway, gMirror, gGlass, gPhone, gKitchen, gVance];

/** Anton capitals from the site's font file. Units: 2048 per em, y down, 0 is the cap line. box = ink extent in x. */
const ANTON = {
  upm: 2048, cap: 1760, space: 480,
  glyphs: {
    L: { adv: 814, box: [78, 792], d: "M78 1760L78 0L430 0L430 1460L792 1460L792 1760Z" },
    A: { adv: 994, box: [30, 964], d: "M30 1760L200 0L797 0L964 1760L631 1760L606 1476L394 1476L372 1760ZM419 1195L579 1195L502 300L486 300Z" },
    S: { adv: 945, box: [42, 906], d: "M496 1776Q255 1776 148.5 1656Q42 1536 42 1274L42 1102L390 1102L390 1322Q390 1383 408.5 1417.5Q427 1452 473 1452Q521 1452 539.5 1424Q558 1396 558 1332Q558 1251 542 1196.5Q526 1142 486.5 1092.5Q447 1043 377 977L219 827Q42 660 42 445Q42 220 146.5 102Q251 -16 449 -16Q691 -16 792.5 113Q894 242 894 505L536 505L536 384Q536 348 515.5 328Q495 308 460 308Q418 308 398.5 331.5Q379 355 379 392Q379 429 399 472Q419 515 478 571L681 766Q742 824 793 888.5Q844 953 875 1038.5Q906 1124 906 1247Q906 1495 814.5 1635.5Q723 1776 496 1776Z" },
    T: { adv: 810, box: [20, 790], d: "M229 1760L229 338L20 338L20 0L790 0L790 338L581 338L581 1760Z" },
    E: { adv: 843, box: [78, 805], d: "M78 1760L78 0L782 0L782 340L436 340L436 683L768 683L768 1014L436 1014L436 1417L805 1417L805 1760Z" },
    N: { adv: 1020, box: [78, 942], d: "M78 1760L78 0L440 0L602 843L602 0L942 0L942 1760L598 1760L422 880L422 1760Z" },
    W: { adv: 1458, box: [27, 1431], d: "M216 1760L27 0L371 0L468 1111L567 0L895 0L989 1111L1083 0L1431 0L1239 1760L817 1760L729 913L645 1760Z" },
  } as Record<string, { adv: number; box: number[]; d: string }>,
};

/** The title as outlines, one <g class="letter"> per letter so each can be morphed; a hit rect per letter for hover. */
function Title({ lines, className = "", hits = true }: { lines: string[]; className?: string; hits?: boolean }) {
  const { cap, space, upm, glyphs } = ANTON;
  const tracking = -0.03 * upm, lineGap = 0.14 * upm;
  const widths = lines.map((line) => [...line].reduce((sum, ch) => sum + (ch === " " ? space : glyphs[ch].adv + tracking), -tracking));
  const height = lines.length * cap + (lines.length - 1) * lineGap;
  const letters: { ch: string; x: number; y: number }[] = [];
  lines.forEach((line, row) => {
    let x = 0;
    for (const ch of line) {
      if (ch === " ") { x += space; continue; }
      letters.push({ ch, x, y: row * (cap + lineGap) });
      x += glyphs[ch].adv + tracking;
    }
  });
  return (
    <svg className={`hero-svg ${className}`} viewBox={`0 0 ${Math.round(Math.max(...widths))} ${Math.round(height)}`} aria-hidden focusable="false" overflow="visible">
      {letters.map(({ ch, x, y }, i) => (
        <g key={i} className="letter" data-ch={ch} transform={`translate(${x.toFixed(1)} ${y.toFixed(1)})`}>
          {hits && <rect className="hit" width={glyphs[ch].adv} height={cap} fill="transparent" />}
          <path d={glyphs[ch].d} />
        </g>
      ))}
    </svg>
  );
}

/** Plain shapes that fit a letter's box, the forms it warps through; each letter gets its own order. */
function shapes([x0, y0, x1, y1]: number[], seed: number) {
  const w = x1 - x0, h = y1 - y0, cx = (x0 + x1) / 2, cy = (y0 + y1) / 2, t = w * 0.28, r = w / 2;
  const f = Math.round;
  const all = [
    `M${f(x0)} ${f(y0)}H${f(x1)}V${f(y1)}H${f(x0)}Z`,
    `M${f(x0)} ${f(cy)}A${f(w / 2)} ${f(h / 2)} 0 1 0 ${f(x1)} ${f(cy)}A${f(w / 2)} ${f(h / 2)} 0 1 0 ${f(x0)} ${f(cy)}Z`,
    `M${f(cx)} ${f(y0)}L${f(x1)} ${f(y1)}H${f(x0)}Z`,
    `M${f(x0)} ${f(y0)}H${f(x1)}V${f(y1)}H${f(x0)}ZM${f(x0 + t)} ${f(y0 + t)}V${f(y1 - t)}H${f(x1 - t)}V${f(y0 + t)}Z`,
    `M${f(cx)} ${f(y0)}L${f(x1)} ${f(cy)}L${f(cx)} ${f(y1)}L${f(x0)} ${f(cy)}Z`,
    `M${f(x0)} ${f(y1)}V${f(y0 + r)}A${f(r)} ${f(r)} 0 0 1 ${f(x1)} ${f(y0 + r)}V${f(y1)}Z`,
    `M${f(x0)} ${f(y0)}H${f(x0 + w * 0.4)}V${f(y1)}H${f(x0)}ZM${f(x1 - w * 0.4)} ${f(y0)}H${f(x1)}V${f(y1)}H${f(x1 - w * 0.4)}Z`,
    `M${f(x0)} ${f(y0)}H${f(x1)}L${f(x0)} ${f(y1)}Z`,
    `M${f(x0)} ${f(y0)}H${f(x1)}V${f(y1)}H${f(x0)}V${f(y1 - w)}A${f(r)} ${f(r)} 0 0 0 ${f(x1)} ${f(y1 - w)}V${f(y0 + w)}A${f(r)} ${f(r)} 0 0 0 ${f(x0)} ${f(y0 + w)}Z`,
    `M${f(cx - t / 2)} ${f(y0)}H${f(cx + t / 2)}V${f(cy - t / 2)}H${f(x1)}V${f(cy + t / 2)}H${f(cx + t / 2)}V${f(y1)}H${f(cx - t / 2)}V${f(cy + t / 2)}H${f(x0)}V${f(cy - t / 2)}H${f(cx - t / 2)}Z`,
  ];
  return all.map((_, i) => all[(i * 3 + seed * 7) % all.length]);
}

type Letter = { g: SVGGElement; path: SVGPathElement; d: string; variants: string[]; current: number };
const lettersOf = (svg: Element) =>
  [...svg.querySelectorAll<SVGGElement>(".letter")].map((g, i): Letter => {
    const path = g.querySelector("path")!;
    const [x0, x1] = ANTON.glyphs[g.dataset.ch!].box;
    return { g, path, d: path.getAttribute("d")!, variants: shapes([x0, 0, x1, ANTON.cap], i), current: -1 };
  });

/** The warp-in: a few random shapes, each step 0.025s slower, then the letter in 0.45s (flashing ember on the way). */
function warpIn(letters: Letter[], { stagger = 0.1, fill = "var(--color-ember)" as string | null, steps = 7 } = {}) {
  const master = gsap.timeline();
  letters.forEach((letter, index) => {
    const sequence = gsap.utils.shuffle(letter.variants.slice()).slice(0, steps);
    const tl = gsap.timeline();
    tl.set(letter.path, { autoAlpha: 1, attr: { d: sequence[0] } });
    if (fill) tl.set(letter.path, { attr: { fill } }, 0);
    sequence.forEach((variant, i) => tl.to(letter.path, { duration: 0.08 + i * 0.025, morphSVG: variant, ease: "none" }));
    tl.to(letter.path, { duration: 0.45, morphSVG: { shape: letter.d }, ease: "power3.out" });
    if (fill) tl.add(() => letter.path.removeAttribute("fill"), "-=0.2");
    master.add(tl, index * stagger);
  });
  return master;
}

/** The warp on hover: the next shape in 0.2s; 300ms after leaving, changed letters go back, 0.02s apart. */
function warpHover(letters: Letter[], enabled: () => boolean, signal: AbortSignal) {
  let timer = 0;
  const reset = () => {
    clearTimeout(timer);
    timer = window.setTimeout(() => letters.forEach((letter, index) => {
      if (letter.current === -1) return;
      letter.current = -1;
      gsap.to(letter.path, { morphSVG: letter.d, duration: 0.4, ease: "power2.out", delay: index * 0.02 });
    }), 300);
  };
  letters.forEach((letter) => {
    letter.g.addEventListener("mouseenter", () => {
      if (!enabled()) return;
      clearTimeout(timer);
      letter.current = (letter.current + 1) % letter.variants.length;
      gsap.to(letter.path, { morphSVG: letter.variants[letter.current], duration: 0.2, ease: "power2.out", overwrite: "auto" });
    }, { signal });
    letter.g.addEventListener("mouseleave", reset, { signal });
  });
  signal.addEventListener("abort", () => clearTimeout(timer));
}

/** The rise out of masks: yPercent 110 (130 for small print) to 0, 0.03s apart, 1.2s, the loader curve. */
function rise(nodes: HTMLElement[]) {
  const tl = gsap.timeline();
  nodes.forEach((node, i) => {
    tl.set(node, { autoAlpha: 1 }, i * 0.03).fromTo(node, { yPercent: node.dataset.small ? 130 : 110 }, { yPercent: 0, duration: 1.2, ease: "loaderEase" }, i * 0.03);
  });
  return tl;
}

/** The opening plays once per page load; coming back to the home page skips straight to the hero. */
let played = false;

const Mask = ({ children }: { children: React.ReactNode }) => <div className="hero-mask">{children}</div>;

function Copy() {
  return (
    <>
      <Mask><p className="hero-question hero-rise">{QUESTION}</p></Mask>
      <Mask><p className="hero-premise hero-rise">{PREMISE}</p></Mask>
    </>
  );
}
function Ctas() {
  return (
    <Mask>
      <div className="hero-ctas hero-rise">
        <a href="#download" className={`${btn} hero-circle bg-ember text-ink hover:brightness-110`}>
          <span>Download free</span>
          <i className="hero-circle-w" aria-hidden><i className="hero-circle-dot" /></i>
        </a>
        <a href="#play" className={`${btn} border border-paper/30 hover:border-paper/70`}>
          How it plays <ArrowDown size={18} />
        </a>
      </div>
    </Mask>
  );
}
function Facts() {
  return (
    <Mask>
      <ul className="hero-facts hero-rise" data-small="1">
        {FACTS.map((f) => <li key={f}>{f}</li>)}
      </ul>
    </Mask>
  );
}

export function Hero({ cards }: { cards: { img: StaticImageData; alt: string; title: string }[] }) {
  const loaderRef = useRef<HTMLDivElement>(null);
  const trackRef = useRef<HTMLElement>(null);
  const [showLoader] = useState(() => !played);

  useEffect(() => {
    const track = trackRef.current!, loader = loaderRef.current;
    const q = <T extends Element = HTMLElement>(s: string, from: ParentNode = track) => from.querySelector<T>(s)!;
    const qa = (s: string, from: ParentNode = track) => [...from.querySelectorAll<HTMLElement>(s)];
    gsap.registerPlugin(CustomEase, MorphSVGPlugin, ScrollTrigger);
    CustomEase.create("loaderEase", "M0,0 C0.6,0 0,1 1,1");
    CustomEase.create("zacamil", ".645,.045,.355,1");
    const Qu = 0.5, Ju = 1.2;
    const reduced = matchMedia("(prefers-reduced-motion: reduce)").matches;
    const mobile = () => innerWidth < 768;
    const root = document.documentElement;

    const stage = q(".hero-stage"), bgW = q(".hero-bgw"), bg = q(".hero-bg"), pic = q(".hero-pic"), picture = q(".hero-pw");
    const intro = q(".hero-intro"), layer = q(".hero-layer"), shade = q(".hero-shade"), content = q(".hero-content"), bottom = q(".hero-bottom");
    const stills = qa(".hero-still"), heroCards = qa(".hero-card");
    const left = lettersOf(q(".hero-title-l")), right = lettersOf(q(".hero-title-r")), head = lettersOf(q(".hero-h1 svg"));
    const abort = new AbortController(), { signal } = abort;
    const outline = Object.assign(document.createElement("div"), { className: "hero-outline" });
    let svgMask: SVGSVGElement | null = null, alive = true, follow = () => {};
    const circleWidth = () => qa(".hero-circle").forEach((b) => b.style.setProperty("--width", b.offsetWidth + "px"));
    const ctx = gsap.context(() => {});

    // 02's hero coming in as the opening ends.
    function heroIntro() {
      const tl = gsap.timeline();
      gsap.set(head.map((l) => l.path), { visibility: "visible" });
      tl.add(warpIn(head, { stagger: 0.06 }), 0).add(rise(qa(".hero-rise", layer)), 0.2);
      heroCards.forEach((card, g) => tl.set(card, { autoAlpha: 1 }, Qu).fromTo(card, { yPercent: [110, 120][g] }, { yPercent: 0, duration: Ju, ease: "loaderEase" }, Qu));
    }

    // 01 on the scroll: 02's layer goes, the photo closes into the gap in the title while it cuts through the
    // stills back to the key art, the letters flicker in from the window outwards, the copy rises.
    function scrollPlay() {
      const clip = { k: 0 };
      let shown = 0;
      const cut = (i: number) => {
        if (i === shown) return;
        shown = i;
        stills.forEach((s, j) => (s.style.visibility = j === i - 1 ? "visible" : "hidden"));
      };
      const paintClip = () => {
        cut(Math.round(clip.k * (stills.length + 1)));
        const b = picture.getBoundingClientRect(), s = stage.getBoundingClientRect(), k = clip.k;
        bgW.style.clipPath = k ? `inset(${(b.top - s.top) * k}px ${(s.right - b.right) * k}px ${(s.bottom - b.bottom) * k}px ${(b.left - s.left) * k}px round ${18 * k}px)` : "";
      };
      addEventListener("resize", paintClip, { signal });
      const outwards = [...left].reverse().flatMap((l, i) => [l, right[i]]).filter(Boolean);
      const tl = gsap.timeline({ defaults: { ease: "none" } });
      tl.to([content, bottom], { autoAlpha: 0, duration: 0.7 }, 0)
        .to(shade, { opacity: 0, duration: 0.9 }, 0.3)
        .set(layer, { pointerEvents: "none" }, 0.4)
        .to(clip, { k: 1, duration: 1.3, ease: "zacamil", onUpdate: paintClip }, 0.2)
        .fromTo(pic, { scale: 1 }, { scale: mobile() ? 0.92 : 0.8, duration: 1.3, ease: "zacamil" }, 0.2)
        .add(warpIn(outwards, { stagger: 0.07 }), 1)
        .add(rise(qa(".hero-rise", intro)), 1.8);
      ScrollTrigger.create({ animation: tl, trigger: root, start: 0, end: () => "+=" + innerHeight * (mobile() ? 0.6 : 0.8), scrub: 0.3 });
      const atEnd = () => tl.progress() > 0.99;
      warpHover(left, atEnd, signal);
      warpHover(right, atEnd, signal);
      warpHover(head, () => tl.progress() === 0, signal);
    }

    function done() {
      gsap.ticker.remove(follow);
      outline.remove();
      if (loader) loader.style.display = "none";
      root.style.overflow = "";
      circleWidth();
      ctx.add(scrollPlay);
      // The page had no scrollbar while the opening held it; pins further down measured it 15px too wide.
      ScrollTrigger.refresh();
    }

    // 02's opening.
    function play(loader: HTMLDivElement) {
      const square = q(".hero-square", loader), mark = q(".hero-mark", loader), icon = q(".hero-icon", loader);
      const text = q(".hero-ltext", loader), wordmark = q(".hero-wordmark", loader), wrap = q(".hero-lwrap", loader);
      const word = lettersOf(q("svg", wordmark));
      document.body.append(outline);
      gsap.set(qa(".hero-rise", layer).concat(heroCards), { autoAlpha: 0 });
      gsap.set(head.map((l) => l.path), { visibility: "hidden" });
      gsap.set(text, { opacity: 0 });
      gsap.set(wrap, { backgroundColor: "transparent" });
      gsap.set(square, { width: "0%", height: "0%" });
      gsap.set(icon, { overflow: "hidden" });
      gsap.set(mark, { autoAlpha: 0, yPercent: 100, rotation: 70, transformOrigin: "50% 50%" });
      gsap.set(word.map((l) => l.path), { autoAlpha: 0 });
      follow = () => { const b = wrap.getBoundingClientRect(); gsap.set(outline, { left: b.left, top: b.top, width: b.width, height: b.height }); };
      gsap.ticker.add(follow);
      const m = q(".hero-linner", wrap).getBoundingClientRect().width, v = text.getBoundingClientRect().width;
      const x = gsap.timeline({ defaults: { ease: "loaderEase" } });
      x.to(square, { width: "100%", height: "100%", duration: 0.8 }, 0)
        .to(mark, { autoAlpha: 1, yPercent: 0, rotation: 0, duration: 0.8 }, 0)
        .set(wrap, { backgroundColor: "var(--color-ember)" }, ">")
        .set(outline, { autoAlpha: 1 }, ">")
        .to(text, { opacity: 1, duration: 0.3 }, "<")
        .to(wrap, { width: m, duration: 0.8 }, "<")
        .add(warpIn(word, { stagger: 0.03, fill: null, steps: 4 }), "<")
        .set(wrap, { justifyContent: "flex-end" }, "+=0.15")
        .to(wrap, { width: v, duration: 0.3 });
      const ns = "http://www.w3.org/2000/svg";
      const hole = document.createElementNS(ns, "rect");
      const shape = { x: 0, y: 0, w: 0, h: 0, rx: 8 };
      const paint = () => { gsap.set(hole, { attr: { x: shape.x, y: shape.y, width: shape.w, height: shape.h, rx: shape.rx } }); gsap.set(text, { left: shape.x, top: shape.y, width: shape.w, height: shape.h }); };
      // The box and wordmark leave the loader, which is then masked with a hole where the box is.
      x.add(() => {
        const box = text.getBoundingClientRect(), c = wordmark.getBoundingClientRect();
        document.body.append(text, wordmark);
        gsap.set(text, { position: "fixed", zIndex: 1001, left: box.left, top: box.top, width: box.width, height: box.height, margin: 0 });
        gsap.set(wordmark, { position: "fixed", zIndex: 1002, left: c.left, top: c.top, width: c.width, height: c.height });
        Object.assign(shape, { x: box.left, y: box.top, w: box.width, h: box.height, rx: 8 });
        svgMask = document.createElementNS(ns, "svg");
        svgMask.setAttribute("class", "hero-mask-svg");
        svgMask.setAttribute("aria-hidden", "true");
        svgMask.innerHTML = `<defs><mask id="heroRevealMask" maskUnits="userSpaceOnUse" maskContentUnits="userSpaceOnUse" x="0" y="0" width="${innerWidth}" height="${innerHeight}" style="mask-type: luminance"><rect x="0" y="0" width="${innerWidth}" height="${innerHeight}" fill="white"/></mask></defs>`;
        svgMask.querySelector("mask")!.append(hole);
        document.body.append(svgMask);
        paint();
        loader.style.setProperty("mask", "url(#heroRevealMask)");
        loader.style.setProperty("-webkit-mask", "url(#heroRevealMask)");
      });
      const windowRect = () => { const w = Math.min(innerWidth * (innerWidth < 768 ? 0.84 : 0.56), 900), h = Math.max((w * 210) / 1080, 150); return { x: (innerWidth - w) / 2, y: (innerHeight - h) / 2, w, h }; };
      // Step one: to the rounded window in the middle, the box's orange giving way; the photo settles from a zoom.
      x.addLabel("window")
        .to(shape, { x: () => windowRect().x, y: () => windowRect().y, w: () => windowRect().w, h: () => windowRect().h, rx: 18, duration: 1, onUpdate: paint }, "window")
        .to(text, { backgroundColor: "transparent", duration: 0.6 }, "window")
        .to([wordmark, outline], { opacity: 0, duration: 0.6 }, "window")
        .fromTo(bg, { scale: 1.25 }, { scale: 1, duration: 2.6, ease: "power3.out" }, "window")
        // Step two, after a beat: past the screen edges, while the hero rises.
        .to(shape, { x: -24, y: -24, w: () => innerWidth + 48, h: () => innerHeight + 48, rx: 0, duration: 1.2, ease: "power3.inOut", onUpdate: paint }, "window+=1.35")
        .add(() => ctx.add(heroIntro), "window+=1.35")
        .add(() => { text.remove(); wordmark.remove(); svgMask?.remove(); done(); });
    }

    // No opening when it already played, a #section was asked for, or motion is reduced.
    const opening = loader && !reduced && !(location.hash && location.hash !== "#top");
    played = true;
    if (!opening) {
      if (loader) loader.style.display = "none";
      document.fonts.ready.then(() => alive && circleWidth());
      if (!reduced) ctx.add(scrollPlay);
    } else {
      root.style.overflow = "hidden";
      scrollTo({ top: 0, behavior: "instant" });
      const key = q<HTMLImageElement>(".hero-key");
      let started = false;
      const start = () => { if (alive && !started) { started = true; ctx.add(() => play(loader)); } };
      Promise.all([document.fonts.ready, key.decode().catch(() => {})]).then(start);
      const fallback = setTimeout(() => document.fonts.ready.then(start), 1500);
      signal.addEventListener("abort", () => clearTimeout(fallback));
    }

    return () => {
      alive = false;
      abort.abort();
      gsap.ticker.remove(follow);
      ctx.revert();
      outline.remove();
      svgMask?.remove();
      document.querySelectorAll("body > .hero-ltext, body > .hero-wordmark").forEach((n) => n.remove());
      root.style.overflow = "";
    };
  }, []);

  return (
    <>
      {showLoader && (
        <div ref={loaderRef} className="hero-loader" aria-hidden>
          <div className="hero-lwrap">
            <div className="hero-linner">
              <div className="hero-icon">
                <div className="hero-square" />
                <div className="hero-mark">
                  <svg viewBox="0 0 32 32">
                    <circle cx="16" cy="16" r="10" fill="none" stroke="currentColor" strokeWidth="1.6" strokeDasharray="3 2.4" />
                    <circle cx="16" cy="16" r="4.2" fill="currentColor" />
                  </svg>
                </div>
              </div>
              <div className="hero-ltext">
                <div className="hero-wordmark"><Title lines={["LAST SEEN WELL"]} hits={false} /></div>
              </div>
            </div>
          </div>
        </div>
      )}
      <section ref={trackRef} id="top" className="hero-track">
        <div className="hero-stage">
          <div className="hero-bgw">
            <div className="hero-bg">
              <div className="hero-pic">
                <Image
                  src={keyart}
                  alt="Rhea, a paramedic, in the foreground; Julian, Leo, Vance and others walk out of the dark behind her"
                  fill
                  preload
                  fetchPriority="high"
                  placeholder="blur"
                  sizes="100vw"
                  className="hero-key object-cover object-[50%_12%] md:object-[50%_18%]"
                />
                {STILLS.map((s) => <Image key={s.src} src={s} alt="" fill sizes="100vw" className="hero-still object-cover" />)}
              </div>
            </div>
          </div>

          {/* 01's window layout: the photo closes into the gap between the halves of the title. */}
          <div className="hero-intro">
            <div className="hero-titlew">
              <div className="hero-title" aria-hidden>
                <Title lines={["LAST SEEN"]} className="hero-title-l" />
                <span className="hero-pw" />
                <Title lines={["WELL"]} className="hero-title-r" />
              </div>
              <div className="hero-powered"><Facts /></div>
            </div>
            <div className="hero-ctaw"><Ctas /></div>
            <div className="hero-desc"><Copy /></div>
          </div>

          {/* 02's full-screen hero over the photo. */}
          <div className="hero-layer">
            <div className="hero-shade" />
            <div className="hero-content">
              <div className="hero-left">
                <h1 className="hero-h1" aria-label={TITLE}><Title lines={["LAST SEEN", "WELL"]} /></h1>
                <Copy />
                <Ctas />
                <Facts />
              </div>
              <div className="hero-right">
                {STATS.map(([label, value]) => (
                  <Mask key={label}>
                    <div className="hero-stat hero-rise">
                      <span className="hero-stat-label">{label}</span>
                      <span className="hero-stat-value">{value}</span>
                    </div>
                  </Mask>
                ))}
              </div>
            </div>
            <div className="hero-bottom">
              {cards.map((c) => (
                <a key={c.title} href="#play" className="hero-card">
                  <span className="hero-card-pic"><Image src={c.img} alt={c.alt} fill sizes="240px" className="object-cover" /></span>
                  <span className="hero-card-label">{c.title} <ArrowRight size={16} weight="bold" /></span>
                </a>
              ))}
            </div>
          </div>
        </div>
      </section>
    </>
  );
}
