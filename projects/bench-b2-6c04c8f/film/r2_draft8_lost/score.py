# Driftwood "Sundial" score: offline synth (mgaudio) + CC0 VCSL samples (kalimba, glock). No voice, no paid APIs.
# Clock: 100 BPM (beat 0.6 s = 18 f at 30 fps). Times below are film seconds (cues from PLAN.md / render events).
import sys
import numpy as np
sys.path.insert(0, r'C:/xampp/htdocs/YEAR 4/CLAUDE MOTION DESIGN/resources/mg-styles-15/lib/audio')
import mgaudio as mg
from mgaudio import sfx, synth, fm, samples, core
from mgaudio.core import Sound, SR

OUT = r'C:/xampp/htdocs/YEAR 4/CLAUDE MOTION DESIGN/projects/bench-b2-6c04c8f/film/audio/'
DUR = 15.0
mg.reset_rng(7)
R = np.random.default_rng(7)


def clink(f0=2350.0, vel=1.0, seed=0, dur=0.55):
    """Ice on glass: a 1.5 ms noise tick + four inharmonic partials with fast, staggered decays."""
    r = np.random.default_rng(seed)
    n = int(dur * SR); t = np.arange(n) / SR
    y = np.zeros(n)
    for k, (ratio, g, t60) in enumerate([(1.0, 1.0, 0.30), (2.31, 0.55, 0.18), (3.97, 0.32, 0.10), (6.1, 0.18, 0.06)]):
        f = f0 * ratio * (1 + 0.004 * r.standard_normal())
        y += g * np.sin(2 * np.pi * f * t + r.random() * 6.28) * np.exp(-6.9 * t / t60)
    tick = r.standard_normal(int(0.0015 * SR)) * np.hanning(int(0.0015 * SR))
    y[:len(tick)] += 0.9 * tick
    y *= vel / np.max(np.abs(y))
    return Sound(core.pan_mono(y.astype(np.float32), (r.random() - 0.5) * 0.4))


def surf(dur, seed=1):
    """Soft surf bed: pink noise, low-passed, with two slow swells (waves)."""
    n = int(dur * SR); t = np.arange(n) / SR
    a = core.pink(n, seed=seed); b = core.pink(n, seed=seed + 1)
    from scipy.signal import butter, sosfilt
    sos = butter(2, 900, 'low', fs=SR, output='sos')
    a, b = sosfilt(sos, a), sosfilt(sos, b)
    sw = 0.55 + 0.45 * np.clip(np.sin(2 * np.pi * t / 5.3 - 1.2), 0, 1) ** 1.5
    y = np.stack([a * sw, b * np.roll(sw, int(0.4 * SR))])
    return Sound((y / np.max(np.abs(y))).astype(np.float32))   # normalised: the raw pink bed sat near -70 dBFS


def shimmer(dur, seed=3):
    """Heat: a band of high noise with a slow beating AM (cicada-like shimmer)."""
    n = int(dur * SR); t = np.arange(n) / SR
    from scipy.signal import butter, sosfilt
    sos = butter(2, [4200, 7600], 'band', fs=SR, output='sos')
    y = sosfilt(sos, core.white(n, seed=seed))
    am = 0.6 + 0.4 * np.sin(2 * np.pi * 23 * t) * np.sin(2 * np.pi * 0.7 * t)
    return Sound(core.to_stereo((y * am).astype(np.float32)))


def pour(dur=1.0, seed=5):
    """Water into a glass: band noise with a fast irregular gurgle, pitch rising as it fills."""
    n = int(dur * SR); t = np.arange(n) / SR
    from scipy.signal import butter, sosfilt
    y = np.zeros(n)
    noise = core.white(n, seed=seed)
    for i, (lo, hi) in enumerate([(500, 1400), (900, 2600)]):
        sos = butter(2, [lo, hi], 'band', fs=SR, output='sos'); y += sosfilt(sos, noise) * (0.8 if i == 0 else 0.5)
    r = np.random.default_rng(seed); g = np.zeros(n)
    for k in range(60):
        c = int(r.random() * n); w = int((0.01 + 0.02 * r.random()) * SR); g[c:c + w] += np.hanning(len(g[c:c + w]))
    env = np.clip(t / 0.04, 0, 1) * np.clip((dur - t) / 0.25, 0, 1)
    return Sound(core.to_stereo((y * (0.55 + 0.6 * g) * env).astype(np.float32)))


m = mg.Mix(DUR, bpm=100)
kal = samples.inst('kalimba')
glk = samples.inst('glock')

# --- world: surf the whole film; pulled down in the breath, tail to silence
bed = m.track('surf', level=-27, group='world')   # own group: mgaudio tracks default to 'music'
bed.add(surf(DUR + 0.5), 0.0)
bed.automate('gain', [(0, 0), (2.6, 0), (3.2, -6), (7.6, -6), (8.1, -26), (8.95, -26), (9.4, -8), (10.2, -10), (12.0, -6), (14.0, -9), (15.0, -22)])

