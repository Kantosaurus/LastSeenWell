"use client";

import { useEffect } from "react";
import gsap from "gsap";
import { CustomEase } from "gsap/CustomEase";
import { ScrambleTextPlugin } from "gsap/ScrambleTextPlugin";
import { ScrollTrigger } from "gsap/ScrollTrigger";
import { SplitText } from "gsap/SplitText";

/* Runs the world page's devices from world.css (Details variation 06, details-variations/world-zypsy-s2k).
   S-2K vtec.js: the title slide and scroll skew (mile(), 657-705), the facts typing in (mile(), 734-768),
   the contents indicator (nav(), 169-264). Zypsy variables-color-scroll 1.0.2 (54-80): the article turns the page
   to the other theme as it reaches mid-screen. jacinto() below runs Part 01, lives() Part 02, story() Part 03, asks()
   Part 04 and inspiration() Part 05. Rendered once on the page; it draws nothing. */

// The two themes in globals.css. The colour scroll tweens body to the one the page is not in.
const THEMES = {
  dark: { "--color-ink": "#0b0b0c", "--color-ink-2": "#141416", "--color-paper": "#edebe7", "--color-ember": "#ff9a3c" },
  light: { "--color-ink": "#f7f6f3", "--color-ink-2": "#edebe7", "--color-paper": "#0b0b0c", "--color-ember": "#a14a0c" },
};

export function WorldMotion() {
  useEffect(() => {
    gsap.registerPlugin(ScrollTrigger, ScrambleTextPlugin, CustomEase, SplitText);
    const ease = CustomEase.create("s2k", "M0,0 C0.7,0.024 0.199,0.976 1,1 ");
    const mm = gsap.matchMedia();

    mm.add("(prefers-reduced-motion: no-preference)", () => {
      // Title: the three copies come in from -180%, front copy first. S-2K scrubs this with scroll; here it is the first
      // thing on the page, so it plays once on load, with the stagger widened from 0.005 to 0.06 to keep the trail visible.
      const layers = gsap.utils.toArray<HTMLElement>(".wt-l");
      gsap.set(layers, { visibility: "visible" });
      gsap.from(layers, { xPercent: -180, duration: 1.1, ease, stagger: -0.06, delay: 0.15 });
      // Scroll speed skews them, up to 20°, easing back over 0.8s.
      const proxy = { skew: 0 };
      const skewSetter = gsap.quickSetter(layers, "skewX", "deg");
      ScrollTrigger.create({
        onUpdate: (self) => {
          const skew = gsap.utils.clamp(-20, 20, self.getVelocity() / -150);
          if (Math.abs(skew) > Math.abs(proxy.skew)) {
            proxy.skew = skew;
            gsap.to(proxy, { skew: 0, duration: 0.8, ease: "power3", overwrite: true, onUpdate: () => skewSetter(proxy.skew) });
          }
        },
      });
      // Facts: each row's label and value type in from spaces, 0.07s apart, once the rows reach the screen.
      gsap.to("[data-scramble]", {
        duration: 0.6,
        stagger: {
          each: 0.07,
          onStart(this: gsap.core.Tween) {
            (this.targets()[0] as HTMLElement).style.visibility = "visible";
          },
        },
        scrambleText: { text: "{original}", chars: " ", speed: 0.6, tweenLength: false, rightToLeft: false },
        scrollTrigger: { trigger: ".wi" },
      });
    });

    jacinto(mm);
    lives(mm);
    story(mm);
    asks(mm);
    inspiration(mm);

    // Contents: the active link is the part crossing mid-screen; the indicator eases to it by CSS transition. The
    // sidebar is beside Parts 06 and 07 only, but it follows every part, so it is already on the right one when it
    // comes into view. Each list (there is one now) has its own indicator.
    const lists = [...document.querySelectorAll<HTMLElement>("[data-progress-nav-list]")];
    const place = (list: HTMLElement, link: HTMLElement) => {
      const indicator = list.querySelector<HTMLElement>(".wr-ind")!;
      const parent = list.getBoundingClientRect();
      const rect = link.getBoundingClientRect();
      indicator.style.left = ((rect.left - parent.left) / list.offsetWidth) * 100 + "%";
      indicator.style.top = ((rect.top - parent.top) / list.offsetHeight) * 100 + "%";
      indicator.style.height = (link.offsetHeight / list.offsetHeight) * 100 + "%";
    };
    const activate = (id: string) =>
      lists.forEach((list) => {
        const link = list.querySelector<HTMLElement>(`[data-progress-nav-target="#${id}"]`);
        if (!link) return;
        list.querySelectorAll("[data-progress-nav-target]").forEach((l) => l.classList.toggle("is--active", l === link));
        place(list, link);
      });
    mm.add("all", () => {
      gsap.utils.toArray<HTMLElement>("[data-progress-nav-anchor]").forEach((anchor) => {
        ScrollTrigger.create({ trigger: anchor, start: "0% 50%", end: "100% 50%", onEnter: () => activate(anchor.id), onEnterBack: () => activate(anchor.id) });
      });
    });
    // Not in S-2K, whose list never changes: below 992px the links wrap in rows, so re-measure on resize.
    const onResize = () =>
      lists.forEach((list) => {
        const active = list.querySelector<HTMLElement>(".is--active");
        if (active) place(list, active);
      });

    // Colour scroll. Rebuilt when the theme toggle flips the page, so "the other theme" stays the other one.
    let swap: gsap.Context | undefined;
    const buildSwap = () => {
      swap?.revert();
      const to = THEMES[document.documentElement.dataset.theme === "light" ? "dark" : "light"];
      swap = gsap.context(() => {
        const triggers = gsap.utils.toArray<HTMLElement>("[data-swap]");
        triggers.forEach((el, i) => {
          const end = i === triggers.length - 1 ? "bottom 50%" : "clamp(bottom 50%)";
          gsap.timeline({ scrollTrigger: { trigger: el, start: "clamp(top 50%)", end, toggleActions: "play complete none reverse" } })
            .to("body", { ...to, duration: 0.7, ease: "power2.inOut" });
        });
      });
    };
    buildSwap();
    const themeWatch = new MutationObserver(buildSwap);
    themeWatch.observe(document.documentElement, { attributes: true, attributeFilter: ["data-theme"] });

    // A spoiler opening or closing moves every part below it. This also re-measures Part 03's timelines (story()).
    const refresh = () => ScrollTrigger.refresh();
    document.addEventListener("toggle", refresh, true);
    addEventListener("resize", onResize);
    return () => {
      themeWatch.disconnect();
      document.removeEventListener("toggle", refresh, true);
      removeEventListener("resize", onResize);
      swap?.revert();
      mm.revert();
    };
  }, []);
  return null;
}

const OK = "(prefers-reduced-motion: no-preference)";

/* Part 01, Jacinto (jacinto.tsx; Details variation 06, details-variations/jacinto-santalarch-indigo-ledger/shared.js).
   Every device runs only without reduced motion; mm.revert() undoes them all. */
