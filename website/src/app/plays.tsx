"use client";

import { useEffect, useRef, type CSSProperties } from "react";
import Image, { type StaticImageData } from "next/image";
import gsap from "gsap";
import { ScrollTrigger } from "gsap/ScrollTrigger";

import { itemTitle } from "./site";
import "./plays.css";

export type Play = { img: StaticImageData; alt: string; title: string; body: string[]; still: StaticImageData; stillPos: string };

const OPEN = "polygon(0% 100%, 100% 100%, 100% 0%, 0% 0%)";
const CLOSED = "polygon(0% 100%, 100% 100%, 100% 100%, 0% 100%)";
// Made in UX's ring path (madeinuxstudio.com): starts at the top and runs clockwise.
const RING = "M299 .5a298.499 298.499 0 1 1 0 596.998A298.499 298.499 0 0 1 299 .5Z";
const pad = (i: number) => String(i + 1).padStart(2, "0");

/* "How it plays": Good Fella's step list (good-fella, details.so) on Made in UX's pinned dial (madeinuxstudio.com),
   moved as variation 01 "Scrubbed wipe" in details-variations/play-goodfella-madeinux.
   The stage pins for one screen per beat and snaps to each. Everything follows the scroll: the next still and the
   next screenshot wipe up from the bottom together, the counter rolls, the ring fills, and the square slides down
   the list and turns. Lenis on the originals is replaced by scrub: 1 over native scroll. */
