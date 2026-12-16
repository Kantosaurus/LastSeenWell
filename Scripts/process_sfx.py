"""Licensed Envato sounds -> RawAudio/<slot>.wav at 48 kHz, levelled to design/gdd/audio.md's delivery targets.
    python3 -I Scripts/process_sfx.py <unzipped downloads, one folder per slot> RawAudio
Sources and item links: docs/third-party-assets.md (Sound effects)."""
import glob, os, re, subprocess, sys, numpy as np
SR = 48000
SRC, OUT = sys.argv[1], sys.argv[2]

def load(slot, ch):
    f = glob.glob(f"{SRC}/{slot}/**/*.wav", recursive=True)[0]
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-f", "f32le", "-ac", str(ch), "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, ch).astype(np.float64)

def write(name, x):
    x = np.clip(x, -1, 1).astype(np.float32)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", str(x.shape[1]), "-i", "-", "-c:a", "pcm_s24le", f"{OUT}/{name}.wav"],
                   input=x.tobytes(), check=True)

def lufs(x):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", str(x.shape[1]), "-i", "-", "/tmp/claude-1000/_m.wav"], input=x.astype(np.float32).tobytes(), check=True)
    err = subprocess.run(["ffmpeg", "-hide_banner", "-i", "/tmp/claude-1000/_m.wav", "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", err)[-1])

def cut(x, a, b): return x[int(a * SR):int(b * SR)].copy()
def fade(x, i=0.005, o=0.02):
    n = len(x); fi, fo = max(1, int(i * SR)), max(1, int(o * SR))
    x[:fi] *= np.linspace(0, 1, fi)[:, None]; x[n - fo:] *= np.linspace(1, 0, fo)[:, None]; return x
def peak(x, db): return x * (10 ** (db / 20) / np.abs(x).max())
def join(parts, xf=1.0):
    out = parts[0]; n = int(xf * SR)
    for p in parts[1:]:
        r = np.linspace(0, 1, n)[:, None]
        out = np.concatenate([out[:-n], out[-n:] * (1 - r) + p[:n] * r, p[n:]])
    return out

def steadiest(x, secs):
    """The window of `secs` whose 1 s loudness varies least: no sirens, no doors."""
    hop = SR; db = np.array([20 * np.log10(np.sqrt(np.mean(x[i:i + hop] ** 2)) + 1e-9) for i in range(0, len(x) - hop, hop)])
    w = int(secs); best = min(range(0, max(1, len(db) - w)), key=lambda s: db[s:s + w].max() - db[s:s + w].min())
    return best
def loop(x, secs, xf=3.0):
    """A seamless loop: the tail crossfades into the head (audio.md: seamless, >= 30 s)."""
    s = steadiest(x, secs + xf) if len(x) / SR > secs + xf + 1 else 0
    seg = cut(x, s, s + secs + xf); n = int(xf * SR); L = len(seg) - n
    r = np.linspace(0, 1, n)[:, None]
    out = seg[:L].copy(); out[:n] = seg[:n] * r + seg[L:] * (1 - r)
    return out, s

def has(slot): return os.path.isdir(f"{SRC}/{slot}")  # a run processes only the slots it was given

# room tones: stereo beds at -30 LUFS (audio.md: -32 to -28), peaks well under -6 dBTP
for slot, secs in [("amb_room", 60), ("amb_kitchen", 31), ("amb_office", 60), ("amb_street", 60), ("amb_street_night", 60), ("amb_bath", 60)]:
    if not has(slot):
        continue
    x, s = loop(load(slot, 2), secs)
    x *= 10 ** ((-30 - lufs(x)) / 20)
    write(slot, x); print(f"{slot}: {secs}s loop from {s}s, peak {20*np.log10(np.abs(x).max()):.1f} dB")

# a place's own bed (places.PLACES "sound", over the room tone) and a source's own loop (chapter_kit PRACTICAL: fans,
# tubes, engines, the burners): (slot, loop secs, crossfade secs, LUFS). Sources sit louder than beds: they are heard
# up close and fall off with distance in the engine. Licensed 2026-12-15, docs/third-party-assets.md.
for slot, secs, xf, target in [("amb_ward", 60, 3, -30), ("amb_hawker", 60, 3, -28), ("amb_mall", 60, 3, -30),
                               ("amb_station", 60, 3, -30), ("amb_servers", 60, 3, -31), ("amb_ambulance", 60, 3, -29),
                               ("amb_temple", 60, 3, -32), ("amb_wake", 60, 3, -33), ("amb_crowd", 30, 3, -29),
                               ("amb_fan", 45, 2, -30), ("amb_tube", 1.8, 0.3, -36), ("amb_car", 1.3, 0.3, -24),
                               ("amb_bus", 45, 2, -22), ("amb_train", 40, 2, -22), ("amb_fire", 45, 2, -27),
                               ("amb_tv", 45, 3, -29), ("amb_getai", 60, 3, -24)]:
    if not has(slot):
        continue
    x, s = loop(load(slot, 2), secs, xf)
    x *= 10 ** ((target - lufs(x)) / 20)
    x *= min(1.0, 10 ** (-6 / 20) / np.abs(x).max())  # crackle and rail clatter: the peak, not the LUFS, is the limit
    write(slot, x); print(f"{slot}: {secs}s loop from {s}s at {target} LUFS, peak {20*np.log10(np.abs(x).max()):.1f} dB")

