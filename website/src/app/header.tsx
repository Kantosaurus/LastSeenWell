"use client";

import Image, { type StaticImageData } from "next/image";
import Link from "next/link";
import { useEffect, useRef } from "react";
import { ArrowRight } from "@phosphor-icons/react/ssr";
import julian from "@/assets/julian.jpg";
import playBatch from "@/assets/play_batch.jpg";
import playDesk from "@/assets/play_desk.jpg";
import playFlagged from "@/assets/play_flagged.jpg";
import rhea from "@/assets/rhea.jpg";
import vance from "@/assets/vance.jpg";
import { ThemeToggle } from "./theme-toggle";
import "./header.css";

type Item =
  | { type: "text"; href: string; title: string; body: string }
  | { type: "img"; href: string; img: StaticImageData; pos?: string; title: string; body?: string }
  | { type: "list"; title: string; body?: string; wide?: boolean; links: [string, string, string?][] };

const PANELS: { key: string; label: string; href: string; items: Item[] }[] = [
  {
    key: "story", label: "Story", href: "/#story",
    items: [
      { type: "text", href: "/#story", title: "Where", body: "Jacinto, an island city-state, in the late 2040s." },
      { type: "text", href: "/#story", title: "When", body: "The Seventh Month: thirty days that end in a storm." },
      { type: "text", href: "/#story", title: "How long", body: "A prologue and 22 chapters, played across three characters." },
      { type: "text", href: "/#screens", title: "Screenshots", body: "Prologue, 21:52. You type her last message, one key at a time." },
    ],
  },
  {
    key: "play", label: "How it plays", href: "/#play",
    items: [
      { type: "img", href: "/#play", img: playDesk, title: "Night shift: Checking the copies" },
      { type: "img", href: "/#play", img: playFlagged, title: "Julian is running out of time" },
      { type: "img", href: "/#play", img: playBatch, title: "Morning: Approving the deletions" },
      {
        type: "list", title: "Play it", body: "Last Seen Well is free. The current build is for Linux.",
        links: [["Download for Linux", "/#download"], ["Controls", "/#controls"], ["System requirements", "/#requirements"]],
      },
    ],
  },
  {
    key: "world", label: "Characters & world", href: "/world/",
    items: [
      { type: "img", href: "/world/#rhea", img: rhea, pos: "50% 22%", title: "Rhea", body: "the paramedic" },
      { type: "img", href: "/world/#julian", img: julian, pos: "50% 22%", title: "Julian", body: "the Echo" },
      { type: "img", href: "/world/#vance", img: vance, pos: "50% 22%", title: "Vance", body: "the architect" },
      {
        type: "list", title: "On the world page",
        links: [
          ["Jacinto", "/world/#world"],
          ["Echoes", "/world/#echoes"],
          ["The story", "/world/#story"],
          ["What it asks", "/world/#ideas"],
          ["Inspiration", "/world/#inspiration"],
          ["The poster", "/world/#poster"],
        ],
      },
    ],
  },
  {
    key: "project", label: "The project", href: "/project/",
    items: [
      { type: "text", href: "/project/", title: "The project", body: "Last Seen Well is Ainsley Woo’s final project for 02.180DH Worldbuilding at SUTD, Summer 2026. It is speculative design: a near future close enough to argue with." },
      {
        type: "list", wide: true, title: "Course lenses",
        links: [
          ["Aura", "/project/", "Benjamin"],
          ["The rules are the world", "/project/", "Nardi"],
          ["Procedural rhetoric", "/project/", "A Dark Room"],
          ["Calibrated misfit", "/project/", "Dunne & Raby"],
          ["The clock as power", "/project/", "Peters"],
          ["The leaderless network", "/project/", "Curtis"],
        ],
      },
      { type: "text", href: "/project/", title: "The futures cone", body: "The futures cone (Voros; Dunne & Raby), with the game’s world marked." },
    ],
  },
];

/** A link label with a small arrow after it, revealed on hover. */
function Arrow({ children }: { children: React.ReactNode }) {
  return (
    <span>
      {children}&nbsp;<ArrowRight size={11} weight="bold" className="harrow__icon" aria-hidden />
    </span>
  );
}

function Card({ item }: { item: Item }) {
  if (item.type === "img")
    return (
      <Link className="card card--img" href={item.href}>
        <Image src={item.img} alt="" fill placeholder="blur" sizes="(min-width: 1024px) 25vw, 1px" style={{ objectPosition: item.pos ?? "50% 50%" }} />
        <span className="card__dark" />
        <span className="card__title"><Arrow>{item.title}</Arrow></span>
        {item.body && <span className="card__body">{item.body}</span>}
      </Link>
    );
  if (item.type === "text")
    return (
      <Link className="card card--text" href={item.href}>
        <span className="card__title"><Arrow>{item.title}</Arrow></span>
        <span className="card__body">{item.body}</span>
      </Link>
    );
  return (
    <div className="card card--list">
      <p className="card__title">{item.title}</p>
      {item.body && <p className="card__body">{item.body}</p>}
      <ul className={item.wide ? "wide-list" : undefined}>
        {item.links.map(([t, href, who]) => (
          <li key={t}>
            <Link href={href}><Arrow>{t}{who && <> <span className="muted">{who}</span></>}</Arrow></Link>
          </li>
        ))}
      </ul>
    </div>
  );
}

/** Details variation 01, "Bounce and slide": the bar bounces open into the panel and slides between categories.
 *  The motion lives in header.css; this only says which category is open by setting attributes. */
