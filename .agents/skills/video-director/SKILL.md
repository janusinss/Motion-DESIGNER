---
name: video-director
description: Default entry point inside Motion-DESIGNER for making, directing, or finishing any video end to end - launch film, fast-paced/hype launch cut, ad or commercial spot, social reel, explainer, logo sting, product demo, title sequence, music/lyric video, data story, art loop, teaser, or 3D product hero. Runs preflight, directs the concept (video-prompt-enhancer engine), locks ONE engine (motionmaxxing, cinetic, HyperFrames, Remotion, anidoodle, huashu-art-motion, Manim, Blender) and checks the concept against that engine's own bans, boards every beat as directional panels plus an animatic for sign-off before motion polish, builds the hero moment first, runs the engine's native gates, sends the render to an independent motion-critic jury for up to 3 revision rounds, and delivers final.mp4 + NOTE.md. Use this before reaching for hyperframes, cinetic, motionmaxxing, or any global video skill whenever the request is "make/create/build/render a video" in this repository. For a plan only, it hands off to video-prompt-enhancer.
---

# Video Director

You are the director running the whole job. You choose the order of work and which engine builds it. The craft lives in the existing skills; this skill makes sure they run **in the right order, with one engine, and are judged by someone else**. Read `AGENTS.md` §1.5 (Creative Director Protocol): this skill is its executable form.

`REPO` = repository root. `ENGINE` = `.agents/skills/<locked engine>`. Windows: Python is `.venv\Scripts\python.exe` (never `python3`), `.sh` scripts run with `& "C:\Program Files\Git\bin\bash.exe"` in PowerShell (never the WSL `bash`). motionmaxxing step 0 (`providers.sh`) does not know Windows Chrome paths; use `doctor.py` (step 0 below) instead.

## 0. Preflight (≈30 s)
```powershell
.venv\Scripts\python.exe .agents/skills/video-director/scripts/doctor.py
```
```bash
.venv/bin/python .agents/skills/video-director/scripts/doctor.py
```
It lists which engines are ready. A blocked engine is not an option in step 3; say so in one line and route around it. Missing ElevenLabs key: no VO/generated music; use CC0 + `librosa`, or `mgaudio`.

## 1. Classify the request
| Signal | Do |
|---|---|
| "plan / enhance / direct / write a prompt" only | Hand off to `video-prompt-enhancer` and stop after its Prompt-Plan. |
| "critique / review / judge" an existing video | Hand off to `motion-critic`. |
| "clone / match / copy this animation" from a live site or Lottie/WebGL | `reanimate` first (needs Bun), then this flow from step 5. |
| "recreate / remake this video" from a video file | `reverse-any-video` (HyperFrames, frame-by-frame check against the original). |
| "an episode in the style of" (collage, finance, science, 3D brand, true-crime explainers) | `style-sampling` (HyperFrames). |
| port existing Remotion / Motion Canvas / Lottie / Manim work | `remotion-to-hyperframes`. |
| a deck or live presentation, not a rendered video | `slideshow` (HyperFrames). |
| make / create / build / render a video | Continue below. |

Map the brief to one playbook in `.agents/skills/video-prompt-enhancer/references/creative-direction.md` Part C: C1 launch · **C1b fast-paced / hype launch** · C2 ad (6/15/30 s) · C3 explainer · C4 sting · C5 social · C6 demo · C7 titles · C8 music · C9 data · C10 art loop · C11 teaser · C12 3D hero.

