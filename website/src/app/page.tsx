import Image, { type StaticImageData } from "next/image";
import { ArrowDown, ArrowUp, DownloadSimple, LinuxLogo } from "@phosphor-icons/react/ssr";

import keyart from "@/assets/keyart.jpg";
import rhea from "@/assets/rhea.jpg";
import julian from "@/assets/julian.jpg";
import vance from "@/assets/vance.jpg";
import playDesk from "@/assets/play_desk.jpg";
import playFlagged from "@/assets/play_flagged.jpg";
import playBatch from "@/assets/play_batch.jpg";
import gHalfway from "@/assets/g_02_halfway.jpg";
import gGlass from "@/assets/g_06_glass.jpg";
import gAegis from "@/assets/g_Ch01_05_line.jpg";
import gKitchen from "@/assets/g_Ch01_12_line.jpg";
import gVance from "@/assets/g_Ch04_13_choice.jpg";
import gPhone from "@/assets/g_Ch11_05_phone.jpg";
import gMirror from "@/assets/g_e05m_mirror.jpg";

/** The Linux build lives in GitHub Releases (Scripts/ue.sh release). Empty = the button says "coming soon". */
const DOWNLOAD_URL = "https://github.com/Kantosaurus/LastSeenWell/releases/latest";

const wrap = "mx-auto w-full max-w-[1400px] px-6 md:px-10";
const btn =
  "inline-flex h-12 items-center gap-2.5 rounded-[2px] px-6 text-[15px] font-bold whitespace-nowrap transition active:scale-[0.98]";

const plays = [
  {
    img: playDesk,
    alt: "The night-shift review screen: a clip of a wife laughing beside her husband's interview, with Consistent and Inconsistent stamps",
    title: "Night shift: Checking the copies",
    body: [
      "As Julian, an Echo working the night shift, you compare each copy against what their families remember. A wife laughs, but her husband insists she never laughed. Every disagreement becomes another mark against the Echo.",
    ],
  },
  {
    img: playFlagged,
    alt: "Julian in Leo's flat as his licence notice arrives: flagged, pending review, Fidelity 28",
    title: "Julian is running out of time",
    body: [
      "Julian scores just 28. Leo, his husband, remembers him as someone who hated the rain, but Julian loves the sound of it. He remembers things Leo doesn’t, and forgets things Leo swears happened. To the company, these aren’t signs of a life of his own. They’re errors.",
      "If his score stays at 30 or below, the company will cut off the fluid keeping him alive.",
    ],
  },
  {
    img: playBatch,
    alt: "Vance's Wednesday batch: forty rows of Echoes with their Fidelity scores and an Approve all (40) button",
    title: "Morning: Approving the deletions",
    body: [
      "By morning, your decisions are in Vance’s hands. Playing as Vance, you can review each case individually or approve all forty deletions at once.",
      "Julian is one of them. Somewhere, Leo is still waiting for him to come home.",
    ],
  },
];

const alsoInGame = [
  ["Choices cross over", "What one character does changes the next chapter of another: who is on shift, what gets said, which doors are open."],
  ["No meters on screen", "Nothing is shown as a number or a bar. You see the results in the rooms: a second mug, a calendar page torn off."],
  ["The unsent reply", "Every night at 22:00, Rhea types a reply under her mother’s last message, then holds backspace."],
  ["Five endings", "None of them is named or ranked. Each one comes from what the three of them did over the month."],
];

const rules = [
  ["Echoes", "Aegis Biotech grows a body and rebuilds a mind from the dead person’s records and the family’s interviews. The law treats it as a medical device."],
  ["Leased, never sold", "Families pay for an Echo every month. Aegis owns every mind."],
  ["Fidelity", "Each Echo is scored on how closely it still matches the family’s version of the dead. At 30 or below, it is flagged."],
  ["The stabiliser", "Echoes live on a synthetic blood only Aegis makes. One dose lasts about thirty days. A flagged Echo gets no more."],
  ["The Seventh Month", "The game covers thirty days. Day 29 is Return Night, Aegis’s yearly maintenance window, with a storm on the way."],
];