function jacinto(mm: gsap.MatchMedia) {
  const root = document.querySelector<HTMLElement>(".jx");
  if (!root) return;
  const all = <T extends HTMLElement = HTMLElement>(sel: string, el: ParentNode = root) => [...el.querySelectorAll<T>(sel)];
  const city = root.querySelector<HTMLElement>(".ii")!;
  const cover = root.querySelector<HTMLElement>(".cv")!;
  const stage = root.querySelector<HTMLElement>(".lg")!;
  const aegis = root.querySelector<HTMLElement>(".sl")!;
  const door = root.querySelector<HTMLElement>(".door")!;

  mm.add(OK, () => {
    // Indigo's list: each topic drops out (0.4 power2.in), jumps above and falls back in (0.4 power2.out), 0.2 apart,
    // when the list comes into view (Indigo plays it on load, as its list opens the page). Hover replays one.
    const one = (l: Element) =>
      gsap.timeline().to(l, { yPercent: 100, duration: 0.4, ease: "power2.in" }).set(l, { yPercent: -100 }).to(l, { yPercent: 0, duration: 0.4, ease: "power2.out" });
    const links = all(".ih-list a");
    const list = gsap.timeline({ scrollTrigger: { trigger: ".jx .ih-list", start: "top 90%", once: true } });
    links.forEach((a, i) => list.add(one(a.firstElementChild!), i * 0.2));
    const hover = (e: Event) => {
      const l = (e.currentTarget as HTMLElement).firstElementChild!;
      if (!gsap.isTweening(l)) one(l);
    };
    links.forEach((a) => a.addEventListener("mouseenter", hover));

    // Indigo's bracket label opens from its middle (0.8 power3.out) as the words fade in.
    all(".br", city).forEach((el) => {
      const m = el.querySelector<HTMLElement>(".br-m")!;
      const half = m.offsetWidth / 2;
      gsap.timeline({ scrollTrigger: { trigger: el, start: "top 90%", once: true } })
        .from(el.querySelector(".br-l"), { x: half, duration: 0.8, ease: "power3.out" }, 0)
        .from(el.querySelector(".br-r"), { x: -half, duration: 0.8, ease: "power3.out" }, 0)
        .from(m, { opacity: 0, duration: 0.5, ease: "power2.out" }, 0.2);
    });

    // Indigo's lines rise out of a mask (0.7 expo.out, 0.1 apart); Ledger's leads come into focus with scroll.
    const splits = [
      ...all(".ii .t-big, .cv-panel .t-big, .ii-col > .p").map((el) =>
        SplitText.create(el, {
          type: "lines", mask: "lines", tag: "span", autoSplit: true,
          onSplit: (self) => gsap.from(self.lines, { yPercent: 100, duration: 0.7, stagger: 0.1, ease: "expo.out", scrollTrigger: { trigger: el, start: "top 85%", once: true } }),
        }),
      ),
      ...all(".d-body > .p:first-child").map((el) =>
        SplitText.create(el, {
          type: "lines", tag: "span", autoSplit: true,
          onSplit: (self) =>
            gsap.fromTo(self.lines, { filter: "blur(3px)", opacity: 0.4 }, { filter: "blur(0px)", opacity: 1, stagger: 0.15, ease: "none", scrollTrigger: { trigger: el, start: "top 85%", end: "bottom 60%", scrub: true } }),
        }),
      ),
    ];

    // Ledger's titles scramble in, 1.4s, once their top reaches 80% of the screen.
    all(".glitch").forEach((el) => {
      gsap.timeline({ scrollTrigger: { trigger: el, start: "top 80%", once: true } })
        .fromTo(el, { autoAlpha: 0 }, { autoAlpha: 1, duration: 0.01 })
        .to(el, { duration: 1.4, ease: "none", scrambleText: { text: el.textContent ?? "", chars: "!<>-_/[]{}=+*^?#01", speed: 0.5, revealDelay: 0.35 } });
    });

    // Indigo's cover: Julian grows from 0.85 as he comes up; the city sinks 33vh and dims to 0.3 from when the cover
    // is 35% up the screen; the side labels rise to mid-height once he fills it. fromTo, because a tween from
    // filter "none" starts at brightness(0).
    const pin = cover.querySelector(".cv-pin")!;
    gsap.fromTo(pin.querySelector("img"), { scale: 0.85 }, { scale: 1, ease: "power1.out", scrollTrigger: { trigger: cover, start: "top bottom", end: "top top", scrub: true } });
    gsap.from(pin.querySelectorAll(".cv-l, .cv-r"), { bottom: 80, duration: 1, ease: "expo.out", scrollTrigger: { trigger: cover, start: "top top", toggleActions: "play none none reverse" } });
    gsap.fromTo(city, { y: 0, filter: "brightness(1)" }, { y: "33vh", filter: "brightness(0.3)", ease: "none", scrollTrigger: { trigger: cover, start: "top 65%", end: "top top", scrub: true } });

    // Santalarch's door: over one screen of scroll the Chorus fades, the getai opens from the bottom and grows from
    // translateY(40%) scale(0.6) to full bleed, and its labels rise at the end.
    const doorPin = door.querySelector(".door-pin")!;
    gsap.timeline({ defaults: { ease: "none" }, scrollTrigger: { trigger: door, start: "top top", end: () => `+=${innerHeight}`, scrub: true } })
      .to(door.previousElementSibling, { opacity: 0, duration: 0.65 }, 0)
      .fromTo(doorPin, { clipPath: "inset(100% 0% 0% 0%)" }, { clipPath: "inset(0% 0% 0% 0%)", duration: 1 }, 0)
      .fromTo(doorPin.querySelector("img"), { yPercent: 40, scale: 0.6 }, { yPercent: 0, scale: 1, duration: 1 }, 0)
      .from(doorPin.querySelectorAll(".door-l, .door-r, .door-cap"), { opacity: 0, y: 24, duration: 0.25, ease: "power2.out" }, 0.75);

    return () => {
      links.forEach((a) => a.removeEventListener("mouseenter", hover));
      splits.forEach((sp) => sp.revert());
    };
  });

  // Indigo's edge photos rise past the city's column, which drifts up 180px.
  mm.add(`(min-width: 1200px) and ${OK}`, () => {
    gsap.from(all(".side", city), { y: 400, stagger: 0.15, ease: "none", scrollTrigger: { trigger: city, start: "top-=25% bottom", end: "top top", scrub: 1.5 } });
    gsap.to(city.querySelector(".ii-col"), { y: -180, ease: "none", scrollTrigger: { trigger: city, start: "top bottom", end: "top 30%", scrub: 1.2 } });
  });

  // Ledger's stage: scroll progress picks the open term; its still and index mark follow. An index label scrolls to its term.
  mm.add(`(min-width: 992px) and ${OK}`, () => {
    const panels = all(".lp", stage);
    const marks = all(".lg-index li", stage);
    const pics = all(".lg-visual img", stage);
    let current = -1;
    const set = (i: number) => {
      if (i === current) return;
      current = i;
      [panels, marks, pics].forEach((els) => els.forEach((el, k) => el.classList.toggle("is-on", k === i)));
    };
    const trigger = ScrollTrigger.create({
      trigger: stage, start: "top top", end: "bottom bottom",
      onUpdate: (self) => set(Math.min(panels.length - 1, Math.floor(self.progress * panels.length))),
    });
    set(0);
    const go = marks.map((_, i) => () => scrollTo({ top: trigger.start + ((trigger.end - trigger.start) * (i + 0.5)) / panels.length, behavior: "smooth" }));
    marks.forEach((m, i) => m.querySelector("button")!.addEventListener("click", go[i]));
    return () => {
      marks.forEach((m, i) => m.querySelector("button")!.removeEventListener("click", go[i]));
      set(-1);
    };
  });

  // Santalarch's approach (Aegis): from 1024px every rule slides in from the right, 0.1 apart, scrubbed across the
  // section; below that the rule that has crossed mid-screen turns full while the rest wait at 0.2.
  const rules = all(".sl-w", aegis);
  mm.add(`(min-width: 1024px) and ${OK}`, () => {
    gsap.fromTo(rules, { xPercent: 100 }, { xPercent: 0, stagger: 0.1, duration: 0.5, ease: "quad.out", scrollTrigger: { trigger: aegis, start: "top bottom", end: "bottom bottom", scrub: true } });
  });
  mm.add(`(max-width: 1023px) and ${OK}`, () => {
    const set = (i: number) => rules.forEach((w, k) => w.classList.toggle("is-on", k === i));
    rules.forEach((w, i) => ScrollTrigger.create({ trigger: w, start: "top center", onEnter: () => set(i), onLeaveBack: () => set(i - 1) }));
    return () => set(-1);
  });
}

/* Part 02, Three lives (lives.tsx; Details variation 06 "Collage, then stills", details-variations/lives-ink-aust-orior/
   06.js): 02's opening as a section of its own, then 04 without its opener.
   1. The collage. 02's opening, which is reference-ink.js's section as it is: INK Games' kicker, three-name headline
      and premise sentence, revealed by SplitText, with eight game stills drifting round them at their own speeds and
      leaning to the pointer. Its 160svh section pins a 100svh stage for INK's own 60svh, then scrolls away. 02's
      handover is dropped: the stills drifting out, the column fading, the turning portrait, the traits, the pill.
   2. 04's Aust split panels, one per lead (studio portrait, huge name, role and full text, the nav of the three names,
      that lead's stills drifting round the text; below 640px in a strip between name and text), then the nine people.
      04's opener (part number, title, premise) is dropped: the collage opens the part instead.
   INK's code comes from reference-ink.js, Aust's from 04.js; their comments citing the sources are kept. Both sets
   of stills share one frame loop, which skips a section while it is off screen. The layout tables (INK's slots,
   which still goes where, the portraits' crops) are in lives.tsx, which writes onto each still what this reads.

   Motion, top to bottom ("on" is when the trigger fires; times in seconds after it):
   | What                         | On                                     | Timing                                         |
   |------------------------------|----------------------------------------|------------------------------------------------|
   | Collage text (CSS)           | each block's top at 90% of the screen  | lines rise 0.8 s, 0.1 s apart; the headline    |
   |                              |                                        | unskews 0.8 s; the kicker's square fades 0.3 s |
   | Collage pin (CSS)            | section 160svh, stage 100svh, sticky   | holds 60svh, then scrolls away                 |
   | Collage drift                | section top at screen bottom to bottom | drawn progress lerps 0.1 a frame from 0; each  |
   |                              | at screen top (2.6 screens)            | still ±0.5 × speed × slot size, rising         |
   | Panel reveal, from 640px     | panel top at 60% of the screen         | veil out 0.5 from 0.1; portrait 1.1 → 1 over   |
   |                              |                                        | 2.1; name 1.2 from 0.25; text lines 1.2 from   |
   |                              |                                        | 0.75, 0.06 apart; nav 0.6 from 0.75, 0.12 apart|
   | Panel reveal, under 640px    | panel top at 60% of the screen         | name 1.2 from 0; text lines 1.2 from 0.25      |
   | Panel drift                  | panel top at screen bottom to bottom   | as the collage's; the panel is not pinned      |
   |                              | at screen top                          |                                                |
   | Lean, from 1024px with a     | pointer move over an on-screen section | 0.015 units away from the pointer, facing a    |
   | fine pointer                 |                                        | point 20 units out, 0.05 of the way a frame    |
   | People                       | list top at 85% of the screen          | title and names rise 1.2, 0.06 apart           |
   Reduced motion: no pin, drift, lean or reveal; everything is shown where it rests. mm.revert() undoes it all. */

// ---------- INK (reference-ink.js) ----------
const PORTAL = 0.8; // INK draws each plane at portalScale 0.8 of its slot
const LINE_DELAY = 0.1; // seconds between lines, INK's lineDelay
const INK_START = "top 90%"; // INK's rootMargin: a block plays once its top is 10% above the screen's bottom
const DRIFT_LERP = 0.1; // ScrollLerp: the drawn progress moves this much of the way to the scroll's each frame
// PointerParallax: posFactor (world units a still steps away from the pointer), 1 / rotFactor (how far in front of
// the pointer the point it faces is, in world units), and the share of the way it moves each frame.
const LEAN_STEP = 0.015, LEAN_DEPTH = 1 / 0.05, LEAN_LERP = 0.05;
// INK's camera is not in the capture. With React Three Fiber's default one (fov 75, frame 7.673 units tall) the lean
// would pass 30° and be plain to see, yet INK's recording shows none as the cursor moves, so the frame here counts
// as 2 units tall (about 10° at most); the perspective keeps that camera's distance. The frame is the screen: the
// collage's stage is one screen tall, and the panels are not pinned.
const WORLD_H = 2;
const EYE = 0.5 / Math.tan((37.5 * Math.PI) / 180); // camera distance in frame heights for fov 75
const LEAN = "(min-width: 1024px) and (hover: hover) and (pointer: fine)";

// ---------- Aust (04.js) ----------
// The source's CustomEase curves (scripts.min.js line 3), "out-default" and "inOut-default", as cubic-bezier points.
// The view rebuilt them by hand because its lib/ has no CustomEase; the site has it.
const OUT = "0,0,0,1", IN_OUT = "0.9,0.1,0.1,0.9";
const DUR = 1.2; // durationDefault
const STAGGER = 0.06; // staggerDefault
const AUST_START = "top 60%"; // a panel's header plays once its top reaches 60% of the screen
const PEOPLE_START = "top 85%"; // the people's title and names rise once the list's top reaches 85%
const GAP = 20; // px kept clear round the text, the name and the panel's top
const LANE = 12; // px between two stills' shares of a zone
const TUCK = 0.35; // the most of a still that may hide behind the portrait column's edge

