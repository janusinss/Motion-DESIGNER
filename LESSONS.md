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
