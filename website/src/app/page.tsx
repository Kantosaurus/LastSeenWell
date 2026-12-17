import { Fragment } from "react";

import rhea from "@/assets/rhea.jpg";
import playDesk from "@/assets/play_desk.jpg";
import playFlagged from "@/assets/play_flagged.jpg";
import playBatch from "@/assets/play_batch.jpg";
// Scenes behind each beat in How it plays; the Leo and Vance stills are cut above their burned-in subtitles.
import julian from "@/assets/julian.jpg";
import stillLeo from "@/assets/still_leo.jpg";
import stillVance from "@/assets/still_vance.jpg";
// The Aegis still on the links to the other pages, also cut above its subtitle.
import stillAegis from "@/assets/still_aegis.jpg";
// Behind the Play it card.
import phoneOnFloor from "@/assets/screens/02.jpg";
// The trailer's title card (Saved/Trailer/clips/credits_04), its poster until it plays.
import trailerStill from "@/assets/trailer.jpg";

import { PlayIt } from "./builds";
import { HashScroll } from "./hash-scroll";
import { Hero } from "./hero";
import { Links, type MorePage } from "./links";
import { Plays, type Play } from "./plays";
import { Screens } from "./screens";
import { Story } from "./story";
import { itemTitle, subTitle, wrap } from "./site";

/** Install steps' file names and commands, in the Install tab. */
const code = "rounded-[2px] bg-paper/10 px-1.5 py-0.5 text-[0.92em] [overflow-wrap:anywhere]";
const stepN = "mr-3 font-serif text-xl italic text-ember";

const plays: Play[] = [
  {
    img: playDesk,
    alt: "The night-shift review screen: a clip of a wife laughing beside her husband's interview, with Consistent and Inconsistent stamps",
    title: "Night shift: Checking the copies",
    body: [
      "As Julian, an Echo working the night shift, you compare each copy against what their families remember. A wife laughs, but her husband insists she never laughed. Every disagreement becomes another mark against the Echo.",
    ],
    still: julian,
    stillPos: "50% 22%",
  },
  {
    img: playFlagged,
    alt: "Julian in Leo's flat as his licence notice arrives: flagged, pending review, Fidelity 28",
    title: "Julian is running out of time",
    body: [
      "Julian scores just 28. Leo, his husband, remembers him as someone who hated the rain, but Julian loves the sound of it. He remembers things Leo doesn’t, and forgets things Leo swears happened. To the company, these aren’t signs of a life of his own. They’re errors.",
      "If his score stays at 30 or below, the company will cut off the fluid keeping him alive.",
    ],
    still: stillLeo,
    stillPos: "50% 40%",
  },
  {
    img: playBatch,
    alt: "Vance's Wednesday batch: forty rows of Echoes with their Fidelity scores and an Approve all (40) button",
    title: "Morning: Approving the batch",
    body: [
      "By morning, your stamps are rows in Vance’s batch: memory purges, rollbacks and flags to confirm. Playing as Vance, you can open each row or approve all forty at once.",
      "Julian is one of them. Somewhere, Leo is still waiting for him to come home.",
    ],
    still: stillVance,
    stillPos: "40% 50%",
  },
];