# --- hook: three cubes into the bottle (the signature clink), cap threads on
hits = m.track('ice', level=-9, group='sfx')
for i, (t, f0, v) in enumerate([(0.31, 2350, 1.0), (0.46, 2620, 0.7), (0.61, 2180, 0.55)]):
    hits.add(clink(f0, v, seed=i, dur=0.5), t)
wood = m.track('wood', level=-20, group='sfx')
for t in (1.02, 1.14, 1.27, 1.36):
    wood.add(sfx.click('wood'), t)
wood.add(sfx.tick('wood'), 1.47)

# --- music: kalimba ostinato (D major pentatonic) from the first morning, brightening to noon, thinning by dusk
mus = m.track('kalimba', level=-17, sends={'hall': -14}, group='music')
pat = ['D4', 'A4', 'F#4', 'B4', 'E5', 'A4', 'F#4', 'D5']
t = 1.8
i = 0
while t < 7.5:
    step = 0.3 if t < 5.6 else 0.6
    v = 0.55 + 0.25 * min(1, (t - 1.8) / 3) - (0.25 if t > 5.6 else 0)
    mus.add(kal.play(pat[i % len(pat)], vel=v), t)
    t += step; i += 1
last = m.track('last', level=-20); last.add(kal.play('D4', vel=0.45), 7.6); last.automate('gain', [(7.6, 0), (7.9, -6), (8.15, -60)])   # the day's last note lands on the cut to night (dry)
pad = m.track('pad', level=-26, sends={'hall': -10}, group='music')
pad.add(synth.pad(['D3', 'A3', 'E4', 'F#4'], 3.4, 0.6, 'air'), 1.6)
pad.add(synth.pad(['D3', 'A3', 'E4', 'G#4'], 2.8, 0.55, 'warm'), 4.6)   # the raised 4th: heat, slightly sour
pad.add(synth.pad(['B2', 'F#3', 'D4', 'A4'], 2.0, 0.5, 'dark'), 7.0)
heat = m.track('heat', level=-33, group='world')
heat.add(shimmer(4.4), 2.8)
heat.automate('gain', [(2.8, -30), (4.6, -4), (5.4, 0), (6.0, -6), (6.8, -40)])
m.sfx(sfx.downlifter(0.6, 'A2'), 7.0, gain=-12, send=None)   # lands on the cut to night, gone before the breath

# --- breath 8.2-9.0: music out, surf only

# --- dawn and the pour
m.sfx(sfx.riser(1.2, 'noise'), 10.22, gain=-16)
m.sfx(glk.play('A6', vel=0.35), 9.02, gain=-10, send=None)                   # first light (cut to dawn)
m.sfx(sfx.swish(0.3), 11.58, gain=-14)                             # the bottle swings back (cut to end)                 # sync = end = the first clink
for t in (9.27, 9.35, 9.43):
    wood.add(sfx.click('wood'), t)
m.sfx(sfx.stamp('wood'), 9.88, gain=-14)                       # the cap lands on the plank
wood.add(sfx.tick('wood'), 10.0)                                 # ...and bounces once
m.sfx(sfx.whoosh(0.6, 'air', direction=1), 9.74, gain=-12)       # the bottle's arc
p = pour(1.0); m.track('pour', level=-19, group='sfx').add(p, 10.37)   # water meets the glass with the first clink
for i, (t, f0, v) in enumerate([(10.38, 2280, 1.0), (10.53, 2560, 0.85), (10.68, 2120, 0.75)]):
    hits.add(clink(f0, v, seed=10 + i, dur=0.6), t)
chord = m.track('chord', level=-14, sends={'hall': -8}, group='music')
for n_, v in (('D4', 0.8), ('A4', 0.7), ('E5', 0.6), ('F#5', 0.55)):
    chord.add(kal.play(n_, vel=v), 10.38)
chord.add(glk.play('A6', vel=0.5), 10.39)
chord.add(synth.pad(['D3', 'A3', 'E4', 'F#4', 'A4'], 3.6, 0.6, 'glass'), 10.38)
m.sfx(sfx.shimmer_hit('E6'), 10.39, gain=-18)

# --- end card: the bottle lands, one soft clink as the name lands, a glock note rings into silence
m.sfx(sfx.stamp('wood'), 12.0, gain=-15)
hits.add(clink(2350, 0.5, seed=21, dur=0.5), 12.5)
ring = m.track('ring', level=-16, sends={'hall': -9}, group='music')
ring.add(glk.play('D6', vel=0.45), 12.52)
ring.add(kal.play('A4', vel=0.4), 13.12)
m.group('music').automate('gain', [(0, 0), (7.6, 0), (8.15, -60), (9.0, -60), (9.8, -8), (10.25, -14), (10.37, -14), (10.38, 0), (13.6, 0), (15.0, -18)])

res = m.export(OUT + 'mix.wav', lufs=-14, tp=-4.0, for_aac=True, spectrogram=OUT + 'spec.png')
print(res if not isinstance(res, dict) else {k: res[k] for k in list(res)[:12]})