/** A drifting still: its INK speed; a panel's also its INK sizes (phone, tablet, desk), zone ("a" above the text, "b"
    right of it), where it rests in its share of the zone (fx, fy) and the width it wants. Then what the drift and the
    lean keep: its place and size (x, y, w; cx, cy its centre in its frame), the lean's offset and turn now (ox, oy,
    rx, ry) and where they are heading. */
type Fig = typeof REST & { el: HTMLElement; speed: number; sizes: number[]; zone: string; fx: number; fy: number; want: number };
const REST = { x: 0, y: 0, w: 0, cx: 0, cy: 0, ox: 0, oy: 0, rx: 0, ry: 0, oxTo: 0, oyTo: 0, rxTo: 0, ryTo: 0 };
/** A set of drifting stills and what the drift keeps for its section: the scroll's progress, the drawn one, the last
    drawn, the pointer, on screen. */
type Drift = typeof RUN & { el: HTMLElement; frame: HTMLElement; figs: Fig[] };
const RUN = { target: 0, drawn: 0, seen: -1, px: null as number[] | null, on: false };
type Zone = { x0: number; x1: number; y0: number; y1: number; tuck: number; list: Fig[]; down: number; up: number };

function lives(mm: gsap.MatchMedia) {
  const root = document.querySelector<HTMLElement>(".lv");
  if (!root) return;
  const all = <T extends HTMLElement = HTMLElement>(sel: string, el: ParentNode = root) => [...el.querySelectorAll<T>(sel)];
  const nums = (s = "") => s.split(" ").map(Number);
  const out = CustomEase.create("lv-out", OUT);
  const inOut = CustomEase.create("lv-in-out", IN_OUT);

  const ink = root.querySelector<HTMLElement>(".ink")!;
  const crowd = root.querySelector<HTMLElement>(".au-people")!;
  const fig = (el: HTMLElement): Fig => {
    const [fx, fy] = nums(el.dataset.at);
    return { el, speed: Number(el.dataset.speed), sizes: nums(el.dataset.size), zone: el.dataset.zone ?? "", fx, fy, want: 0, ...REST };
  };
  const inkFigs = all(".ink-img", ink).map(fig);
  const collage: Drift = { el: ink, frame: ink.querySelector<HTMLElement>(".ink-stage")!, figs: inkFigs, ...RUN };
  // A panel and its stills. A panel's stills are placed in the panel's own box, so it is also their frame.
  const panels: Drift[] = all(".au").map((el) => ({ el, frame: el, figs: all(".au-still", el).map(fig), ...RUN }));
  // Every set of drifting stills, top to bottom: the collage's, then each panel's.
  const sets = [collage, ...panels];

  // ==================== Placing the stills ====================

  // The collage's stills sit in their slots by CSS; their centres and sizes are read for the drift and the lean.
  const measure = () => {
    inkFigs.forEach((f) => {
      f.w = f.el.offsetWidth;
      f.cx = f.el.offsetLeft + f.w / 2;
      f.cy = f.el.offsetTop + f.w / 2;
    });
    collage.seen = -1; // redraw at the new size
  };

  /* Places each panel's stills in its left column's free space, again on every refresh (resize, fonts). From 640px
     that is above the text (zone a) and right of it down to the name (zone b), whose right side runs under the
     portrait column, so a still there may tuck behind its edge; when one zone is too small, its stills join the other.
     Below 640px it is the strip between the name and the text. A zone is shared out in rows or in columns, whichever
     gives bigger stills. A still's drift is (0.5 - p) × speed × slot at scroll progress p (down before the panel is
     centred, up after), so each is sized and placed in its share so that the drift stays clear of the text below it
     from the moment that text comes up the screen, and of the text above it until that text leaves the top. A still
     that would be under 60% of its INK size is hidden. With reduced motion nothing drifts and only the share is kept. */
  let drift = false;
  const wider = (q: number) => matchMedia(`(min-width: ${q}px)`).matches;
  const layout = () =>
    panels.forEach((P) => {
      const { el, figs } = P;
      const W = el.clientWidth, H = el.clientHeight, vh = innerHeight;
      const intro = el.querySelector<HTMLElement>(".au-intro")!, name = el.querySelector<HTMLElement>(".au-name")!;
      const textTop = intro.offsetTop, textRight = intro.offsetLeft + intro.offsetWidth;
      const nameTop = name.offsetTop, nameBottom = nameTop + name.offsetHeight;
      const at = (y: number) => y / (H + vh); // the progress at which the panel's y meets the screen's bottom edge
      const zone = (x0: number, x1: number, y0: number, y1: number, tuck = 0): Zone => ({ x0, x1, y0, y1, tuck, list: [],
        down: Math.max(0, 0.5 - at(y1 + GAP)), // the text below comes on screen while the drift still runs down
        up: Math.max(0, at(y0 - GAP + vh) - 0.5) }); // the text above leaves the top once the drift runs up
      figs.forEach((f) => {
        const [size, tablet, desk] = f.sizes; // lives.tsx resolves INK's fallbacks: tablet to phone, desk to tablet
        f.want = (wider(1024) ? desk : wider(768) ? tablet : size) * PORTAL * W;
        f.w = 0;
        f.el.hidden = true;
      });
      const min = Math.max(40, 0.6 * Math.min(...figs.map((f) => f.want)));
      // a zone is used if it holds one still of that size with the drift of INK's fastest (1.2)
      const fits = (z: Zone) =>
        (z.x1 - z.x0) / (1 - z.tuck) >= min && z.y1 - z.y0 >= min * (1 + (z.up + z.down) * (drift ? 1.2 / PORTAL : 0));
      let zones: Record<string, Zone> = {};
      if (wider(640)) {
        const edge = el.querySelector<HTMLElement>(".au-pic")!.offsetLeft;
        const a = zone(GAP, textRight, GAP, textTop - GAP), b = zone(textRight + GAP, edge, GAP, nameTop - GAP, TUCK);
        if (!fits(b)) a.x1 = edge; // then the column above the text is free all the way to the portrait
        if (fits(a) || fits(b)) zones = { a: fits(a) ? a : b, b: fits(b) ? b : a };
      } else {
        const strip = zone(GAP, W - GAP, nameBottom + GAP, textTop - GAP);
        if (fits(strip)) zones = { a: strip, b: strip };
      }
      figs.forEach((f) => zones[f.zone]?.list.push(f));
      new Set(Object.values(zones)).forEach((z) => {
        const n = z.list.length, zw = z.x1 - z.x0, zh = z.y1 - z.y0;
        const rows = Math.min(zw / (1 - z.tuck), zh / n) > Math.min(zw / n, zh);
        const tuck = rows ? z.tuck : 0; // in columns only the last would reach the edge: none tucks
        const lw = rows ? zw : (zw - (n - 1) * LANE) / n, lh = rows ? (zh - (n - 1) * LANE) / n : zh;
        z.list.forEach((f, i) => {
          const k = drift ? f.speed / PORTAL : 0; // drift per px of width per unit of progress
          const span = 1 + (z.up + z.down) * k; // the still's height and its drift while text is near, per px of width
          const w = Math.min(f.want, lw / (1 - tuck), lh / span);
          if (w < min) return;
          f.w = w;
          f.x = z.x0 + (rows ? 0 : i * (lw + LANE)) + f.fx * (lw + tuck * w - w);
          f.y = z.y0 + (rows ? i * (lh + LANE) : 0) + z.up * k * w + f.fy * (lh - span * w);
          f.cx = f.x + w / 2;
          f.cy = f.y + w / 2;
          f.el.hidden = false;
          Object.assign(f.el.style, { left: `${f.x}px`, top: `${f.y}px`, width: `${w}px` });
        });
      });
      P.seen = -1; // redraw at the new places
    });
  const place = () => {
    measure();
    layout();
  };
  // 06.js calls ScrollTrigger.refresh() once the fonts are in, which places them through this listener. Here a refresh
  // at that moment would cut short the browser's smooth scroll to a #link the page opened on (/world/#rhea stops
  // mid-way), so the stills are placed directly; the fonts are already in by the time this runs, and the panels'
  // SplitText re-splits (and so re-places) if they change.
  mm.add("all", () => {
    ScrollTrigger.addEventListener("refresh", place);
    document.fonts.ready.then(place);
    return () => ScrollTrigger.removeEventListener("refresh", place);
  });

  // ==================== Reveals ====================

  /* The collage. SplitText reveal (chunk 90, lines 508-518, 758-832): lines split into masks, each given its index ×
     0.1s as a delay; once a block's top is 10% above the bottom of the screen (INK's rootMargin), its lines rise. Like
     INK the text stays at opacity 0 until it is split, and is shown 10ms after the split so the hidden state paints
     first. The split waits for the fonts and runs before the headline's skew is applied: SplitText measures on screen,
     and a skewed block puts "&" on a line of its own. .lv-on lets go of world.css's hold, which keeps the words and
     the veils hidden until this runs. */
  mm.add(OK, () => {
    let splits: SplitText[] = [], sts: ScrollTrigger[] = [], wait = 0;
    const blocks = all(".ink-rev", ink);
    ink.classList.add("ink-wait");
    root.classList.add("lv-on");
    document.fonts.ready.then(() => {
      if (!ink.classList.contains("ink-wait")) return; // reverted while the fonts loaded
      splits = all(".ink-split", ink).map((el) =>
        SplitText.create(el, {
          type: "lines", mask: "lines", tag: "span", linesClass: "ink-line", autoSplit: true,
          onSplit: (self) => self.lines.forEach((line, i) => (line as HTMLElement).style.setProperty("--d", `${i * LINE_DELAY}s`)),
        }),
      );
      ink.classList.replace("ink-wait", "ink-anim");
      void ink.offsetWidth; // apply the hidden state now, so adding .is-in is a change the transitions can run
      wait = window.setTimeout(() => {
        sts = blocks.map((el) => ScrollTrigger.create({ trigger: el, start: INK_START, once: true, onEnter: () => el.classList.add("is-in") }));
      }, 10);
    });
    return () => {
      clearTimeout(wait);
      sts.forEach((st) => st.kill());
      splits.forEach((s) => s.revert());
      blocks.forEach((el) => el.classList.remove("is-in"));
      ink.classList.remove("ink-wait", "ink-anim");
      root.classList.remove("lv-on");
    };
  });

  /* The panels. The source plays this once on page load: the white loading screen fades (0.5, from 0.1), the portrait
     settles from scale 1.1 (2.1 inOut), the name rises from y 104% (1.2 out, from 0.25), then the role and text
     lines rise from y 100% through their masks (1.2 out, 0.06 apart) and the names in the list from y 100%
     (0.6 out, 0.12 apart), both from 0.75. This part sits mid-page, so each header plays that timeline once,
     when its top reaches 60% of the screen; the screen-sized loader becomes a veil over the header alone, and the
     stills appear from under it with the rest. Below 640px the source's phone branch runs instead: the name rises
     inside its mask from y 105% at 0, the lines from 0.25; no portrait zoom, no list (the source hides it on phones). */
  const reveal = (wide: boolean) => {
    const splits = panels.map(({ el: sec }) => {
      let played = false;
      return SplitText.create(all(".au-intro p", sec), {
        type: "lines", mask: "lines", autoSplit: true,
        onSplit(self) {
          // After a resize the text is re-split after ScrollTrigger's refresh, and until then the old lines wrap
          // at the new width, so the stills are placed again on the text's real height.
          layout();
          if (played) return; // a re-split after the reveal (resize) leaves the header as it is
          const tl = gsap.timeline({ scrollTrigger: { trigger: sec, start: AUST_START, once: true, onEnter: () => { played = true; } } });
          tl.fromTo(sec.querySelector(".au-veil"), { autoAlpha: 1 }, { autoAlpha: 0, duration: 0.5, delay: 0.1, ease: out }, 0);
          if (wide) {
            tl.from(sec.querySelector(".au-pic-ct"), { scale: 1.1, duration: 1.75 * DUR, ease: inOut }, 0)
              .from(sec.querySelector(".au-name"), { y: "104%", duration: DUR, ease: out }, 0.25)
              .from(self.lines, { y: "100%", duration: DUR, stagger: STAGGER, ease: out }, 0.75)
              .from(all(".au-nav a", sec), { y: "100%", duration: DUR / 2, stagger: 2 * STAGGER, ease: out }, 0.75);
          } else {
            tl.from(sec.querySelector(".au-name-in"), { y: "105%", duration: DUR, ease: out }, 0)
              .from(self.lines, { y: "100%", duration: DUR, stagger: STAGGER, ease: out }, 0.25);
          }
          return tl;
        },
      });
    });
    return () => splits.forEach((s) => s.revert());
  };
  mm.add(`(min-width: 640px) and ${OK}`, () => reveal(true));
  mm.add(`(max-width: 639px) and ${OK}`, () => reveal(false));

  // The people list uses the same line mask: its title and names rise from y 100%, 0.06 apart, once its top
  // reaches 85% of the screen.
  mm.add(OK, () => {
    let played = false;
    const split = SplitText.create(all(".t-big, h4", crowd), {
      type: "lines", mask: "lines", autoSplit: true,
      onSplit: (self) =>
        played
          ? undefined
          : gsap.from(self.lines, {
              y: "100%", duration: DUR, stagger: STAGGER, ease: out,
              scrollTrigger: { trigger: crowd, start: PEOPLE_START, once: true, onEnter: () => { played = true; } },
            }),
    });
    return () => split.revert();
  });

  // ==================== Drift and lean ====================

  /* INK's scroll drift and pointer lean, one frame loop for every set of stills, like INK's pre-render loop.
     Drift: a ScrollTrigger from the section's top at the screen's bottom to its bottom at the top writes raw progress
     (INK sets scrub: 1, but its onUpdate reads the scroll progress, not the scrubbed timeline's). Each frame the drawn
     progress moves 0.1 of the way there, starting from 0, and each still sits between -0.5 and +0.5 × its speed of
     its own slot size from where it rests, rising as the page scrolls (bb32 1166-1178, 1234-1239; ScrollLerp's
     lerpVectors). The collage's section is 160svh, so its drift runs over 2.6 screens and through its pin; a panel is
     not pinned, so its stills drift through it as it passes.
     Lean, from 1024px with a fine pointer (INK's PointerParallax, posFactor 0.015, rotFactor 0.05): each still turns
     to face a point 1/0.05 = 20 world units in front of the pointer and steps 0.015 units away from it, moving 0.05 of
     the way each frame. Like INK, a still stops turning once its position settles.
     A set runs only while its section is on screen. As it leaves, its stills settle where the loop would have taken
     them, off screen, and the loop and the pointer skip it until it returns. */
  const draw = (S: Drift, eye: number) =>
    S.figs.forEach((f) => {
      const lift = (0.5 - S.drawn) * f.speed * (f.w / PORTAL);
      f.el.style.transform = `perspective(${eye}px) translate3d(${f.ox}px, ${f.oy + lift}px, 0) rotateY(${f.ry}deg) rotateX(${f.rx}deg)`;
    });
  const settle = (S: Drift) => {
    S.drawn = S.seen = S.target;
    S.figs.forEach((f) => Object.assign(f, { ox: f.oxTo, oy: f.oyTo, rx: f.rxTo, ry: f.ryTo }));
    draw(S, EYE * innerHeight);
  };
  mm.add({ motion: OK, lean: LEAN }, (ctx) => {
    drift = !!ctx.conditions?.motion;
    place();
    if (!drift) return;
    // Off screen, a set rests where the loop would have taken it: as it leaves, and when the page opens or jumps
    // (a #link) past it.
    const track = (S: Drift, self: ScrollTrigger) => {
      S.target = self.progress;
      S.on = self.isActive;
      if (!S.on) settle(S);
    };
    const sts = sets.map((S) => {
      const st = ScrollTrigger.create({ trigger: S.el, start: "top bottom", end: "bottom top",
        onUpdate: (self) => track(S, self), onToggle: (self) => track(S, self) });
      track(S, st);
      return st;
    });

    const aim = (e: PointerEvent) => {
      const unit = innerHeight / WORLD_H;
      sets.forEach((S) => {
        if (!S.on) return;
        const box = S.frame.getBoundingClientRect();
        const x = e.clientX - box.left, y = e.clientY - box.top;
        // INK ignores a move under 0.01 of the half-frame
        if (S.px && Math.abs(x - S.px[0]) < 0.005 * box.width && Math.abs(y - S.px[1]) < 0.005 * innerHeight) return;
        S.px = [x, y];
        S.figs.forEach((f) => {
          const dx = f.cx - x, dy = f.cy - y, len = Math.hypot(dx, dy) || 1;
          f.oxTo = (dx / len) * LEAN_STEP * unit;
          f.oyTo = (dy / len) * LEAN_STEP * unit;
          const ux = -dx / unit, uy = dy / unit; // pointer relative to the still, in world units, y up
          f.ryTo = (Math.atan2(ux, LEAN_DEPTH) * 180) / Math.PI;
          f.rxTo = (Math.atan2(uy, Math.hypot(ux, LEAN_DEPTH)) * 180) / Math.PI;
        });
      });
    };
    if (ctx.conditions?.lean) addEventListener("pointermove", aim, { passive: true });

    const tick = () => {
      const unit = innerHeight / WORLD_H, eye = EYE * innerHeight;
      sets.forEach((S) => {
        if (!S.on) return;
        let dirty = false;
        if (Math.abs(S.target - S.drawn) >= 0.001) {
          S.drawn += (S.target - S.drawn) * DRIFT_LERP;
          dirty = true;
        }
        S.figs.forEach((f) => {
          if (Math.hypot(f.oxTo - f.ox, f.oyTo - f.oy) < 0.001 * unit) return;
          f.ox += (f.oxTo - f.ox) * LEAN_LERP;
          f.oy += (f.oyTo - f.oy) * LEAN_LERP;
          f.rx += (f.rxTo - f.rx) * LEAN_LERP;
          f.ry += (f.ryTo - f.ry) * LEAN_LERP;
          dirty = true;
        });
        if (!dirty && S.seen === S.drawn) return;
        S.seen = S.drawn;
        draw(S, eye);
      });
    };
    gsap.ticker.add(tick);
    return () => {
      drift = false;
      gsap.ticker.remove(tick);
      removeEventListener("pointermove", aim);
      sts.forEach((st) => st.kill());
      sets.forEach((S) => {
        Object.assign(S, RUN);
        S.figs.forEach((f) => {
          Object.assign(f, { ox: 0, oy: 0, rx: 0, ry: 0, oxTo: 0, oyTo: 0, rxTo: 0, ryTo: 0 });
          f.el.style.transform = "";
        });
      });
    };
  });
}

