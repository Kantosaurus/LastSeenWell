import type { Metadata } from "next";

import { itemTitle, subTitle, wrap } from "../site";

export const metadata: Metadata = {
  title: "The project",
  description: "Last Seen Well is a speculative-design project for 02.180DH Worldbuilding at SUTD: the futures cone and six course lenses behind the game.",
};

const lenses = [
  ["Aura", "Benjamin", "An Echo is a reproduction of a person. The turn is that the copy starts to gather a history of its own, and Aegis calls that a glitch."],
  ["The rules are the world", "Nardi", "One rule starts the plot: Fidelity 30 or less means no more stabiliser. Move the line and Julian is never flagged."],
  ["Procedural rhetoric", "A Dark Room", "The game argues through play: the stamp, the Approve-all screen, the easy option under pressure. The critique is made of your own choices."],
  ["Calibrated misfit", "Dunne & Raby", "Chatbots trained on the dead, subscriptions and medical-device law already exist. Grown bodies do not, yet."],
  ["The clock as power", "Peters", "Whoever sets the clock holds power. Here the clock is a supply chain: Aegis’s shipment schedule."],
  ["The leaderless network", "Curtis", "One ending releases the Echoes with nobody in charge, and freedom arrives without anyone to make the fluid."],
];

export default function Project() {
  return (
    <section className="pt-36 pb-28 md:pt-44 md:pb-36">
      <div className={`${wrap} grid gap-16 lg:grid-cols-[minmax(0,5fr)_minmax(0,6fr)] lg:gap-24`}>
        <div>
          <h1 className="rise font-display text-[clamp(3.5rem,8vw,7rem)] uppercase leading-[0.88]">The project</h1>
          <p className="mt-6 max-w-[46ch] text-lg leading-relaxed text-paper/75">
            Last Seen Well is Ainsley Woo’s final project for 02.180DH Worldbuilding at SUTD, Summer 2026. It is speculative design: a near future close
            enough to argue with.
          </p>
          <p className="mt-4 max-w-[46ch] text-paper/60">
            The world, the whole story, the ideas behind it and the readings that shaped it are on{" "}
            <a href="/world/#inspiration" className="underline decoration-paper/30 underline-offset-4 hover:decoration-ember">
              the Characters &amp; world page
            </a>
            .
          </p>
          <figure className="mt-12">
            <FuturesCone />
            <figcaption className="mt-4 text-sm text-paper/60">The futures cone (Voros; Dunne &amp; Raby), with the game’s world marked.</figcaption>
          </figure>
        </div>
        <div>
          <h2 className={subTitle}>Course lenses</h2>
          <ul className="mt-8 grid gap-x-10 gap-y-8 sm:grid-cols-2">
            {lenses.map(([t, who, d]) => (
              <li key={t} className="reveal border-t border-paper/15 pt-4">
                <p className={itemTitle}>{t}</p>
                <p className="mt-1.5 text-sm text-paper/60">{who}</p>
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
  );
}

/** The poster's futures cone: Last Seen Well's Jacinto sits in the dashed zone above the probable cone. */
function FuturesCone() {
  const label = "fill-paper/75 font-sans text-[7.6px] font-bold tracking-[0.14em]";
  return (
    <svg viewBox="0 0 420 160" className="w-full overflow-visible" role="img" aria-label="Futures cone placing Last Seen Well above the probable future">
      <g fill="none" strokeLinecap="round">
        <path d="M6 70 L330 12 A28 58 0 0 1 330 128 Z" className="stroke-paper/28" strokeWidth=".8" />
        <path d="M6 70 L330 34 A17 36 0 0 1 330 106 Z" className="stroke-paper/48" strokeWidth=".8" />
        <path d="M6 70 L330 56 A7 14 0 0 1 330 84 Z" className="stroke-paper/75" strokeWidth=".9" />
        <ellipse cx="262" cy="42" rx="52" ry="13" className="fill-ember/10 stroke-ember" strokeWidth=".9" strokeDasharray="3 2.5" transform="rotate(-6 262 42)" />
        <circle cx="262" cy="42" r="3.8" className="fill-ember" stroke="none" />
        <circle cx="262" cy="42" r="7.5" className="stroke-ember" strokeWidth=".7" opacity=".6" />
        <path d="M6 146 L404 146" className="stroke-paper/30" strokeWidth=".7" />
      </g>
      <circle cx="6" cy="70" r="2.4" className="fill-paper" />
      <path d="M406 146 l-5 -2.5 v5 z" className="fill-paper/50" />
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
