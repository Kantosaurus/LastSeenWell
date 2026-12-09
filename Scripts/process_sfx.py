"""Licensed Envato sounds -> RawAudio/<slot>.wav at 48 kHz, levelled to design/gdd/audio.md's delivery targets.
    python3 -I Scripts/process_sfx.py <unzipped downloads, one folder per slot> RawAudio
Sources and item links: docs/third-party-assets.md (Sound effects)."""
import glob, re, subprocess, sys, numpy as np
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

# room tones: stereo beds at -30 LUFS (audio.md: -32 to -28), peaks well under -6 dBTP
for slot, secs in [("amb_room", 60), ("amb_kitchen", 31), ("amb_office", 60), ("amb_street", 60), ("amb_street_night", 60), ("amb_bath", 60)]:
    x, s = loop(load(slot, 2), secs)
    x *= 10 ** ((-30 - lufs(x)) / 20)
    write(slot, x); print(f"{slot}: {secs}s loop from {s}s, peak {20*np.log10(np.abs(x).max()):.1f} dB")

# one-shots (audio.md: SFX peaks -12..-6, phone -24..-18, interface <= -24)
S = {}
S["sfx_kettle"] = peak(fade(join([cut(load("sfx_kettle", 1), 0, 5), cut(load("sfx_kettle", 1), 30, 36), cut(load("sfx_kettle", 1), 68, 74)]), 0.01, 0.5), -10)  # on, the boil, settle and click off: 14 s
S["sfx_pour"] = peak(fade(cut(load("sfx_pour", 1), 1.0, 4.6), 0.05, 0.4), -12)
S["sfx_bath_fill"] = peak(fade(cut(load("sfx_bath_fill", 1), 20, 32), 0.3, 2.0), -10)
S["sfx_step"] = peak(fade(load("sfx_step", 1), 0.002, 0.05), -12)
S["sfx_thud"] = peak(fade(cut(load("sfx_thud", 1), 0.2, 0.9), 0.002, 0.1), -7)      # the stamp, Approve all
S["sfx_phone_drop"] = peak(fade(load("sfx_phone_drop", 1), 0.001, 0.05), -6)        # the loudest thing at 21:52
S["sfx_use"] = peak(fade(load("sfx_use", 1), 0.002, 0.08), -16)
S["sfx_give_bag"] = peak(fade(cut(load("sfx_give_bag", 1), 0, 2.0), 0.01, 0.4), -14)
S["sfx_feed"] = peak(fade(load("sfx_feed", 1), 0.005, 0.15), -14)
S["sfx_send"] = peak(fade(cut(load("sfx_send", 1), 0, 0.8), 0.002, 0.1), -20)
S["sfx_tick"] = peak(fade(load("sfx_tick", 1), 0.001, 0.02), -21)
S["sfx_buzz"] = peak(fade(cut(load("sfx_buzz", 1), 6.9, 7.9), 0.01, 0.1), -22)
for k, v in S.items():
    write(k, v); print(f"{k}: {len(v)/SR:.2f}s")
