"use client";

import { useEffect, useRef } from "react";
import Image, { type StaticImageData } from "next/image";
import Link from "next/link";
import { ArrowUpRight } from "@phosphor-icons/react";

import "./links.css";

export type MorePage = { href: string; img: StaticImageData; pos: string; title: string; text: string };

/* The links to the other two pages: Animus's colour cards (animusstudios.com) in Roboto's hairline box
   (robotostudio.com), moved as variation 03 "Bands" in details-variations/links-animus-roboto.
   The heading sits beside a field of hairlines that spring away from the pointer; each page is a full-width
   band that slides in from the right as the box scrolls up and stops in place, the second one lagging. */
export function Links({ pages }: { pages: MorePage[] }) {
  const root = useRef<HTMLElement>(null);

  useEffect(() => {
    const el = root.current!;
    const stopDrift = drift(el, [...el.querySelectorAll<HTMLElement>(".links-card")]);
    const stopLines = lines(el.querySelector<HTMLElement>(".links-lines")!);
    return () => {
      stopDrift();
      stopLines();
    };
  }, []);

  return (
    <section ref={root} aria-labelledby="links-h" className="links-sec">
      <div className="links-frame">
        <div className="links-head">
          <h2 id="links-h" className="font-display text-[clamp(3rem,6vw,5.5rem)] uppercase leading-[0.9]">
            Keep reading
          </h2>
        </div>
        <div className="links-field">
          <div className="links-lines" aria-hidden="true" />
        </div>
        <div className="links-row">
          {pages.map((p, i) => (
            <div key={p.href} className="links-cell">
              <Link href={p.href} className="links-card" data-i={i}>
                <span className="links-sheen" aria-hidden="true" />
                <div className="links-body">
                  <div className="links-photo">
                    <Image src={p.img} alt="" placeholder="blur" sizes="(min-width: 1001px) 36vw, 80vw" style={{ objectPosition: p.pos }} />
                  </div>
                  <span className="links-num font-mono">{String(i + 1).padStart(2, "0")}</span>
                  <h3 className="links-title font-display uppercase">{p.title}</h3>
                  <p className="links-text">{p.text}</p>
                  <div className="links-go-wrap">
                    <span className="links-go" aria-hidden="true">
                      <ArrowUpRight size={16} />
                    </span>
                  </div>
                </div>
              </Link>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}

/* Animus's scrollpal (renderOne): f is the distance from the viewport's centre to the box's middle, in tenths of
   the window width; each card eases toward f at its own rate (lerp 2.5, then 4) and moves -5 × (f + 2) rem
   sideways, Animus's rem being a 168th of the window width. Clamped at 0 (pal-reverse-clamp), so the bands arrive
   from the right and stop. Desktop only and off with reduced motion: on phones the bands are a carousel. */
function drift(box: HTMLElement, cards: HTMLElement[]) {
  const desktop = matchMedia("(min-width: 1001px)");
  const still = matchMedia("(prefers-reduced-motion: reduce)");
  const moves = cards.map((el, i) => ({ el, lerp: [2.5, 4][i] ?? 4, f: 0 }));
  let offset = 0;
  const measure = () => {
    const r = box.getBoundingClientRect();
    offset = r.top + scrollY + r.height / 2;
  };
  measure();
  const timer = setInterval(measure, 300);
  let raf = 0;
  const render = () => {
    raf = requestAnimationFrame(render);
    const on = desktop.matches && !still.matches;
    const f = ((scrollY + innerHeight / 2 - offset) / innerWidth) * 10;
    for (const m of moves) {
      m.f += (f - m.f) / m.lerp;
      m.el.style.transform = on ? `translateX(${Math.max(-5 * (m.f + 2), 0) * (innerWidth / 168)}px)` : "";
    }
  };
  render();
  return () => {
    cancelAnimationFrame(raf);
    clearInterval(timer);
  };
}

/* Roboto's InteractiveLines (horizontal, distribution "start"): one 1px line per 15px of height, packed toward the
   top (base = (n / (L - 1))² × height). While the pointer is inside, each line within 180px of it is pushed away by
   60 × (1 - distance / 180)²; when it leaves, all return. Each line follows its target on a spring with Motion's
   values (stiffness 150, damping 25, mass 0.5), integrated here instead of adding Motion. Off with reduced motion. */
function lines(box: HTMLElement) {
  const RADIUS = 180, SPREAD = 60, SPACING = 15, K = 150, C = 25, M = 0.5;
  let items: { el: HTMLElement; base: number; y: number; v: number }[] = [];
  let resting = true;
  let pointer = 0;
  let height = -1;
  let raf = 0;
  let last = 0;

  const goal = (base: number) => {
    if (resting) return base;
    const t = base - pointer;
    const n = Math.abs(t);
    return n < RADIUS ? base + SPREAD * (1 - n / RADIUS) ** 2 * Math.sign(t) : base;
  };
  const build = () => {
    const V = box.clientHeight;
    if (V === height) return;
    height = V;
    const L = Math.ceil(V / SPACING);
    items = Array.from({ length: L }, (_, n) => {
      const e = n / (L - 1 || 1);
      const el = document.createElement("i");
      const base = e * e * V;
      el.style.transform = `translateY(${base}px)`;
      return { el, base, y: base, v: 0 };
    });
    box.replaceChildren(...items.map((it) => it.el));
  };
  const tick = (now: number) => {
    const dt = Math.min((now - last) / 1000, 1 / 30);
    last = now;
    let moving = false;
    for (const it of items) {
      const g = goal(it.base);
      for (let s = 0; s < 4; s++) {
        it.v += ((-K * (it.y - g) - C * it.v) / M) * (dt / 4);
        it.y += it.v * (dt / 4);
      }
      // Motion's rest thresholds: restSpeed 0.01, restDelta 0.001.
      if (Math.abs(it.v) < 0.01 && Math.abs(it.y - g) < 0.001) {
        it.y = g;
        it.v = 0;
      } else moving = true;
      it.el.style.transform = `translateY(${it.y}px)`;
    }
    raf = moving ? requestAnimationFrame(tick) : 0;
  };
  const kick = () => {
    if (raf) return;
    last = performance.now();
    raf = requestAnimationFrame(tick);
  };
  const at = (y: number) => {
    pointer = y - box.getBoundingClientRect().top;
    resting = false;
    kick();
  };
  const rest = () => {
    resting = true;
    kick();
  };
  const onMouse = (e: MouseEvent) => at(e.clientY);
  const onTouch = (e: TouchEvent) => e.touches[0] && at(e.touches[0].clientY);

  build();
  const ready = setTimeout(() => box.classList.add("ready"), 50);
  addEventListener("resize", build);
  const still = matchMedia("(prefers-reduced-motion: reduce)").matches;
  if (!still) {
    box.addEventListener("mousemove", onMouse);
    box.addEventListener("mouseleave", rest);
    box.addEventListener("touchmove", onTouch, { passive: true });
    box.addEventListener("touchend", rest);
  }
  return () => {
    clearTimeout(ready);
    cancelAnimationFrame(raf);
    removeEventListener("resize", build);
    box.removeEventListener("mousemove", onMouse);
    box.removeEventListener("mouseleave", rest);
    box.removeEventListener("touchmove", onTouch);
    box.removeEventListener("touchend", rest);
  };
}
