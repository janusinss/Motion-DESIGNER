# blocking-pass sound: a click on the 100 BPM grid (18 f) + the three planned hits
import sys; sys.path.insert(0, r'C:/xampp/htdocs/YEAR 4/CLAUDE MOTION DESIGN/resources/mg-styles-15/lib/audio')
import mgaudio as mg
from mgaudio import sfx
m = mg.Mix(15.0, bpm=100)
c = m.track('click', level=-24)
for i in range(int(15 / 0.6)): c.add(sfx.click('soft'), i * 0.6)
h = m.track('hits', level=-12)
for t in (0.35, 10.35, 12.0): h.add(sfx.ding('E6', 'bell', 0.8), t)
m.export('C:/xampp/htdocs/YEAR 4/CLAUDE MOTION DESIGN/projects/bench-b2-6c04c8f/film/audio/mix.wav', lufs=-16, tp=-2.5)
