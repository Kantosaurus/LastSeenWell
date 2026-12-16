"use client";

import { useEffect, useState, type ReactNode } from "react";
import type { StaticImageData } from "next/image";
import { DownloadSimple, GithubLogo, LinuxLogo, WindowsLogo } from "@phosphor-icons/react";

import { Download, type DownloadTab } from "./download";
import { REPO, btn } from "./site";

/* The builds live in GitHub Releases. Each platform's build is the newest release with assets named
   LastSeenWell-<Platform>… (Linux: Scripts/ue.sh release; Windows: LastSeenWell-Windows.zip.001, .002, …), so publishing a
   release is all it takes: the page asks GitHub's API on load and links each button to its release, with the size and
   part count read from the assets. Until that answer comes, or if it never does (no JS, rate limit, offline), the
   fallbacks stand: v1.0.0 for Linux, and Windows "coming soon". */
type Build = { url: string; bytes: number; parts: number; date: string };
type Platform = "Linux" | "Windows";

const FALLBACK: Record<Platform, Build | null> = {
  Linux: { url: `${REPO}/releases/tag/v1.0.0`, bytes: 5066535700, parts: 3, date: "2026-12-09T07:35:54Z" },
  Windows: null,
};
const API = "https://api.github.com/repos/Kantosaurus/LastSeenWell/releases?per_page=30";

type Release = { draft: boolean; prerelease: boolean; html_url: string; published_at: string; assets: { name: string; size: number }[] };

function useBuilds() {
  const [builds, setBuilds] = useState(FALLBACK);
  useEffect(() => {
    const ctl = new AbortController();
    fetch(API, { signal: ctl.signal })
      .then((r) => (r.ok ? (r.json() as Promise<Release[]>) : []))
      .then((list) => {
        // The API lists the newest release first; the first one carrying a platform's assets is its build.
        const found = { ...FALLBACK };
        for (const p of Object.keys(FALLBACK) as Platform[]) {
          for (const r of list) {
            const files = r.assets.filter((a) => a.name.startsWith(`LastSeenWell-${p}`));
            if (r.draft || r.prerelease || !files.length) continue;
            found[p] = { url: r.html_url, bytes: files.reduce((s, a) => s + a.size, 0), parts: files.length, date: r.published_at };
            break;
          }
        }
        setBuilds(found);
      })
      .catch(() => {});
    return () => ctl.abort();
  }, []);
  return builds;
}

// GitHub's sizes are bytes; shown in GiB as "GB", as file managers show them (4.7 GB for v1.0.0's three parts).
const size = (b: Build) => `${(b.bytes / 2 ** 30).toFixed(1)} GB${b.parts > 1 ? ` in ${b.parts} parts` : ""}`;
const day = (iso: string) => new Date(iso).toLocaleDateString("en-GB", { day: "numeric", month: "long", year: "numeric" });

const ICON = { Linux: LinuxLogo, Windows: WindowsLogo };

function Button({ platform, build }: { platform: Platform; build: Build | null }) {
  const Icon = ICON[platform];
  if (!build)
    return (
      <span aria-disabled className={`${btn} cursor-not-allowed bg-paper/10 text-paper/60`}>
        <Icon size={20} /> {platform} build coming soon
      </span>
    );
  return (
    <a href={build.url} className={`${btn} bg-ember text-ink hover:brightness-110`}>
      <DownloadSimple size={20} weight="bold" /> Download for {platform}
    </a>
  );
}

/** "Play it" with each platform's newest build: the badge, intro, buttons and facts follow what is released. */
export function PlayIt({ note, backdrop, tabs }: { note: ReactNode; backdrop: StaticImageData; tabs: DownloadTab[] }) {
  const builds = useBuilds();
  const out = (Object.keys(builds) as Platform[]).filter((p) => builds[p]);
  const newest = out.map((p) => builds[p]!).sort((a, b) => b.date.localeCompare(a.date))[0];
  return (
    <Download
      badge={builds.Windows ? `Now on Windows, ${day(builds.Windows.date)}` : `Released ${day(newest.date)}`}
      badgeHref={newest.url}
      intro={
        builds.Windows
          ? "Last Seen Well is free, for Linux and Windows."
          : "Last Seen Well is free. The current build is for Linux; the Windows build is on its way."
      }
      actions={
        <>
          <Button platform="Linux" build={builds.Linux} />
          <Button platform="Windows" build={builds.Windows} />
          <a href={REPO} className={`${btn} bg-paper/10 text-paper hover:bg-paper/15`}>
            <GithubLogo size={20} /> View the source
          </a>
        </>
      }
      note={note}
      facts={(Object.keys(builds) as Platform[]).map((p) => `${p}: ${builds[p] ? size(builds[p]) : "coming soon"}`).concat("64-bit only")}
      backdrop={backdrop}
      tabs={tabs}
    />
  );
}
