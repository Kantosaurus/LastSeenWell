# Last Seen Well

A cinematic, story-driven game set in Jacinto, a 2040s city where people rent digital copies of the dead, called Echoes. Over one month you live three lives: a paramedic holding on to her mother's copy, an Echo fighting to exist, and the architect tasked with erasing them.

Made in Unreal Engine 5.8 for SUTD 02.180DH Worldbuilding.

- **Play it:** [latest release](https://github.com/Kantosaurus/LastSeenWell/releases/latest) (Linux x86-64)
- **Website:** https://lsw.wooainsley.com

## What's in this repo

| Path | What |
|---|---|
| `Source/`, `Config/`, `LastSeenWell.uproject` | The Unreal project's code and settings |
| `Scripts/` | Editor Python and the `ue.sh` helper (build, self-play, package, release) |
| `design/` | Game design docs; `design/gameplan/` is the worldbuilding notes (story, canon, characters, world) |
| `website/` | The site at lsw.wooainsley.com (Next.js static export) |
| `poster/` | The A3 poster: `keyart.html`, rendered by `render.sh` into the final PDF |
| `docs/`, `production/`, `.claude/` | Technical docs, production notes, and the Claude Code studio setup |

`Content/` (about 20 GB of maps, MetaHumans and marketplace assets) is not in the repo: the MetaHuman and Fab licences don't allow redistributing those assets. Packaged builds go to GitHub Releases instead.

## Releasing

```sh
Scripts/ue.sh package            # cook and package into Packages/Shipping/Linux
Scripts/ue.sh release v1.1.0     # split it into parts under GitHub's 2 GiB limit and publish the release
```

Pushes to `main` that change `website/` rebuild the site (`.github/workflows/website.yml`); the server picks up the new image within 5 minutes.
