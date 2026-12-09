"""Spoken lines → voice clips (design/gdd/voice.md; temporary AI voices, user 2026-11-10).

    python3 Scripts/voice_lines.py list  Scripts/chapters/ch02.py [...]   the voiced lines, with keys
    python3 Scripts/voice_lines.py script Scripts/chapters/ch02.py [...]  JSON for generation (key, role, voice, text)
    python3 Scripts/voice_lines.py fetch results.tsv                      download key<TAB>job<TAB>url clips into
                                                                          RawAudio/Voice/<key>.wav, trimmed, -24 LUFS

A line's key is FNV-1a over "SPEAKER|text" (UTF-8), the same as LSWSound::VoiceKey in C++, so a clip only ever
plays for the exact words it says. Choice replies are spoken by the chapter's POV. Screens, files, phones and
metrics are never voiced (voice.md Rule 1)."""
import contextlib, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chapter_kit

# voice.md Rule 1: people talking in a room. Everything else stays text.
UNVOICED = {"SCREEN", "FILE", "LETTER", "SLIDE", "PANEL", "PORT", "CONSOLE", "READER", "DRY RUN", "AEGIS BIOTECH", "AEGIS",
            "FAREWELL SESSION", "PRF", "PTL", "FMS", "CD", "MYNAS", "ROTA", "BURNERFLICKER", "SELF-MAINTENANCE", "GLASS WALL",
            "DOYLE FILE", "DOYLE", "KIOSK", "ACCESS LOG", "CALENDAR", "BAY 2", "BOARD", "FORM", "PREVIEW", "CARD", "RHEA'S PHONE",
            "SEAL", "SECURITY", "LEAFLET", "HELP POINT", "LICENSEE APP", "LEO'S PHONE", "SIDE DOOR", "DISPENSER", "LABEL", "NOTICE",
            "OVERRIDE", "CHIME", "CRADLE", "AMBULANCE SERVICE", "THE REPLY", "GUARD"}
# the cast: one voice per role (voice.md Rule 5); ids from the Higgsfield voice list (ElevenLabs engine)
CAST = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "voice_cast.json"))) \
    if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), "voice_cast.json")) else {}


def key(speaker, text):
    h = 2166136261
    for b in (speaker.upper() + "|" + text).encode("utf-8"):
        h = ((h ^ b) * 16777619) & 0xFFFFFFFF
    return f"vo_{h:08x}"


def chapters(files):
    got = []
    orig = chapter_kit.Chapter.build
    chapter_kit.Chapter.build = lambda self: (orig(self), got.append(self))[0]
    for f in [f for f in files if "chapters" in f]:
        with contextlib.redirect_stdout(sys.stderr):  # the kit's check report is not data
            exec(compile(open(f).read(), f, "exec"), {"__file__": os.path.abspath(f), "__name__": "__chapter__"})
    chapter_kit.Chapter.build = orig
    return got


def spoken(files):
    seen, out = set(), []
    for ch in chapters(files):
        for b in ch.beats:
            pairs = [(l["speaker"], l["text"]) for l in b.get("lines", [])] if b["kind"] == "Lines" else []
            pairs += [(ch.pov, o["reply"]) for o in b.get("options", []) if o.get("reply")]
            for s, t in pairs:
                k = key(s, t)
                if not s.strip() or s.upper() in UNVOICED or s.upper().startswith("ROW ") or not t.strip() \
                        or (t.strip().startswith("(") and t.strip().endswith(")")) or k in seen:  # no narrator, no stage directions
                    continue
                seen.add(k)
                out.append({"map": ch.map, "role": s.upper(), "text": t, "key": k})
    # the Night Desk's pantry, a hand-built map (Scripts/build_nightdesk.py)
    import re
    nd = os.path.join(os.path.dirname(os.path.abspath(__file__)), "build_nightdesk.py")
    if any(f.endswith("build_nightdesk.py") for f in files):
        for s, t in re.findall(r'line\("([A-Z][A-Z ]+)", "((?:[^"\\]|\\.)+)"', open(nd).read()):
            if key(s, t) not in seen:
                seen.add(key(s, t)); out.append({"map": "NightDesk", "role": s, "text": t, "key": key(s, t)})
    return out


def fetch(tsv):
    """Each generated clip → RawAudio/Voice/<key>.wav: 48 kHz mono, silence trimmed, -24 LUFS, <= -3 dBTP (audio.md Rule 15)."""
    import subprocess, tempfile, urllib.request
    out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "RawAudio", "Voice")
    os.makedirs(out, exist_ok=True)
    n = 0
    for row in open(tsv):
        k, _, url = row.rstrip("\n").split("\t")[:3]
        dst = os.path.join(out, k + ".wav")
        if os.path.exists(dst):
            continue
        with tempfile.NamedTemporaryFile(suffix=".mp3") as t:
            t.write(urllib.request.urlopen(url, timeout=60).read()); t.flush()
            trim = "silenceremove=start_periods=1:start_threshold=-50dB"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", t.name, "-af", f"{trim},areverse,{trim},areverse,loudnorm=I=-24:TP=-3:LRA=11:linear=true,apad=pad_dur=0.05",
                            "-ar", "48000", "-ac", "1", "-c:a", "pcm_s16le", dst], check=True)
        n += 1
    print("fetched", n)


if __name__ == "__main__":
    mode, files = sys.argv[1], sys.argv[2:]
    if mode == "fetch":
        fetch(files[0]); sys.exit(0)
    lines = spoken(files)
    if mode == "list":
        for l in lines:
            print(f'{l["map"]} {l["key"]} {l["role"]:>12}: {l["text"]}')
        roles = {}
        for l in lines:
            roles[l["role"]] = roles.get(l["role"], 0) + 1
        print(len(lines), "lines;", roles)
    else:
        import re  # the spoken prompt drops stage directions such as "(flat)"; the key keeps the full subtitle
        print(json.dumps([dict(l, voice=CAST.get(l["role"]), spoken=re.sub(r"\([^)]*\)\s*", "", l["text"]).strip()) for l in lines], indent=1))
