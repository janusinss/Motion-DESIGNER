# Driftwood · "Sundial": Director's Treatment & Production Plan

Playbook: C2 ad (15 s: 3-5 beats, ONE idea). Lens: CICLOPE (Motion Craft 0.25, World/Light 0.20). Emotion: sweaty → refreshed.

## 0. Concept Pitch
| # | Film Kind | One sentence that predicts the screen | Cover-logo | Mute | Specific | Score /15 |
|---|---|---|---|---|---|---|
| Discarded first idea | category costume | condensation macro, ice splash in slow motion, a glacier, a "24h" badge stamped on the bottle | ✗ | ✓ | ✗ | – |
| A | Single held shot that slowly changes | On a sun-bleached driftwood plank the bottle is a sundial's gnomon: its shadow sweeps a whole day and night while a plain glass of ice beside it sweats and melts; at the next sunrise the bottle pours ice that still clinks into the warm glass. | ✓ (the plank and the driftwood cap are the name) | ✓ | ✓ | 12 |
| B | Joke with a character | An ice cube in a deckchair inside the bottle reads a paperback, unbothered, while outside the window the beach melts: sunglasses drip, the sun sags. | ✗ | ✓ | ✗ | 9 |
| C | Typographic essay | The words of a hot day ("noon", "sand", "3 pm") soften and drip in the heat haze; only "cold" stays sharp edged, and at night it is still sharp. | ✗ | ✓ | ✗ | 8 |

**Chosen: A**, because the sun is the only clock (no clock, number or stat needed), the plank IS the name, and every element (sun, shadow, ice) is buildable in one lit 3D world where the light itself carries CICLOPE's World/Light weight. **Grafted from C:** the heat haze warps the world at noon but never the copy (copy stays crisp). **Grafted from a bookend idea:** the same ice clink opens the film and lands the hero (sonic logo).

**Engine lock (Move 4b)**: primary engine `motionmaxxing` (seek-safe GSAP + `M.hero3d` Three.js layer for the one world) · engine-ban check: PASS vs motionmaxxing Never-ship 1-12 (no HUD, no clock or time readout, no counter, no stat slide, no "24h" number on screen, no deck layout, no flood wipe, no dot-to-logo, no web-footer end: the end is name + URL only, no tagline/button). Deviation logged: the hero3d README asks for one 3D object spent on one event; here the 3D layer is the whole held world (one object, the bottle, plus its set), because the moving sun shadow IS the idea and 2D would fake the light. Conflicts resolved in favour of motionmaxxing: Inter sentence case, words 4-6 f apart, centred lines only for the two short statements.

## 1. Director's Treatment
- **PAGE**: Problem: every drink you bring is warm by mid-afternoon · Audience: a muted vertical feed on a hot day, ~1 s of attention · Goal: believe "still cold tomorrow morning" + the name · Emotion: sweaty → refreshed
- **The one true thing**: ice put in at sunrise is still ice, with sharp edges, at the next sunrise (24 h cold).
- **Inventory**: name = wood that has floated all day in sun and salt and survived (the plank, the cap) · non-obvious behaviour = unlike a glass, it is still clinking tomorrow · verb = keep · material = bleached driftwood, ice, sand, low sun · number = 24 h, shown only as one sun circuit · success frame = sharp cubes clinking out at the next dawn · voice = dry, calm, coastal · clichés banned = glacier, splash slow-mo, thermometer, "24h" stamp, hiker on a summit.
- **Idea** (≤ 8 words): the sun goes round; the ice stays.
- **Device**: the bottle as a sundial gnomon → path: ice in at dawn → shadow sweeps the plank (morning, noon, dusk) → moon shadow at night → next dawn, the bottle pours → upright under its name.
- **Grammar**: the sun is the only clock; the camera moves only when the light changes act; nothing in frame shows a number.
- **Logline** (≤ 15 words, seen): a bottle's shadow sweeps a whole day; next sunrise it pours ice that still clinks.
- **Idea sentence**: In this film, **a piece of driftwood that sat in the sun all day** becomes **a sundial whose gnomon keeps the ice**.
- **Hero moment** (the screenshot frame): 10.0-11.2 s, the bottle tipped at -149° (mouth down) over the glass, the stream and three sharp cubes in the air, frost climbing the glass from its base to 62 % of its height in 15 f, a cold-white light event on the first clink at 10.38 s (exposure 1.0 → 1.35 → 1.0 over 14 f), poster at 10.9 s.
- **System decisions**: Clock smooth 30 · Motion grammar crisp (no smear; 3D has no shutter blur) · Type Inter 540-560: thesis word "Cold" 19 % H (370 px, spent once), "all day." 7.8 % H, name 9.4 % H (180 px), URL 3.75 % H · Accent #A8E6FF = "cold" (ice, frost, cold light only) · Carrier: the shadow (never pinned: it sweeps in every beat) · Cursor n/a · Overshoot spent on the bottle swinging back upright (12.0 s) · Scale spent on the hook macro (bottle mouth 0.9 W) and the hero push-in.
- **World per act**:
  | Act | Ground | Light (+ light event) | Depth | Texture | Sound |
  |---|---|---|---|---|---|
  | 1 dawn | bleached driftwood plank on pale sand, sea horizon | low warm sun from the left (event: sun clears the horizon, key 0 → 2.2) | macro mouth near, sea far | wood grain, fine film grain | surf bed, first clink |
  | 2 heat | same plank, bleaching | white overhead sun (event: noon whiteout, exposure 1.0 → 1.25, heat haze) | glass close, set mid, sea hazed | haze shimmer, condensation beads | rising heat shimmer, kalimba ostinato |
  | 3 night | plank under moon | amber dusk → blue moonlight (event: sun sets, key dies, moon key 0 → 0.6) | stars far, set lit by moon | none on purpose | music drops out, near-silence breath |
  | 4 morning | plank, frosted glass | cold dawn rim + cold-white flash on the clink (event) | push to the pour, then pull back | frost, vapour | clink ×3, pour, chord, ring-out |