/* Part 03, The story (story.tsx; Details variation "reference-gkc", details-variations/story-gkc-spyker/
   reference-gkc.js): GKC Architecture & Design's About-page timeline (gkc.ca/en/about-us). Each moment is a full-screen
   tile; on wide screens one sticky layer holds every tile's numeral, and the timeline's scroll progress fades and
   slides their characters in and out (GKC's Timeline module). The three spoiler rows each run a timeline of their own.
   Sources: Timeline.js (runtime-0.js, the source-map original; bundled as app.js 20931-20994), Locomotive Scroll's
   progress (app.js 20425-20551), markup (desktop/document.html 1565-1585, 2006-2120; region.html 1-55). GKC drives
   the progress with Locomotive Scroll and Lenis; here it is a ScrollTrigger on native scrolling.

   | What                       | On                                           | Timing                                        |
   |----------------------------|----------------------------------------------|-----------------------------------------------|
   | Numerals, from 1000px      | timeline top at screen bottom to its bottom  | scrubbed, no tween: each numeral turns in as  |
   |                            | at screen bottom                             | its tile's top crosses the screen, out as the |
   |                            |                                              | next one's does, characters 0.1 apart         |
   | Stills                     | picture's top at 80% of the screen, loaded   | fade in 1 s, cubic-bezier(0.23, 1, 0.32, 1)   |
   Reduced motion: no scrub, each tile shows its own still numeral (world.css); a still shows as soon as it has loaded.
   mm.revert() undoes it all. */

