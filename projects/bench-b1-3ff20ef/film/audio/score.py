"""Offline score for bench-b1-3ff20ef (mgaudio, CC0 samples, no API).

150 BPM: beat = 12 f, half-beat = 6 f, bar = 48 f at 30 fps; bar 0 sits on the drop (frame 384 = 12.8 s).
Designed breath 12.0-12.8 s: the music bus is muted (breath_quiet needs < -30 dBFS).
Run from the repo root:  .venv\\Scripts\\python.exe projects/bench-b1-3ff20ef/film/audio/score.py [events.json]
With a render.mjs events.json the removal ticks are placed on the real cut times; without it, on the plan's.
"""
import json
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../..'))
sys.path.insert(0, os.path.join(ROOT, 'resources/mg-styles-15/lib/audio'))
import mgaudio as mg  # noqa: E402
from mgaudio import recipes, sfx  # noqa: E402

FPS = 30
DUR = 20.0
DROP = 384 / FPS          # 12.8
BREATH = (360 / FPS, DROP)  # 12.0-12.8
MARK = 528 / FPS          # 17.6
TURN = 186 / FPS          # 6.2
OUT = os.path.join(os.path.dirname(__file__), 'mix.wav')

# plan cut frames in the narrowing act (overridden by events.json cuts when given)
cuts = [216, 246, 270, 288, 306, 318, 330, 342, 348, 354]
if len(sys.argv) > 1:
    ev = json.load(open(sys.argv[1], encoding='utf-8'))
    ev = ev.get('events', ev) if isinstance(ev, dict) else ev
    cuts = sorted({e['frame'] for e in ev if e.get('type') == 'cut' and TURN * FPS < e['frame'] < 360})

m = recipes.future_bass(duration=DUR, bpm=150, drop=DROP, build=DROP - 4 * 1.6, outro=MARK, gap=True)
print('form: bpm', m.form.bpm, 'drop', m.form.drop, 'build', m.form.build, 'outro', m.form.outro)

# designed breath: nothing from the music bus for 0.8 s before the drop
m.group('music').region('mute', BREATH[0], BREATH[1] - BREATH[0] - 0.004)

# subtraction: the held chord decays to digital silence before the last frame
m.group('music').automate('gain', [(0, 0), (18.4, 0), (19.85, -60)])

# turn: the first removal, on a downbeat
m.sfx(sfx.impact('punch', size=0.6), TURN, gain=-2)
m.sfx(sfx.whoosh(0.5, 'swish', direction=-1), TURN + 0.05, gain=-8)
# removal ticks on the narrowing cuts, quieter as they get faster
for i, f in enumerate(cuts):
    m.sfx(sfx.tick('hi' if i % 2 else 'wood'), f / FPS, gain=-6 - 0.4 * i)
# the pick lands (accent outline) right before the breath
m.sfx(sfx.click('switch'), 354 / FPS, gain=-3)
# drop: the hero
m.sfx(sfx.impact('cinematic', size=1.0), DROP, gain=2)
m.sfx(sfx.sub_drop(), DROP, gain=-2)
m.sfx(sfx.whoosh(0.6, 'heavy', direction=1), DROP + 0.25, gain=-6)
# echo proofs: judged
m.sfx(sfx.transition(0.4, 'swish_pop'), 468 / FPS, gain=-4)
m.sfx(sfx.tick('clock'), 492 / FPS, gain=-6)
m.sfx(sfx.tick('clock'), 510 / FPS, gain=-7)
# the mark lands by cause
m.sfx(sfx.impact('soft', size=0.5), MARK, gain=-1)
m.sfx(sfx.shimmer_hit(m.form.chord_at(MARK)[0] if hasattr(m.form, 'chord_at') else 'D5'), MARK, gain=-5)

res = m.export(OUT, lufs=-14.0, for_aac=True)
print(json.dumps({k: v for k, v in res.items() if k != 'warnings'}, default=str)[:600])
print('warnings:', res.get('warnings'))
