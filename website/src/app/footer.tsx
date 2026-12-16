"use client";

import Image from "next/image";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { useEffect, useRef } from "react";
import gsap from "gsap";
import { ScrollTrigger } from "gsap/ScrollTrigger";
import { LinkPreview } from "./link-preview";
import { REPO, wrap } from "./site";
import "./footer.css";

gsap.registerPlugin(ScrollTrigger);

/* forpeople's footer (Details forpeople-221af7; their Footer and ImgVid components, component-BVdvHygt.js 6-39 and
   component-DGSlDuku.js 12484-12543). The footer scrolls up over a video fixed to the screen, which shows only through
   the footer's clip and brightens from 0.3 to 0.8 opacity as the footer comes in. The video plays once the footer's top
   reaches the screen and pauses when it scrolls back out; with reduced motion it stays on its poster.
   footer.mp4 is recorded play from the trailer's opening clip (Saved/Trailer/clips/e00_open, the void deck at night);
   public/footer.jpg is a frame of it. */

const columns: { name: string; title: string; links: [string, string][] }[] = [
  { name: "pages", title: "Pages", links: [["Home", "/"], ["Characters & world", "/world/"], ["The project", "/project/"]] },
  { name: "source", title: "Source", links: [["GitHub", REPO], ["Report a bug", `${REPO}/issues/new`]] },
  { name: "play", title: "Play it", links: [["Download", "/#download"], ["Controls", "/#controls"], ["System requirements", "/#requirements"]] },
];

export function Footer() {
  const ref = useRef<HTMLElement>(null);
  // The footer stays mounted across pages; a new page moves it, so the trigger is made again for each one.
  const path = usePathname();

  useEffect(() => {
    const el = ref.current!;
    const bg = el.querySelector<HTMLElement>(".ftr-bg")!;
    const video = el.querySelector("video")!;
    const still = matchMedia("(prefers-reduced-motion: reduce)").matches;
    gsap.set(bg, { visibility: "hidden" });
    const tween = gsap.fromTo(
      bg,
      { opacity: 0.3 },
      {
        opacity: 0.8,
        duration: 1,
        ease: "none",
        scrollTrigger: {
          trigger: el,
          start: "top bottom",
          end: "bottom bottom",
          scrub: 1.5,
          onEnter: () => {
            gsap.set(bg, { visibility: "visible" });
            if (!still) video.play().catch(() => {});
          },
          onLeaveBack: () => {
            gsap.set(bg, { visibility: "hidden" });
            video.pause();
          },
        },
      },
    );
    return () => {
      tween.scrollTrigger?.kill(true);
      tween.kill();
      video.pause();
    };
  }, [path]);

  return (
    <footer ref={ref} className="ftr">
      <div className="ftr-bg" aria-hidden>
        <video src="/footer.mp4" poster="/footer.jpg" muted loop playsInline preload="none" tabIndex={-1} />
      </div>
      <div className="ftr-content">
        <div className={`${wrap} ftr-grid`}>
          {columns.map((c) => (
            <div key={c.name} className={`ftr-col ftr-col--${c.name}`}>
              <h2 className="ftr-title">{c.title}</h2>
              <ul>
                {c.links.map(([label, href]) => (
                  <li key={href}>{href.startsWith("http") ? <a href={href}>{label}</a> : <Link href={href}>{label}</Link>}</li>
                ))}
              </ul>
            </div>
          ))}
          <div className="ftr-col ftr-col--credit">
            <h2 className="ftr-title">Last Seen Well</h2>
            <p className="ftr-credit">
              Ainsley Woo, 02.180DH Worldbuilding
              <br />
              <LinkPreview url="https://wooainsley.com">wooainsley.com</LinkPreview>
            </p>
            <p>Singapore University of Technology and Design</p>
            <p>Summer 2026</p>
          </div>
          <Image className="ftr-mark" src="/sutd.svg" alt="" width={120} height={46} />
        </div>
      </div>
    </footer>
  );
}