const gallery: { img: StaticImageData; alt: string; caption: string }[] = [
  { img: gHalfway, alt: "Rhea's mother at her bathroom mirror, typing on her phone", caption: "Prologue, 21:52. You type her last message, one key at a time." },
  { img: gGlass, alt: "A phone lying face up on a bathroom floor", caption: "The phone on the floor." },
  { img: gPhone, alt: "Rhea looking at her mother's last text message on her phone", caption: "Rhea and the message she says she never saw." },
  { img: gVance, alt: "Vance standing in a dark office, a dialogue choice on screen", caption: "Vance, Wednesday, 08:14." },
  { img: gKitchen, alt: "Leo in his kitchen, talking about the funeral", caption: "Leo’s kitchen." },
  { img: gMirror, alt: "A woman at a tiled bathroom mirror at night", caption: "The evening before." },
];

const controls = [
  ["Move", "W A S D", "Left stick"],
  ["Look", "Mouse", "Right stick"],
  ["Use", "E or left click", "A / Cross"],
  ["Back", "Q or right click", "B / Circle"],
  ["Advance text", "Any key", "A, Y or a trigger"],
  ["Erase", "Hold Backspace", "X / Square"],
  ["Pause", "Esc", "Start / Options"],
];

const lenses = [
  ["Aura", "Benjamin", "An Echo is a reproduction of a person. The turn is that the copy starts to gather a history of its own, and Aegis calls that a glitch."],
  ["The rules are the world", "Nardi", "One rule starts the plot: Fidelity 30 or less means no more stabiliser. Move the line and Julian is never flagged."],
  ["Procedural rhetoric", "A Dark Room", "The game argues through play: the stamp, the Approve-all screen, the easy option under pressure. The critique is made of your own choices."],
  ["Calibrated misfit", "Dunne & Raby", "Chatbots trained on the dead, subscriptions and medical-device law already exist. Grown bodies do not, yet."],
  ["The clock as power", "Peters", "Whoever sets the clock holds power. Here the clock is a supply chain: Aegis’s shipment schedule."],
  ["The leaderless network", "Curtis", "One ending releases the Echoes with nobody in charge, and freedom arrives without anyone to make the fluid."],
];

function DownloadButton({ className = "" }: { className?: string }) {
  if (!DOWNLOAD_URL)
    return (
      <span aria-disabled className={`${btn} cursor-not-allowed bg-paper/10 text-paper/60 ${className}`}>
        <LinuxLogo size={20} /> Download link coming soon
      </span>
    );
  return (
    <a href={DOWNLOAD_URL} className={`${btn} bg-ember text-ink hover:bg-[#ffae63] ${className}`}>
      <DownloadSimple size={20} weight="bold" /> Download for Linux
    </a>
  );
}

