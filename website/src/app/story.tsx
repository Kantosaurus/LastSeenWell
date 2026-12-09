"use client";

import { useEffect, useRef } from "react";
import Image from "next/image";
import Link from "next/link";
import { PlusCircle } from "@phosphor-icons/react";
import gsap from "gsap";
import { ScrollTrigger } from "gsap/ScrollTrigger";
import { SplitText } from "gsap/SplitText";

import cast from "@/assets/cast.webp";
import city01 from "@/assets/story/01.jpg";
import city02 from "@/assets/story/02.jpg";
import city03 from "@/assets/story/03.jpg";
import { StoryTree } from "./story-tree";
import "./story.css";

/* "Welcome to Jacinto": the three you play standing in front of the city's name, the premise in front of them;
   then Iceberg's pinned photo stack and coloured sentence (icebergdoc.org), with the story tree under it.
   The cast is a render of the game's MetaHumans (Scripts/web_cast.py, cut out by tools/cast_cutout.py).
   Photos are Pexels stand-ins until the game has exteriors of Jacinto: 5391879 (housing blocks at night),
   32533880 (canal at night), 32339582 (storm). */
// Name tags on each chest, as % of the cast box (cast_cutout.py prints them for the full image; the box shows 74%).
const TAGS = [
  { name: "Julian", role: "the Echo", left: "14.7%", top: "33.4%" },
  { name: "Rhea", role: "the paramedic", left: "41.7%", top: "40%" },
  { name: "Vance", role: "the architect", left: "77%", top: "31.1%" },
];
const CITY = [
  { img: city01, text: "Jacinto is an island city-state in the late 2040s. Families lease their Echoes by the month, and Aegis owns every mind." },
  { img: city02, text: "Each Echo is scored on how closely it still matches the family’s memory of the dead. At 30 or below, it is flagged." },
  { img: city03, text: "It is the Seventh Month: thirty days that end in a storm, told in a prologue and 22 chapters." },
];

