# NOTE · bench-b1-3ff20ef · "One cut" (b1 · C1b hype · 20 s · Motion Awards)

Repo commit 3ff20ef · engine `motionmaxxing` (seek-safe GSAP runtime) · score `mgaudio` offline · cold run, unattended (interview answered from the brief's "If asked"; hero clip self-checked) · wall-clock 17:10:54 → 17:58 (47 min).

Deliverables: `film/final.mp4` (= `film/v3/film.mp4`), source `film/index.html` + `film/runtime/` + `film/assets/` + `film/audio/score.py`, cue sheet `cues.json`, `PLAN.md`, `BRIEF.md`, `REFERENCES.md`, `CREDITS.md`, `film/STORYBOARD.md`.

## The one idea
Everything narrows to one cut. A wall of 59 real skill names and 13 real looks this repo's style pack rendered is cut faster and faster down to 13, 3, then 1. In 0.7 s of silence one small frame is left. On the drop it takes the screen and plays, with the act-1 prompt under it. Then the film is shown judged: its own contact sheet and measured motion curve. The marked cell becomes the picture above the wordmark.

## Beats and what each buys
| Frames | Beat | Buys: the viewer… |
|---|---|---|
| 0-186 | hook: wall + prompt typed | …feels too many options, already moving |
| 186-246 | turn: names lift away, 10 looks fold | …sees removal begin ("59 skills could make this.") |
| 246-360 | race: 3 → candidates cut 0.6 → 0.2 s | …compares, faster ("one gets the job."); accent = the pick |
| 360-384 | breath, 0.8 s, music bus muted | …sits in the quiet |
| 384-468 | hero: the pick flies to full bleed, keeps pushing; prompt returns under it | …gets control: one prompt, one film |
| 468-528 | judged: contact sheet, motion curve, macro on the marked cell | …learns it was judged before they see it |
| 528-600 | mark: other cells fall, the pick rises above "Motion-DESIGNER" | …remembers the name; the film ends smaller, still playing |

## Real vs illustrative
- **Real**: the skill names (the `.agents/skills` folder list), the count "59", the 13 look films (MIT gallery frames from `resources/mg-styles-15/videos`, unmodified), the contact sheet (frames of `09-bauhaus.mp4`), the motion curve (`looks/metrics/09-bauhaus.json` `energy_curve_0p5s`).
- **Illustrative**: the prompt text is the brief's own sentence. The film does not show the repo making the Bauhaus film from that prompt; the Bauhaus film is a gallery demo shown as "the pick".

## Hero sign-off (step 5, unattended self-check)
`film/hero_clip.mp4` (11.6-15.0 s with sound) and `critic/hero_strip.jpg` were checked before the rest was polished. It reads at speed: one continuous flight from a 0.22 W tilted frame to full bleed on the 12.8 s impact, then a push that keeps moving. The poster is taken mid-push at 13.4 s, not held: LESSONS 2026-11-28 said a held poster reads as "a flash, then a still". Sound: silence before, impact plus sub-drop on frame 384. Verdict: pass, no notes from anyone.

## Gates on the final (quoted from the scripts)
- `look.py` (v3 = final): `G0 render exists PASS duration 20.00 s matches --expect 20.00 s; audio stream present` · `G2 no empty frame PASS no run of > 3 flat frames` · `G3 end card hold, CTA share PASS end hold 0.27 s: ends mid-motion (NOTE: fine when intended); final shot 0.10 s = 1 % of the film (<= 25 %)`
- `lint.mjs`: `GATE G5: PASS`
- G1 and G4 by eye on `critic/final/sheet.jpg`. Copy is 60 px (5.6 % H), the prompt is 44 px, the hero is full bleed, and there is one hero per frame. Act 1 is a deliberate wall, kept to about 7 sharp cards (far plane blurred 5 px at 0.42 opacity).
- `text_overlap.mjs`: `TEXT OVERLAP: PASS  (0 fail, 0 warn; 300 frames sampled every 2 f)`
- `motion_principles.mjs --cues` (final):
  ```
  [WARN] follow_through: 61 big moves that come to rest on screen (15 more are cut away mid-move): 3 overshoot and settle (5 %), 57 ease to rest, 1 hit a dead stop (2 %); e.g. #c0 at 18.00 s
  [PASS] anticipation: 24/61 big moves wind up against their direction first (39 %; aim for the hero and every hit)
  [WARN] stagger: 2 groups of 3+ actors start on the same frame in the same direction: 15.63 s (12: #c2, #c3, #c4, #c11); 15.63 s (5: #c7, #c13, #c14, #c20) (offset each by 2-4 frames)
  [PASS] focus: 0.6 s with 3+ prominent actors moving at once outside planned breaths/holds: 17.0-17.5 s (peak 9) (make the others stop moving)
  [PASS] hero_size: largest actor at the hero poster 13.40 s is #hero, 107 % of frame width (min 12 %)
  MOTION PRINCIPLES: WARN  (0 fail, 2 warn; 83 actors, 61 big moves, 600 frames)
  ```
  The stagger WARN at 15.63 s is the contact-sheet camera pulling back from 1.3 to 1.0. The tracker multiplies child positions by the ancestor scale, so the 24 cells register as one group starting together. The outer cells are staggered 1-5 f, but the camera move itself is one move by design.
  First pre-build run: `follow_through FAIL` (58 % dead stops: accelExit exits, the typing caret, a linear lattice drift). Fixed by giving exits a wind-up, ending them with an ease to rest, and removing the caret. Down to 2 %.
- `critic_scan.py --cues` (final, `critic/final/critic.json`): all PASS, 0 FAIL, 0 UNVERIFIED.
  - peak 15.83 s (79 %); quarter energy CV 0.34
  - -14.1 LUFS / -2.1 dBTP
  - cut sync 68 % of 19 authored cuts; hits_on_sound 3/3 within 53 ms
  - breath_quiet -31.5 dBFS; holds_alive PASS
  - reference grammar: correlation 0.46, median shot 0.7 s vs 1.08 s
- `Motion.selfTest`: ok, 0 mismatches. `plan_check.py`: PASS (one WARN: planned median shot 0.8 s vs the Bauhaus reference band 1.7-2.3 s, a deliberate hype pace).
- `ffprobe`: h264 1920x1080 30/1, aac 48 kHz stereo, 20.000 s.

## Jury (fresh design-blind subagents, Motion Awards lens, three passes)
| Round | Pass | Total | Idea/Story/Craft/Design/World/Sound/Orig/Tech | Blind A/B before judging | Refute pass |
|---|---|---|---|---|---|
| r1 (v1) | weight | 6.75 | 7/7/6/7/6/7/7/8 | – | fix 1 PARTLY (wind-up existed; deepen it and add a 3.8 % overshoot), fix 2 REFUTED (the hero's own assembly already moves), fix 3 PARTLY (3 f wind-up before the cut, not a spring-in) |
| r2 (v2) | overlap | 7.15 | 7/7/7/7.5/6.5/7.5/7/8.5 | first r2 draft lost to v1 before judging (slight); its act-1 whips and gravity collapse were rolled back. The rebuilt v2 was judged by the r2 jury first, and its A/B against v1 ran **after** judging (v2 won, slight): a deviation from the A/B-before-judging order | fix 1 PARTLY (stagger outer tiles only, ≤ 5 f), fix 2 PARTLY (slow swaps only), fix 3 reduced to a baseline settle |
| r3 (v3) | staging | 6.8 | 7/7/7/6/7/7/6/8 | v3 beat v2 (slight; the prompt bookend decided it) | not run: round cap |

**Shipped: v3**, the winner of the last blind A/B. Round 3's jury scored it 0.35 below round 2's jury, although the A/B judge saw the picture as identical outside 13-16 s. That is jury drift between subagents, so the honest number is the final-round 6.8. Not at the ship threshold (all dimensions ≥ 8, Idea and Craft ≥ 9).
Process notes:
- v1 shipped to the r1 jury with a `text_overlap` FAIL I had not re-run after a timing change: the wordmark and tagline overlapped at 18.9 s. It was fixed in v2.
- The losing first draft of v2 was replaced in `film/v2/`. It survives only as `critic/ab12/videos/r1-vs-r2-R.mp4`.

## What I would still improve (r3 staging list, not applied: cap)
1. Thesis captions read as footnotes: set them at about 9 % H and let them become the image (one word per cut at 11-12 s).
2. The prompt pill overlaps the red circle and triangle at 13.4-15 s. Lock it below a poster scaled to 0.88, or fade it before 13.4 s.
3. The judged grid has 24 equal-weight cells: dim the other 23 to 55 % and double the pick.
4. The end card is small: wordmark at 13 % H, subline in ink rather than grey.
5. The hook reads as a showreel of other styles. Fewer, larger cards in focus.
