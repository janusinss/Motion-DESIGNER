r"""Driftwood score: mgaudio (CC0 VCSL samples + synthesis), deterministic. Run from the repo root:
.venv\Scripts\python.exe projects/bench-b2-2307953/film/audio/score.py"""
import sys, os
sys.path.insert(0, 'resources/mg-styles-15/lib/audio')
import mgaudio as mg
from mgaudio import recipes, sfx
HERE = os.path.dirname(os.path.abspath(__file__))

m = recipes.ambient(duration=15.0, flavor='glass', key='E', drop=10.0, build=5.4, outro=12.3)
# the night: a held near-silence 8.6-9.4 s (the designed breath), music returns low under dawn two
m.group('music').automate('gain', [(0, -3), (2.0, 0), (8.35, 0), (8.62, -42), (9.36, -42), (9.6, -8), (9.98, 0), (12.3, -1), (14.2, -10), (15, -40)])

# act 1: ice in, one misses, cap screws on, the sun crests
for t, n in ((.50, 'B6'), (.68, 'E7'), (.84, 'G#6')):
    m.sfx(sfx.ding(n, dur=.35), t, gain=-5)
m.sfx(sfx.click('hard'), .62, gain=-4)            # stray clips the rim
m.sfx(sfx.tick('wood'), 1.25, gain=-3)            # lands on stone
m.sfx(sfx.tick('wood'), 1.40, gain=-9)
m.sfx(sfx.click('wood'), 1.82, gain=-2)           # cap seats
for i, t in enumerate((1.95, 2.05, 2.14, 2.22)):  # thread ratchet
    m.sfx(sfx.tick('hi'), t, gain=-10 - i)
m.sfx(sfx.swell(sfx.shimmer_hit('E5'), decay=1.6), 2.0, gain=-4)   # first sun
# act 2: the day burns, the cube melts
m.sfx(sfx.whoosh(.6, 'air', peak=.5), 2.4, gain=-10)
m.sfx(sfx.click('soft'), 2.4, gain=-2)                # cut to the wide day
m.sfx(sfx.whoosh(.5, 'soft', peak=.5), 5.4, gain=-10)
m.sfx(sfx.drip(1.3), 5.4, gain=-2)                    # cut to the cube
for t, p in ((5.85, 1.0), (6.55, .8), (7.05, 1.15)):
    m.sfx(sfx.drip(p), t, gain=-4)
m.sfx(sfx.whoosh(.5, 'soft', peak=.5, direction=-1), 7.4, gain=-11)
m.sfx(sfx.tick('wood'), 7.4, gain=-3)                 # cut to dusk
# act 4: hero - cap winds back, cracks open, cold air, clink on the downbeat
m.sfx(sfx.tick('wood'), 9.40, gain=-2)                # cut to dawn two (cap wind-back)
m.sfx(sfx.whoosh(.45, 'swish', peak=.8), 9.85, gain=-6)
m.sfx(sfx.impact('soft', size=.8), 10.0, gain=-1)
m.sfx(sfx.whoosh(1.4, 'air', peak=.25, direction=0), 10.35, gain=-3)   # cold air spilling
m.sfx(sfx.ding('E7', dur=.6), 10.3, gain=-4)
m.sfx(sfx.ding('B6', dur=.5), 10.45, gain=-8)
# act 5: frost writes the name
m.sfx(sfx.sparkle(.6, density=22, key='E', lo=88, hi=106), 12.35, gain=-7)
m.sfx(sfx.ding('E6', dur=2.2), 12.0, gain=-4)         # cut to the name

out = os.path.join(HERE, 'mix.wav')
m.export(out, for_aac=True, spectrogram=os.path.join(HERE, 'mix.png'))