const GRID_MARGIN = 20; // main.css 18-21 and 74-80: --grid-margin is 20px at every width
const GKC_WIDE = "(min-width: 1000px)"; // GKC's Timeline.MQ_FROM_MEDIUM: the shared layer and its scrub
const STAGGER_OFFSET = 0.1; // Timeline.STAGGER_OFFSET: how far ahead of the next character each one turns
// Locomotive adds is-inview once the image is 20% inside the screen at either edge (data-scroll-offset="20% 20%", no
// repeat): a picture is seen once its top passes 80% of the viewport. An IntersectionObserver whose band starts at that
// line and runs far above the viewport does that on native scrolling, and also counts a picture the reader jumped past
// (End, a #link, a reload part-way down) as seen, so it never stays an empty frame.
const SEEN_MARGIN = "100000px 0px -20% 0px";

// GKC's utils/maths, with the argument order its calls use: clamp(min, max, value) and
// mapRange(inMin, inMax, outMin, outMax, value).
const clamp = (min: number, max: number, v: number) => Math.min(max, Math.max(min, v));
const mapRange = (inMin: number, inMax: number, outMin: number, outMax: number, v: number) =>
  outMin + ((v - inMin) * (outMax - outMin)) / (inMax - inMin);
const roundNumber = (v: number, digits: number) => Math.round(v * 10 ** digits) / 10 ** digits;

/** GKC's Timeline (runtime-0.js): one timeline's tiles and the numerals in its shared layer. */
class Timeline {
  el: HTMLElement;
  items: HTMLElement[];
  years: HTMLElement[];
  progress = 0;
  metrics: { progressStart: number; progressEnd: number }[] = [];

  constructor(el: HTMLElement) {
    this.el = el;
    this.items = [...el.querySelectorAll<HTMLElement>('[data-timeline="item"]')];
    this.years = [...el.querySelectorAll<HTMLElement>('[data-timeline="year"]')];
  }

  // Runtime-0.js 88-103: each tile's numeral turns over while that tile's top crosses the screen, bottom to top.
  setMetrics() {
    // A closed <details> still lays out its content (content-visibility), so ask whether it is shown.
    if (!this.el.checkVisibility()) return void (this.metrics = []);
    let acc = 0;
    const totalHeight = this.el.offsetHeight, wHeight = innerHeight;
    this.metrics = this.items.map((item) => {
      const m = { progressStart: acc / totalHeight, progressEnd: (acc + wHeight) / totalHeight };
      acc += item.offsetHeight;
      return m;
    });
  }

  // Runtime-0.js 78-83; GKC's (min-width: 1000px) check is the matchMedia in story().
  onScrollProgress(progress: number) {
    this.progress = progress;
    this.setStepProgress();
  }

  /* Runtime-0.js 105-152. The first half of a numeral's progress (0 to 0.5) brings it in as its tile arrives; the second
     half (0.5 to 1) takes it out as the next tile arrives. Each character runs the same ramp, the first character
     STAGGER_OFFSET ahead of the second and so on; the last runs the plain half-progress. GKC writes this out for four
     digits (offsets 0.3, 0.2, 0.1, 0); here it runs over each numeral's own characters, the colon and the space
     included. A numeral longer than five characters would push the first ramp past its start, so its offsets are
     squeezed to stay within the 0.4 that five take. */
  setStepProgress() {
    if (!this.metrics.length) return;
    this.years.forEach((year, i) => {
      const { progressStart, progressEnd } = this.metrics[i];
      const next = this.metrics[i + 1];
      const halfStartProgress = i === 0 ? 0.5 : clamp(0, 0.5, mapRange(progressStart, progressEnd, 0, 0.5, this.progress));
      const halfEnd = next ? clamp(0, 0.5, mapRange(next.progressStart, next.progressEnd, 0, 0.5, this.progress)) : 0;
      const n = year.firstElementChild!.childElementCount;
      const step = Math.min(STAGGER_OFFSET, 0.4 / Math.max(1, n - 1));
      for (let k = 0; k < n; k++) {
        const offset = step * (n - 1 - k);
        const start = clamp(0, 0.5, mapRange(0, 0.5 - offset, 0, 0.5, halfStartProgress));
        const end = clamp(0, 0.5, mapRange(0, 0.5 - offset, 0, 0.5, halfEnd));
        year.style.setProperty(`--progress-${k}`, String(roundNumber(start + end, 4)));
      }
    });
  }
}

function story(mm: gsap.MatchMedia) {
  const root = document.querySelector<HTMLElement>(".gkc");
  if (!root) return;
  const timelines = [...root.querySelectorAll<HTMLElement>(".c-timeline")];

  // GKC's years are four digits at 440/1440 of the screen width. Ours run to "Days 15 and 16" and "Claire Doyle", so a
  // timeline whose longest numeral would overrun the width scales all of its numerals down together (world.css --fit).
  const fit = () =>
    timelines.forEach((tl) => {
      tl.style.removeProperty("--fit");
      const ratios = [...tl.querySelectorAll<HTMLElement>(".c-timeline_year, .c-tile-timeline_year")]
        .map((el) => [el, el.firstElementChild as HTMLElement] as const)
        .filter(([el, text]) => el.checkVisibility() && el.offsetWidth > 1 && text.offsetWidth) // shown, not empty
        .map(([el, text]) => (el.clientWidth - 2 * GRID_MARGIN) / text.offsetWidth);
      if (ratios.length) tl.style.setProperty("--fit", Math.min(1, ...ratios).toFixed(4));
    });

  /* With or without motion: numerals that fit, and the stills shown once loaded and in view. A spoiler row's numerals
     only have a size once it is open, so they are fitted again on toggle; WorldMotion's own toggle listener runs
     ScrollTrigger.refresh() for the whole page, which re-measures each Timeline through its onRefresh. */
  mm.add("all", () => {
    const off = new AbortController();
    const seen = new IntersectionObserver(
      (entries) =>
        entries.forEach((e) => {
          if (!e.isIntersecting) return;
          e.target.classList.add("is-inview");
          seen.unobserve(e.target);
        }),
      { rootMargin: SEEN_MARGIN },
    );
    // GKC's inline onload marks the picture loaded (document.html 1585). next/image renders the img, and it may have
    // loaded before this runs.
    root.querySelectorAll<HTMLElement>(".c-image[data-wire]").forEach((el) => {
      seen.observe(el);
      const img = el.querySelector("img")!;
      const loaded = () => el.classList.add("is-loaded");
      if (img.complete && img.naturalWidth) loaded();
      else img.addEventListener("load", loaded, { once: true, signal: off.signal });
    });
    fit();
    document.fonts.ready.then(() => off.signal.aborted || fit());
    addEventListener("resize", fit, { signal: off.signal });
    root.querySelectorAll("details").forEach((d) => d.addEventListener("toggle", fit, { signal: off.signal }));
    return () => {
      off.abort();
      seen.disconnect();
    };
  });

  /* Locomotive Scroll's progress for the timeline (app.js 20498-20551, data-scroll-offset="0, 100%" at document.html
     1565): 0 when its top reaches the bottom of the screen, 1 when its bottom does. A timeline already in the first
     screen starts at 0 scroll, as Locomotive's "fold" case does: clamp() here. Scrubbed with no tween, from 1000px. */
  mm.add(`${GKC_WIDE} and ${OK}`, () => {
    const sts = timelines.map((el) => {
      const tl = new Timeline(el);
      return ScrollTrigger.create({
        trigger: el, start: "clamp(top bottom)", end: "bottom bottom",
        onRefresh: (self) => {
          tl.setMetrics();
          tl.onScrollProgress(self.progress);
        },
        onUpdate: (self) => tl.onScrollProgress(self.progress),
      });
    });
    // GKC waits for its fonts before setMetrics. It refreshes the whole page; that would cut short the browser's smooth
    // scroll to a #link the page opened on (see lives()), so only these triggers are measured again.
    let live = true;
    document.fonts.ready.then(() => live && sts.forEach((st) => st.refresh()));
    return () => {
      live = false;
      root.querySelectorAll<HTMLElement>("[data-timeline='year']").forEach((y) => y.removeAttribute("style"));
    };
  });
}

/* Part 04, What it asks (asks.tsx; Details variation 04 "Rail as index", details-variations/asks-sons-monument/04.js).
   Sons & Daughters' opening stands as it is: the part's title fitted edge to edge as a wordmark, and a pinned stage
   where a narrow crop of the prologue's mirror still opens to full bleed while the question and the first intro line
   leave. Then Monument's language runs the body: its rail (a thin bar along the top up to 1024px) fills as the reader
   goes through the six arguments, one tick per argument, and each section is a box with Monument's sticky vertical
   title beside a hairline that grows as it is read. The items in those boxes are S&D's: centred serif headlines over a
   narrow column, entering line by line, with S&D's image grids, their stills opening from the hero's slit or dropping
   in. S&D: hoisted.BXG_VIKU.js (df9453…, lines 25-61: the intro-hero timeline, and its generations reveal, function b),
   _slug_.DY0MY6AK.css (467d…, 157-256) and hoisted.CVW--kUO.js (b10e…, 5904-5998: text-animate-on-enter). Monument:
   main.js (rail 1348-1362) and main.css (rail 958-990 and 1131-1155, boxes 8938-9004). All as cited in the view's two
   references. Left out, as in the view: S&D's page-wide Lenis, fixed header and preloader; Monument's Lenis, scroll
   snap, and the rail's logo and menu.

   | What                         | On                                            | Timing                                     |
   |------------------------------|-----------------------------------------------|--------------------------------------------|
   | Hero (CSS sticky stage)      | hero top at screen top to its bottom at       | scrubbed: slit to full frame and img 1.1   |
   |                              | screen bottom (the 250svh track)              | to 1 (0.5, sine.inOut); question up, line  |
   |                              |                                               | and arrow down, all fading (0.3, 0.05 apart)|
   | Rail fill and ticks          | arguments' box top at screen bottom to the    | straight lines between the stops, no tween |
   |                              | last argument's end at mid-screen             |                                            |
   | Box hairline                 | box top at 80% to box end at screen bottom    | scrubbed 0 to 1                            |
   | Box title                    | box top at 80% of the screen                  | from -110% and tilted -3°, 1.15 s quad.out |
   | Text lines (after the fonts) | block top at 70% of the screen                | opacity 0, y 35% to rest, 1.4 s, 0.3 s     |
   |                              |                                               | spread over the lines                      |
   | Argument stills, the getai   | figure top at screen bottom to its bottom at  | scrubbed: slit to full frame, img 1.1 to 1 |
   |                              | screen bottom                                 |                                            |
   | Portraits, the pair, the     | block top at mid-screen                       | clip drops from the top, 1 s, 0.1 s apart, |
   | spoiler's three (on opening) |                                               | power2.out                                 |
   Reduced motion: no pin, crop or reveal (world.css's still page); the wordmark is still fitted and the rail still
   follows the reader, as Monument's always does. mm.revert() undoes it all. */