const alsoInGame = [
  ["Choices cross over", "What one character does changes the next chapter of another: who is on shift, what gets said, which doors are open."],
  ["No meters on screen", "Nothing is shown as a number or a bar. You see the results in the rooms: a second mug, a calendar page torn off."],
  ["The unsent reply", "Every night at 22:00, Rhea types a reply under her mother’s last message, then holds backspace."],
  ["Five endings", "None of them is named or ranked. Each one comes from what the three of them did over the month."],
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

// Windows: DirectX 12 only (no Vulkan), checked by self-play on Windows 11; sizes in GiB, shown as GB like the downloads.
const specs = [
  ["OS", "64-bit Linux, or 64-bit Windows 10 or 11"],
  ["Graphics", "Linux: a recent GPU with Vulkan drivers, tested on an NVIDIA RTX 3070 Ti. Windows: a DirectX 12 GPU with Shader Model 6, tested on an RTX 4050 Laptop GPU."],
  ["Memory", "Tested with 32 GB RAM"],
  ["Disk space", "About 5.5 GB installed on Linux, 5.4 GB on Windows. Unpacking needs twice the download free on Linux and three times on Windows (the parts and the joined zip sit beside the game); delete them afterwards."],
];

/** The two other pages, linked from the home page so they're reachable on mobile too (the nav hides them there). */
const morePages: MorePage[] = [
  { href: "/world/", img: rhea, pos: "50% 22%", title: "Characters & world", text: "Rhea, Julian and Vance, the people around them, and the rules Jacinto runs on." },
  { href: "/project/", img: stillAegis, pos: "50% 35%", title: "The project", text: "The SUTD Worldbuilding project behind the game: speculative design, the futures cone and six course lenses." },
];

/** One card in Play it: its heading (and a note) on the left, the content on the right from 768px. */
function Panel({ title, note, children }: { title: string; note?: string; children: React.ReactNode }) {
  return (
    <div className="grid gap-8 p-6 md:grid-cols-[minmax(0,1fr)_minmax(0,2fr)] md:gap-12 md:p-12">
      <div>
        <h3 className={subTitle}>{title}</h3>
        {note && <p className="mt-4 max-w-[30ch] text-sm leading-relaxed text-paper/60">{note}</p>}
      </div>
      <div className="min-w-0">{children}</div>
    </div>
  );
}

export default function Home() {
  return (
    <>
      <Hero cards={plays.slice(0, 2)} />

      {/* The trailer from the game's own recorded play (Saved/Trailer/trailer.mp4, re-encoded for the web). It plays on
          its own, so browsers require it muted; the native controls unmute it. Its lines are burned in, so it needs no
          captions track. From 768px it fills the screen edge to edge, cropped to cover (a screen there is near 16:9).
          Below, it runs full width at its own 16:9: covering a tall phone screen would cut off the sides and the
          subtitles, and letterboxing it there leaves mostly black. The native fullscreen button is there for phones. */}
      <section id="trailer" aria-labelledby="trailer-h" className="bg-black md:h-[100dvh]">
        <h2 id="trailer-h" className="sr-only">Trailer</h2>
        <video
          src="/trailer.mp4"
          poster={trailerStill.src}
          controls
          autoPlay
          muted
          loop
          playsInline
          className="block aspect-video w-full object-cover md:aspect-auto md:h-full"
        />
      </section>

      <Screens />

      <Story />

      {/* How it plays: a pinned stage that steps through the three beats (plays.tsx), then the rest of what's in the game. */}
      <section id="play" aria-labelledby="play-h" className="bg-ink-2 pb-28 md:pb-36">
        <Plays plays={plays} />
        <div className={`${wrap} pt-28 md:pt-36`}>
          <h3 className={subTitle}>Also in the game</h3>
          <ul className="mt-8 grid gap-x-16 gap-y-10 md:grid-cols-2">
            {alsoInGame.map(([t, d]) => (
              <li key={t} className="reveal border-t border-paper/15 pt-5">
                <p className={itemTitle}>{t}</p>
                <p className="mt-2 max-w-[52ch] text-paper/70">{d}</p>
              </li>
            ))}
          </ul>
        </div>
      </section>

      {/* The other two pages as large links, so they're reachable on phones too (the nav hides them there). */}
      <Links pages={morePages} />


      {/* Download: each platform's newest build (builds.tsx reads them from GitHub Releases), how to run it, specs and
          controls behind tabs, and the content note up front. */}
      <PlayIt
        note={
          <p>
            <strong className="font-bold text-paper/80">Content note:</strong> this game deals with a parent’s stroke and death, grief,
            medical emergencies, a fatal road crash, dementia, debt and violence.
          </p>
        }
        backdrop={phoneOnFloor}
        tabs={[
          {
            id: "install",
            label: "Install",
            panel: (
              <Panel title="Install" note="GitHub caps a file at 2 GB, so each build comes in parts you join first.">
                <h4 className="mb-3 font-bold text-paper">Linux</h4>
                <ol className="grid gap-4 text-[15px] text-paper/80">
                  <li><span className={stepN}>1</span>Download every <code className={code}>LastSeenWell-Linux.tar.zst.part…</code> file into one folder.</li>
                  <li>
                    <span className={stepN}>2</span>Open a terminal in that folder and run{" "}
                    <code className={code}>cat LastSeenWell-Linux.tar.zst.part* | tar --zstd -xf -</code>
                  </li>
                  <li>
                    <span className={stepN}>3</span>Start the game with <code className={code}>./LastSeenWell/LastSeenWell.sh</code>.
                  </li>
                </ol>
                {/* The layout the Windows release follows (agreed with the build session): a Zip64 of LastSeenWell/ in
                    1900 MiB binary parts named LastSeenWell-Windows.zip.001, .002, … (7-Zip's -v1900m volumes). */}
                <h4 className="mt-8 mb-3 font-bold text-paper">Windows</h4>
                <ol className="grid gap-4 text-[15px] text-paper/80">
                  <li><span className={stepN}>1</span>Download every <code className={code}>LastSeenWell-Windows.zip.0…</code> file into one folder.</li>
                  <li>
                    <span className={stepN}>2</span>Open Command Prompt in that folder and run{" "}
                    <code className={code}>copy /b LastSeenWell-Windows.zip.0* LastSeenWell.zip</code>, or open the{" "}
                    <code className={code}>.001</code> file with 7-Zip.
                  </li>
                  <li>
                    <span className={stepN}>3</span>Extract <code className={code}>LastSeenWell.zip</code> and start{" "}
                    <code className={code}>LastSeenWell\LastSeenWell.exe</code>.
                  </li>
                </ol>
                <p className="mt-4 text-sm leading-relaxed text-paper/60">
                  On first start the game may ask permission to install the Visual C++ runtime it ships with. The game isn’t signed, so Windows SmartScreen may warn you:
                  choose More info, then Run anyway.
                </p>
              </Panel>
            ),
          },
          {
            id: "requirements",
            label: "Requirements",
            panel: (
              <Panel title="System requirements" note="Minimum specs haven’t been measured yet.">
                <dl className="grid grid-cols-[6.5rem_minmax(0,1fr)] gap-x-4 gap-y-3 text-sm">
                  {specs.map(([k, v]) => (
                    <Fragment key={k}>
                      <dt className="text-paper/60">{k}</dt>
                      <dd>{v}</dd>
                    </Fragment>
                  ))}
                </dl>
              </Panel>
            ),
          },
          {
            id: "controls",
            label: "Controls",
            panel: (
              <Panel title="Controls" note="Typing scenes advance on any key: you never write the words yourself.">
                <table className="w-full text-left text-[13px] sm:text-sm [&_td]:pr-3 [&_th]:pr-3 [&_th]:align-bottom">
                  <thead className="text-paper/60">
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
              </Panel>
            ),
          },
        ]}
      />

      {/* Last, so it runs after the pins above have added their length. */}
      <HashScroll />
    </>
  );
}