export function Story() {
  const about = useRef<HTMLDivElement>(null);
  const sentence = useRef<HTMLParagraphElement>(null);
  const field = useRef<HTMLDivElement>(null);

  useEffect(() => {
    gsap.registerPlugin(ScrollTrigger, SplitText);
    const el = about.current!;
    const stage = el.querySelector<HTMLElement>(".story-images")!;
    const rail = el.querySelector<HTMLElement>(".story-rail")!;
    const imgs = gsap.utils.toArray<HTMLElement>(".story-img", el);
    const blocks = gsap.utils.toArray<HTMLElement>(".story-block", el);

    // Iceberg's About timeline (D51_WxQ5.js 613-739). Phones get the same pin and crossfade; the rail is desktop only.
    const mm = gsap.matchMedia();
    mm.add({ isDesktop: "(min-width: 1025px)", ok: "(prefers-reduced-motion: no-preference)" }, (ctx) => {
      const { isDesktop, ok } = ctx.conditions!;
      ScrollTrigger.create({ trigger: stage, start: "top top", end: "bottom bottom", endTrigger: el, pin: true });
      if (ok) {
        gsap.timeline({ scrollTrigger: { trigger: stage, start: "top bottom", end: "+=100%", scrub: 0.1 } })
          .from(imgs[0], { yPercent: -50, ease: "none" });
        gsap.timeline({
          scrollTrigger: {
            trigger: el,
            start: () => `top+=${el.getBoundingClientRect().height}px bottom`,
            end: "+=100%",
            scrub: 0.1,
            invalidateOnRefresh: true,
          },
        }).to(imgs[imgs.length - 1], { yPercent: 50, ease: "none" });
      }
      blocks.forEach((b, o) => {
        gsap.set(imgs, { zIndex: 1 });
        gsap.set(imgs[o], { zIndex: 2, opacity: o === 0 ? 1 : 0 });
        gsap.fromTo(imgs[o], { opacity: o === 0 ? 1 : 0 }, {
          opacity: 1,
          ease: "none",
          scrollTrigger: { trigger: b, start: "top 75%", toggleActions: "play none none reverse" },
        });
      });
      if (isDesktop) {
        gsap.timeline({
          scrollTrigger: { trigger: el, start: "top top", end: "bottom bottom", endTrigger: el, toggleActions: "play reverse play reverse", pin: rail },
        })
          .from(rail, { scaleX: 0, duration: ok ? 0.4 : 0, ease: "power2.out" })
          .from(rail.firstElementChild, { opacity: 0, duration: ok ? 0.6 : 0, ease: "power2.out" });
      }
      // The story tree grows along the month: the lanes draw from Day 1, and each crossing, the knot and the endings
      // appear as the lanes reach them (data-at, 0-1, from story-tree.tsx). Each tree (only one shows) is timed to
      // its own place on screen, so it finishes, endings included, while it is still in view.
      if (ok) {
        field.current!.querySelectorAll<SVGSVGElement>(".story-tree").forEach((svg) => {
          const tl = gsap.timeline({ scrollTrigger: { trigger: svg, start: "top 90%", end: "bottom 95%", scrub: 0.75 } });
          gsap.utils.toArray<SVGElement>("[data-at]", svg).forEach((m) => {
            const at = Number(m.dataset.at);
            if (m.tagName === "circle") {
              tl.fromTo(m, { opacity: 0 }, { opacity: 1, duration: 0.02, ease: "none" }, Math.min(at, 0.98));
            } else {
              const d = m.classList.contains("tree-lane") ? 0.84 : m.classList.contains("tree-end") ? 0.11 : 0.08;
              tl.fromTo(m, { strokeDasharray: 1, strokeDashoffset: 1 }, { strokeDashoffset: 0, duration: d, ease: "none" }, at);
            }
          });
        });
      }
      ScrollTrigger.sort();
    });

    // Iceberg's Sentence (D51_WxQ5.js 808-832): each character scrubs from muted to full colour.
    // It tweens --p, not color, so the light theme's swapped colours still apply.
    let split: SplitText | undefined, tl: gsap.core.Timeline | undefined, dead = false;
    document.fonts.ready.then(() => {
      if (dead || !sentence.current) return;
      split = SplitText.create(sentence.current, { type: "words,chars", charsClass: "chars" });
      tl = gsap.timeline({ scrollTrigger: { trigger: sentence.current, start: "top 90%", end: "bottom 60%", scrub: 0.75 } })
        .to(split.chars, { "--p": 1, stagger: 0.1, ease: "none" }, 0.1);
    });

    return () => {
      dead = true;
      mm.revert();
      tl?.scrollTrigger?.kill();
      tl?.kill();
      split?.revert();
    };
  }, []);

  return (
    <section id="story" aria-labelledby="story-h" className="scroll-mt-16">
      <div className="story-stage">
        <h2 id="story-h" className="story-title font-display uppercase">
          <span className="story-title-small">Welcome to</span>
          <span className="story-title-big">Jacinto</span>
        </h2>
        <div className="story-cast">
          <Image src={cast} alt="Rhea, Julian and Vance" sizes="(max-width: 767px) 92vw, 48rem" />
          {TAGS.map((t) => (
            <span key={t.name} aria-hidden className="story-tag" style={{ left: t.left, top: t.top }}>
              <span className="font-display uppercase">{t.name}</span>
              <span className="font-serif italic">{t.role}</span>
            </span>
          ))}
        </div>
        <p className="story-premise">
          A cinematic story-driven game in a city where people rent digital copies of the dead, called Echoes. Over one
          month, you live three lives: a paramedic holding on to her mother’s copy, an Echo fighting to exist, and the
          architect tasked with erasing them.
        </p>
      </div>

      <div ref={about} className="story-about">
        <div className="story-images" aria-hidden>
          {CITY.map((c) => (
            <Image key={c.img.src} src={c.img} alt="" placeholder="blur" sizes="100vw" className="story-img" />
          ))}
        </div>
        <div className="story-grid" aria-hidden />
        <div className="story-wrapper">
          {CITY.map((c, i) => (
            <div key={c.text} className="story-block">
              <span className="story-num">0{i + 1}.</span>
              <p className="story-text">{c.text}</p>
            </div>
          ))}
        </div>
        <Link href="/world/" className="story-rail">
          <span className="story-rail-inner">
            Characters &amp; world
            <PlusCircle size={26} weight="fill" aria-hidden />
          </span>
        </Link>
      </div>

      <div ref={field} className="story-sentence">
        <p ref={sentence} className="story-sentence-text">Every decision affects the other two.</p>
        <StoryTree />
        <StoryTree vertical />
      </div>
    </section>
  );
}