## 2. Direct (concept before tools)
1. Read the last 10 entries of `LESSONS.md` (repo root). Each is what an earlier jury said this repo's films get wrong; plan against them.
2. Ask the 2-4 scoping questions from `video-prompt-enhancer/references/interview-bank.md`, only for decisions the brief leaves open, with at least one creative question. In Claude Code use `AskUserQuestion`, with the recommended option first. If the brief already answers them, skip the interview and state your assumptions.
3. **References & look** (before any concept). Pick 2-3 references that set the bar, and write what you take from each into `projects/<slug>/REFERENCES.md` as numbers and rules, never as copied content:
   - Start at the look catalogue `references/looks/INDEX.md`: 15 rendered looks with the video types each fits, the engine that builds it here, and measured grammar; `references/looks/metrics/<look>.json` is ready to pass as `critic_scan.py --reference`.
   - Look sources: the rendered gallery `resources/mg-styles-15/videos/*.mp4` (15 styles, MIT), `anidoodle/references/styles/INDEX.md` (31 style cards), `huashu-art-motion` style cards (36), a `hyperframes-registry` search, or a clip the user supplies.
   - Measure each clip's grammar (shot band and spread, cut sync, curve mix, density, tempo): `.venv\Scripts\python.exe .agents/skills/cinetic/scripts/like.py measure <clip> --out projects/<slug>/refs/<name>`. Its `like.json` is the target for steps 2.5 and 7. Borrow grammar, never shots, text, logos, colours or music.
   - Per beat, pull the human rule: `.venv\Scripts\python.exe .agents/skills/motionmaxxing/scripts/precedent.py query --beat hook|turn|proof|cta --content ui|type|logo|number|3d --text "<what the beat does>"`; write the one adopted rule id into the beat table.
   - Brand film from a URL: `node .agents/skills/motionmaxxing/scripts/brand.mjs <url>` for real colours, fonts and logo.
   - Reference clips stay out of git (a user's clip is private; `refs/` holds only the measured JSON).
4. Run the 10-move Direction Engine (`creative-direction.md` Part A, including **Move 4b**) and apply the matching Part C playbook.
5. Write `projects/<slug>/BRIEF.md` (PAGE, one true thing, format) and `projects/<slug>/PLAN.md` (the `plan-template.md` sections 0-4). Unlike the planner, you continue building after the plan.
6. **Plan-check** before any build; fix every FAIL in the text, where it is cheap:
   ```powershell
   .venv\Scripts\python.exe .agents/skills/video-director/scripts/plan_check.py projects/<slug>/PLAN.md --like projects/<slug>/refs/<name>/like.json
   ```
   It fails a plan calmer than the brief's words, a missing `Hero moment` timing spec or a hero outside 55-80 %, a missing `Sound arc`, a beat table that leaves time uncovered or repeats one length more than 4 times, a C1b plan missing a designed breath or drop/hit, or a non-C1b plan with neither breath nor drop/hit, and warns if `engine-ban check: PASS` is omitted. UNVERIFIED means the plan does not say it: write it in.

## 3. Lock ONE engine (Move 4b)
| Video type | Default engine | Switch when |
|---|---|---|
| C1 launch · C1b hype · C2 ad · C4 sting · C11 teaser | `motionmaxxing` (brand URL capture, seek-safe GSAP, `look.py` + `lint.mjs`) | the brief wants Remotion, house scenes, a licensed track, chapters → `cinetic` |
| C6 demo / UI walkthrough | `cinetic` (UI walkthrough + feature-loop formats) | bespoke brand-voice film from a URL → `motionmaxxing` |
| C5 social / reel | the C1/C2 engine at 1080x1920, composed for 9:16 | an illustrated loop → `anidoodle` |
| C3 explainer | `anidoodle` (EN), `huashu-art-motion` (ZH / bilingual), Manim (math) | captions over a React build → `remotion-best-practices` |
| C7 titles · C12 3D hero | `blender-core` → `blender-workflow-recipes`, then 2D type in the promo engine | — |
| C8 music · C10 art loop | `anidoodle` / `resources/mg-styles-15/` (+ `three.quarks` for audio-reactive) | lyrics-led → `remotion-captions` |
| C9 data story | Manim (`Text`/`MarkupText`) or `huashu-art-motion` `t3_finance_chart` | charts / maps from ready blocks → HyperFrames + `hyperframes-registry` |
| Captioned vertical clips, overlays, title cards, a Figma design brought to life | `hyperframes` (+ `hyperframes-registry` blocks, `figma`) | a bespoke brand film from a URL → `motionmaxxing` |

**HyperFrames** (`hyperframes`, `hyperframes-cli`, `hyperframes-registry`, `media-use`) is a full engine here, not a runtime under the others. Pick it when a ready block (one of ~450: captions, charts, maps, transitions, kinetic type) or its audio mixer does the hero job better than hand-building. Before hand-building any named visual (CRT, glitch, film grain, chart, terminal window) in any engine, search `hyperframes-registry` first. Its native gate is `npx hyperframes check --json` plus `snapshot --review` → `REVIEW.md`. HyperFrames' house style never overrides `motionmaxxing` or `cinetic` rules in a film locked to those engines.

Then read `ENGINE/SKILL.md` in full and check the concept against **its** ban list (motionmaxxing "Never ship", cinetic "Hard bans"). Where engines disagree (serif type, colour floods, word timing, centred lines, generated music), the locked engine wins; never mix the two promo engines' rules in one film. Write `engine-ban check: PASS` (or what changed) into `PLAN.md`.

## 4. Lay out the project
```
projects/<slug>/
  BRIEF.md  PLAN.md          # step 2
  REFERENCES.md  refs/       # step 2.3 (measured grammar JSON only; reference clips stay out of git)
  film/                      # the engine's own layout (motionmaxxing: index.html, runtime/, STORYBOARD.md, audio/, look/)
  board/                     # step 4.5: board.jpg + board.json kept; panels/ and animatic.mp4 regenerate
  critic/                    # motion-critic output per round: critic/r1, critic/r2 ...
  NOTE.md                    # delivery note (engine format), written last
```
- `motionmaxxing`: copy `ENGINE/templates/film.html` → `projects/<slug>/film/index.html` and `ENGINE/runtime/` → `projects/<slug>/film/runtime/`.
- `cinetic` (from `ENGINE`, absolute target path): `& "C:\Program Files\Git\bin\bash.exe" scripts/new-film.sh "<REPO>/projects/<slug>/film" --name "<Product>" [--size 1080x1920] [--pace crisp] [--bpm N]`. Set `PYTHON` to the venv interpreter first (`$env:PYTHON = "<REPO>\.venv\Scripts\python.exe"`, or `export PYTHON=<REPO>/.venv/bin/python`), or cinetic picks a system Python without `soundfile`/`cv2`. `earshot` (cinetic's sound listener) lives in its own venv (`EARSHOT_PYTHON`); without it the sound check is advisory.
- Remotion (direct): `remotion-create` (per-project `npx`; nothing installs at the repo root).
- Others: follow `ENGINE/SKILL.md`; keep outputs under `projects/<slug>/`.

## 4.5 Board before motion (≈20 min)
A directional storyboard catches staging, hierarchy and idea problems while they cost minutes; after motion polish they cost a jury round. Earlier juries' top notes (copy dwarfed by the image next to it, eight near-identical panels in a row, an idea the frames do not say) were all visible on a board of the first draft.
1. **Blocking pass.** In the engine's own source, put every beat's key pose at its time with plain moves: one ease, no overshoot, no secondary motion, no grain or particles. Final copy at final size; placeholder art is fine. Sound: the planned track, or a click on the beat grid. This pass is the skeleton every later step polishes; it is not thrown away.
2. **Board** (≈35 s for an HTML film):
   ```powershell
   node .agents/skills/video-director/scripts/storyboard.mjs projects/<slug>/film/index.html --plan projects/<slug>/PLAN.md [--notes projects/<slug>/board/notes.json] [--vector-dt 0.15]
   ```
   One panel per beat-table row at its key pose (70 % into the beat, or `pose` per beat in the notes), with yellow arrows for every move measured from the page: path from start through pose to end with IN/OUT, zoom ticks, rotation, camera PUSH/PULL/PAN, cut count. Under each panel: the beat's buys, copy, motion and sound from `PLAN.md`. Out: `board/board.jpg` (the sheet), `board/board.json`, `board/board.html`, `board/panels/`, and `board/animatic.mp4` (panels held for their beats, cut on the beat, with `film/audio/mix.wav` when it exists).
   - **Canvas / WebGL scenes**: when `--notes` is absent, `storyboard.mjs` automatically reads `window.__motionActors(t)` (when exposed) or computes dominant optical-flow motion vectors (`t` → `t + 0.15 s`, override with `--vector-dt`) and camera tags via `visual_motion.py`, drawn as cyan arrows (disable with `--no-auto-arrows`). Add `board/notes.json` only when you want to override poses or annotate planned intent: `{"beats":{"3":{"pose":6.1,"note":"fog radiates from the cap","arrows":[{"from":[540,900],"to":[540,300],"label":"rise"}]}}}`, coordinates in film pixels.
   - Engines without a seek-safe HTML page (cinetic Remotion, anidoodle, Manim, Blender): render one still per beat at its pose time with the engine's still command into `board/panels/`, tile them (`ffmpeg -i p%02d.jpg -vf tile=3x<rows> board.jpg`), and write each beat's move under its panel as one line: subject, direction, IN/OUT.
3. **Board review** in a fresh subagent that did not build the film, against `references/board-review.md`, in **two messages**. The first gives the board paths, lens and format, and asks only for the retelling: what the film says, its peak panel, its poster panel. Once that is back, `SendMessage` the same subagent the one true thing and the planned hero beat, and ask for the B1-B10 checklist. The one true thing never goes in the first message; a retelling that has already seen it proves nothing. Fix every FAIL in the blocking pass, then re-run the board.
4. **Sign-off.** Show the user `board.jpg` and `animatic.mp4` with the review verdict and get a yes before motion polish. The board is where staging, hierarchy and the order of beats change; the hero clip in step 5 is where the feel of the move changes. motionmaxxing's `film/STORYBOARD.md` stays the written source; the board is its picture.

## 5. Hero first
Polish the hero moment (60-75 % of runtime) and its hardest seam **before any other beat**, on top of the signed-off blocking pass. Render 3-5 stills around it and look at them, then render the hero **as a 2-3 s clip with its sound** (stills cannot show whether a move reads at speed). Show the user the clip and the poster still and get a yes before building the rest; this is the riskiest decision in the film and the cheapest place to change it. If it does not read at speed, change the idea or the staging now. The rest of the film is built around a hero that already works.

Hero craft (from earlier juries, `LESSONS.md`): the hero is ONE continuous move a viewer can follow, landing on a held frame of at least 0.5 s; the poster frame keeps every element inside an 80 px margin; each act gets its own light event; the end mark is built from the film's own material, not set as a stock wordmark.

**3D Material / UV / Fluid Craft Gate (mandatory on WebGL, `hero3d`, and Blender builds)**: before building the rest of the film, render and inspect **1:1 full-resolution hero crops** covering the primary material seam, the fluid/particle peak, and the on-product brand mark. Reject and fix immediately if any of these appear:
- visible UV seams or stretched cap/wrap textures;
- rigid, rod-like fluid or pour primitives (replace with layered droplets, tapered ribbons, vapour, or a real fluid/particle sim);
- plastic or pearl-like condensation beads or flat single-specular shading;
- cropped or edge-clipped brand marks/logos on the hero object.

Cinetic films: run `node ENGINE/scripts/film-diff.mjs` so the devices differ from the last three films.

## 6. Build, then the engine's native gate
Build the full film at target spec with the sound cut to picture, following `ENGINE/SKILL.md` step by step. Run the engine's own gate (`AGENTS.md` §6) and fix every FAIL before the jury sees it. Never self-certify from source code.

HTML films (motionmaxxing, mg-styles harness: any page with `window.__seek` or `window.renderAt`) also run the text-collision gate, about 5 s:
```powershell
node .agents/skills/video-director/scripts/text_overlap.mjs projects/<slug>/film/index.html --json projects/<slug>/critic/overlap.json
```
FAIL = the frame's headline is covered by other text for ≥ 0.2 s. That is what earlier juries marked as craft flaws (copy crossed by flood words, two crash-in words on top of each other), which no video metric catches. When `window.__motionActors(t)` is present, it also flags foreground 3D/Canvas actor boxes crossing headline DOM text (WARN unless `--no-actors`). Fix it: move, scale back or blur the other text/prop, or clear a zone around the copy. A deliberate overlap is allowed only with a one-line reason in `NOTE.md`. WARN lines list piles of equal-weight words; check them against craft rule K4.

Then the motion-principles check, the Motion Craft dimension measured before the jury sees it (3-15 s):
```powershell
node .agents/skills/video-director/scripts/motion_principles.mjs projects/<slug>/film/index.html [--video projects/<slug>/film/final.mp4] --cues projects/<slug>/cues.json --json projects/<slug>/critic/principles.json [--margin-px 80] [--visual-fps 12]
```
It also accepts a rendered `.mp4` directly (`motion_principles.mjs film/final.mp4 --cues cues.json`). It tracks every moving actor (DOM elements, `window.__motionActors(t)`, or automatic `visual_motion.py` optical-flow + silhouette fallback whenever `--video`/`.mp4` is passed or `<canvas>` covers >40 % without `__motionActors`) and checks:
- **follow-through**: big moves that overshoot and settle, ease to rest, or hit a dead stop. FAIL when more than half are dead stops.
- **anticipation**: wind-ups before big moves.
- **stagger**: 3+ actors starting on one frame in one direction.
- **focus**: seconds with 3+ prominent actors moving at once.
- **hero size**: the largest actor at the poster time. FAIL below 12 % of frame width.
- **edge_clip & text_collision**: FAIL when a salient foreground prop/actor unexpectedly clips a frame margin (`--margin-px`, default 80 px) or collides with headline text/silhouette (stops `draft8`-class tossed-prop edge clips before full render).

**Canvas / WebGL Telemetry Hook (recommended on every Three.js / Canvas film)**: expose a 3-line pure function returning actor boxes in viewport px (top-left origin) so `motion_principles.mjs`, `text_overlap.mjs`, and `storyboard.mjs` have sub-pixel precision instead of optical-flow approximations:
```js
// Required: id, x, y, w, h (viewport px; off-screen coords allowed).
// Optional: opacity (default 1), scale, rotation (rad), role ('hero'|'prop'|'text'|'camera'|'background'), allowEdgeClip (default false — set true only for intentional off-screen exits/entrances).
window.__motionActors = (t) => [
  { id: 'hero', x: 320, y: 610, w: 190, h: 640, opacity: 1, role: 'hero', allowEdgeClip: false },
];
```

Earlier juries' "a flash, then a still" and "a dense wash" show up here as dead stops with 0 % anticipation and as focus overload. Fix every FAIL; give the hero and each hit a wind-up and a settle; offset grouped starts by 2-4 frames; keep moved props inside the frame margin unless `allowEdgeClip: true` is intentional.

## 7. Independent jury (max 3 rounds)
The maker does not judge its own film. First write the film's cue sheet (one clock for picture, sound and QA; schema `references/cues.schema.json`) from the engine's own timing plus `PLAN.md`:
```powershell
# motionmaxxing (render.mjs events) | cinetic: from-cinetic film/out/cues.json | anidoodle: from-anidoodle out/<film>.cues.json
.venv\Scripts\python.exe .agents/skills/video-director/scripts/cues.py from-events projects/<slug>/film/final.mp4.events.json --plan projects/<slug>/PLAN.md --hits "<t>:drop,<t>:logo" --breath "<t0>-<t1>" --hold "<t0>-<t1>" --out projects/<slug>/cues.json
```
In Claude Code, run `motion-critic` in a **fresh subagent** that did not build the film. Give it only the paths, the planned numbers and the target lens:
```powershell
.venv\Scripts\python.exe .agents/skills/motion-critic/scripts/critic_scan.py projects/<slug>/film/final.mp4 --out projects/<slug>/critic/r1 --expect <s> --cues projects/<slug>/cues.json [--reference projects/<slug>/refs/<name>/critic.json] [--baseline-critic projects/<slug>/critic/r<N-1>/critic.json]
```
(scan a reference clip once with the same script to get its `critic.json`). `critic_scan.py` always emits `sheet.jpg`, `energy.png`, **`audio.png`** (RMS loudness envelope, spectral brightness, audio onsets, visual cuts, and `cues.json` breath/drop/tail windows), and `critic.json` (with `video_sha256`, audio-arc metrics `dynamic_range_db`/`breath_drop_db`/`hero_impact_db`/`tail_decay_db`/`spectral_balance`/`cut_onset_median_ms`, palette-aware `blue_purple_slop`, and `baseline_delta` when `--baseline-critic` is passed).
The jury is **design-blind**: it gets the render, `sheet.jpg`, `energy.png`, `audio.png`, `critic.json`, the event log, the planned duration and hero time, and the lens, never `PLAN.md`, `BRIEF.md` or the source, so it judges what is on screen and not what was meant. When `REFERENCES.md` measured a clip, also pass its `like.json` path so the jury can quote the grammar gap.

Rounds follow the **three passes** in `motion-critic/references/jury-rubric.md` (Round Protocol 6): r1 fixes **weight**, r2 **overlap**, r3 **staging**. The jury scores every dimension each round, but its fix list covers only that round's pass, plus any Critical item or FAIL. Tell the jury which pass the round is.

**Mandatory Pre-Render Weight/Staging Refute Gate (before ANY r1/r2/r3 full render)**: weight and staging passes historically regressed blind A/B when a moved prop clipped a frame edge or crossed the hero silhouette (`b2-6c04c8f` `draft8`, `b2-2307953`, `b1-3ff20ef`). Before rendering a full draft MP4 on any revision pass:
1. Render a **5-frame fast motion contact strip** across every edited beat (e.g. `node .agents/skills/motionmaxxing/scripts/render.mjs projects/<slug>/film/index.html --still t0,t1,t2,t3,t4 projects/<slug>/film/refute`, tiled and inspected by eye).
2. Run `motion_principles.mjs` (checking `edge_clip`, `text_collision`, `follow_through`) and `text_overlap.mjs` on the edited source.
3. **Abort and refine immediately** if any moved prop clips a frame margin (`edge_clip` FAIL), crosses headline copy (`text_overlap` FAIL/WARN), or muddies the hero silhouette — never waste a full render, blind A/B, or jury round on a broken trajectory.

Apply that round's fixes (Critical items first, plus at least one fix that raises the idea), clear the Refute Gate, and re-render. **Order for rounds 2 and 3: blind A/B first, anchor-locked jury second.** Compare the new draft with the previous one blind, before any jury sees it, so a revision cannot regress unseen and no jury scores a draft that is about to be rolled back:
```powershell
.venv\Scripts\python.exe .agents/skills/motionmaxxing/scripts/blind_review.py projects/<slug>/critic/ab --round "r1 vs r2" <prev.mp4> <new.mp4>
```
(the user, or a fresh subagent that only opens `index.html`, picks; the key stays hidden until then). On `r2`/`r3`, pass `--baseline-critic projects/<slug>/critic/r<N-1>/critic.json` to `critic_scan.py` and enforce **Anchor-Locked Revision Scoring** (`motion-critic/references/jury-rubric.md`): the jury starts from `r<N-1>`'s dimension scores, inspects `audio.png` + `energy.png` + `sheet.jpg` + `--baseline-critic` deltas, and only changes a dimension when a concrete visual/audio diff justifies the delta (`[IDENTICAL RENDER]` carries scores forward unchanged — eliminating `+1.0` drift). Ship when every dimension is ≥ 8, Idea + Motion Craft are ≥ 9, and no check FAILs. If the blind A/B prefers the earlier round, roll that round's changes back and say so, then build the next pass on the earlier draft; only a draft that won its A/B is judged into `critic/r<N>`. Keep every losing draft in `critic/ab/` (never overwrite it). Stop after round 3, or when a round neither raises the total nor wins its blind A/B, and report the scores honestly. Ship the version that won the last A/B.

## 8. Deliver
- `final.mp4` at spec (verify with `ffprobe -v error -show_format -show_streams`), the editable source, and `NOTE.md` in the engine's format: the one idea, beats and what each buys, what is real vs illustrative, gate numbers quoted from scripts, the jury scores per round, and what you would still improve.
- Other aspect ratios are **re-composed** from source at the new size, never letterboxed or centre-cropped.
- Licences: record every CC/licensed asset with its attribution in `CREDITS.md`. Copyrighted audio never goes into the repository.
- **Lessons**: append one entry to `LESSONS.md` (repo root): date, slug, engine, final jury total and lowest dimensions, and the 1-3 fixes that moved the score most or that the cap left undone, each as a rule a future film can follow. Never edit earlier entries.
- Ask before pushing, before any paid API spend (ElevenLabs, image generation, HeyGen generation via `media-use`), and before downloading binaries. HyperFrames asks once whether to send its usage note; respect the answer.

## Time budget (for a 15-30 s film)
Preflight + direction 15 % · board signed off by 25 % · hero clip by 35 % · full draft with sound by 50 % · gates + jury rounds 50-85 % · final render + NOTE 85-100 %. A 2 h job keeps this shape; renders are slow, so cut every later look from one early full draft.
