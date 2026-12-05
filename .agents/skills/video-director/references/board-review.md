# Board review (step 4.5)

Run in a fresh subagent that did not build the film. It judges **staging, hierarchy and the idea** from the board, never polish: placeholder art, plain eases and missing grain are expected at this stage and are not marked down.

## Two messages, so step 1 stays blind
The director sends the review in two parts and never puts the one true thing in the first:
1. **First message**: the paths below plus the lens and format. Instruction: do step 1 only, then stop.
2. **Second message** (Claude Code: `SendMessage` to the same subagent), sent only after the step 1 answer is back: the one true thing from `BRIEF.md` (one line), and a request for the match verdict and step 2.

The reviewer never opens `BRIEF.md`, `PLAN.md` (beyond the captions on the sheet) or the source.

## Inputs
- `board/board.jpg` (the sheet: one panel per beat; yellow solid arrows = measured DOM or `window.__motionActors(t)` moves, cyan solid arrows = auto-computed Canvas/WebGL motion vectors between `t` and `t + 0.15 s` when `notes.json` is absent, yellow dashed arrows = manual intended moves from `notes.json`).
- `board/panels/pNN.jpg` and `pNN_clean.jpg` (full-size panels, with and without arrows) for judging copy size and subjects.
- `board/board.json` (beat times, pose times, marks per panel, and `cuts`: every cut time read from the page, so a blocking pass shows its cuts before any render).
- `board/animatic.mp4` (panels held for their beats, cut on beat boundaries, with the score when one exists). It is for the user. A subagent cannot watch video, and the animatic cannot show cuts inside a beat, so judge B3 and B8 from `board.json`: beat lengths, pose times and `cuts.t`.
- The lens (Motion Awards, CICLOPE, Staff Pick, D&AD) and the format (16:9, 9:16).

## Step 1: retell before reading (first message)
From the panels and `board.json` alone, write:
1. one sentence on what the film says;
2. the panel number of its peak (where the eye should stop);
3. the panel you would use as the poster.

Stop there. In the second message the director gives the one true thing and the planned hero beat. **FAIL** when the retelling misses the one true thing, or the peak or poster panel is not the planned hero beat.

## Step 2: checklist (second message)
Each line gets PASS or FAIL with panel numbers. A FAIL needs a one-line fix.

| # | Check | FAIL when |
|---|---|---|
| B1 | **One subject per panel.** The eye lands on one thing within about 0.5 s. | Two equal-weight subjects, or the subject is unclear. |
| B2 | **Copy carries its beat.** Copy that the beat depends on is the panel's first or second read, on a clean ground. | An image or texture dwarfs it (copy cap height under about a third of the subject's height), or anything crosses it. |
| B3 | **Hook.** Panel 1 has a subject. For ads and hype cuts, the hook reads by 1 s in the animatic. | Panel 1 is empty build-up, a lone texture, or a logo with nothing said. |
| B4 | **Eye path.** Arrows chain across cuts: an exit leads into the next entry, or a reversal is deliberate and visible. | Direction flips with no reason, or the eye has to search each new panel. |
| B5 | **Contrast between neighbours.** Scale, angle, layout or ground changes beat to beat; each act looks different. | 3 or more consecutive panels with the same layout, scale and direction. |
| B6 | **Hero is the poster.** The hero panel holds the film's biggest subject, one continuous move arrow, and everything inside an 80 px margin (no prop half-clipped on a frame edge or crossing over the hero silhouette). | Another panel is bigger or clearer, the hero arrow splits into several moves, or a foreground prop clips a frame border / muddies the hero silhouette. |
| B7 | **Every move earns its beat.** Each arrow serves the beat's "buys" caption. | A panel with 4 or more mark groups (focus overload), or a move that does nothing for its beat. |
| B8 | **Energy shape.** The cut rate (`board.json` `cuts.t` and beat lengths) follows the planned curve: a designed breath before a drop (C1b), the peak at 55-80 % of runtime. | Even cut rate throughout, or the peak sits outside 55-80 %. |
| B9 | **End card.** The last panel sits on a clean ground, is built from the film's own material, and reads at thumbnail size. | Busy ground, a stock wordmark, or copy that needs full screen to read. |
| B10 | **Safe zones (9:16).** Copy stays out of the bottom 20 % and the right-hand UI rail; moving props stay clear of frame edges and headline copy. | Any copy panel breaks the zone, or a non-exiting prop sits half-clipped on a frame edge / crosses headline copy. |

> **Canvas/WebGL pre-render check**: When `board/notes.json` is omitted on 3D/Canvas films, `storyboard.mjs` auto-draws cyan motion vectors (`t → t + 0.15 s`) and camera tags via `visual_motion.py`. Pair the board review with `motion_principles.mjs` (supports `window.__motionActors(t)` telemetry and zero-instrumentation visual fallback) to catch foreground edge-clipping, silhouette collisions, and dead stops before full render.

## Output
```
BOARD: SHIP-TO-MOTION | REVISE
Retelling: <one sentence> | peak: p<NN> | poster: p<NN> | matches the one true thing: yes/no
B1..B10: PASS/FAIL (panels) ...
Fixes (max 5, ranked): p<NN> - what - how
```
## Calibration (2026-12-02)
The bench b1 films were tested on their finished boards, each reviewed by its own fresh two-message reviewer. The b1 rerun had beaten the earlier b1 clearly in the blind head-to-head.
- The **retelling** separated them. The earlier film's retelling missed half its idea ("checks the plan and judges the render"); the rerun's matched.
- The **FAIL counts** did not separate them: 6 against 7.
- The rerun's reviewer independently found the jury's top two notes from the board alone: copy dwarfed by the image (B2), and eight near-identical race panels (B5, p8-p15).

So B1-B10 are a fix list, never a score. Never rank two films by their FAIL counts; the blind head-to-head does that.

SHIP-TO-MOTION needs step 1 to match and zero FAIL. Otherwise REVISE: fix the blocking pass, re-run `storyboard.mjs`, review again (max 2 board rounds, then show the user the open FAILs with the board).