// S&D's two branches, isMobile "(max-width: 1099px)" and isDesktop "(min-width: 1100px)" (df9453 18-21)
const DESK = "(min-width: 1100px)";
// The intro-hero crop (df9453 25-29, 467d 203-210): a slit 35-80% down the stage, 30-70% across below 1100px and 43-57%
// from 1100px, opening to the whole frame.
const SLIT = { mobile: [0.3, 0.7], desk: [0.43, 0.57], top: 0.35, bottom: 0.8 };
const FULL = "polygon(0% 0%, 100% 0%, 100% 100%, 0% 100%)";
// The view's: Anton is far taller for its width than S&D's logo, so on a wide screen the edge-to-edge wordmark pushes
// the question past 35% of the stage. The slit's top then drops to 16px under the question, never below 60%.
const CLEAR = { gap: 16, lowest: 0.6 };
const pc = (v: number) => `${+(v * 100).toFixed(2)}%`;
const poly = ([l, r]: number[], t: number, b = SLIT.bottom) => `polygon(${pc(l)} ${pc(t)}, ${pc(r)} ${pc(t)}, ${pc(r)} ${pc(b)}, ${pc(l)} ${pc(b)})`;
// The intro-hero timeline (df9453 25-50). The crop's tween names no duration, so it takes GSAP's 0.5; the text tweens
// use GSAP's default ease. The img starts at S&D's scale-110.
const HERO = { open: 0.5, ease: "sine.inOut", scale: 1.1, out: 0.3, stagger: 0.05, up: -110, down: 110 };
// The view's: where the crop should land on the mirror still (1280×720), between her face and the phone in her hands,
// as fractions of the picture.
const FOCUS = { x: 0.37, y: 0.5, ratio: 1280 / 720 };
// text-animate-on-enter (b10e 5958-5963, 5975-5998): lines from opacity 0 and 35% down, 1.4s, 0.3s spread over the
// lines, once the block's top passes 70% of the screen
const LINES = { duration: 1.4, amount: 0.3, y: 35, start: "top 70%" };
// The generations reveal (df9453, function b): each picture's clip drops from a line along its top, 1s apart by 0.1s,
// power2.out, once the block's top reaches the middle of the screen
const WIPE = { from: "polygon(0% 0%, 100% 0%, 100% 0%, 0% 0%)", duration: 1, stagger: 0.1, ease: "power2.out", start: "top center" };
// Monument's: each box's vertical title slides in from the left, tilted as the scene's title is, once the box's top
// passes 80% of the screen; its hairline grows down the box from there until the box's end reaches the screen's bottom.
const VT = { xPercent: -110, r: "-3deg", duration: 1.15, ease: "Quad.easeOut", start: "top 80%", end: "bottom bottom" };
// The view's: the rail is split into one equal stretch per argument, a tick at the middle of each. The fill reaches an
// argument's tick as its headline's top crosses READ, starts as the arguments' box enters the screen and is full as
// the last argument's end crosses READ.
const READ = "center";

function asks(mm: gsap.MatchMedia) {
  const root = document.querySelector<HTMLElement>(".ask");
  if (!root) return;
  const hero = root.querySelector<HTMLElement>(".sd-hero")!;
  const head = hero.querySelector<HTMLElement>(".sd-head")!; // the real one; the stage's invisible copy comes after it
  const words = [...hero.querySelectorAll<HTMLElement>(".sd-word")];
  const stage = hero.querySelector<HTMLElement>(".sd-stage")!;
  const upper = hero.querySelector<HTMLElement>(".sd-upper")!;
  const body = root.querySelector<HTMLElement>(".mb")!;
  const railBar = body.querySelector<HTMLElement>(".mrail-bar")!;
  const [argues, answers] = [...body.querySelectorAll<HTMLElement>(".mr-group")]; // asks.tsx's order: argues, answers, open
  const spoil = body.querySelector<HTMLDetailsElement>(".sd-spoil")!;

  // The view's: edge to edge, as S&D's logo is an SVG the width of the grid
  const fitWord = () => {
    const set = (px: number) => words.forEach((w) => (w.style.fontSize = `${px}px`));
    const wide = () => words[0].getBoundingClientRect().width;
    set(100);
    let px = (100 * head.clientWidth) / wide();
    set(px);
    // hinted glyphs widen in steps at small sizes, so step down until it fits
    while (wide() > head.clientWidth && px > 8) set((px *= 0.99));
  };

  /* With or without motion: the wordmark fitted, and the rail as the index (always, as Monument's rail is). Monument's
     rail follows the whole document (main.js 1348-1362). This one follows the six arguments: its stops are where the
     arguments' box enters, where each headline crosses READ and where the last argument's end crosses READ.
     ScrollTrigger works out those scroll positions on every refresh, so the stops follow the layout. */
  mm.add("all", (ctx) => {
    fitWord();
    const items = [...argues.querySelectorAll<HTMLElement>(".sd-item")];
    const stops = [
      ScrollTrigger.create({ trigger: argues, start: "top bottom" }),
      ...items.map((it) => ScrollTrigger.create({ trigger: it.querySelector(".sd-h"), start: `top ${READ}` })),
      ScrollTrigger.create({ trigger: items[items.length - 1], start: `bottom ${READ}` }),
    ];
    const values = [0, ...items.map((_, i) => (i + 0.5) / items.length), 1];
    // Straight lines between the stops: the first stop still ahead of the reader says which stretch they are in.
    const fill = () => {
      const y = scrollY, i = stops.findIndex((st) => y < st.start);
      const [a, b] = i > 0 ? [stops[i - 1].start, stops[i].start] : [0, 1];
      const p = i < 0 ? 1 : i === 0 ? 0 : values[i - 1] + ((values[i] - values[i - 1]) * (y - a)) / (b - a || 1);
      railBar.style.setProperty("--scroll-p", p.toFixed(4));
    };
    ScrollTrigger.create({ trigger: body, start: "top bottom", end: "bottom top", onUpdate: fill, onRefresh: fill });
    // The view refits the wordmark and refreshes the whole page once the fonts are in. A whole-page refresh would cut
    // short the browser's scroll to a #link the page opened on (see lives()), so only this part's triggers are measured
    // again, as story() does.
    document.fonts.ready.then(() => {
      if (ctx.isReverted) return;
      fitWord();
      ScrollTrigger.getAll().forEach((st) => {
        if (st.trigger && root.contains(st.trigger)) st.refresh();
      });
    });
    addEventListener("resize", fitWord);
    return () => {
      removeEventListener("resize", fitWord);
      words.forEach((w) => w.style.removeProperty("font-size"));
      railBar.style.removeProperty("--scroll-p");
    };
  });

  // Where the img must start so the slit's centre lands on FOCUS: it is scaled about its centre by HERO.scale and moved
  // by (x, y). Each edge is kept outside the slit, so as both open on the same ease no gap ever shows.
  const focus = (img: HTMLElement, [l, r]: number[], top: number) => {
    const W = img.clientWidth, H = img.clientHeight, s = HERO.scale;
    const rw = Math.max(W, H * FOCUS.ratio), rh = rw / FOCUS.ratio; // object-fit: cover
    const [px, py] = getComputedStyle(img).objectPosition.split(" ").map((v) => parseFloat(v) / 100);
    const ox = (W - rw) * px, oy = (H - rh) * py;
    const at = (o: number, c: number) => (o - c) * s + c; // where an img point ends up before the move
    const x = ((l + r) / 2) * W - at(ox + FOCUS.x * rw, W / 2);
    const y = ((top + SLIT.bottom) / 2) * H - at(oy + FOCUS.y * rh, H / 2);
    return {
      x: gsap.utils.clamp(r * W - at(ox + rw, W / 2), l * W - at(ox, W / 2), x),
      y: gsap.utils.clamp(SLIT.bottom * H - at(oy + rh, H / 2), top * H - at(oy, H / 2), y),
    };
  };

  /* The intro hero (df9453 25-61). Scroll from the hero's top at the screen's top to its bottom at the screen's bottom
     scrubs one timeline: the slit opens to the whole stage, the img settles from 1.1 to 1 and from its start offset to
     0, the question leaves upwards and the intro line and arrow leave downwards. The stage is held by CSS sticky over
     the 250svh track, as S&D hold theirs. The argument stills and the getai open from the same slit, without its pin:
     scrubbed from the figure's top at the screen's bottom until all of it is in view. S&D's slit is narrower from
     1100px, so this runs once per branch. */
  const slitMotion = (slit: number[]) => {
    const pic = hero.querySelector<HTMLElement>(".sd-pic")!, img = pic.querySelector("img")!;
    const top = () => gsap.utils.clamp(SLIT.top, CLEAR.lowest, (upper.offsetTop + upper.offsetHeight + CLEAR.gap) / stage.clientHeight);
    const tl = gsap.timeline();
    tl.addLabel("start")
      .fromTo(pic, { clipPath: () => poly(slit, top()) }, { clipPath: FULL, duration: HERO.open, ease: HERO.ease }, "start")
      .fromTo(img, { scale: HERO.scale, x: () => focus(img, slit, top()).x, y: () => focus(img, slit, top()).y },
        { scale: 1, x: 0, y: 0, duration: HERO.open, ease: HERO.ease }, "start")
      .fromTo(upper, { yPercent: 0, autoAlpha: 1 }, { yPercent: HERO.up, autoAlpha: 0, duration: HERO.out }, "start")
      .fromTo(hero.querySelectorAll(".sd-lower, .sd-arrow"), { yPercent: 0, autoAlpha: 1 },
        { yPercent: HERO.down, autoAlpha: 0, duration: HERO.out, stagger: HERO.stagger }, "start");
    ScrollTrigger.create({ animation: tl, trigger: hero, start: "top top", end: "bottom bottom", scrub: true, invalidateOnRefresh: true });

    body.querySelectorAll<HTMLElement>(".sd-open").forEach((fig) => {
      const t = gsap.timeline()
        .fromTo(fig, { clipPath: poly(slit, SLIT.top) }, { clipPath: FULL, duration: HERO.open, ease: HERO.ease }, 0)
        .fromTo(fig.querySelector("img"), { scale: HERO.scale }, { scale: 1, duration: HERO.open, ease: HERO.ease }, 0);
      ScrollTrigger.create({ animation: t, trigger: fig, start: "top bottom", end: "bottom bottom", scrub: true });
    });
  };
  mm.add(`${OK} and ${DESK}`, () => slitMotion(SLIT.desk));
  mm.add(`${OK} and (max-width: 1099px)`, () => slitMotion(SLIT.mobile));

  // The generations reveal for a group of pictures. One staggered tween, not the view's timeline: a timeline's trigger
  // waits a tick to be measured, and a page opened at a #link below it then has that once-trigger kill itself in the
  // middle of the next trigger's first measure, which throws inside ScrollTrigger.
  const drop = (pics: gsap.TweenTarget, trigger: Element) =>
    gsap.fromTo(pics, { clipPath: WIPE.from }, {
      clipPath: FULL, duration: WIPE.duration, stagger: WIPE.stagger, ease: WIPE.ease,
      scrollTrigger: { trigger, start: WIPE.start, once: true },
    });

  /* The rest does not depend on the slit's branch, so it is set up once rather than again at 1100px as in the view
     (which replayed every reveal on crossing it). */
  mm.add(OK, (ctx) => {
    // Monument's boxes: the vertical hairline grows down each box as it is read, and the title slides in from the left
    // as the scene's title does.
    body.querySelectorAll<HTMLElement>(".mr-left").forEach((left) => {
      gsap.fromTo(left, { "--p": 0 }, { "--p": 1, ease: "none", scrollTrigger: { trigger: left, start: VT.start, end: VT.end, scrub: true } });
      gsap.from(left.querySelector(".mr-vt"), { xPercent: VT.xPercent, "--r": VT.r, duration: VT.duration, ease: VT.ease,
        scrollTrigger: { trigger: left, start: VT.start, once: true } });
    });

    // Portraits and the pair of Night Desk stills drop in like S&D's generations pictures
    answers.querySelectorAll(".sd-portrait").forEach((fig) => drop(fig, fig));
    argues.querySelectorAll(".sd-pair").forEach((pair) => drop(pair.children, pair));

    /* One text-animate-on-enter block (b10e 5927-5998). S&D hide the text until it is split, show it as the tween
       starts and undo the split when it ends. world.css holds the text hidden until .ask-on, so the hidden state is
       there from the first paint; here it moves to inline styles, which the tween's start clears. */
    const splits: SplitText[] = [];
    const reveal = (block: Element) => {
      const els = block.querySelectorAll("p, h1, h2, h3, h4, h5, h6");
      const split = SplitText.create(els, { type: "lines", linesClass: "line" });
      splits.push(split);
      const tween = gsap.fromTo(split.lines, { opacity: 0, yPercent: LINES.y }, {
        duration: LINES.duration, opacity: 1, yPercent: 0, stagger: { amount: LINES.amount },
        onStart: () => void gsap.set(els, { clearProps: "visibility" }),
        onComplete: () => {
          split.revert();
          gsap.set(els, { clearProps: "visibility" });
        },
      });
      ScrollTrigger.create({ trigger: block, animation: tween, start: LINES.start, once: true });
    };
    // Text blocks hide until they are split; the split waits for the fonts, which set where lines break
    const blocks = [...root.querySelectorAll(".sd-anim")].filter((b) => !spoil.contains(b));
    gsap.set(blocks.flatMap((b) => [...b.querySelectorAll("p, h3, h4")]), { visibility: "hidden" });
    root.classList.add("ask-on");
    document.fonts.ready.then(() => {
      if (!ctx.isReverted) ctx.add(() => blocks.forEach(reveal));
    });

    // The spoilers are set up the first time they open: their text is split only once it is on screen. WorldMotion's
    // own toggle listener has already re-measured the page (it listens in the capture phase), so the rail and the
    // hero's track are where the open row leaves them.
    let shown = false;
    const onToggle = () => {
      if (!spoil.open || shown || ctx.isReverted) return;
      shown = true;
      ctx.add(() => {
        spoil.querySelectorAll(".sd-anim").forEach(reveal);
        drop(spoil.querySelectorAll(".sd-trio > figure"), spoil.querySelector(".sd-trio")!);
      });
    };
    spoil.addEventListener("toggle", onToggle);
    return () => {
      spoil.removeEventListener("toggle", onToggle);
      splits.forEach((s) => s.revert());
      root.classList.remove("ask-on");
    };
  });
}

