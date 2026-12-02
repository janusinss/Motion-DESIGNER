# Benchmark results

Append one row per brief per run; never edit a row. Scores are the final-round lens total from an independent, design-blind `motion-critic` jury. `Dims` = Idea / Story / Craft / Design / World / Sound / Originality / Technical.

| Date | Commit | Brief | Engine | Rounds | Lens total | Dims | FAIL / UNVERIFIED | Notes |
|---|---|---|---|---|---|---|---|---|
| 2026-11-27 | f95659f | b1 (pre-bench prompt, same brief) | motionmaxxing | 3 | **7.05** (Motion Awards) | 7/8/7/7/6/8/6/8 | 0 / 0 | Baseline before Director 2.0; `projects/motion-designer-hype` |
| 2026-11-28 | e9ebd82 | b1 | motionmaxxing | 2 (stopped: r2 did not raise the total; blind A/B picked r2 clearly) | **6.95** (Motion Awards) | 7/7/7/7/7/7/6/8 | 0 / 0 scan (jury: 1 UNVERIFIED, audio tail judged from metrics) | ~40 min wall-clock; r1 6.95 → r2 6.95; `projects/bench-b1-e9ebd82` |
| 2026-11-29 | 3ff20ef | b1 | motionmaxxing | 3 (r1 6.75 → r2 7.15 → r3 6.8; every round's blind A/B checked; first r2 draft lost to r1 and its act-1/collapse fixes were rolled back; shipped v3, winner of the last A/B) | **6.8** (Motion Awards) | 7/7/7/6/7/7/6/8 | 0 / 0 (`critic_scan --cues` all PASS; motion_principles WARN 0 FAIL; text_overlap PASS) | 47 min wall-clock (17:10-17:58); three-pass rounds + refute passes; idea: 59 skills/13 real looks cut down to one frame that takes the screen on the drop; `projects/bench-b1-3ff20ef` |
| 2026-11-29 | 2307953 | b2 | motionmaxxing (+ hero3d) | 2 (r1 6.6 → r2 7.2; r1 weight fixes lost their blind A/B to v1 and were rolled back; overlap fixes on v1 won A/B slightly; r3 staging not built, usage limit) | **7.2** (CICLOPE) | 7/7.5/7/7/7/8/7/8.5 | 0 / 0 (`critic_scan --cues` 16 PASS; text_overlap PASS; motion_principles 0 FAIL, 1 WARN, canvas UNVERIFIED) | sundial: the bottle's shadow sweeps a day, a missed cube melts, the next morning's cap opens on ice; `projects/bench-b2-2307953` |

## Head-to-head (blind A/B, same brief)
Jury totals drift by about ±0.35 between juries on near-identical films, as large as the effects measured here. A blind A/B of the same brief across repo versions is the primary signal; totals are secondary.

| Date | Brief | A (older) | B (newer) | Pick | Strength | Judge's main reasons |
|---|---|---|---|---|---|---|
| 2026-11-28 | b1 | baseline `motion-designer-hype` (f95659f) | `bench-b1-e9ebd82` | e9ebd82 | slight | dark-to-light arc, copy-driven problem statement, wordmark built from the line |
| 2026-11-29 | b1 | `bench-b1-e9ebd82` | `bench-b1-3ff20ef` | 3ff20ef | clear | a real arc (prompt → real looks → one picked → judged), style cards read as real work, hero with weight and order, no colliding copy; weakness: small crowded end-card text |
| 2026-12-02 | b2 | `bench-b2-9811e68` v1 (stopped run, its A/B winner) | `bench-b2-2307953` | 2307953 | clear | "Cold all day." readable muted in the first second, the melting cube as visible proof, sunset → night → dawn with a real shadow, the cap lifting off intact ice as the payoff; weakness: logo and tiny URL on busy sand, staggered "Next morning, still ice." |
