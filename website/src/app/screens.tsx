"use client";

import { useEffect, useRef, useState } from "react";
import Image from "next/image";
import { ArrowLeft, ArrowRight, X } from "@phosphor-icons/react";
import { gsap } from "gsap";
import { Flip } from "gsap/Flip";
import { ScrollTrigger } from "gsap/ScrollTrigger";

import s01 from "@/assets/screens/01.jpg";
import s02 from "@/assets/screens/02.jpg";
import s03 from "@/assets/screens/03.jpg";
import s04 from "@/assets/screens/04.jpg";
import s05 from "@/assets/screens/05.jpg";
import s06 from "@/assets/screens/06.jpg";
import "./screens.css";

/**
 * Stock stand-ins until the game's own captures exist (Mixkit, free licence: clips 43385, 1795, 39773, 39838, 3198, 10458).
 * To swap one: replace public/screens/NN.mp4 and src/assets/screens/NN.jpg, then fix its alt text.
 */
const SHOTS = [
  { still: s01, alt: "A woman on a sofa at night, lit by her phone", caption: "Prologue, 21:52. You type her last message, one key at a time." },
  { still: s02, alt: "A black phone lying on wooden slats", caption: "The phone on the floor." },
  { still: s03, alt: "Hands holding a phone open on a chat", caption: "Rhea and the message she says she never saw." },
  { still: s04, alt: "A man in a shirt and tie at a computer in an office at night", caption: "Vance, Wednesday, 08:14." },
  { still: s05, alt: "A man smiling over coffee at a kitchen counter", caption: "Leo’s kitchen." },
  { still: s06, alt: "A woman tying her hair in front of a tiled bathroom wall", caption: "The evening before." },
].map((s, i) => ({ ...s, video: `/screens/${String(i + 1).padStart(2, "0")}.mp4` }));

const N = SHOTS.length;
const LAST = N - 1;
const mobile = () => matchMedia("(max-width: 900px)").matches;

/** A label that rolls the old text up and out as the new text comes in from below. */
function Roll({ text, className = "" }: { text: string; className?: string }) {
  const [[cur, prev], set] = useState<[string, string | null]>([text, null]);
  if (text !== cur) set([text, cur]);
  return (
    <span className={`shots-roll ${className}`}>
      {prev !== null && <span key={`o${prev}`} className="shots-roll-out" aria-hidden>{prev}</span>}
      <span key={`i${cur}`} className={prev !== null ? "shots-roll-in" : undefined}>{cur || " "}</span>
    </span>
  );
}

/**
 * The screenshots: a sticky stage scrubbed by scroll. A full-screen clip (stepping backwards through the
 * set) shrinks into the first thumbnail, the row opens out, then hovering a thumbnail picks the clip
 * playing darkened behind it and clicking plays it large. Phones swipe the row instead.
 * Without JS, or with reduced motion, it is the finished row.
 */
