# One Cut: Director's Treatment & Production Plan (bench b1, fast-paced hype launch)

## 0. Concept Pitch
| # | Film Kind | One sentence that predicts the screen | Cover-logo | Mute | Specific | Score /15 |
|---|---|---|---|---|---|---|
| Discarded first idea | transformation chain | a prompt is typed, icons of tools fly in and morph into a video player | ✗ | ✓ | ✗ | – |
| A | counter as spine (physical) + scale jump | a wall of 59 real skill names and 13 real looks this repo made is cut faster and faster as it shrinks to 15, 3, 1; in the silence one small frame is left, and on the drop it flies to full frame, playing | ✓ | ✓ | ✓ | 12 |
| B | typographic essay | the prompt line is the only picture; every flag and skill name crashes into it until the words reorder themselves into one command | ✓ | ✗ | ✓ | 8 |
| C | UI documentary of one real task | the terminal runs doctor, plan_check, render, critic_scan in real output, cut to the beat | ✗ | ✗ | ✓ | 8 |

**Chosen: A**, because the reduction from many to one is this repo's real behaviour (one locked engine, one film) and it is built from the repo's own output (the mg-styles gallery), so it fails for a competitor. **Grafted from C:** the proof echo shows the real critic material (the chosen film's contact sheet and its measured motion curve). **Grafted from B:** the real prompt line typed in the product's own input is the hook copy (PL0079).

**Engine lock (Move 4b)**: primary engine `motionmaxxing` · engine-ban check: PASS vs `motionmaxxing` Never-ship 1-12 (no HUD/labels/counters; no stat slide: the count is shown physically, never as a number on screen; no colour-flood wipe; no dot-becomes-logo; no web-footer end; end hold ≤ 1.4 s; no slogan triplet) · conflicts resolved in favour of motionmaxxing: words whole, 2-4 f apart in the hook; no serif; CC0/offline synth music.

## 1. Director's Treatment
- **PAGE**: Problem: 59 skills, 15 looks, 8 engines and nobody to choose · Audience: designers/devs on a repo launch post, sound on · Goal: believe one prompt gets one directed, judged film · Emotion: overwhelmed → in control
- **The one true thing**: everything narrows to ONE locked engine and ONE film, judged by an independent jury before delivery.
- **Idea** (≤ 8 words): everything narrows to one cut.
- **Device**: the 16:9 frame (a look thumbnail) → path: one of 13 in the wall → one of 3 → the last one, alone in the dark → full-frame film → a cell in its own contact sheet → the playing frame above the wordmark.
- **Grammar**: every cut removes things; nothing new enters until the drop, and after the drop the film only gets smaller.
- **Logline**: thirteen looks and 59 skills cut down to one frame that fills the screen.
- **Idea sentence**: In this film, **the repo's own gallery of looks and its 59 skills** becomes **the one frame that survives every cut**.
- **Hero moment**: 12.8-15.6 s (64-78 %): the last thumbnail (0.22 W) flies to full bleed in one continuous 18 f move (6 f counter-shrink to 0.94 first, then scale 0.22 → 1.06 W snapSettle, 4° → 0° rotation), the Bauhaus film playing inside it, then keeps pushing 1.06 → 1.14 until 15.6 s so the energy never drops below ~30 % of peak. Poster at 13.4 s, mid-push (LESSONS 2026-11-28: a held poster read as "flash, then still"; K1's ≥ 0.5 s hold is replaced by a slow continuous push, stated here on purpose).
- **System decisions**: Clock smooth 30 · Motion grammar crisp (per-element smear only on the hero and the whip-outs; no shutter) · Type Inter 450-600, sentence case, copy 5.5 % H, wordmark 9 % H · Accent #FF4A1C = "the pick" (one outline on the chosen frame, nothing else) · Carrier: the chosen frame · Cursor n/a · Overshoot: none (ease to rest) · Scale spent on the hero only; the end is smaller.
- **World per act**:
  | Act | Ground | Light (+ light event) | Depth | Texture | Sound |
  |---|---|---|---|---|---|
  | 1 overwhelm | graphite #0E0F12 | the thumbnails are the light; each cut the wall gets brighter and denser | 3 parallax depths 1.0/0.6/0.3, far plane blurred 6 px | none (crisp) | build, arp, hats |
  | 2 narrow | graphite going to black | dims as things leave; 2 f light-out at 12.7 s | 2 depths, then 1 | none | filter opening, riser, then a gap |
  | 3 hero | the Bauhaus film's cream ground, full bleed | biggest luma rise of the film on the drop | camera push | the film's own | drop: impact + full mix |
  | 4 judged / mark | graphite | the contact sheet is lit cell by cell; the end frame lit only by the playing film | 1 plane | none | echoes, then subtraction to one pad + tail |
- **Energy curve**: 60 f, 48 f, 42 f, 36 f, 30 f, 30 f, 24 f, 18 f, 18 f, 12 f, 12 f, 12 f, 6 f, 6 f, 6 f → breath 24 f → hero 84 f → 24 f, 18 f, 18 f → mark 72 f
- **Sound arc**: world sound = soft tick per removal → first hit on the turn at 6.2 s (downbeat) → silence (breath) 12.0-12.8 s → drop impact at 12.8 s on the hero → echoes ride the track → subtraction into the mark at 17.6 s, one held chord, tail decays to digital silence
- **Ending**: the contact sheet collapses cell by cell (cascade, 2-3 f gaps) into its one marked cell, which rises to sit above the wordmark "Motion-DESIGNER" (words land 3 f apart) and a small line "one prompt in. one directed film out."; the cell keeps playing and the lockup breathes 1.00 → 1.02; final frame = poster
- **Banned for this film**: rockets, sparkles/glowing AI orb, film reel/clapperboard, play-button player chrome, timeline UI, HUD labels, stat slide + Part B tells

## 2. Format & Specs
- 1920x1080 (16:9), 30 fps, 20 s (600 f), deliverable MP4
- Palette: graphite #0E0F12 (ground, 70 %), ink #F2F0EA (type), accent #FF4A1C (the pick, one element); the gallery frames carry their own colour
- Audio: mgaudio `future_bass` 150 BPM (beat 12 f, half-beat 6 f, bar 48 f; bar 0 on the drop at frame 384) + mgaudio SFX, CC0 VCSL samples; -14 LUFS, ≤ -1 dBTP
- Constraints: seek-safe GSAP runtime; gallery frames are stills extracted with ffmpeg (no `<video>`), stepped per frame; no HUD/chrome; copy never covered by other text (clear zone y > 820 px)

## 3. Exact Ordered Skill Chain
1. `.agents/skills/video-director/SKILL.md`: orchestration, gates, jury
2. `.agents/skills/motionmaxxing/SKILL.md`: build (runtime/motion.js), `render.mjs`, `look.py`, `lint.mjs`
3. `resources/mg-styles-15/lib/audio/mgaudio`: offline score + SFX; `librosa` to verify the grid
4. `.agents/skills/video-director/scripts/text_overlap.mjs`, `motion_principles.mjs`, `cues.py`
5. `.agents/skills/motion-critic`: `critic_scan.py --cues` + design-blind jury, 3 passes

## 4. Shot-by-Shot Timeline
| Frames | Role | Imp | Buys: the viewer… | Picture (text covered) | Motion | Copy | Seam out | Sound | Rule |
|---|---|---|---|---|---|---|---|---|---|
| 0-60 | hook | 2 | …sees a lot of options, already moving | wall of skill names + look thumbnails on 3 depths, drifting left | camera drift, far plane 0.3x | prompt field typed (product input): "make a fast-paced hype launch for this repo" | cut mid-drift to a tighter crop | arp starts, tick | PL0079 |
| 60-108 | hook | 1 | …feels the wall get denser | tighter crop, more thumbnails, pan right | camera whip-in 10 f then drift | prompt holds | cut mid-pan | | PR-A03 |
| 108-150 | hook | 1 | …is overwhelmed | dense wall, 3 depths, ~7 sharp | push 1.0 → 1.08 | prompt holds | cut mid-push | hats | K4 |
| 150-186 | hook | 1 | …can't pick | widest, brightest wall | drift up | prompt holds | cut on the turn | | K4 |
| 186-216 | turn | 2 | …sees removal begin | the names drop away row by row, thumbnails stay | names exit downward, 2-3 f cascade | "59 skills could make this." | lattice match-cut | turn hit (downbeat) | PR-C19 |
| 216-246 | proof | 1 | …sees 13 looks left | lattice of 13 thumbnails | cells shrink-out one by one | line holds | match-cut on lattice | tick per removal | PR-C19 |
| 246-270 | proof | 1 | …sees 3 left | 3 thumbnails, the rest whipped out | whip-out 8 f accelExit | line holds | cut | tick | PL0446 |
| 270-288 | proof | 1 | …compares candidates | candidate A big | push | "one gets the job." | cut mid-push | | |
| 288-306 | proof | 1 | …compares | candidate B big | push | line holds | cut | | |
| 306-318 | proof | 1 | …compares faster | candidate C | push | line holds | cut | | |
| 318-330 | proof | 1 | …compares faster | A | push | line holds | cut | | |
| 330-342 | proof | 1 | …compares faster | B | push | line holds | cut | | |
| 342-348 | proof | 1 | …races | C | – | – | cut | | |
| 348-354 | proof | 1 | …races | A | – | – | cut | | |
| 354-360 | proof | 1 | …races | the pick (Bauhaus), accent outline lands | – | – | cut to breath | riser end | |
| 360-384 | breath | 2 | …sits in the quiet (designed breath, 0.8 s, near-silence) | black, one small frame (0.22 W) with the accent outline, slow drift; 2 f light-out at 382-384 | drift 1 px/f; counter-shrink 378-384 | – | the frame itself | silence | |
| 384-468 | hero | 3 | …gets control: one frame owns the screen | the Bauhaus film fills the frame and plays | 18 f scale 0.22 → 1.06 snapSettle, then push 1.06 → 1.14 | – | cut mid-push | drop impact | PL0446 |
| 468-492 | proof | 2 | …learns it was judged | the film's contact sheet, one cell marked | pull back 1.3 → 1.0 softLand | "judged before you see it." | cut | echo hit | K5 |
| 492-510 | proof | 1 | …sees the measurement | its motion curve draws across the sheet, peak marked | line draws 14 f | line holds | cut | | K5 |
| 510-528 | proof | 1 | …sees the marked cell chosen | macro on the marked cell | push | line holds | cut | | |
| 528-600 | cta | 2 | …remembers the name | cells collapse into one cell above "Motion-DESIGNER" + small line | cascade 2-3 f, words 3 f, breathe 1.00 → 1.02 | "Motion-DESIGNER" / "one prompt in. one directed film out." | final frame = poster | mark hit, held chord, tail | PL0077 |

## 5. Gates
look.py G0/G2/G3 · lint.mjs G5 · text_overlap.mjs · motion_principles.mjs --cues · critic_scan.py --cues · selfTest 0 mismatches