export function Header() {
  const ref = useRef<HTMLElement>(null);

  useEffect(() => {
    const hdr = ref.current!;
    const popup = hdr.querySelector<HTMLElement>(".popup")!;
    const triggers = [...hdr.querySelectorAll<HTMLElement>(".trigger")];
    const trigger = (k: string) => hdr.querySelector<HTMLElement>(`#trigger-${k}`)!;
    const content = (k: string) => hdr.querySelector<HTMLElement>(`#panel-${k}`)!;
    const desktop = matchMedia("(min-width: 1024px)");

    // A part's life as Floating UI names it: "initial" for one frame, then "open"; "close", then gone.
    const unmountTimers = new WeakMap<HTMLElement, number>();
    const mount = (el: HTMLElement) => {
      clearTimeout(unmountTimers.get(el));
      if (el.dataset.status === "open") return;
      el.dataset.status = "initial";
      el.getBoundingClientRect(); // commit "initial" so the change to "open" transitions
      requestAnimationFrame(() => {
        if (el.dataset.status === "initial") el.dataset.status = "open";
      });
    };
    const unmount = (el: HTMLElement, ms: number) => {
      if (!el.dataset.status) return;
      el.dataset.status = "close";
      clearTimeout(unmountTimers.get(el));
      unmountTimers.set(el, window.setTimeout(() => el.removeAttribute("data-status"), ms));
    };

    const onChange = (next: string | null, prev: string | null) => {
      if (next && prev) {
        const following = trigger(prev).compareDocumentPosition(trigger(next)) & Node.DOCUMENT_POSITION_FOLLOWING;
        hdr.dataset.direction = following ? "following" : "preceding";
        unmount(content(prev), 100);
        mount(content(next));
      } else if (next) {
        hdr.removeAttribute("data-direction");
        hdr.querySelectorAll(".content[data-status]").forEach((c) => c.removeAttribute("data-status"));
        hdr.style.removeProperty("--panel-h"); // so the panel takes its first height without a transition
        mount(popup);
        mount(content(next));
        hdr.style.setProperty("--panel-h", content(next).offsetHeight + "px");
        hdr.dataset.open = "";
      } else if (prev) {
        delete hdr.dataset.open;
        hdr.removeAttribute("data-direction");
        unmount(popup, 200);
        unmount(content(prev), 200);
      }
      if (next) hdr.style.setProperty("--panel-h", content(next).offsetHeight + "px");
    };

    // Which category is open: 100 ms hover intent before the first open, none once a panel is open.
    let value: string | null = null;
    let openTimer = 0;
    const set = (next: string | null) => {
      clearTimeout(openTimer);
      if (next === value || (next && !desktop.matches)) return;
      const prev = value;
      value = next;
      triggers.forEach((t) => t.setAttribute("aria-expanded", String(t.parentElement!.dataset.key === next)));
      onChange(next, prev);
    };

    const ac = new AbortController();
    const on = (el: EventTarget, type: string, fn: (e: Event) => void) => el.addEventListener(type, fn, { signal: ac.signal });
    for (const t of triggers) {
      const key = t.parentElement!.dataset.key!;
      on(t, "mouseenter", () => {
        clearTimeout(openTimer);
        if (value) set(key);
        else openTimer = window.setTimeout(() => set(key), 100);
      });
      on(t, "mouseleave", () => clearTimeout(openTimer));
      on(t, "focus", () => set(key));
      on(t, "keydown", (e) => {
        if ((e as KeyboardEvent).key !== "ArrowDown") return;
        e.preventDefault();
        set(key);
        content(key).querySelector<HTMLElement>("a")?.focus();
      });
    }
    on(hdr, "mouseleave", () => set(null));
    on(hdr, "focusout", (e) => {
      if (!hdr.contains((e as FocusEvent).relatedTarget as Node)) set(null);
    });
    on(hdr, "keydown", (e) => {
      if ((e as KeyboardEvent).key !== "Escape" || !value) return;
      trigger(value).focus();
      set(null);
    });
    // The header stays mounted across pages, so a followed link closes the panel.
    on(hdr, "click", (e) => {
      if ((e.target as Element).closest("a")) set(null);
    });
    on(desktop, "change", () => set(null));
    return () => {
      ac.abort();
      clearTimeout(openTimer);
    };
  }, []);

  return (
    <header ref={ref} className="hdr">
      <div className="overlay" aria-hidden />
      <nav className="bar" aria-label="Main">
        <span className="bar__bg" aria-hidden />
        <Link className="mark" href="/">Last Seen Well</Link>
        <ul className="links">
          {PANELS.map((p) => (
            <li key={p.key} data-key={p.key}>
              <Link className="trigger" id={`trigger-${p.key}`} href={p.href} aria-expanded={false} aria-controls={`panel-${p.key}`}>
                <span className="trigger__pill">
                  {p.label}
                  {/* Two halves, so each can turn on its own */}
                  <svg className="chev" viewBox="0 0 16 16" aria-hidden><path d="M4 6l4 4" /><path d="M12 6l-4 4" /></svg>
                </span>
              </Link>
            </li>
          ))}
        </ul>
        <div className="bar__end">
          <ThemeToggle />
          <Link className="cta" href="/#download">Download</Link>
        </div>
      </nav>
      <div className="popup">
        <div className="viewport">
          {PANELS.map((p) => (
            <section key={p.key} className="content" id={`panel-${p.key}`} aria-labelledby={`trigger-${p.key}`}>
              <ul className="cards">
                {p.items.map((i) => (
                  <li key={i.title} className={i.type === "list" && i.wide ? "wide" : undefined}><Card item={i} /></li>
                ))}
              </ul>
            </section>
          ))}
        </div>
      </div>
    </header>
  );
}
