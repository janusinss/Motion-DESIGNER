# Benchmark: five fixed briefs

Proof that a change to the repo makes better films, not just different ones. Each repo version that changes how films are made (a skill, a gate, a rule) runs the same five briefs end to end through `video-director` and records the independent jury scores in `RESULTS.md`.

## Rules
- Run each brief exactly as written in `briefs/`, in a fresh session, with the defaults the brief states (no extra guidance from the operator). Answer the director's interview with the brief's "If asked" lines.
- **Unattended steps**: a bench run never waits on the user. The step-2 interview is answered from the "If asked" lines (no `AskUserQuestion`). The step-4.5 board still gets its fresh-subagent board review; its user sign-off is replaced by that review's SHIP-TO-MOTION verdict, logged in `NOTE.md` with `board.jpg`. The step-5 hero clip sign-off is self-checked against the director's hero gate (reads at speed, sound on, no notes from anyone) and logged in `NOTE.md`. No user feedback enters the film; that would be operator guidance.
- The jury is `motion-critic` in a fresh subagent, design-blind, lens as stated in the brief, max 3 rounds, `critic_scan.py --cues` on the final.
- Record per brief: repo commit, engine, rounds, final lens total, the 8 dimension scores, FAIL/UNVERIFIED count, wall-clock time. Never edit an earlier row.
- Films go to `projects/bench-<id>-<commit>/` (only `final.mp4`, `NOTE.md`, source and cue sheet are kept; drafts and critic scans are gitignored).
- **Target**: every brief's latest film wins its head-to-head against the previous version, median lens total ≥ 8.0 across the five, every film with zero FAIL. Baseline: 7.05 (one film, pre-Director 2.0).
- **Primary signal: head-to-head.** After a run, a fresh subagent that built neither film compares it blind with the latest earlier film of the same brief (`motionmaxxing/scripts/blind_review.py`, sides hidden, 2 fps contact sheets + full-res stills at each film's peak and last second + loudness). Record the pick and its strength (slight / clear / strong) in the head-to-head table of `RESULTS.md`. A repo change counts as an improvement when it wins clearly. Jury totals are secondary: two juries scored near-identical b1 films 0.35 apart, as large as the effects being measured.

## Briefs
| id | Type (Part C) | Length | Lens | File |
|---|---|---|---|---|
| b1 | C1b fast-paced hype launch | 20 s, 16:9 | Motion Awards | `briefs/b1-hype.md` |
| b2 | C2 ad | 15 s, 9:16 | CICLOPE | `briefs/b2-ad.md` |
| b3 | C3 explainer | 45 s, 16:9 | Staff Pick | `briefs/b3-explainer.md` |
| b4 | C4 logo sting | 6 s, 16:9 | Motion Awards | `briefs/b4-sting.md` |
| b5 | C9 data story | 30 s, 16:9 | D&AD | `briefs/b5-data.md` |
