# LESSONS

What independent juries said this repo's films get wrong, as rules the next film follows. `video-director` reads the last 10 entries at step 2 and appends one at delivery (step 8). Append only; never edit an earlier entry.

Entry format: `## YYYY-MM-DD · <slug> · <engine> · jury <total>/10 (<lens>)`, then lowest dimensions, then rules.

---

## 2026-11-27 · motion-designer-hype · motionmaxxing · jury 7.05/10 (Motion Awards)
Lowest: World/Light 6, Originality 6, Idea 7, Motion Craft 7, Design 7 (r1 6.65 → r2 6.70 → r3 7.05; capped at 3 rounds).
- **Peak at the hero**: the drop needs the largest luma event of the film (a 2-frame light-out, then the key light) or the measured energy peak lands in the build instead (r1 peaked at 49 %).
- **Hero = one readable move**: a 0.5 s collapse reads as a hit, not as "order arriving". Make it one continuous move of ~14-22 f with a ≥0.5 s held poster frame inside an 80 px margin.
- **No clipped text**: fade long lists into the ground; size terminal lines so the longest one keeps an 80 px right margin at the end of its push.
- **Build the end mark from the film's material**: a stock wordmark on a flat ground scored "generic" in every round; grain alone does not keep a hold alive.
- **Chaos must be choreographed**: cap ~7 sharp elements at once, 3 parallax depths; random overlaps read as mush, not as "too many".
- **Proof beats show transformation, not readouts**: two terminal panels in a row read as a slide deck.
- **Seek-safety**: two keyframes on the same frame are not seek-safe (selfTest mismatch); hold for one frame instead.
- **AAC headroom**: master to -2.5 dBTP before an AAC mux; AAC adds ~1.2 dB of true peak on hard transients.

## 2026-11-28 · bench-b1-e9ebd82 · motionmaxxing · jury 6.95/10 (Motion Awards)
Lowest: Originality 6; Idea, Story, Craft, Design, World, Sound all 7 (r1 6.95 → r2 6.95; stopped at 2 rounds because r2 did not raise the total, although a blind A/B picked r2 clearly).
- **A held poster is not a hero**: a 0.5 s+ still after a 20 f move read as "a 0.25 s flash, then a still" in both rounds. Keep the hero moving through its whole window (energy above ~30 % of peak until the next beat), and take the poster frame mid-move, not as a hold.
- **Show the product's output, not its menu**: names, a prompt and an orange pick are text about the product. The control half needs real output being made (a title, a chart, a 3D turn) carried by the same move. Recycling the film's own opening frames read as a callback, not as proof.
- **Accelerate from the first cut and protect the headline zone**: cuts of 2.5 / 2.0 / 1.5 s in the first 6 s read as an equal-density build. Start at ≤ 2.0 s and halve each beat. Keep flood words out of a clear zone around the copy, and keep crash-in words inside a 120 px margin (collisions at 1.5 s and 8 s were marked as craft flaws).

## 2026-11-29 · bench-b1-3ff20ef · motionmaxxing · jury 6.8/10 (Motion Awards)
Lowest: Design & Typography 6, Originality 6; Idea, Story, Craft, World, Sound 7 (r1 6.75 → r2 7.15 → r3 6.8; shipped v3 as the winner of the last blind A/B; capped at 3 rounds).
- **Make the thesis the image, not a caption**: three 60 px lines at the frame bottom read as footnotes to the r3 jury ("the film's argument is a footnote"). In a hype cut, set the one claim at ~9 % H and let it carry a cut (one word per cut in the last bar before the breath).
- **Give exits a wind-up and an ease to rest**: `motion_principles` scored 58 % dead stops on the first build (accelExit exits fading to 0, a typing caret, a linear drift). A 2-3 f wind-up plus an ease to rest on every removal took it to 2 %, and Motion Craft rose from 6 (r1) to 7. Run it before the first draft, not after.
- **Showing other output is not the product's voice**: a wall of the repo's own gallery looks read as "a showreel of other styles" (Originality 6 in r3). The control half needs the film's own made thing, not a borrowed demo; the prompt returning under the result (bookend) won its A/B.