export function Plays({ plays }: { plays: Play[] }) {
  const root = useRef<HTMLDivElement>(null);

  useEffect(() => {
    gsap.registerPlugin(ScrollTrigger);
    const el = root.current!;
    const n = plays.length;
    const pin = el.querySelector<HTMLElement>(".plays-pin")!;
    const inner = el.querySelector<HTMLElement>(".plays-inner")!;
    const sq = el.querySelector<HTMLElement>(".plays-sq")!;
    const path = el.querySelector<SVGPathElement>(".plays-ring path")!;
    const bgs = gsap.utils.toArray<HTMLElement>(".plays-bg", el);
    const shots = gsap.utils.toArray<HTMLElement>(".plays-shot", el);
    const rows = gsap.utils.toArray<HTMLButtonElement>(".plays-step", el);
    const counts = gsap.utils.toArray<HTMLElement>(".plays-count span", el);
    const len = path.getTotalLength();
    const wipe = gsap.utils.interpolate(CLOSED, OPEN);
    const layer = (els: HTMLElement[], c: number, u: number) =>
      els.forEach((e, k) => (e.style.clipPath = k <= c ? OPEN : k === c + 1 ? wipe(u) : CLOSED));
    // Made in UX's counter: the leaving number rises out, the next rises in from below.
    const roll = (k: number, c: number, u: number) => (k < c ? -110 : k === c ? -110 * u : k === c + 1 ? 110 * (1 - u) : 110);
    // Good Fella's square: how far down the list a row sits (0 below 1024px, where the beats share one place).
    const rowY = (i: number) => rows[i].offsetTop - rows[0].offsetTop;
    // The page scrolls smoothly (globals.css); these jumps must not.
    const jump = (y: number) => window.scrollTo({ top: y, behavior: "instant" });

    const mm = gsap.matchMedia();
    mm.add({ ok: "(prefers-reduced-motion: no-preference)", wide: "(min-width: 1200px)" }, (ctx) => {
      const { ok, wide } = ctx.conditions!;
      gsap.set(path, { strokeDasharray: len, strokeDashoffset: len });
      let step = 0;
      const render = (p: number) => {
        if (!ok) p = Math.round(p * (n - 1)) / (n - 1);
        const i = p * (n - 1);
        const c = Math.min(Math.floor(i), n - 1);
        const u = i - c;
        layer(bgs, c, u);
        layer(shots, c, u);
        counts.forEach((e, k) => e.style.setProperty("--y", roll(k, c, u) + "%"));
        path.style.strokeDashoffset = String(len * (1 - p));
        gsap.set(sq, { y: c + 1 < n ? gsap.utils.interpolate(rowY(c), rowY(c + 1), u) : rowY(c), rotation: p * (n - 1) * 90 });
        const s = Math.round(i);
        if (s === step) return;
        step = s;
        rows.forEach((row, k) => {
          row.toggleAttribute("data-active", k === s);
          if (k === s) row.setAttribute("aria-current", "step");
          else row.removeAttribute("aria-current");
        });
      };

      // Made in UX's entry: the stage rises out of the section above it, wide screens only.
      if (ok && wide) {
        gsap.fromTo(inner, { yPercent: -50 }, {
          yPercent: 0,
          ease: "none",
          scrollTrigger: { trigger: el, start: "top bottom", end: () => "+=" + innerHeight, scrub: true },
        });
      }
      const proxy = { p: 0 };
      let st: ScrollTrigger | null = null;
      st = ScrollTrigger.create({
        trigger: pin,
        start: "top top",
        end: () => "+=" + innerHeight * (n - 1),
        pin: true,
        scrub: ok ? 1 : true,
        invalidateOnRefresh: true,
        // On to the next beat in the direction of the last scroll, but stays on a beat it is already on.
        snap: {
          snapTo: (v: number) => {
            const k = v * (n - 1);
            return ((st ? st.direction : 1) > 0 ? Math.ceil(k - 0.02) : Math.floor(k + 0.02)) / (n - 1);
          },
          inertia: false,
          duration: ok ? 1.2 : 0.01,
          // The snap sets the scroll every frame; the page's smooth scrolling would ease each of those and stall it.
          onStart: () => (document.documentElement.style.scrollBehavior = "auto"),
          onInterrupt: () => document.documentElement.style.removeProperty("scroll-behavior"),
          onComplete: () => document.documentElement.style.removeProperty("scroll-behavior"),
        },
        animation: gsap.to(proxy, { p: 1, ease: "none", onUpdate: () => render(proxy.p) }),
      });
      render(0);

      // A beat's row scrolls to that beat.
      const go = (i: number) => {
        const at = { y: scrollY };
        gsap.to(at, { y: st!.start + ((st!.end - st!.start) * i) / (n - 1), duration: ok ? 0.8 : 0, ease: "power3.inOut", onUpdate: () => jump(at.y) });
      };
      const clicks = rows.map((row, i) => {
        const f = () => go(i);
        row.addEventListener("click", f);
        return f;
      });
      return () => rows.forEach((row, i) => row.removeEventListener("click", clicks[i]));
    });
    return () => mm.revert();
  }, [plays]);

  return (
    <div ref={root} className="plays">
      <div className="plays-pin">
        <div className="plays-inner">
          <div className="plays-bgs" aria-hidden>
            {plays.map((p) => (
              <div key={p.title} className="plays-bg">
                <div className="plays-bg-in">
                  <Image src={p.still} alt="" sizes="100vw" className="object-cover" style={{ objectPosition: p.stillPos }} fill />
                </div>
              </div>
            ))}
          </div>
          <div className="plays-grid">
            <div className="plays-left">
              <header className="plays-head">
                <h2 id="play-h" className="plays-h2 font-display uppercase">How it plays</h2>
                <p className="plays-intro text-paper/70">
                  Three people, one month. Their chapters take turns, and each night’s work lands on someone else’s desk by morning.
                </p>
              </header>
              <div className="plays-steps">
                <i className="plays-sq" aria-hidden />
                <ol className="plays-list">
                  {plays.map((p, i) => (
                    <li key={p.title} className="plays-li">
                      <button
                        type="button"
                        className="plays-step"
                        data-active={i === 0 ? "" : undefined}
                        aria-current={i === 0 ? "step" : undefined}
                      >
                        <span className="plays-num font-mono text-paper/60">{pad(i)}</span>
                        <span>
                          <span className={`plays-title ${itemTitle}`}>{p.title}</span>
                          <span className="plays-body font-serif italic text-paper/85">
                            {p.body.map((t) => (
                              <span key={t}>{t}</span>
                            ))}
                          </span>
                        </span>
                      </button>
                    </li>
                  ))}
                </ol>
              </div>
            </div>
            {/* The dial: the ring sits behind the screenshot, so only its top and bottom show. */}
            <div className="plays-dial">
              <div className="plays-ring" aria-hidden>
                <svg viewBox="0 0 598 598">
                  <circle cx="299" cy="299" r="298.5" />
                  <path d={RING} />
                </svg>
                {plays.slice(1).map((p, i) => (
                  <i key={p.title} className="plays-tick" style={{ transform: `rotate(${(i * 360) / (plays.length - 1)}deg) translateY(calc(var(--d) / -2))` }} />
                ))}
              </div>
              <span className="plays-count font-mono" aria-hidden>
                {plays.map((p, i) => (
                  <span key={p.title} style={{ "--y": i ? "110%" : "0%" } as CSSProperties}>{pad(i)}</span>
                ))}
              </span>
              <div className="plays-frame">
                {plays.map((p) => (
                  <div key={p.title} className="plays-shot">
                    <Image src={p.img} alt={p.alt} placeholder="blur" sizes="(min-width: 1024px) 45vw, 100vw" className="object-cover" fill />
                  </div>
                ))}
              </div>
              <span className="plays-total font-mono text-paper/60" aria-hidden>/ {pad(plays.length - 1)}</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
