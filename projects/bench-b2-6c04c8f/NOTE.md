# NOTE · Driftwood "Sundial" · bench b2 · repo 6c04c8f

Shipped `film/final.mp4` (= v2 / `draft9.mp4`, winner of the final blind A/B; 3-round cap reached). Source: `film/index.html` + `film/runtime/`, `film/audio/score.py`, `cues.json`. Product, brand, and identity are fictional; all picture is code-generated (hero3d Three.js + HTML) and all sound is offline `mgaudio` (CC0 VCSL samples + synthesis).

## The one idea
The sun is the only clock. A matte navy bottle with a driftwood cap stands on a sun-bleached driftwood plank as the gnomon of a sundial. Its shadow sweeps a whole day; a plain glass of ice beside it sweats and melts. At the next sunrise the bottle turns over the glass in one arc and pours ice that is still sharp and still clinking. Cold all day, shown by one sun circuit and no numbers.

## Board (step 4.5)
- Blocking pass in `film/index.html` (hero3d world + DOM copy), `storyboard.mjs` with `board/notes.json` arrows for canvas motion (3D moves are invisible to the measurement).
- **Round 1** (fresh subagent, two messages): retelling matched the one true thing; peak p5, poster p5 (= planned hero). Verdict **REVISE**: FAIL B1 (p3 two subjects), B2 (p1 copy 140 px cap vs 1,060 px bottle), B6 (p5 outside the 80 px margin, two arrows, cubes too small), B7 (p1 four mark groups). Fixed: "Cold" 370 px thesis word over "all day." 150 px; glass-only close-up; hero re-framed inside margins; one hero arc arrow; ice arrow dropped from p1.
- **Round 2** (fresh subagent, two messages): retelling matched; peak p5, poster p5. Verdict **REVISE**: FAIL B5 (p4-p6 three similar wide frames), B6 (hero smaller than p1/p3, cubes tiny). Round cap (2) reached, so these were fixed in the build without a third review: p4 became a low-angle night frame on the bottle alone (new cut at 9.0 s); p5 became a vertical pour frame where the bottle turns about its centre to -149° over the glass (now the largest subject of the film, inside the margins in the held pose); p6 became a low-angle wide with the bottle centred and the URL at 92 px (≥ half the name's cap height); cubes and frost raised in contrast.
- Kept: `board/board.jpg` + `board/board.json` = the round-2 reviewed board (also in `board/r2-reviewed/`). `board/postfix/` = the board regenerated from the v1 build (documentation only, not reviewed).
- Sign-off: bench run, so the review verdict replaces user sign-off. Both rounds ended REVISE; the open round-2 FAILs were fixed and are listed here rather than claimed as passed.

## Hero clip (step 5, self-checked; bench rule)
`film/hero_clip.mp4` (9.0-11.9 s, with sound). Checked on a 15 fps filmstrip and the 10.9 s poster still: the bottle's arc is one continuous 17 f move with no reset; the stream and the first cube leave the mouth only after it arrives (fixed: in the first clip they appeared 0.1 s early); the landed pour holds 0.9 s with stream, frost, vapour and bobbing cubes alive; clinks at 10.38 / 10.53 / 10.68 s. Self-check verdict: reads at speed, sound on. Changed after the check: ice re-materialised (it read as teal plastic), thinner stream (read as a straw), denser frost.

## Drafts before the jury (draft1-draft7)
Measured with `critic_scan.py --cues` on each draft; v1 = draft7, kept in `film/v1/`.
- **Peak in the wrong place (draft1-3: 7.42 s = 49 %).** The scan's peak is luma change smoothed over 0.5 s, so the hard cuts at 7.58 s (lit dusk glass → dark night bottle, raw diff 48) and 9.0 s (night → lit dawn, raw diff 62) out-measured the pour. Fix: dusk now settles before the night cut (sunset ≈ 7.1 s, τ slows to 1.7 h/s), the moon key fades in from zero (the sun→moon swap used to pop), and the pre-dawn stays dim until **the sun crests on the first clink** (τ 29.5 → 30.35 over 10.38-10.7 s) with a 0.22 s cold flash. Draft5 on: peak 10.42 s = 69 % (PASS).
- **Hook competed with the hero (draft4: peak 1.33 s).** Cap and crane moved at once. Now the cap drops from just above the frame edge (0.85-1.35 s) and the crane waits until 1.4 s.
- **Breath not quiet (draft1-3: -18 → -28.7 dBFS).** Cause: mgaudio tracks default to group `music`, so the surf, clinks and pour were all automated with the music (the surf bed sat near -70 dBFS all film, and the downlifter tail ran into the breath). Fix: surf/heat on group `world`, ice/wood/pour on `sfx`, downlifter 0.6 s ending on the 7.6 s cut, surf -26 dB in the breath. Now -38.5 dBFS (PASS); the surf is audible as the world bed.
- **Gate FAIL (motion_principles, follow_through):** the two copy lines accelerated out and were hidden on the last frame, which reads as a dead stop. Now they lift 90 px and dissolve, easing to rest (10 f fade). Re-run: 0 FAIL, 0 WARN.
- **look.py FLAG silent tail 0.58 s:** fades now reach the last frame (tail 0.17 s, flags none).

## Gates on v1 (`film/v1/draft7.mp4`)
- `critic_scan.py --cues`: duration 15.00 s; frame-0 motion 2.36; dead spans none; static tail 0.00 s; perceived tail 0.83 s; black frames none; **peak 10.42 s = 69 %**, inside the hero span 10.00-11.20 s; energy quarters [6.88, 5.06, 7.23, 3.01], CV 0.30; **-14.0 LUFS, -3.8 dBTP**; cut sync 75 % of 4 cuts within ±0.1 s of an onset; hits 3/3 within ±53 ms; breath -38.5 dBFS (max -30). WARN blue_purple_slop 11/30 (37 %); WARN holds_alive (13.6-15.0 s, 0.45 at 48 px).
- `look.py --expect 15 --expect-audio`: G0 PASS (15.00 s, audio), G2 PASS, G3 PASS (end hold 0.70 s, final shot 3.40 s = 23 %); flags none; mean luma change 2.5/255 (below the human band 4.4-9.8: the film is calm by design, the jury judges whether it reads held).
- `lint.mjs`: G5 PASS. `text_overlap.mjs`: PASS (0 fail, 0 warn, 225 frames). `motion_principles.mjs`: UNVERIFIED (0 fail, 0 warn; 100 % of the frame is WebGL, so the 3D motion is judged on the render).
- Blue-purple WARN, kept on purpose: the brand body is navy `#1F3346` and the turn beat is night; the 11 frames are the night close-up, the pre-dawn and the navy bottle filling the frame.

## Jury (motion-critic, fresh design-blind subagents, CICLOPE lens)
CICLOPE weights: Idea .10 · Story .10 · Motion Craft .25 · Design .10 · World/Light .20 · Sound .10 · Originality .10 · Technical .05.

### Round 1: weight pass, on v1 (`critic/r1/jury.md`)
| Idea | Story | Motion Craft | Design | World/Light | Sound | Originality | Technical | **CICLOPE** |
|---|---|---|---|---|---|---|---|---|
| 6 | 6.5 | 5.5 | 7 | 7 | 7 (scan numbers only) | 6 | 7.5 | **6.4** |

Verdict: Revise, no Critical flags. Non-PASS: WARN blue_purple_slop 37 % (the jury: "cream/peach sky, not the default gradient tell"), WARN holds_alive 0.45. Protected: the wood-cap macro opening, the 8.2-9.0 s breath into the drop, the day-to-dusk light.
Refute pass (second fresh subagent, `critic/r1/refute.md`): fixes 1, 2, 3, 5 survive with corrected windows; fix 4 dropped (the "70 % → 12 % shrink in 4 f" is the hard cut at 11.6 s, not a move; only "the righting after the cut has no overshoot" survives).
Applied to **draft8** (all rolled back, see below):
1. Cap: twists off 9.25-9.45 s, tossed left in one parabola clear of the bottle (9.45-9.88 s), lands with two decaying bounces and a 6° roll (wood stamp 9.88 s, tick 10.0 s).
2. Bottle anticipation: leans back 0.1 rad on its base and squats 3.5 % over 9.58-9.74 s, then one 16 f softInOut tip (9.74-10.26 s).
3. Pour: overshoots 8° past -149° as the cubes leave (10.26 s), settles over 9 f, sways ±1.5° until 11.2 s, holds 4 f, then swings back; the stream and the cubes follow the moving mouth.
4. Righting in the end shot (11.6-12.0 s) lands still moving and rocks once on its base (+3°, 9 f).
5. End card: name and URL drift up 22 px while the camera recedes.
Idea fix (SKILL step 7): the plain glass's ice now melts on screen in the afternoon close-up (melt over τ 11.5-19 h instead of 7.8-17), so the contrast with the sharp cubes of the pour is shown, not implied.

### Blind A/B r1 vs r2 (v1 vs draft8), before any round-2 jury
`blind_review.py critic/ab --round "r1 vs r2"`; a fresh subagent judged from 2 fps sheets, 15 fps strips, peak and last-second stills and loudness (`critic/ab/r2_review/verdict.md`; key kept as `critic/ab/answer-key_r1-vs-r2.json`). **It picked v1 (draft7), medium confidence**: in draft8 the tossed cap still crosses the bottle's face while the body tips, then lands half-clipped at the left frame edge through the pour, and the end group (bottle, cap, glass) is looser with a floatier righting arc. It saw nothing else differ (the melt, the overshoot and sway were not noticed).
**All round-1 changes were rolled back, including the melt change** (source restored byte-identical from `film/v1/`; draft8's source is kept in `film/r2_draft8_lost/`, its render in `critic/ab/kept/`). Rule applied: SKILL step 7, "roll that round's changes back … then build the next pass on the earlier draft"; v1 is therefore the draft judged into `critic/r2`, and the stop clause ("a round neither raises the total nor wins its A/B") binds at round 3.

### Round 2: overlap pass, on v1 (`critic/r2/jury.md`)
| Idea | Story | Motion Craft | Design | World/Light | Sound | Originality | Technical | **CICLOPE** |
|---|---|---|---|---|---|---|---|---|
| 7 | 7.5 | 7.5 | 7 | 7.5 | 7.5 (scan numbers only) | 7 | 8.5 | **7.4** |

Same render as round 1 (v1 won its A/B), so the +1.0 is jury drift between two fresh subagents, not an improvement. Verdict: Revise, 0 FAIL. Non-PASS: WARN blue_purple_slop 37 %, WARN holds_alive 0.45.
Applied to draft9 (overlap pass only; the round-1 weight fixes stay rolled back):
1. Pour 10.3-11.3 s: the bottle keeps tipping 1.5° as it empties (softInOut); the stream and the cubes stay on the moving mouth; the water surface ripples on each cube (10.38 / 10.53 / 10.68 s) and the cubes bob longer, so the glass settles after the stream.
2. The landed cap rocks twice (6°, then 2°, 8 f each) from 10.07 s.
3. The wordmark rises at 12.2 s, overlapping the bottle's settle (was 12.5 s); the URL follows 6 f after the name lands (12.8 s, was 13.1 s); the end clink and glock move with it (12.2 s).
4. End hold: the bottle breathes 1 % over 40 f from 12.6 s; a glint travels the glass rim from 12.8 s.
5. Hook: the cap's drop starts 4 f before "day." (0.63 s, was 0.85 s), so the copy lands after the cap move; the thread clicks move with it.

### Blind A/B r2 vs r3 (v1 vs draft9), before the round-3 jury
`blind_review.py critic/ab --round "r2 vs r3"`; a fresh subagent with evenly spaced 15 fps windows (0-1.5, 2.5-4, 5-6.5, 7.5-9, 9.5-11, 11-12.5, 13.5-15 s), sheets, peak and last-second stills and loudness (`critic/ab/r3_review/verdict.md`; key `critic/ab/answer-key_r2-vs-r3.json`). **It picked draft9, medium confidence**: the cap arrives sooner with more travel (0.2-1.5 s), the wordmark arrives while the bottle is still settling and reads ~2.5 s (12.4-13.5 s), the stream reads as one continuous pour (10.5-11.6 s). What v1 did better: its later cap leaves "Cold all day." uncovered longer (in draft9 the cap crosses the headline around 0.7 s). draft9 = v2 (`film/v2/`).

### Round 3: staging pass, on draft9 (`critic/r3/jury.md`)
| Idea | Story | Motion Craft | Design | World/Light | Sound | Originality | Technical | **CICLOPE** |
|---|---|---|---|---|---|---|---|---|
| 7 | 7.5 | 7.5 | 7 | 8 | 7.5 (scan numbers only) | 7 | 8.5 | **7.5** |

Verdict: Revise (five dimensions below 8; Idea and Motion Craft below 9), no Critical flags, no FAIL checks. Non-PASS: WARN blue_purple_slop 37 % (the jury: "the navy bottle on a navy ground at 7.5-8.5 s, not a default gradient"), WARN holds_alive 0.44. Protected: the dusk-to-day light arc, the -38.5 dBFS silence at 8.2-9.0 s, the uncap and tilt-pour arc, the "Cold" headline scale.
**Stop: 3-round cap reached. Shipped draft9 (winner of the last blind A/B) as `film/final.mp4`.** The round-3 staging fixes were not built; they are listed under "What I would still improve".

### Score summary
| Round | Draft judged | Pass | CICLOPE | Blind A/B before it |
|---|---|---|---|---|
| r1 | v1 (draft7) | weight | 6.4 | n/a |
| r2 | v1 (draft7) | overlap | 7.4 | v1 beat draft8 (r1 fixes rolled back) |
| r3 | v2 (draft9) | staging | 7.5 | draft9 beat v1 |
r1 and r2 judged the same render: their 1.0 gap is jury drift, which is about three times the drift the bench expects (±0.35).

## Final gates & eye-check (`film/final.mp4` = v2 / draft9)
- `ffprobe`: h264 1080x1920 @ 30 fps, aac 48 kHz stereo, 15.00 s (450 f).
- `critic_scan.py --cues` (`critic/final/critic.json`): 14 PASS, 2 WARN, 0 FAIL, 0 UNVERIFIED. Duration 15.00 s; frame-0 motion 2.36; dead spans none; black frames none; static tail 0.00 s; perceived tail 1.17 s (max 1.4 s; perceived hold 13.75–14.92 s); **peak 10.42 s = 69.4%** inside planned hero span 10.00–11.20 s; energy quarters `[7.01, 5.06, 7.24, 3.04]`, CV 0.30; **-14.0 LUFS / -4.0 dBTP** (40 onsets); cut sync 75% of 4 authored cuts within ±0.1 s of an onset; hits 3/3 within ±53 ms; breath `[8.2, 9.0]` peak -38.5 dBFS (max -30). Non-PASS: WARN `blue_purple_slop` 11/30 (37%, navy bottle + night close-up, kept intentionally); WARN `holds_alive` (13.6–15.0 s, 0.44 motion at 48 px).
- `look.py --expect 15 --expect-audio`: G0 PASS (15.00 s, audio present), G2 PASS, G3 PASS (end hold 0.67 s / 20 f; final shot 3.40 s = 23%); 4 cuts at 5.40 / 7.60 / 9.00 / 11.60 s; LRA 9.0 LU, audible 0.00–14.82 s (tail silence 0.18 s), flags none; mean luma change 2.5/255 (calm by design).
- `lint.mjs`: GATE G5 PASS (all C/D/P/T/V/K1 checks PASS). `text_overlap.mjs`: PASS (0 fail, 0 warn, 225 frames). `motion_principles.mjs`: UNVERIFIED (0 fail, 0 warn; 100% WebGL canvas invisible to DOM tracking).
- **Eye-check (G1 / G4 on `critic/final/sheet.jpg` & full-res stills)**:
  - Works: bold `"Cold / all day."` hierarchy reads muted within 1 s; continuous `Driftwood` branding on the navy bottle (2.25–14.75 s); clean midday shadow sweep across the plank (3.25–5.25 s); crisp high-contrast dark-navy end lockup (`Driftwood` + large `driftwood.example`) safely inside upper-middle 9:16 sky (12.25–14.75 s).
  - Visible flaws: cap briefly overlaps `"all"` at 0.5–0.75 s; vertical UV wrap seam down the center of the macro cap (1.25–1.50 s); uniform pearl-like condensation droplets extending past the glass edge (5.5–6.75 s); bottom of `"D"` in `"Driftwood"` clipped at frame bottom in the dark night close-up (7.5–8.5 s); hero pour stream at 10.42 s reads as a rigid opaque cylinder between chalky cubes; end-card bottle is small (~20% H) with a large vertical void beneath the wordmark.

## What I would still improve (unbuilt r3 staging fixes)
From `critic/r3/jury.md` (not built due to 3-round cap), plus material flaws exposed in blind head-to-head:
1. **12.0–15.0 s end card**: move `"Driftwood"` down to ~62% H directly above the bottle, scale the bottle to ~30% H (closing the ~55% H dead sky gap), hold with a slow 3% push-in + living steam, and bring the URL in 0.5 s later.
2. **7.5–8.5 s night close-up**: add a 6 px warm rim light on the bottle's left silhouette, lift ground contrast so navy separates from night sky, and reframe so `"Driftwood"` sits cleanly inside 90% H without bottom cropping.
3. **5.5–7.0 s glass macro**: replace uniform pearl condensation spheres with irregular fine beads, rack focus onto one melting ice cube at 35% H, and darken the ground with a subtle edge vignette so the ice is the brightest read.
4. **0.5–1.5 s hook cap vs copy**: keep `"Cold all day."` unobstructed during the cap entry (cap below 30% H or lowered opacity until headline settles at 1.0 s) and remove the cylindrical UV wrap seam on the driftwood cap.
5. **10.25–11.5 s hero pour**: replace the rigid rod-like stream with a curved refractive liquid stream + sharper translucent ice shaders, and hold the tilted pour pose at full scale until 11.5 s before pulling back over 20 f expo-out.

## Blind head-to-head vs `bench-b2-2307953`
- Method: cold-start blind judge (`critic/ab/h2h/verdict.md`; randomized key `critic/ab/h2h_key.json`: `Film X` = `bench-b2-6c04c8f`, `Film Y` = `bench-b2-2307953`; anonymized 2 fps contact sheets, 4-ups, paired-beat grid, full-res peak & end stills, loudness/peak metrics; plus interactive `critic/ab/h2h_player/index.html`).
- **Result: `bench-b2-2307953` (`Film Y`) won clearly (`Strength: clear`)**, despite `6c04c8f`'s higher nominal CICLOPE jury score (7.5 vs 7.2).
- **Why `2307953` won**: tactile 3D materials (brushed stainless rim, satin teal finish, travertine stone, wood cap), a richer 24 h lighting arc (2.75–12.25 s), an immediate melting-cube puddle proof (5.5–7.25 s), and a poster-worthy dawn unseal at 10.25 s with curling cold mist cascading across the stone (10.75–12.25 s) beat `6c04c8f`'s procedural pour (rigid opaque stream, chalky cubes, cap UV seam 1.25–1.50 s, pearl condensation spheres 5.5–6.75 s, clipped bottle wordmark 8.5 s, small ~20% H end-card bottle).
- **Where `6c04c8f` won clearly**: End Card & Brand Lockup (12.25–14.75 s — crisp dark-navy `Driftwood` + large `driftwood.example` in clean upper 9:16 sky vs `2307953`'s tiny low-contrast URL on speckled stone near the bottom UI zone), continuous on-bottle branding (2.25–14.75 s vs unbranded bottle), strict one-message discipline (no extra `"Next morning, still ice."` broken staggered exit), and wider audio LRA (6.5 LU vs 5.0 LU in loudnorm probe).
