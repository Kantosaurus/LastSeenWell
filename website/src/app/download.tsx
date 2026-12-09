"use client";

import { useEffect, useLayoutEffect, useRef, useState, type ReactNode } from "react";
import Image, { type StaticImageData } from "next/image";
import { CaretLeft, CaretRight } from "@phosphor-icons/react";

import "./download.css";

export type DownloadTab = { id: string; label: string; panel: ReactNode };

/* "Play it": Visitors' hero (visitors.now, details.so) built as is. A centred column (badge, title, text, two buttons),
   a muted row where Visitors has customer marks, then a photo band with a notched tab strip over one large card.
   Choosing a tab slides the pill to it (spring 0.4 s, bounce 0.2) and swaps the card: the old one fades, shrinks,
   drops 15px and blurs while the new one does the reverse (spring 0.5 s, bounce 0.2), the two overlapping.
   Phones get the label between previous and next arrows that wrap. Motion's springs run here as the CSS linear()
   curves Motion itself emits for them (download.css). A hash naming a tab (#controls) opens it. */
export function Download({
  badge,
  badgeHref,
  intro,
  actions,
  facts,
  note,
  backdrop,
  tabs,
}: {
  badge: string;
  badgeHref: string;
  intro: string;
  actions: ReactNode;
  facts: string[];
  note: ReactNode;
  backdrop: StaticImageData;
  tabs: DownloadTab[];
}) {
  const [index, setIndex] = useState(0);
  const strip = useRef<HTMLDivElement>(null);
  const n = tabs.length;

  // The pill sits under the selected tab. Measured before paint; it only animates once it has a first place.
  useLayoutEffect(() => {
    const el = strip.current!;
    const place = () => {
      const b = el.querySelectorAll<HTMLButtonElement>("[role=tab]")[index];
      el.style.setProperty("--x", `${b.offsetLeft}px`);
      el.style.setProperty("--w", `${b.offsetWidth}px`);
    };
    place();
    const ro = new ResizeObserver(place);
    ro.observe(el);
    const ready = requestAnimationFrame(() => el.classList.add("dl-moving"));
    return () => {
      ro.disconnect();
      cancelAnimationFrame(ready);
    };
  }, [index]);

  // Links such as the header's "Controls" (/#controls) open their tab.
  useEffect(() => {
    const open = () => {
      const i = tabs.findIndex((t) => `#${t.id}` === location.hash);
      if (i >= 0) setIndex(i);
    };
    open();
    addEventListener("hashchange", open);
    return () => removeEventListener("hashchange", open);
  }, [tabs]);

  const onKey = (e: React.KeyboardEvent) => {
    const step = e.key === "ArrowRight" ? 1 : e.key === "ArrowLeft" ? -1 : 0;
    if (!step) return;
    const next = (index + step + n) % n;
    setIndex(next);
    strip.current!.querySelectorAll<HTMLButtonElement>("[role=tab]")[next].focus();
  };

  return (
    <section id="download" aria-labelledby="download-h" className="dl scroll-mt-16 bg-ink-2">
      <div className="dl-top">
        <a href={badgeHref} className="dl-badge">
          <span className="dl-badge-chip">New</span>
          <span className="dl-shimmer">{badge}</span>
          <CaretRight size={16} className="-ml-1" />
        </a>
        <h2 id="download-h" className="font-display text-[clamp(3.5rem,8vw,7rem)] uppercase leading-[0.88]">
          Play it
        </h2>
        <p className="max-w-md text-lg leading-relaxed text-paper/75 [text-wrap:pretty]">{intro}</p>
        <div className="dl-actions">{actions}</div>
        <div className="dl-note">{note}</div>
      </div>

      <ul className="dl-facts" aria-label="Build">
        {facts.map((f) => (
          <li key={f}>{f}</li>
        ))}
      </ul>

      <div className="dl-band">
        <Image src={backdrop} alt="" fill placeholder="blur" sizes="100vw" className="dl-band-img" />
        <div className="dl-notch" ref={strip}>
          <span className="dl-cut dl-cut-l" aria-hidden />
          <span className="dl-cut dl-cut-r" aria-hidden />
          <div className="dl-tabs" role="tablist" aria-label="Before you play" onKeyDown={onKey}>
            <span className="dl-pill" aria-hidden />
            {tabs.map((t, i) => (
              <button
                key={t.id}
                type="button"
                role="tab"
                id={`${t.id}-tab`}
                aria-selected={i === index}
                aria-controls={t.id}
                tabIndex={i === index ? 0 : -1}
                className="dl-tab"
                onClick={() => setIndex(i)}
              >
                {t.label}
              </button>
            ))}
          </div>
          <div className="dl-step">
            <button type="button" className="dl-arrow" aria-label="Previous" onClick={() => setIndex((index - 1 + n) % n)}>
              <CaretLeft size={16} className="mr-px" />
            </button>
            <span className="dl-step-label" aria-live="polite">{tabs[index].label}</span>
            <button type="button" className="dl-arrow" aria-label="Next" onClick={() => setIndex((index + 1) % n)}>
              <CaretRight size={16} className="ml-px" />
            </button>
          </div>
        </div>

        <div className="dl-stage">
          {tabs.map((t, i) => (
            <div
              key={t.id}
              id={t.id}
              role="tabpanel"
              aria-labelledby={`${t.id}-tab`}
              className="dl-card"
              data-on={i === index || undefined}
              inert={i !== index}
            >
              {t.panel}
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}