## 2026-11-29 · bench-b2-2307953 · motionmaxxing · jury 7.2/10 (CICLOPE)
Lowest: Idea, Craft, Design, World, Originality 7 (r1 6.6 → r2 7.2; r1's weight fixes lost a blind A/B and were rolled back; stopped before r3 at the usage limit).
- **A frame-diff peak goes to the biggest cut, not the hero**: the macro → wide cut at 2.4 s out-measured the cap opening until the hero got a frame-wide light event (a 3 f cold wash at 0.9 that decays within 14 f). Keep hook light changes small, and run `critic_scan` on draft 1 before any jury sees it.
- **A screen-blend light wash greys whatever sits under it**: the hero cap went "flat grey" in two rounds. Keep the wash off the secondary object, or put it under that object's layer.
- **Weight fixes can lose to the version that already had them in spirit**: the A/B judge preferred v1's tumbling cube and its cap at rest under the name over a rolling cap and a flattened cube. Refute every fix against the protected strengths before building it.

## 2026-12-05 · bench-b2-6c04c8f · motionmaxxing (+ hero3d) · jury 7.5/10 (CICLOPE)
Lowest: Idea 7, Design 7, Originality 7; Story 7.5, Craft 7.5, Sound 7.5 (r1 6.4 → r2 7.4 on byte-identical v1 after r1 rollback → r3 7.5 on draft9; lost blind H2H clearly to `bench-b2-2307953`).
- **Unanchored juries drift up to +1.0 on identical renders**: r1 scored `v1` at 6.4 and r2 scored the exact same byte-identical `draft7.mp4` at 7.4 (+1.0 drift, ~3× the bench's ±0.35 assumption), and the 7.5 final still lost a clear blind head-to-head to 7.2 (`bench-b2-2307953`). Anchor revision rounds to the prior round's dimension scores (delta only on concrete visual/audio diff) and treat blind A/B as the primary signal.
- **Verify moved props on a beat strip before rendering a weight pass**: for the second consecutive b2 run, r1 weight fixes (`draft8`) lost blind A/B and rolled back because the tossed cap crossed the bottle silhouette during the tip and sat half-clipped at the left frame edge through the pour. Check every edited beat on a fast contact strip for margin clipping and silhouette clearance before paying for a full render and jury.
- **Close the WebGL/Canvas `UNVERIFIED` gate blind spot**: `motion_principles.mjs` reported `UNVERIFIED` on 100% of the frame (DOM tracking cannot see Three.js actors), allowing `draft8`'s cap edge-clipping and crossing to pass unflagged. 3D/Canvas films need actor telemetry or rendered-frame motion/edge-clipping diagnostics, not a silent `UNVERIFIED` bypass.
- **Step 4.5 boards fix layout & safe zones, not procedural 3D physics**: 2-round storyboard review delivered clear wins on mobile end-card legibility, 9:16 safe-zone hierarchy, continuous on-bottle branding, and one-message copy discipline, yet `6c04c8f` lost H2H clearly because its hero action (floating tilted pour + opaque rod-like liquid stream + cap UV seam + pearl beads) exceeded procedural Three.js craft; pick hero physics you can render with tactile photoreal fidelity (like `2307953`'s brushed-rim unseal + curling mist).
- **Isolate world/SFX tracks from `music` in `mgaudio` for designed breaths**: tracks defaulting to `group="music"` dragged surf/clinks/pour down during breath automation (leaving the 8.2–9.0 s breath at -28.7 dBFS and crushing the surf bed to -70 dBFS) until surf/heat moved to `world` and foley to `sfx` (-38.5 dBFS PASS).
