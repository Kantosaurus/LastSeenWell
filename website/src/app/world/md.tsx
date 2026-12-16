import { readFileSync } from "node:fs";
import { join } from "node:path";
import { Fragment, type ReactNode } from "react";
import { LinkPreview } from "../link-preview";

/*
  The world page's copy lives in src/content/world/*.md, condensed from the SUTD Worldbuilding notes.
  This reads it at build time and renders the little markdown it uses: ## sections, ### subheads,
  paragraphs, "- " lists, **bold**, *italic* and [links](url). HTML comments (source notes) are dropped.
*/

export type Section = { title: string; id: string; body: string };

export const slug = (s: string) => s.toLowerCase().replace(/[’']/g, "").replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "");

/** A content file: the text before its first ## heading, then one entry per ## section. */
export function load(name: string) {
  const src = readFileSync(join(process.cwd(), "src/content/world", `${name}.md`), "utf8").replace(/<!--[\s\S]*?-->/g, "");
  const [intro, ...rest] = src.split(/^## /m);
  const sections: Section[] = rest.map((r) => {
    const [title, ...body] = r.split("\n");
    return { title: title.trim(), id: slug(title), body: body.join("\n").trim() };
  });
  return { intro: intro.trim(), sections };
}

/** Curly quotes for the notes' straight ones. */
const smart = (s: string) =>
  s.replace(/(^|[\s([—])"/g, "$1“").replace(/"/g, "”").replace(/(^|[\s([—])'/g, "$1‘").replace(/'/g, "’");

const link = "underline decoration-paper/30 underline-offset-4 transition-colors hover:decoration-ember";

export function inline(s: string): ReactNode[] {
  const out: ReactNode[] = [];
  const re = /\*\*(.+?)\*\*|\*(.+?)\*|\[([^\]]+)\]\(([^)\s]+)\)/g;
  let last = 0;
  for (let m; (m = re.exec(s)); last = re.lastIndex) {
    if (m.index > last) out.push(smart(s.slice(last, m.index)));
    const k = m.index;
    if (m[1] !== undefined) out.push(<strong key={k} className="font-semibold text-paper">{inline(m[1])}</strong>);
    else if (m[2] !== undefined) out.push(<em key={k}>{inline(m[2])}</em>);
    else if (m[4].startsWith("http")) out.push(<LinkPreview key={k} url={m[4]} className={link}>{inline(m[3])}</LinkPreview>);
    else out.push(<a key={k} href={m[4]} className={link}>{inline(m[3])}</a>);
  }
  if (last < s.length) out.push(smart(s.slice(last)));
  return out;
}

/** Block-level markdown. Single line breaks inside a paragraph are kept (the readings use them). */
export function Md({ src }: { src: string }) {
  return src
    .trim()
    .split(/\n\s*\n/)
    .map((b, i) => {
      if (b.startsWith("### ")) return <h4 key={i} className="mt-10 text-xl font-semibold text-paper">{inline(b.slice(4))}</h4>;
      if (b.startsWith("- "))
        return (
          <ul key={i} className="mt-5 grid gap-3">
            {b.split(/\n(?=- )/).map((li, j) => (
              <li key={j} className="relative pl-6 before:absolute before:top-[0.8em] before:left-0 before:h-px before:w-3 before:bg-ember">
                {inline(li.slice(2).replace(/\s*\n\s*/g, " "))}
              </li>
            ))}
          </ul>
        );
      return (
        <p key={i} className="mt-5">
          {b.split("\n").map((l, j) => (
            <Fragment key={j}>
              {j > 0 && <br />}
              {inline(l)}
            </Fragment>
          ))}
        </p>
      );
    });
}