def footfalls(x, n=8, gap=0.28, longest=0.42):
    """Single steps cut from a walking take: the n strongest 10 ms onsets at least `gap` s apart, in time order, each
    from 30 ms before its peak to just before the next step (at most `longest` s)."""
    hop = int(0.01 * SR); e = np.array([np.sqrt(np.mean(x[i:i + hop] ** 2)) for i in range(0, len(x) - hop, hop)])
    picks = []
    for f in np.argsort(e)[::-1]:
        if e[f] < e.max() * 0.15 or len(picks) == n:
            break
        if all(abs(f - g) * 0.01 >= gap for g in picks):
            picks.append(f)
    picks.sort(); out = []
    for k, f in enumerate(picks):
        a = max(0.0, f * 0.01 - 0.03)
        b = min(a + longest, (picks[k + 1] * 0.01 - 0.04) if k + 1 < len(picks) else len(x) / SR)
        out.append(fade(cut(x, a, b), 0.002, 0.06))
    return out

# footsteps per surface (EveningCharacter: sfx_step_<surface>_<k>, the floor's material picks the set; levels are her
# weight on it: carpet swallows a step, shoes on concrete carry)
for surface, db in [("tile", -12), ("hard", -11), ("carpet", -19), ("wood", -13)]:
    if not has(f"step_{surface}"):
        continue
    takes = footfalls(load(f"step_{surface}", 1))
    for k, t in enumerate(takes, 1):
        write(f"sfx_step_{surface}_{k}", peak(t, db))
    print(f"step_{surface}: {len(takes)} steps, {', '.join(f'{len(t)/SR:.2f}' for t in takes)} s")

# one-shots (audio.md: SFX peaks -12..-6, phone -24..-18, interface <= -24)
S = {}
S["sfx_kettle"] = lambda: peak(fade(join([cut(load("sfx_kettle", 1), 0, 5), cut(load("sfx_kettle", 1), 30, 36), cut(load("sfx_kettle", 1), 68, 74)]), 0.01, 0.5), -10)  # on, the boil, settle and click off: 14 s
S["sfx_pour"] = lambda: peak(fade(cut(load("sfx_pour", 1), 1.0, 4.6), 0.05, 0.4), -12)
S["sfx_bath_fill"] = lambda: peak(fade(cut(load("sfx_bath_fill", 1), 20, 32), 0.3, 2.0), -10)
S["sfx_step"] = lambda: peak(fade(load("sfx_step", 1), 0.002, 0.05), -12)
S["sfx_thud"] = lambda: peak(fade(cut(load("sfx_thud", 1), 0.2, 0.9), 0.002, 0.1), -7)      # the stamp, Approve all
S["sfx_phone_drop"] = lambda: peak(fade(load("sfx_phone_drop", 1), 0.001, 0.05), -6)        # the loudest thing at 21:52
S["sfx_use"] = lambda: peak(fade(load("sfx_use", 1), 0.002, 0.08), -16)
S["sfx_give_bag"] = lambda: peak(fade(cut(load("sfx_give_bag", 1), 0, 2.0), 0.01, 0.4), -14)
S["sfx_feed"] = lambda: peak(fade(load("sfx_feed", 1), 0.005, 0.15), -14)
S["sfx_send"] = lambda: peak(fade(cut(load("sfx_send", 1), 0, 0.8), 0.002, 0.1), -20)
S["sfx_tick"] = lambda: peak(fade(load("sfx_tick", 1), 0.001, 0.02), -21)
S["sfx_buzz"] = lambda: peak(fade(cut(load("sfx_buzz", 1), 6.9, 7.9), 0.01, 0.1), -22)
# what her hands touch (chapter_kit.use_sound picks one by verb and material; licensed 2026-12-16 via the Envato MCP)
S["sfx_door"] = lambda: peak(fade(cut(load("sfx_door", 1), 0.05, 1.86), 0.005, 0.3), -11)
S["sfx_paper"] = lambda: peak(fade(cut(load("sfx_paper", 1), 0.0, 1.2), 0.01, 0.3), -15)
S["sfx_sit"] = lambda: peak(fade(load("sfx_sit", 1), 0.01, 0.15), -13)
S["sfx_keyboard"] = lambda: peak(fade(cut(load("sfx_keyboard", 1), 0.0, 0.75), 0.002, 0.1), -17)
S["sfx_mug"] = lambda: peak(fade(cut(load("sfx_mug", 1), 0.05, 1.0), 0.005, 0.2), -14)
S["sfx_card"] = lambda: peak(fade(load("sfx_card", 1), 0.005, 0.1), -15)
S["sfx_bell"] = lambda: peak(fade(load("sfx_bell", 1), 0.001, 0.2), -12)
S["sfx_cloth"] = lambda: peak(fade(load("sfx_cloth", 1), 0.02, 0.15), -16)
S["sfx_keys"] = lambda: peak(fade(load("sfx_keys", 1), 0.01, 0.15), -15)
S["sfx_piano"] = lambda: peak(fade(cut(load("sfx_piano", 1), 0.0, 13.0), 0.005, 0.25), -9)  # the twelve bars: stops on the chord at 12.05 s
S["sfx_switch"] = lambda: peak(fade(cut(load("sfx_switch", 1), 0.0, 0.15), 0.001, 0.03), -16)
for k, f in S.items():
    if has(k):
        v = f(); write(k, v); print(f"{k}: {len(v)/SR:.2f}s")