/* Part 05, Inspiration (inspiration.tsx; Details variation 05 "Reading room", details-variations/insp-everwonder-champ/
   05.js). Champ's numbered statements carry the whole part, and the readings and the sessions borrow EverWonder's
   opening lines; one crossfading clip sits behind the readings.
   - Please Call Me Champ (pleasecallmechamp.com/about, rebuilt in reference-champ.*): a statement and its index entry
     light up once the statement's top passes the middle of the screen (d.js Jt, 2778-2852; styles d.css 2084-2218),
     and clicking an index entry scrolls its statement into place (Jt.sTo).
   - EverWonder Studio (everwonder.studio, rebuilt in reference-everwonder.*): a reading or a session shows only its
     heading until it is active, then opens the lines under it on Le()'s tween (bundle.js 1812-1896); the readings sit
     over ke()'s clip layer, which crossfades to the active row's clip and turns the block dark while a clip shows
     (bundle.js 1910-1998).
   What joins them: the row is made active by Champ's mid-screen line (or by keyboard focus) instead of the pointer. A
   row opens once and stays open, so scrolling back up to reread never moves the text. Not in the view: the stills
   under Other influences open with their statement the first time it lights, on the same tween (world.css, .ip).

   | What                      | On                                              | Timing                                 |
   |---------------------------|-------------------------------------------------|----------------------------------------|
   | Statement and index entry | statement top above mid-screen (LINE)           | opacity 0.3 (index 0.6) to 1, 0.3s CSS |
   | Reading or session lines  | the first time it is lit, or focused            | height and opacity from 0, 0.4s osmo   |
   | Influence stills          | the first time their statement is lit           | drawn down, 0.4s osmo, 0.1s apart, CSS |
   | Clip and dark block       | the last lit reading, from the block's top at   | 0.4s power2.out crossfade; the ground  |
   |                           | mid-screen until the last reading's bottom is   | and text turn on 0.4s osmo (CSS)       |
   |                           | above END; a focused reading takes it           |                                        |
   | Index click               | its statement's bottom 50px below mid-screen,   | the browser's smooth scroll            |
   |                           | top never above TALL                            |                                        |
   Reduced motion: every statement lit and every row open, the block dark under the first clip's still poster, no clip
   playing (world.css); clicks jump. mm.revert() removes every listener, tween and class it set and pauses the clips;
   only the rows' is-open and the stills' is-in stay, since closing them would move the text. */

// Champ's thresholds from Jt.loop and ts.loop, as fractions of the screen's height.
const LINE = 0.5; // a statement turns on once its top is above the middle: s > top - winSemi.h
const END = 0.25; // the clip goes once the last reading's bottom is above a quarter: s > bottom - winSemi.h / 2
const TALL = 0.1; // a click-to-scroll target too tall for Champ's placement keeps its top this far down instead
const BELOW = 50; // Jt.sTo puts the statement's bottom this many px below the middle: top - (winSemi.h - height + 50)
// EverWonder's Le(): every tween 0.4s on "osmo" (bundle lines 1826-1829). ke(): clips fade 0.4s on power2.out (1917,
// 1957-1966) and a row left by focus waits 120ms before its clip fades (1985), so tabbing to the next row cancels it.
const T = { dur: 0.4, fade: 0.4, fadeEase: "power2.out", leaveMs: 120 };
// The site's: the clips fetch only their posters (preload="none") until the readings' top is a screen below the fold.
const NEAR = "top 200%";
// The site's: a scroll with no scroll event for this long has come to rest (the browser's own jump to a #link included).
const SETTLE_MS = 150;