export default function Home() {
  return (
    <>
      <header className="fixed inset-x-0 top-0 z-20 border-b border-paper/10 bg-ink/80 backdrop-blur-md">
        <nav className={`${wrap} flex h-16 items-center justify-between`} aria-label="Main">
          <a href="#top" className="font-display text-xl uppercase tracking-wide">
            Last Seen Well
          </a>
          <div className="flex items-center gap-7 text-sm text-paper/75">
            <a href="#story" className="hidden hover:text-paper md:block">Story</a>
            <a href="#play" className="hidden hover:text-paper md:block">How it plays</a>
            <a href="#characters" className="hidden hover:text-paper md:block">Characters</a>
            <a href="#world" className="hidden hover:text-paper lg:block">World</a>
            <a href="#project" className="hidden hover:text-paper lg:block">The project</a>
            <a href="#download" className="rounded-[2px] bg-paper px-4 py-2 font-bold text-ink hover:bg-white">Download</a>
          </div>
        </nav>
      </header>

      <main>
        {/* Hero: copy left, the poster's key art right (stacked on mobile). */}
        <section id="top" className="relative grid min-h-[100dvh] lg:grid-cols-[minmax(0,5fr)_minmax(0,6fr)]">
          <div className="relative h-[70dvh] lg:order-2 lg:h-auto">
            <Image
              src={keyart}
              alt="Rhea, a paramedic, in the foreground; Julian, Leo, Vance and others walk out of the dark behind her"
              fill
              preload
              fetchPriority="high"
              placeholder="blur"
              sizes="(min-width: 1024px) 55vw, 100vw"
              className="object-cover object-[50%_28%]"
            />
            <div className="absolute inset-0 bg-linear-to-t from-ink via-ink/10 to-transparent lg:bg-linear-to-r lg:via-transparent" />
          </div>
          <div className="relative z-10 -mt-44 flex flex-col justify-end px-6 pb-16 md:px-10 lg:order-1 lg:mt-0 lg:justify-center lg:pb-10 lg:pt-24 lg:pl-[max(2.5rem,calc((100vw-1400px)/2+2.5rem))]">
            <h1 className="rise font-display text-[clamp(4.5rem,8.6vw,9rem)] uppercase leading-[0.86] [text-shadow:0_2px_24px_rgb(0_0_0/0.5)]">
              Last Seen Well
            </h1>
            <p className="rise mt-7 max-w-[22ch] pb-1 font-serif text-[clamp(1.9rem,3vw,2.6rem)] italic leading-[1.1]" style={{ "--i": 1 } as React.CSSProperties}>
              How long would you keep paying for your mother?
            </p>
            <p className="rise mt-5 max-w-[40ch] text-lg leading-relaxed text-paper/75" style={{ "--i": 2 } as React.CSSProperties}>
              A story-driven game set in a city that rents out copies of its dead. Three lives. One month.
            </p>
            <div className="rise mt-9 flex flex-wrap gap-3" style={{ "--i": 3 } as React.CSSProperties}>
              <a href="#download" className={`${btn} bg-ember text-ink hover:bg-[#ffae63]`}>
                <DownloadSimple size={20} weight="bold" /> Download free
              </a>
              <a href="#play" className={`${btn} border border-paper/30 hover:border-paper/70`}>
                How it plays <ArrowDown size={18} />
              </a>
            </div>
          </div>
        </section>

        {/* The premise: one big statement, then three plain facts. */}
        <section id="story" className={`${wrap} scroll-mt-16 py-28 md:py-40`}>
          <p className="reveal mb-8 text-xs font-bold uppercase tracking-[0.22em] text-ember">The story</p>
          <p className="reveal max-w-[34ch] text-[clamp(1.6rem,3.2vw,2.75rem)] leading-[1.22]">
            A cinematic story-driven game in a city where people rent digital copies of the dead, called Echoes. Over one month, you live three lives: a
            paramedic holding on to her mother’s copy, an Echo fighting to exist, and the architect tasked with erasing them.{" "}
            <span className="text-ember">Every decision affects the other two.</span>
          </p>
          <dl className="reveal mt-20 grid gap-10 border-t border-paper/15 pt-10 sm:grid-cols-3">
            {[
              ["Where", "Jacinto, an island city-state, in the late 2040s."],
              ["When", "The Seventh Month: thirty days that end in a storm."],
              ["How long", "A prologue and 22 chapters, played across three characters."],
            ].map(([k, v]) => (
              <div key={k}>
                <dt className="font-serif text-2xl italic">{k}</dt>
                <dd className="mt-2 max-w-[30ch] text-paper/70">{v}</dd>
              </div>
            ))}
          </dl>
        </section>

        {/* How it plays: sticky intro on the left, the three beats from the poster on the right. */}
        <section id="play" className="scroll-mt-16 bg-ink-2 py-28 md:py-36">
          <div className={`${wrap} grid gap-14 lg:grid-cols-[minmax(0,4fr)_minmax(0,7fr)] lg:gap-20`}>
            <div className="lg:sticky lg:top-28 lg:self-start">
              <h2 className="font-display text-[clamp(3rem,6vw,5.5rem)] uppercase leading-[0.9]">How it plays</h2>
              <p className="mt-6 max-w-[36ch] text-lg leading-relaxed text-paper/70">
                Three people, one month. Their chapters take turns, and each night’s work lands on someone else’s desk by morning.
              </p>
            </div>
            <ol className="grid gap-20">
              {plays.map((p) => (
                <li key={p.title} className="reveal">
                  <Image src={p.img} alt={p.alt} placeholder="blur" sizes="(min-width: 1024px) 55vw, 100vw" className="aspect-video w-full rounded-[2px] border border-paper/10 object-cover" />
                  <h3 className="mt-6 text-2xl font-bold">{p.title}</h3>
                  {p.body.map((t) => (
                    <p key={t} className="mt-3 max-w-[62ch] font-serif text-xl leading-snug text-paper/85 italic">
                      {t}
                    </p>
                  ))}
                </li>
              ))}
            </ol>
          </div>
          <div className={`${wrap} mt-28`}>
            <h3 className="font-serif text-3xl italic">Also in the game</h3>
            <ul className="mt-8 grid gap-x-16 gap-y-10 md:grid-cols-2">
              {alsoInGame.map(([t, d]) => (
                <li key={t} className="reveal border-t border-paper/15 pt-5">
                  <p className="font-bold">{t}</p>
                  <p className="mt-2 max-w-[52ch] text-paper/70">{d}</p>
                </li>
              ))}
            </ul>
          </div>
        </section>

        {/* The three playable lives: one large, two stacked. */}
        <section id="characters" className={`${wrap} scroll-mt-16 py-28 md:py-40`}>
          <h2 className="font-display text-[clamp(3rem,6vw,5.5rem)] uppercase leading-[0.9]">Three lives</h2>
          <div className="mt-14 grid gap-10 lg:grid-cols-12 lg:gap-12">
            <figure className="reveal lg:col-span-6">
              <Image src={rhea} alt="Rhea, the paramedic" placeholder="blur" sizes="(min-width: 1024px) 55vw, 100vw" className="aspect-[4/5] w-full rounded-[2px] object-cover" />
              <figcaption className="mt-6">
                <p className="font-display text-4xl uppercase">Rhea <span className="font-serif text-3xl normal-case italic text-paper/70">the paramedic</span></p>
                <p className="mt-3 max-w-[52ch] text-lg leading-relaxed text-paper/75">
                  29, and in debt from keeping her mother’s Echo. She works nights for Civil Defence and tells everyone she never saw her mother’s last text.
                </p>
              </figcaption>
            </figure>
            <div className="grid content-start gap-12 lg:col-span-6">
              {[
                { img: julian, name: "Julian", role: "the Echo", alt: "Julian, the Echo", text: "The Echo of Leo’s husband, twenty months old. Flagged at Fidelity 28 on day one, his last dose is now a countdown, so he takes a night job reviewing other families’ dead." },
                { img: vance, name: "Vance", role: "the architect", alt: "Dr Ethan Vance, the architect", text: "52, Aegis’s Chief Neural Architect. He wrote the Fidelity score and the deletion switch. Every Wednesday at 08:14 he approves the batch. Every Sunday his mother calls him by his dead father’s name." },
              ].map((c) => (
                <figure key={c.name} className="reveal grid grid-cols-[minmax(0,2fr)_minmax(0,3fr)] gap-6">
                  <Image src={c.img} alt={c.alt} placeholder="blur" sizes="(min-width: 1024px) 18vw, 40vw" className="aspect-[4/5] w-full rounded-[2px] object-cover" />
                  <figcaption className="self-end">
                    <p className="font-display text-3xl uppercase">{c.name}</p>
                    <p className="font-serif text-2xl italic text-paper/70">{c.role}</p>
                    <p className="mt-3 text-paper/75">{c.text}</p>
                  </figcaption>
                </figure>
              ))}
              <div className="reveal border-t border-paper/15 pt-6 text-paper/70">
                <p className="font-bold text-paper">Also in Jacinto</p>
                <p className="mt-2 leading-relaxed">
                  Maya, the Echo of Rhea’s mother. Leo, a music teacher who was driving the night his husband died. Dana Kessler of Aegis security. Claire Doyle,
                  who refuses an Echo. Wren, whose phone-repair stall is a front.
                </p>
              </div>
            </div>
          </div>
        </section>

        {/* A single line from the script, full width. */}
        <section className="border-y border-paper/10 py-28 md:py-36">
          <blockquote className={`${wrap} reveal text-center`}>
            <p className="mx-auto max-w-[20ch] pb-1 font-serif text-[clamp(2.4rem,6vw,5rem)] italic leading-[1.05]">
              “Whose version of the dead do we keep alive?”
            </p>
          </blockquote>
        </section>

        {/* The world's rules, with one in-game frame among them. */}
        <section id="world" className={`${wrap} scroll-mt-16 py-28 md:py-40`}>
          <p className="mb-6 text-xs font-bold uppercase tracking-[0.22em] text-ember">Jacinto</p>
          <h2 className="font-display text-[clamp(3rem,6vw,5.5rem)] uppercase leading-[0.9]">The rules of the city</h2>
          <div className="mt-14 grid gap-x-10 gap-y-14 sm:grid-cols-2 lg:grid-cols-3">
            {rules.map(([t, d]) => (
              <div key={t} className="reveal border-t border-ember/60 pt-5">
                <h3 className="font-serif text-3xl italic">{t}</h3>
                <p className="mt-3 max-w-[40ch] leading-relaxed text-paper/75">{d}</p>
              </div>
            ))}
            <figure className="reveal sm:col-span-2 lg:col-span-1">
              <Image src={gAegis} alt="Leo, holding the letter from Aegis" placeholder="blur" sizes="(min-width: 1024px) 30vw, 100vw" className="aspect-video w-full rounded-[2px] object-cover" />
              <figcaption className="mt-3 text-sm text-paper/60">Day 1: the letter from Aegis.</figcaption>
            </figure>
          </div>
        </section>

        {/* Screenshots: one horizontal, swipeable row. */}
        <section id="screens" className="scroll-mt-16 bg-ink-2 py-28 md:py-36">
          <h2 className={`${wrap} font-display text-[clamp(3rem,6vw,5.5rem)] uppercase leading-[0.9]`}>Screenshots</h2>
          <ul className="mt-12 flex snap-x snap-mandatory gap-5 overflow-x-auto scroll-px-6 px-6 pb-6 md:scroll-px-10 md:px-10 lg:scroll-pl-[max(2.5rem,calc((100vw-1400px)/2+2.5rem))] [scrollbar-color:theme(colors.paper/20%)_transparent] lg:pl-[max(2.5rem,calc((100vw-1400px)/2+2.5rem))]">
            {gallery.map((g) => (
              <li key={g.caption} className="w-[82vw] shrink-0 snap-start md:w-[52vw] lg:w-[40vw]">
                <Image src={g.img} alt={g.alt} placeholder="blur" sizes="(min-width: 1024px) 40vw, 82vw" className="aspect-video w-full rounded-[2px] object-cover" />
                <p className="mt-3 text-sm text-paper/65">{g.caption}</p>
              </li>
            ))}
          </ul>
        </section>

        {/* Download: the build, how to run it, controls and a content note. */}
        <section id="download" className={`${wrap} scroll-mt-16 py-28 md:py-40`}>
          <div className="grid gap-16 lg:grid-cols-2 lg:gap-24">
            <div>
              <h2 className="font-display text-[clamp(3.5rem,8vw,7rem)] uppercase leading-[0.88]">Play it</h2>
              <p className="mt-6 max-w-[42ch] text-lg leading-relaxed text-paper/75">
                Last Seen Well is free. The current build is for Linux; a Windows build is not available yet.
              </p>
              <DownloadButton className="mt-9" />
              <dl className="mt-10 grid grid-cols-2 gap-6 text-sm sm:grid-cols-3">
                <div><dt className="text-paper/55">Platform</dt><dd className="mt-1 font-bold">Linux x86-64</dd></div>
                <div><dt className="text-paper/55">Download</dt><dd className="mt-1 font-bold">4.7 GB, 3 parts</dd></div>
                <div><dt className="text-paper/55">Tested on</dt><dd className="mt-1 font-bold">RTX 3070 Ti, 32 GB RAM</dd></div>
              </dl>
              <ol className="mt-12 grid gap-4 text-paper/80">
                <li><span className="mr-3 font-serif text-xl italic text-ember">1</span>Download all three parts into one folder.</li>
                <li>
                  <span className="mr-3 font-serif text-xl italic text-ember">2</span>Open a terminal in that folder and run{" "}
                  <code className="rounded-[2px] bg-paper/10 px-1.5 py-0.5 text-[0.92em] [overflow-wrap:anywhere]">cat LastSeenWell-Linux.tar.zst.part* | tar --zstd -xf -</code>
                </li>
                <li>
                  <span className="mr-3 font-serif text-xl italic text-ember">3</span>Start the game with{" "}
                  <code className="rounded-[2px] bg-paper/10 px-1.5 py-0.5 text-[0.92em]">./LastSeenWell/LastSeenWell.sh</code>
                  . It needs a GPU with Vulkan drivers.
                </li>
              </ol>
            </div>
            <div className="grid content-start gap-14">
              <div>
                <h3 className="font-serif text-3xl italic">Controls</h3>
                <table className="mt-6 w-full text-left text-[13px] sm:text-sm [&_td]:pr-3 [&_th]:pr-3 [&_th]:align-bottom">
                  <thead className="text-paper/55">
                    <tr><th className="pb-3 font-normal">Action</th><th className="pb-3 font-normal">Keyboard and mouse</th><th className="pb-3 font-normal">Gamepad</th></tr>
                  </thead>
                  <tbody>
                    {controls.map(([a, k, g]) => (
                      <tr key={a} className="even:bg-paper/[0.04]">
                        <td className="py-2.5 pl-2 font-bold">{a}</td>
                        <td className="py-2.5">{k}</td>
                        <td className="py-2.5 text-paper/75">{g}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
                <p className="mt-4 text-sm text-paper/60">Typing scenes advance on any key: you never write the words yourself.</p>
              </div>
              <div className="rounded-[2px] border border-ember/40 p-6">
                <h3 className="font-bold">Content note</h3>
                <p className="mt-2 leading-relaxed text-paper/75">
                  This game deals with a parent’s stroke and death, grief, medical emergencies, a fatal road crash, dementia, debt and violence.
                </p>
              </div>
            </div>
          </div>
        </section>

        {/* The course project behind the game. */}
        <section id="project" className="scroll-mt-16 border-t border-paper/10 bg-ink-2 py-28 md:py-36">
          <div className={`${wrap} grid gap-16 lg:grid-cols-[minmax(0,5fr)_minmax(0,6fr)] lg:gap-24`}>
            <div>
              <h2 className="font-display text-[clamp(3rem,6vw,5.5rem)] uppercase leading-[0.9]">The project</h2>
              <p className="mt-6 max-w-[46ch] text-lg leading-relaxed text-paper/75">
                Last Seen Well is Ainsley Woo’s final project for 02.180DH Worldbuilding at SUTD, Summer 2026. It is speculative design: a near future close
                enough to argue with.
              </p>
              <figure className="mt-12">
                <FuturesCone />
                <figcaption className="mt-4 text-sm text-paper/60">The futures cone (Voros; Dunne &amp; Raby), with the game’s world marked.</figcaption>
              </figure>
            </div>
            <div>
              <h3 className="font-serif text-3xl italic">Course lenses</h3>
              <ul className="mt-8 grid gap-x-10 gap-y-8 sm:grid-cols-2">
                {lenses.map(([t, who, d]) => (
                  <li key={t} className="reveal border-t border-paper/15 pt-4">
                    <p className="font-bold">
                      {t} <span className="font-normal text-paper/55">({who})</span>
                    </p>
                    <p className="mt-2 text-sm leading-relaxed text-paper/70">{d}</p>
                  </li>
                ))}
              </ul>
              <p className="mt-14 text-sm leading-relaxed text-paper/60">
                Design, writing and build by Ainsley Woo. Made in Unreal Engine 5.8 with MetaHumans. Some voice lines are AI-generated.
              </p>
            </div>
          </div>
        </section>
      </main>

      <footer className={`${wrap} flex flex-col gap-8 py-12 text-sm text-paper/60 md:flex-row md:items-center md:justify-between`}>
        <div className="flex items-center gap-6">
          <Image src="/sutd.svg" alt="Singapore University of Technology and Design" width={120} height={36} className="h-9 w-auto" />
          <p>Ainsley Woo, 02.180DH Worldbuilding, Summer 2026</p>
        </div>
        <a href="#top" className="inline-flex items-center gap-2 hover:text-paper">
          Back to top <ArrowUp size={16} />
        </a>
      </footer>
    </>
  );
}

/** The poster's futures cone: Last Seen Well's Jacinto sits in the dashed zone above the probable cone. */
function FuturesCone() {
  const label = "fill-paper/75 font-sans text-[7.6px] font-bold tracking-[0.14em]";
  return (
    <svg viewBox="0 0 420 160" className="w-full overflow-visible" role="img" aria-label="Futures cone placing Last Seen Well above the probable future">
      <g fill="none" strokeLinecap="round">
        <path d="M6 70 L330 12 A28 58 0 0 1 330 128 Z" stroke="rgb(237 235 231 / .28)" strokeWidth=".8" />
        <path d="M6 70 L330 34 A17 36 0 0 1 330 106 Z" stroke="rgb(237 235 231 / .48)" strokeWidth=".8" />
        <path d="M6 70 L330 56 A7 14 0 0 1 330 84 Z" stroke="rgb(237 235 231 / .75)" strokeWidth=".9" />
        <ellipse cx="262" cy="42" rx="52" ry="13" fill="rgb(255 154 60 / .1)" stroke="#ff9a3c" strokeWidth=".9" strokeDasharray="3 2.5" transform="rotate(-6 262 42)" />
        <circle cx="262" cy="42" r="3.8" fill="#ff9a3c" stroke="none" />
        <circle cx="262" cy="42" r="7.5" stroke="#ff9a3c" strokeWidth=".7" opacity=".6" />
        <path d="M6 146 L404 146" stroke="rgb(237 235 231 / .3)" strokeWidth=".7" />
      </g>
      <circle cx="6" cy="70" r="2.4" fill="#edebe7" />
      <path d="M406 146 l-5 -2.5 v5 z" fill="rgb(237 235 231 / .5)" />
      <text className={label} x="362" y="24">POSSIBLE</text>
      <text className={label} x="362" y="46">PLAUSIBLE</text>
      <text className={label} x="362" y="73">PROBABLE</text>
      <text className="fill-paper font-serif text-[19px] italic" x="206" y="21" textAnchor="end">Last Seen Well</text>
      <text className={label} x="206" y="33" textAnchor="end">JACINTO, 2040s</text>
      <text className={label} x="6" y="158">NOW</text>
      <text className={label} x="406" y="158" textAnchor="end">2040s</text>
    </svg>
  );
}
