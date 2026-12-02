# NOTE · bench-b2-2307953 · Driftwood "Sundial" (15 s, 9:16)


## Hero clip self-check (bench "Unattended steps", step 5)
Clip `film/hero/hero.mp4` (9.4-12.0 s, with sound), checked against the director's hero gate, no notes from anyone:
- One continuous move: wind-back → 540° twist → lift → cap leaves frame right → vapour spills; no cut or reset inside 9.4-12.0 s. PASS.
- Reads at speed: the twist-off is legible at 6 fps sampling; the vapour reads by 10.4 s. PASS.
- Sound on: crack/impact on 10.0 s, air spill, two clinks at 10.3 and 10.45 s. PASS.
- Weak on the first pass: ice barely visible inside the mouth and no real light event. Fixed before the full build: ice raised to the lip, a cold #8FD3F4 bloom over the mouth from 10.0 s, stronger camera push.
- Poster taken mid-move (10.4 s), all elements inside an 80 px margin except the cap, which is leaving frame on purpose.

## Delivery (final = v3, the winner of the last blind A/B)
- **Idea:** the bottle never moves for 24 h; the sun swings its shadow round like a sundial and melts the one cube that missed the mouth, and next morning the cap opens on ice and cold vapour. The end mark is the hero's frost, written on the stone.
- **Beats:** hook 0-2.4 s (ice in, one cube misses, "Cold all day.") · day 2.4-5.4 s (shadow sweep) · melt 5.4-7.4 s · dusk 7.4-8.6 s · night breath 8.6-9.4 s · hero 9.4-12.0 s (cap off, cold bloom, "Next morning, still ice.") · name 12.0-15.0 s.
- **Real vs illustrative:** the product, the brand and its identity are fictional. All picture is built in code (hero3d Three.js + HTML). The score is offline mgaudio (CC0 VCSL samples + synthesis, `film/audio/score.py`).
- **Source:** `film/index.html` + `film/runtime/`, `film/audio/score.py`. Cue sheet: `cues.json`.

### Gates (final source / final.mp4)
- `lint.mjs`: `GATE G5: PASS`
- `text_overlap.mjs`: `TEXT OVERLAP: PASS (0 fail, 0 warn; 225 frames sampled every 2 f)`
- `motion_principles.mjs --cues`: `MOTION PRINCIPLES: UNVERIFIED (0 fail, 1 warn; 25 actors, 5 big moves, 450 frames)`. follow_through PASS (0 % dead stops), anticipation WARN (0/5 DOM moves; the cap's wind-back is on canvas), stagger PASS, focus PASS, hero_size PASS (57 % W). 56 % of the frame is canvas and cannot be seen by this check.
- `look.py` (v1 build, same shot list): G0 PASS, G2 PASS, G3 PASS (end hold 0.80 s, final shot 3.00 s = 20 %). Cut sync 33 % of 6 cuts.
- `critic_scan.py --cues` on final.mp4: 16 PASS, 0 WARN, 0 FAIL, 0 UNVERIFIED. Peak at 10.25 s (68 %), -14.1 LUFS, -2.4 dBTP, cut_audio_sync 67 %, hits_on_sound 3/3, breath_quiet -32 dBFS.
- `ffprobe`: h264 1080x1920 30/1, aac, 15.000 s.
- G1 and G4 checked by eye on the sheet: the proof (cube melt, ice in the mouth) is magnified, and there is one hero per frame.

### Jury (design-blind motion-critic subagents, CICLOPE)
| Round | Draft | Pass | Total | Idea/Story/Craft/Design/World/Sound/Orig/Tech |
|---|---|---|---|---|
| r1 | v1 | weight | 6.6 | 7/7/5.5/6.5/7/7.5/6.5/8 |
| (r2a) | v2 (weight fixes) | — | not judged | lost the blind A/B to v1 (slight-clear); rolled back, kept in `critic/ab/lost-r2a` |
| r2 | v3 (overlap fixes on v1) | overlap | **7.2** | 7/7.5/7/7/7/8/7/8.5 |

The refute passes dropped r1 fix 2 (the hook cap drop) and r2-overlap fixes 1-2 (fog does carry across the cut, and the steam does react to the lift).
Round 3 (staging) was not built: the session's usage limit was reached. The r3 staging list is in `critic/r2/STAGING.md`.

### What I would still improve (r3 staging list)
1. Hero poster: crop 12 % onto the ice, get the cap out by 10.35 s, and stop the cold wash greying the cap.
2. Keep "Cold all day." clear of the cap landing at 1.5-2.4 s.
3. End card: darken the stone under the name, keep fog out from behind it, and make the URL lighter and larger.
4. Bring the loose cap inside a 64 px margin.
5. Open on ice, rim and sky from frame 0.