function inspiration(mm: gsap.MatchMedia) {
  const root = document.querySelector<HTMLElement>(".ins");
  if (!root) return;
  // EverWonder's CustomEase.create("osmo", "0.625, 0.05, 0, 1") (bundle line 23). The view solved the same Bezier by
  // hand because CustomEase was not in its lib/; here it is installed.
  CustomEase.create("osmo", "0.625, 0.05, 0, 1");
  const pairs = [...root.querySelectorAll<HTMLElement>(".st[id]")].map((li) => ({
    li, ix: root.querySelector<HTMLElement>(`.se-ix a[href="#${li.id}"]`),
  }));
  const openers = [...root.querySelectorAll<HTMLElement>(".st-x")];
  const boxes = openers.map((li) => li.querySelector<HTMLElement>(".st-o")!);
  const room = root.querySelector<HTMLElement>(".rd")!;
  const rows = [...room.querySelectorAll<HTMLElement>(".st-x")];
  const videos = [...room.querySelectorAll<HTMLVideoElement>(".rd-v")];
  // Six clips for seven readings, reused in order; ke()'s Map keyed them by source, so the seventh points at the first.
  const clipFor = (i: number) => videos[i % videos.length];
  // React sets muted as a property only on elements it creates; the server-rendered ones need it before play() (ke()
  // sets both, 1927).
  videos.forEach((v) => (v.muted = true));
  // Outside the media query: a row opened stays open when reduced motion is switched on or off.
  const opened = new WeakSet<HTMLElement>();
  const theme = (dark: boolean) => (dark ? (room.dataset.theme = "dark") : delete room.dataset.theme);

  /* Opening a row moves everything after it, and ScrollTrigger measures only on refresh: the triggers from this part
     down (the sidebar's and the colour scroll's) are measured again once the rows settle. Not a whole-page refresh,
     which would cut short the browser's scroll to a #link the page opened on (see lives()). */
  let settle = 0;
  const remeasure = () => {
    clearTimeout(settle);
    settle = window.setTimeout(() => ScrollTrigger.getAll().forEach((st) => {
      const t = st.trigger;
      if (t && (t === root || root.contains(t) || root.compareDocumentPosition(t) & Node.DOCUMENT_POSITION_FOLLOWING)) st.refresh();
    }), 100);
  };

  mm.add({ motion: OK, still: "(prefers-reduced-motion: reduce)" }, (ctx) => {
    const on = !!ctx.conditions?.motion;
    let current: HTMLVideoElement | null = null, focused = -1, frame = 0, timer = 0;
    /* Not in the view, which is a page of its own: here the part is passed through on the way to the poster or the
       glossary. Until the reader scrolls by hand, a scroll is the browser's own (to a #link the page opened on, or to
       a restored place) and no row opens while it runs, since a row opening on the way would move the place it is
       going to. In any scroll, a row above the screen waits until the scroll rests, so the height it gains can be
       scrolled away without cutting the scroll short. */
    let hand = false, moving = true, rest = 0;
    const onHand = () => (hand = true);
    const onScroll = () => {
      moving = true;
      clearTimeout(rest);
      rest = window.setTimeout(() => ((moving = false), queue()), SETTLE_MS);
      queue();
    };

    /* EverWonder's Le() opened a row's lines to their measured height and closed them on leaving. Here a row opens
       once: the class sets its full height and gsap.from runs Le()'s tween up to it, then hands the height back to the
       CSS so a resize rewraps it. A row already above the screen opens at once, so nothing being read is pushed (the
       lighting pass below holds the screen still). When it has opened, the rows below it have moved, so the lighting
       pass runs again. Tabbing faster than a row opens lets it push the next focused title off the screen; a row
       opened by focus brings the focus back into view. */
    const open = (li: HTMLElement, now: boolean, byFocus = false) => {
      if (opened.has(li)) return;
      opened.add(li);
      li.classList.add("is-open");
      remeasure();
      if (now || !on) return;
      gsap.from(li.querySelector(".st-o"), {
        height: 0, opacity: 0, duration: T.dur, ease: "osmo", clearProps: "all",
        onComplete: () => {
          queue();
          remeasure();
          const f = byFocus ? (document.activeElement as HTMLElement | null) : null, box = f?.getBoundingClientRect();
          if (f && box && (box.top < 0 || box.bottom > innerHeight)) f.scrollIntoView({ block: "nearest" });
        },
      });
    };

    /* ke()'s show and hide, driven by the active reading instead of the pointer. Showing fades the new clip in over
       the last one and turns the block dark; a hidden clip pauses once it has faded. */
    const show = (v: HTMLVideoElement) => { // b(), lines 1952-1967
      if (v === current) return;
      theme(true);
      const prev = current;
      current = v;
      v.play().catch(() => {}); // a pause before it starts rejects; nothing to do
      gsap.killTweensOf(prev ? [v, prev] : v);
      gsap.to(v, { opacity: 1, duration: T.fade, ease: T.fadeEase });
      if (prev) gsap.to(prev, { opacity: 0, duration: T.fade, ease: T.fadeEase, onComplete: () => prev.pause() });
    };
    const hide = () => { // t(), lines 1969-1979
      if (!current) return;
      theme(false);
      const v = current;
      current = null;
      gsap.killTweensOf(v);
      gsap.to(v, { opacity: 0, duration: T.fade, ease: T.fadeEase, onComplete: () => v.pause() });
    };

    /* One pass of Champ's Jt.loop on the native scroll position. Each statement is lit, with its index entry, while
       its top is above the middle; a reading or session opens, and an influence's stills open, the first time it is
       lit. The clip follows ts.loop's rule for its list: the last reading whose top is above the middle, the first one
       from the moment the block's top reaches the middle, and none once the last reading's bottom rises above END. A
       focused reading takes the clip while focus stays in it, as the pointed-at row did in ke(). */
    const update = () => {
      frame = 0;
      const vh = innerHeight, mid = vh * LINE;
      /* Rows opened above the screen push down everything after them. The view left that to the browser's scroll
         anchoring, which fails when the anchor it picks is in a sticky layer (the clip, an index) and the page jumps
         by the rows' height (the view's too, measured). The part's bottom is below every such row and never sticky:
         however far it moved, the browser's own correction included, is scrolled back. Every row is measured before
         any opens, so a row is judged where the reader saw it, not where the rows above it pushed it. */
      const was = root.getBoundingClientRect().bottom, boxes = pairs.map(({ li }) => li.getBoundingClientRect());
      for (const [i, { li, ix }] of pairs.entries()) {
        const box = boxes[i];
        const lit = box.top < mid;
        li.classList.toggle("o", lit);
        ix?.classList.toggle("o", lit);
        if (!lit) continue;
        const above = box.bottom < 0;
        if (li.classList.contains("st-x") && (!moving || (hand && !above))) open(li, above);
        if (li.classList.contains("st-p")) li.classList.add("is-in");
      }
      const moved = root.getBoundingClientRect().bottom - was;
      if (moved > 0.5) scrollBy({ top: moved, behavior: "instant" });
      const tops = rows.map((row) => row.getBoundingClientRect());
      let lit = 0;
      tops.forEach((box, i) => box.top < mid && (lit = i));
      const block = room.getBoundingClientRect();
      const shown = block.top < mid && tops[tops.length - 1].bottom > vh * END;
      // A focused reading keeps its clip only while the block is on screen, so a clip never plays out of sight.
      if (focused >= 0 && block.top < vh && block.bottom > 0) show(clipFor(focused));
      else if (shown) show(clipFor(lit));
      else hide();
    };
    const queue = () => {
      if (!frame && on) frame = requestAnimationFrame(update);
    };

    /* Focus does what the pointer did in Le() and ke() (lines 1987-1993): focusing a reading or a session opens it,
       and a focused reading brings its clip in; leaving waits T.leaveMs, so moving to the next row cancels the fade. */
    const onFocusIn = (e: FocusEvent) => {
      const li = (e.target as Element).closest<HTMLElement>(".st-x");
      if (!li) return;
      open(li, false, true);
      const i = rows.indexOf(li);
      if (i < 0 || !on) return;
      clearTimeout(timer);
      focused = i;
      queue();
    };
    const onFocusOut = (e: FocusEvent) => {
      const next = e.relatedTarget instanceof Element ? e.relatedTarget.closest<HTMLElement>(".st-x") : null;
      if (focused < 0 || (next && rows.includes(next))) return;
      clearTimeout(timer);
      timer = window.setTimeout(() => ((focused = -1), queue()), T.leaveMs);
    };

    /* Champ's sTo. Clicking an index entry puts its statement's bottom BELOW px under the middle, so it ends up lit;
       the top never goes above TALL. Every row before the target would open on the way there and push it down, so
       those open first, at once, and the target's place holds. A contents link keeps the browser's own jump, after
       the same opening. Champ glides on its own scroll; here the browser's smooth scroll does, and with reduced
       motion it jumps. */
    const onClick = (e: MouseEvent) => {
      const a = (e.target as Element).closest<HTMLAnchorElement>('a[href^="#"]');
      const el = a && document.getElementById(a.hash.slice(1));
      if (!a || !el) return;
      openers.forEach((li) => (li === el || li.compareDocumentPosition(el) & Node.DOCUMENT_POSITION_FOLLOWING) && open(li, true));
      if (!a.dataset.to) return;
      e.preventDefault();
      const vh = innerHeight, box = el.getBoundingClientRect();
      const at = vh / 2 - box.height + BELOW;
      scrollTo({ top: scrollY + box.top - Math.max(at, vh * TALL), behavior: on ? "smooth" : "auto" });
    };

    // Reduced motion: every row open and the block dark under its still poster, with no clip playing.
    const still = () => {
      openers.forEach((li) => open(li, true));
      gsap.killTweensOf(videos);
      gsap.set(videos, { clearProps: "opacity" });
      videos.forEach((v) => v.pause());
      current = null;
      theme(true);
    };

    root.classList.add("ins-on");
    root.addEventListener("click", onClick);
    root.addEventListener("focusin", onFocusIn);
    root.addEventListener("focusout", onFocusOut);
    const inputs = ["wheel", "touchstart", "keydown", "pointerdown"] as const;
    if (on) {
      inputs.forEach((t) => addEventListener(t, onHand, { passive: true }));
      addEventListener("scroll", onScroll, { passive: true });
      addEventListener("resize", queue);
      addEventListener("load", queue);
      ScrollTrigger.create({
        trigger: room, start: NEAR, once: true,
        onEnter: () => videos.forEach((v) => (v.preload = "auto")),
      });
      // The fonts set where lines break, so the rows' boxes move once they are in.
      document.fonts.ready.then(() => ctx.isReverted || (queue(), remeasure()));
      onScroll(); // the first pass, and the first rest
    } else still();

    return () => {
      inputs.forEach((t) => removeEventListener(t, onHand));
      removeEventListener("scroll", onScroll);
      clearTimeout(rest);
      removeEventListener("resize", queue);
      removeEventListener("load", queue);
      root.removeEventListener("click", onClick);
      root.removeEventListener("focusin", onFocusIn);
      root.removeEventListener("focusout", onFocusOut);
      clearTimeout(timer);
      clearTimeout(settle);
      gsap.killTweensOf([...videos, ...boxes]);
      gsap.set([...videos, ...boxes], { clearProps: "opacity,height" });
      videos.forEach((v) => v.pause());
      pairs.forEach(({ li, ix }) => {
        li.classList.remove("o");
        ix?.classList.remove("o");
      });
      theme(false);
      root.classList.remove("ins-on");
      cancelAnimationFrame(frame);
    };
  });
}
