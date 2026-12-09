"use client";

import { useEffect } from "react";
import { ScrollTrigger } from "gsap/ScrollTrigger";

/* The browser (or Next, after a client navigation) jumps to /#section before the pinned sections above it add their
   scroll length, so the target ends up far below the screen. Rendered last on the page, this jumps again once those
   pins exist, and after every ScrollTrigger refresh, until the reader scrolls on their own. */
export function HashScroll() {
  useEffect(() => {
    const go = () => {
      const el = location.hash.length > 1 && document.getElementById(decodeURIComponent(location.hash.slice(1)));
      if (el) el.scrollIntoView({ behavior: "instant" });
    };
    const inputs = ["wheel", "touchstart", "keydown", "pointerdown"] as const;
    const stop = () => {
      ScrollTrigger.removeEventListener("refresh", go);
      inputs.forEach((t) => removeEventListener(t, stop));
    };
    const raf = requestAnimationFrame(go);
    ScrollTrigger.addEventListener("refresh", go);
    inputs.forEach((t) => addEventListener(t, stop, { once: true, passive: true }));
    return () => {
      cancelAnimationFrame(raf);
      stop();
    };
  }, []);
  return null;
}