- **Energy curve**: 2.8 s → 2.6 s → 2.2 s → 1.4 s → hero 2.6 s → 3.4 s resolve (time-lapse speed rises toward the hero; the hero is the longest single move).
- **Sound arc**: world sound = surf + the ice clink at 0.35 s → first hit = clink (0.35 s) → kalimba ostinato 100 BPM (18 f beat) rising with the heat → silence = 8.2-9.0 s breath (music out, surf only) → drop = first pour clink at 10.35 s with a full chord → subtraction into the lockup: one glock note rings under the name → tail decays to digital silence after 14.6 s.
- **Ending**: the name arrives by cause (lands in the exact slot where "Cold all day." stood, the moment the bottle settles upright), built from the opening line's type and position; hold 1.0 s with the sun still rising (living element); final frame = poster.
- **Banned for this film**: glacier, slow-mo splash, thermometer, "24h" badge or counter, clock/stopwatch, hiker; plus Part B tells.

## 2. Format & Specs
- 1080x1920 (9:16), 30 fps, 15 s (450 f), deliverable MP4 + editable HTML
- Palette: sky gradients per act (dawn peach #F3C9A0, noon bleach #FFF8EC, dusk #F08A5A, night #0B1630), plank #D8CFC0, bottle #1F3346, accent #A8E6FF (≤ 5 % of frame) · Typography: Inter, 180 px statements at y 470-700, URL 60 px; safe zones: copy within x 90-990, y 250-1500
- Audio: offline `mgaudio` synth + CC0 VCSL samples (kalimba, glock) at -14 LUFS, ≤ -1.1 dBTP (AAC export capped -2.5 dBTP)
- Constraints: no HUD/chrome, no numbers on screen, no generated images, no paid APIs.

## 3. Exact Ordered Skill Chain
1. `.agents/skills/video-director/SKILL.md`: order of work, board, jury.
2. `.agents/skills/motionmaxxing/SKILL.md` + `runtime/README.md` (hero3d): build, `render.mjs`, `look.py`, `lint.mjs`.
3. `resources/mg-styles-15/lib/audio/mgaudio/`: score + SFX, `qc.py`.
4. `video-director/scripts/storyboard.mjs`, `text_overlap.mjs`, `motion_principles.mjs`, `cues.py`.
5. `.agents/skills/motion-critic/`: `critic_scan.py --cues` + jury rubric (CICLOPE).

## 4. Shot-by-Shot Timeline
Cuts (hard, on motion): 5.4 s (wide noon → low close on the glass), 7.6 s (glass close at dusk → low-angle night on the bottle alone), 9.0 s (night → the dawn pour frame), 11.6 s (pour → end card, match on the bottle's swing). Board r2 fixes (B5, B6) re-staged beats 4-6.

| Time | Role | Imp | Buys: the viewer… | Picture (text covered) | Motion | Copy | Sound | Seam out | Rule |
|---|---|---|---|---|---|---|---|---|---|
| 0.0-2.8 s | hook | 2 | …sees ice go into this bottle at sunrise and reads the promise | macro, high angle: the open bottle mouth fills the lower half (0.9 W), three ice cubes already falling through a peach dawn sky into it; driftwood cap drops and twists shut; camera cranes up and back until the whole set (bottle, glass of ice, plank, sea) sits in frame | cubes fall (gentleIn, 10 f each, 3 f stagger) · cap twist 270° softLand 12 f · crane pull-back 1.0-2.4 s softInOut (hook → wide) · sun clears the horizon | "Cold" (370 px, the thesis word) over "all day." (150 px), words rise 6 f apart from 0.9 s | surf bed; ice clink 0.35 s; cap thread tick 1.2 s | shadow starts its sweep (carried) | PL0017 |
| 2.8-5.4 s | proof | 1 | …watches a whole morning pass: the shadow swings and shortens, the plain glass sweats and its ice shrinks | wide 3/4 view, locked: sun climbs to the top of frame, the bottle's shadow swings from long-right to a short pool under it; the glass beside it beads with sweat, its cubes shrink to half; sky bleaches white, heat haze ripples the sea | sun arc softInOut · shadow sweep 110° · copy exits up 3.2 s (accelExit 10 f) · exposure 1.0 → 1.25 | none | kalimba ostinato enters on 2.8 s; heat shimmer rises | cut at 5.4 on the shadow's motion | PR-B16 |
| 5.4-7.6 s | proof | 2 | …sees what heat does to an ordinary drink by afternoon | low close angle on the plain glass alone (bottle out of frame, board r1 B1): last sliver of ice gone, water still; beads run down; its shadow swings across the plank; sky turns amber | slow push 1.00 → 1.06 · shadow sweeps 70° fast · beads slide (gentleIn) · sun sets right | none | ostinato thins; a warm low drone | cut at 7.6 on the shadow still moving | PR-B16 |
| 7.6-9.0 s | turn | 1 | …feels a full night pass in a held breath: the ice inside has had 20 hours | low angle at plank level, the bottle alone against a deep-blue night sky with stars; moonlight rims its edge; the set is still | camera drift 1 px/f · moon key 0 → 0.6 · designed breath 8.2-9.0 s | none | music out; surf only (breath, near-silence) | first light at the left horizon | PL0347 |
| 9.0-11.6 s | proof (hero) | 3 | …sees ice from yesterday's sunrise pour out still sharp and still clinking: cold all day, proved | next dawn, a vertical frame with sky above the set: the cap twists off and lands on the plank; the bottle turns about its own centre in one 17 f arc up and over the glass to -149° (mouth down); a clear stream and three sharp cubes drop into the warm glass; frost climbs the glass from its base; a cold-white flash; camera pushes in 1.00 → 1.14 | anticipation dip 5 f · cap off softLand 9 f + arc 12 f · bottle arc 17 f softInOut (centre on one Bezier, rotation lags 1 f) · cubes 4.5 f apart · frost 15 f · landed pose held 0.9 s with stream, vapour, bobbing cubes | none | silence, then clink ×3 at 10.38/10.53/10.68 s, pour, full chord on 10.38 s | bottle starts swinging upright; cut mid-swing at 11.6 | PR-E23 |
| 11.6-15.0 s | cta | 2 | …gets the name of the thing that did it | low-angle wide: the bottle (centred) completes its swing and settles upright (one overshoot) on the plank against a pale morning sky, the frosted glass beside it, the cap on the plank; "Driftwood" (200 px) lands where "Cold" stood, URL (92 px) beneath | bottle settle snapSettle 14 f · name words rise 5 f apart at 12.0 s · URL 12.5 s · slow recede 1.00 → 0.97 · sun keeps rising | "Driftwood" / "driftwood.example" | one soft clink as the name lands (12.0 s); glock note rings; tail to silence | end (hold 1.0 s, sun moving) | PL0118 |

## 5. Step-by-Step Build Commands
0. Preflight: `.venv\Scripts\python.exe .agents/skills/video-director/scripts/doctor.py` (READY, motionmaxxing ready).
1. Blocking pass: `film/index.html` (template, 1080x1920) + `film/runtime/`; key poses per beat; `node .agents/skills/video-director/scripts/storyboard.mjs projects/bench-b2-6c04c8f/film/index.html --plan projects/bench-b2-6c04c8f/PLAN.md --notes projects/bench-b2-6c04c8f/board/notes.json`.
2. Hero polish, then the rest; draft `node .agents/skills/motionmaxxing/scripts/render.mjs film/index.html film/draft.mp4`.
3. Score `film/audio/score.py` (mgaudio) → `film/audio/mix.wav`; final `render.mjs ... film/final.mp4 --audio film/audio/mix.wav`.

## 6. Mandatory QA Gates & Creative Review
1. `look.py film/final.mp4 --expect 15 --expect-audio` (G0, G2, G3), `lint.mjs` (G5), `text_overlap.mjs`, `motion_principles.mjs` (canvas motion: UNVERIFIED, judged on render), G1/G4 by eye.
2. `ffprobe` 1080x1920 @ 30, 15.0 s; -14 LUFS, ≤ -1.1 dBTP.
3. `critic_scan.py film/final.mp4 --out critic/rN --expect 15 --hero 10.9 --cues cues.json`: zero FAIL; peak within ±0.75 s of 10.9 s.
4. Jury (CICLOPE), 3 passes (weight, overlap, staging), blind A/B before rounds 2-3.
5. Creative review: cover the logo (the plank + cap still say Driftwood) · mute (sunrise ice → day → still-ice pour) · frame 0 in motion · hero strongest frame · 1 of 6 beats at importance 3 · every seam carried, no crossfades between scenes · accent only on ice/frost · zero banned props/copy · final frame reads at 480 px wide.
