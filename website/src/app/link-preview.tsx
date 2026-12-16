"use client";

import * as HoverCard from "@radix-ui/react-hover-card";
import { AnimatePresence, motion, useMotionValue, useReducedMotion, useSpring } from "motion/react";
import { useState, type ReactNode } from "react";
import previews from "@/content/previews.json";

/*
  Aceternity UI's Link Preview (ui.aceternity.com/components/link-preview): pointing at or focusing an outbound link
  springs a small screenshot of the page above it, drifting with the pointer. Changes from the original:
  - Screenshots are local (public/previews, listed in src/content/previews.json), so they show at once and the reader's
    hover is not sent to a third party. A link without one falls back to the original's live Microlink screenshot.
  - The image is fetched when the reader first points at or focuses the link, not for every link on mount: the world
    page has dozens, and Microlink's free tier allows 50 a day.
  - The card renders in a portal (the links sit inside <p>), is hidden from screen readers and the tab order (it repeats
    the link), and under reduced motion it fades without the spring or the drift.
  Touch opens nothing (Radix ignores touch on hover cards); a tap follows the link.
*/

const W = 200;
const H = 125;

function srcFor(url: string) {
  const file = (previews as Record<string, string>)[url];
  if (file) return `/previews/${file}`;
  const q = new URLSearchParams({
    url,
    screenshot: "true",
    meta: "false",
    embed: "screenshot.url",
    colorScheme: "dark",
    "viewport.isMobile": "true",
    "viewport.deviceScaleFactor": "1",
    "viewport.width": String(W * 3),
    "viewport.height": String(H * 3),
  });
  return `https://api.microlink.io/?${q}`;
}

/** An outbound link that previews its page on hover and keyboard focus. Opens in a new tab. */
export function LinkPreview({ url, children, className }: { url: string; children: ReactNode; className?: string }) {
  const [open, setOpen] = useState(false);
  const [src, setSrc] = useState<string>();
  const reduce = useReducedMotion();
  const x = useMotionValue(0);
  const translateX = useSpring(x, { stiffness: 100, damping: 15 });

  // Warm the image during the 50 ms open delay.
  const warm = () => {
    if (src) return;
    const s = srcFor(url);
    new Image().src = s;
    setSrc(s);
  };

  return (
    <HoverCard.Root openDelay={50} closeDelay={100} onOpenChange={setOpen}>
      <HoverCard.Trigger
        href={url}
        target="_blank"
        rel="noreferrer"
        className={className}
        onPointerEnter={warm}
        onFocus={warm}
        onMouseMove={(e) => {
          if (reduce) return;
          const r = e.currentTarget.getBoundingClientRect();
          x.set((e.clientX - r.left - r.width / 2) / 2); // half the offset from centre, so the drift stays subtle
        }}
      >
        {children}
      </HoverCard.Trigger>
      <HoverCard.Portal>
        <HoverCard.Content side="top" align="center" sideOffset={10} className="z-50 [transform-origin:var(--radix-hover-card-content-transform-origin)]">
          <AnimatePresence>
            {open && src && (
              <motion.div
                initial={reduce ? { opacity: 0 } : { opacity: 0, y: 20, scale: 0.6 }}
                animate={reduce ? { opacity: 1 } : { opacity: 1, y: 0, scale: 1, transition: { type: "spring", stiffness: 260, damping: 20 } }}
                exit={reduce ? { opacity: 0 } : { opacity: 0, y: 20, scale: 0.6 }}
                className="rounded-xl shadow-xl shadow-black/40"
                style={{ x: reduce ? 0 : translateX }}
                aria-hidden
              >
                <a href={url} target="_blank" rel="noreferrer" tabIndex={-1} className="block rounded-xl bg-ink-2 p-1 ring-1 ring-paper/10 transition hover:ring-ember/60" style={{ fontSize: 0 }}>
                  {/* eslint-disable-next-line @next/next/no-img-element -- static export, and a remote fallback */}
                  <img src={src} width={W} height={H} alt="" className="h-[125px] w-[200px] rounded-lg bg-ink object-cover object-top" />
                </a>
              </motion.div>
            )}
          </AnimatePresence>
        </HoverCard.Content>
      </HoverCard.Portal>
    </HoverCard.Root>
  );
}