export function Screens() {
  const root = useRef<HTMLElement>(null);
  const track = useRef<HTMLDivElement>(null);
  const fullEl = useRef<HTMLDivElement>(null);
  const fullItems = useRef<HTMLDivElement>(null);
  const thumbs = useRef<HTMLDivElement>(null);
  const list = useRef<HTMLUListElement>(null);
  const cursor = useRef<HTMLDivElement>(null);
  const dialog = useRef<HTMLDialogElement>(null);
  const fullVids = useRef<HTMLVideoElement[]>([]);
  const prevVids = useRef<HTMLVideoElement[]>([]);
  const live = useRef(true);

  const [full, setFull] = useState(false); // the full-screen clip is up (the intro), not the row
  const [t, setT] = useState(true); // interaction mode: the row can be picked from
  const [q, setQ] = useState(0); // which clip the full-screen frame shows
  const [l, setL] = useState(0); // the picked thumbnail
  const [watch, setWatch] = useState(false); // the pointer is on a thumbnail
  const [over, setOver] = useState(false); // the pointer is on the stage
  const [inView, setInView] = useState(false);
  const [open, setOpen] = useState<number | null>(null);

  // Scroll progress drives the timeline; it also picks the full-screen clip and switches interaction on.
  useEffect(() => {
    gsap.registerPlugin(Flip, ScrollTrigger);
    const mm = gsap.matchMedia();
    mm.add({ mob: "(max-width: 900px)", ok: "(prefers-reduced-motion: no-preference)" }, (ctx) => {
      if (!ctx.conditions!.ok) return;
      const small = !!ctx.conditions!.mob;
      const items = gsap.utils.toArray<HTMLElement>(".shots-thumb", list.current);
      let lastQ = -1;

      const progress = (p: number) => {
        const k = gsap.utils.clamp(0, 1, gsap.utils.mapRange(0.01, 0.4, 0, 1, p));
        const nq = LAST - Math.round(k * LAST);
        if (nq !== lastQ) setQ((lastQ = nq));
        const nt = p > 0.66;
        if (nt === live.current) return;
        live.current = nt;
        setT(nt);
        if (!nt) {
          setL(0);
          list.current!.scrollLeft = 0;
        }
      };

      const build = () => {
        const tl = gsap.timeline();
        gsap.set(items, { clearProps: true });
        thumbs.current!.classList.add("intro");
        const fit = Flip.fit(fullEl.current, items[0], { duration: 1, ease: "power3.inOut", simple: true }) as gsap.core.Tween;
        const state = Flip.getState(items);
        thumbs.current!.classList.remove("intro");
        const from = Flip.from(state, { duration: small ? 0.5 : 1, ease: small ? "power3.out" : "power2.out", simple: true });
        tl.add(fit, 0)
          .to(fullItems.current, { scale: 1.4, duration: 0.7, ease: "sine.in" }, 0)
          .to(fullItems.current, { scale: 1, duration: 0.3, ease: "sine.out" }, ">")
          .call(() => setFull(true), [], ">-=0.01")
          .call(() => setFull(false), [], "<+=0.01")
          .add(from, ">");
        return tl.call(() => {}, [], small ? ">+=0.5" : ">+=0.2");
      };

      let tl: gsap.core.Timeline;
      let st: ScrollTrigger;
      const make = () => {
        setFull(true);
        live.current = true;
        tl = build();
        st = ScrollTrigger.create({ trigger: track.current, start: "top top", end: "bottom bottom", scrub: true, animation: tl, onUpdate: (s) => progress(s.progress) });
        progress(st.progress);
      };
      make();

      // The row's geometry depends on the width, so rebuild when it changes (not on a phone's toolbar resize).
      let w = innerWidth;
      let timer = 0;
      const onResize = () => {
        if (innerWidth === w) return;
        w = innerWidth;
        clearTimeout(timer);
        timer = window.setTimeout(
          () =>
            ctx.add(() => {
              st.kill();
              tl.revert();
              make();
            }),
          200,
        );
      };
      addEventListener("resize", onResize);
      return () => {
        removeEventListener("resize", onResize);
        clearTimeout(timer);
        live.current = true;
        setFull(false);
        setT(true);
        setQ(0);
      };
    });
    return () => mm.revert();
  }, []);

  // Play only what is on screen: the focused full-screen clip during the intro, the picked one after.
  useEffect(() => {
    const still = matchMedia("(prefers-reduced-motion: reduce)").matches;
    fullVids.current.forEach((v, i) => (full && inView && i === q && !still ? v.play().catch(() => {}) : v.pause()));
    prevVids.current.forEach((v, i) => {
      if (t && inView && i === l && !still) v.play().catch(() => {});
      else {
        v.pause();
        if (!t) v.currentTime = 0;
      }
    });
  }, [full, inView, q, t, l]);

  useEffect(() => {
    const io = new IntersectionObserver(([e]) => setInView(e.isIntersecting));
    io.observe(root.current!);
    const x = gsap.quickTo(cursor.current, "x", { duration: 0.3, ease: "power3" });
    const y = gsap.quickTo(cursor.current, "y", { duration: 0.3, ease: "power3" });
    const move = (e: PointerEvent) => {
      x(e.clientX);
      y(e.clientY);
    };
    addEventListener("pointermove", move, { passive: true });
    return () => {
      io.disconnect();
      removeEventListener("pointermove", move);
    };
  }, []);

  const pick = (i: number) => {
    if (!t) return;
    setL(i);
    setWatch(true);
  };
  const play = (i: number) => {
    if (!t) return;
    setOpen(i);
    dialog.current!.showModal();
  };
  // Arrows wrap round. On a phone the row scrolls and the scroll position picks.
  const step = (d: number) => {
    if (!t) return;
    const i = (l + d + N) % N;
    if (!mobile()) return setL(i);
    const items = list.current!.children;
    list.current!.scrollTo({ left: (items[i] as HTMLElement).offsetLeft - (items[0] as HTMLElement).offsetLeft, behavior: "smooth" });
  };
  const onSwipe = () => {
    if (!t || !mobile()) return;
    const el = list.current!;
    setL(Math.min(LAST, Math.round(el.scrollLeft / (el.children[0] as HTMLElement).offsetWidth)));
  };

  const cursorOn = inView && open === null && t && over;

  return (
    <section
      id="screens"
      ref={root}
      aria-labelledby="screens-h"
      className="shots scroll-mt-16 bg-ink-2"
      data-full={full ? "" : undefined}
      data-live={t ? "" : undefined}
      data-cursor={cursorOn ? "" : undefined}
    >
      <h2 id="screens-h" className="sr-only">Screenshots</h2>
      <div ref={track} className="shots-track">
        <div className="shots-sticky">
          <div className="shots-stage">
            <div ref={fullEl} className="shots-full" aria-hidden>
              <div ref={fullItems} className="shots-full-items">
                {SHOTS.map((s, i) => (
                  <div key={s.video} className="shots-full-item" data-on={q === i ? "" : undefined}>
                    <video ref={(v) => void (fullVids.current[i] = v!)} src={s.video} poster={s.still.src} muted loop playsInline preload="none" />
                  </div>
                ))}
              </div>
            </div>

            <div className="shots-previews" aria-hidden>
              {SHOTS.map((s, i) => (
                <div key={s.video} className="shots-preview" data-on={l === i && !full ? "" : undefined}>
                  <video ref={(v) => void (prevVids.current[i] = v!)} src={s.video} poster={s.still.src} muted loop playsInline preload="none" />
                </div>
              ))}
            </div>

            <div ref={thumbs} className="shots-thumbs" onPointerEnter={() => setOver(true)} onPointerLeave={() => setOver(false)}>
              <ul ref={list} className="shots-list" onScroll={onSwipe}>
                {SHOTS.map((s, i) => (
                  <li
                    key={s.video}
                    className="shots-thumb"
                    data-sel={t && l === i ? "" : undefined}
                    onMouseEnter={() => pick(i)}
                    onMouseLeave={() => setWatch(false)}
                  >
                    <div className="shots-inner">
                      <Image src={s.still} alt={s.alt} placeholder="blur" sizes="(min-width: 901px) 25vw, 20rem" />
                    </div>
                    <button type="button" aria-label={`Play: ${s.caption}`} aria-pressed={t && l === i} tabIndex={t ? 0 : -1} onClick={() => play(i)} />
                  </li>
                ))}
              </ul>
            </div>

            <div className="shots-ui">
              <Roll className="shots-cat" text={t ? `${l + 1} / ${N}` : ""} />
              <Roll className="shots-title" text={t ? SHOTS[l].caption : ""} />
              <nav className="shots-arrows" aria-label="Screenshots">
                <button type="button" aria-label="Previous screenshot" tabIndex={t ? 0 : -1} onClick={() => step(-1)}>
                  <ArrowLeft size={22} />
                </button>
                <button type="button" aria-label="Next screenshot" tabIndex={t ? 0 : -1} onClick={() => step(1)}>
                  <ArrowRight size={22} />
                </button>
              </nav>
            </div>
          </div>
        </div>
      </div>

      <div ref={cursor} className="shots-cursor" aria-hidden>
        <i />
        {watch ? "Watch the clip" : "Select a scene"}
      </div>

      <dialog ref={dialog} className="shots-dialog" aria-label="Clip" onClose={() => setOpen(null)} onClick={(e) => e.target === e.currentTarget && dialog.current!.close()}>
        {open !== null && (
          <>
            <video src={SHOTS[open].video} poster={SHOTS[open].still.src} controls autoPlay loop muted playsInline />
            <div className="shots-dialog-bar">
              <p>{SHOTS[open].caption}</p>
              <button type="button" aria-label="Close" onClick={() => dialog.current!.close()}>
                <X size={22} />
              </button>
            </div>
          </>
        )}
      </dialog>
    </section>
  );
}
