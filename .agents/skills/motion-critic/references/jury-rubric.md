# Jury Rubric (Calibrated)

Distilled from how D&AD (idea inspiring? brilliantly executed? does the medium elevate the idea?), The Motion Awards (concept, design, craft), CICLOPE (craft and direction of motion first) and Vimeo Staff Pick (voice, originality, pacing, polish) evaluate moving image, plus the jury prompt in `resources/mg-styles-15/rubric.md`.

## Score Anchors (all dimensions)
| Score | Means |
|---|---|
| 3-4 | broken or confused; reads as unfinished |
| 5 | competent student work; template-level idea |
| 6 | decent template; nothing wrong, nothing memorable |
| 7 | solid professional; a client would approve it |
| 8 | high-end agency; other designers would notice |
| 9 | award shortlist; people send it to each other |
| 10 | best in the world this year |

Most first renders land 5-7. A 9 needs a specific, nameable reason.

## Repo Benchmark Anchor Table (Cross-Film Calibration)
Anchor every score against real rendered films in this repository so fresh juries stay calibrated within ≤ ±0.2 across runs and never drift +1.0 on identical renders:

| Calibrated Band | Repo Benchmark Film | Observable On-Screen & Audio Traits |
|---|---|---|
| **6.5** | `projects/bench-b2-6c04c8f` r1 baseline (and `draft8` A/B loser) | Spec exact, real breath (`-38.5 dBFS`) and hero peak (`69%`), clean mobile end card; held back by visible 3D/motion breaks (cap popping/crossing bottle silhouette or edge-clipping, rigid rod-like pour primitive, cap UV seam, pearl-like beads, missing settle). |
| **6.8 – 7.05** | `projects/bench-b1-3ff20ef` (**6.8** Motion Awards) · `projects/motion-designer-hype` (**7.05** Motion Awards) | Clear arc, zero dead spans, tight loudness & cut-onset sync (`-14 LUFS`, `cut_audio_sync >= 75%`, `DR >= 12 dB`, clean breath + tail decay); capped around 7.0 by small/crowded end-card type, showreel/borrowed-output feel, or a flat ground/generic wordmark beat. |
| **7.2 – 7.5** | `projects/bench-b2-2307953` (**7.2** CICLOPE; beat `bench-b2-6c04c8f` clearly in cold-start blind H2H) | Tactile physical materials (brushed stainless rim, travertine stone, straight-grain wood cap), full 24 h sun-to-night-to-dawn lighting arc, unmistakable visual proof (melting cube puddle → intact dawn ice + cascading cold mist), strong audio breath (`-41 dB` dip) and tail (`-56.5 dBFS`); misses 8.0 due to 1-2 staging blemishes (cap-vs-copy overlap, tiny low-contrast end-card URL). |
| **8.0** | High-end agency bar (cleanly above `bench-b2-2307953` with zero staging/craft blemishes) | Every beat carries tactile world/light/depth, zero UV/material/fluid breaks, zero text collisions or edge clips, cohesive motion grammar with weight + overlap + clean settle, owned end card legible at mobile scale, audio arc with `DR >= 8 dB`, clear breath dip, crisp hero impact, and clean tail decay. |
| **9.0** | `resources/mg-styles-15/videos/09-bauhaus.mp4` (craft & voice reference) · D&AD / CICLOPE shortlist | Unmistakable visual voice nobody else in the category would ship; every cut, arc, overshoot, material, typographic beat, and sound hit locked to one bold graphic/physical system (`energy_cv >= 0.20`, zero clutter, zero generic tells, instant poster frame). |

**Cross-film sanity check**: Before assigning any weighted total **≥ 7.5**, ask: *"Would this render cleanly beat `bench-b2-2307953` (7.2) in a cold-start blind A/B?"* If not, cap at ≤ 7.2. Never score **≥ 8.0** on Motion Craft or World/Light/Finish if any frame breaks material/fluid/UV realism or contains a readable collision/edge-clipping flaw.

## The 8 Dimensions

### 1. Idea & Concept
- 9: one owned idea a viewer retells as an image ("the highlighter that let everything else fall"); the device carries every shot; passes cover-logo, mute, specificity.
- 7: clear message and structure, but the idea could belong to a competitor.
- 5: a topic, not an idea; feature tour; transformation chain by default.
- Evidence: retell sentence, device path visible on the sheet, poster frame.

### 2. Story & Pacing
- 9: frame 0 in motion; beats shorten toward the peak; one hero at 55-80 %; designed breath before the payoff; ending arrives by cause and lands smaller than the climax.
- 7: readable arc, but uniform beat lengths or a soft middle.
- 5: equal-energy beats, logo opener, slide-deck rhythm, ending fades out.
- Evidence: `energy.png` contour, `energy_cv`, `peak_fraction`, `dead_spans_s`, `static_tail_s`.

### 3. Motion Craft
- 9: zero linear spatial motion; spacing, anticipation, overlap, follow-through, arcs; one motion grammar (smear / crisp / shutter); one overshoot payoff; every seam carried at velocity.
- 7: clean eases but generic curves; a few crossfades; some popping.
- 5: linear tweens, opacity-only state changes, jitter, everything bounces.
- Evidence: filmstrips around the fastest move; `.agents/skills/motion-design/reference/quality-checklist.md`.

### 4. Design & Typography
- 9: strong grid and hierarchy; scale is hierarchy (not weight); one accent with one meaning; type in the brand's voice; negative space used as a beat.
- 7: tidy but safe; a second accent creeping in; title-case benefit copy.
- 5: centred title pages, clutter, fallback fonts, copy tells ("Not just X. It's Y.").
- Evidence: full-res frames; banned copy list in `creative-direction.md` Part B.

### 5. World, Light & Finish
- 9: every act has ground + light + depth + texture; a light event per act; no banding/aliasing; material feels physical; zero UV seams, rigid fluid rods, or plastic/pearl specular tells.
- 7: attractive but flat in places; a card on a void in one beat.
- 5: flat swatch grounds, glow on everything, undeclared dark glowing blue-purple gradient slop.
- Evidence: sheet + 1:1 hero frames; `slop_ratio` + `slop_detail` (palette-aware and gradient-aware: flat solid brand blue and matte navy/night pass cleanly; undeclared dark glowing blue→purple gradients warn).

### 6. Sound & Sync (Read Directly from `audio.png` + `critic.json`)
Always open `audio.png` alongside `energy.png` and `critic.json` (`audio.*`). Because `audio.png` exposes RMS loudness envelope, breath dip, hero drop jump, spectral centroid trajectory, cut-vs-onset alignment, and tail decay visually, **Sound & Sync is empirically scorable** (never write "unaudited by ear — scan numbers only" once `audio.png` has been inspected).

| Score | Observable `audio.png` & `critic.json` Evidence |
|---|---|
| **9** | Clear dynamic silhouette (`dynamic_range_db >= 10 dB`); designed breath visibly drops into the blue band below the `-30 dB` line (`breath_drop_db >= 15 dB`, peak `<= -30 dBFS`); unmistakable drop/impact spike (`hero_impact_db >= 8 dB`) locked to a visual cut/hit (`cut_onset_median_ms <= 35 ms`, `cut_audio_sync >= 80%`, `hits_on_sound` 100%); spectral centroid contour tracks the visual mood (dark→bright shift on dawn/drop); balanced spectrum (`audio_spectral_balance` PASS); `-14 ±1 LUFS`, `<= -1.0 dBTP`; clean tail subtraction (`tail_decay_db >= 10 dB` or `tail_end_dbfs <= -32 dBFS`). |
| **7 – 8** | Loudness & true peak PASS; healthy dynamics (`dynamic_range_db >= 6 dB`); cuts mostly aligned (`cut_onset_median_ms <= 65 ms`, `cut_audio_sync >= 60%`); visible breath dip (`breath_drop_db >= 10 dB` when authored) and hero impact (`hero_impact_db >= 3 dB`); balanced spectrum; clean tail decay (`>= 6 dB` or `<= -28 dBFS`); minor timing drift or modest centroid range. |
| **5 – 6** | Flat wallpaper RMS line (`dynamic_range_db < 4.5 dB`); weak/missing breath (`breath_drop_db < 10 dB`) or flat hero entry (`hero_impact_db < 3 dB`); cuts miss audio onsets (`cut_onset_median_ms > 85 ms` or `cut_audio_sync < 50%`); harsh (`high > 25%`) or muddy (`low > 85%`) spectral balance WARN; or abrupt ending that fails to decay (`tail_decay_db < 6 dB` and `tail_end_dbfs > -24 dBFS`). |
| **≤ 4** | Missing audio stream, true-peak clipping (`> -1.0 dBTP`), severe loudness miss, or picture completely ignores sound. |

- Evidence: `audio.png` (top RMS panel + bottom centroid panel + spectral bar), `audio.integrated_lufs`, `audio.true_peak_dbtp`, `audio.dynamic_range_db`, `audio.breath_drop_db`, `audio.hero_impact_db`, `audio.tail_decay_db`, `audio.tail_end_dbfs`, `audio.spectral_balance`, `audio.cut_onset_median_ms`, `cut_audio_sync`.

### 7. Originality & Voice
- 9: a stylistic decision nobody else in the category would make, justified by the idea; zero category clichés.
- 7: well-executed current trend.
- 5: derivative of a known template or of AI-default aesthetics.
- Evidence: cover-logo / competitor-swap test; banned props list.

### 8. Technical
- 9: exact spec (duration, res, fps), fonts loaded, no dropped frames, clean encode, safe zones respected, zero FAILs and zero genuine WARNs.
- 5: spec drift, tofu glyphs, black frames, popping assets.
- Evidence: `critic.json` probe + checks; primary skill's native gate.

## Award Lens Weights (sum = 1.0)
| Dimension | D&AD | Motion Awards | CICLOPE | Staff Pick |
|---|---|---|---|---|
| Idea & Concept | 0.25 | 0.20 | 0.10 | 0.15 |
| Story & Pacing | 0.10 | 0.10 | 0.10 | 0.15 |
| Motion Craft | 0.15 | 0.20 | 0.25 | 0.10 |
| Design & Typography | 0.10 | 0.15 | 0.10 | 0.10 |
| World, Light & Finish | 0.10 | 0.10 | 0.20 | 0.10 |
| Sound & Sync | 0.10 | 0.10 | 0.10 | 0.10 |
| Originality & Voice | 0.15 | 0.10 | 0.10 | 0.25 |
| Technical | 0.05 | 0.05 | 0.05 | 0.05 |

Pick the lens by purpose: commercial launch/ad → D&AD · motion/brand/explainer → Motion Awards · craft showpiece, 3D, VFX, music video → CICLOPE · personal/art/loop/short → Staff Pick.

## Ship Thresholds
- **Ship**: every dimension ≥ 8, Idea and Motion Craft ≥ 9, zero FAIL checks, zero Critical flags.
- **Revise**: anything below; next round targets the two lowest-weighted-gap dimensions first.
- **Stop (3 rounds or no gain)**: report the invalid assumption and a 2-option choice per `AGENTS.md` Strike 3.

## Round Protocol (independence, zero-drift anchoring, refutation, no silent regressions)
1. **Design-blind jury**: a fresh subagent that did not build the film gets only the render, its event log or cue sheet, the planned duration and hero span, `sheet.jpg`, `energy.png`, `audio.png`, `critic.json`, a reference `critic.json` if measured, and the lens (plus, on `r2`/`r3`, the baseline dimension table and `--baseline-critic` deltas). No `PLAN.md`, no `BRIEF.md`, no source.
2. **Anchor-Locked Revision Scoring (`r2` / `r3`, mandatory — eliminates jury drift)**:
   - Run `critic_scan.py ... --baseline-critic <prev/critic.json>` before calling the `r2`/`r3` jury, and inspect `audio.png`, `energy.png`, `sheet.jpg`, and the `--baseline-critic` delta table together.
   - **Identical-render lock (`vN == vN-1`)**: if the previous revision lost blind A/B and rolled back — or `baseline_delta.identical_render` is `true` (SHA-256 identical) — **all 8 dimension scores MUST carry forward verbatim from `vN-1` (0.0 drift)**. Never re-roll scores on byte-identical pixels; emit only the next pass's ranked fix list (e.g. r2 overlap fixes on v1).
   - **Diff-gated delta rule (`vN != vN-1`)**: start from `vN-1`'s exact 8 dimension scores. Change a dimension **only** when a concrete, timecoded visual diff (frames/strips) or `audio.png` / `--baseline-critic` metric diff justifies the exact step (`+0.5`, `-0.5`, `+1.0`). Record every changed dimension as `prev → curr (Δ: timecoded diff)`; leave every unchanged dimension locked to `vN-1`.
   - **A/B monotonicity guardrail**: if `vN` won the blind A/B against `vN-1`, its weighted lens total must not drop below `vN-1` unless a newly introduced Critical flag or FAIL check is explicitly cited.
3. **Refute pass** (before fixes are applied): a second fresh subagent receives the render and the top 3 fixes and tries to disprove each one (wrong timecode, already true on screen, would break a protected strength, measured evidence contradicts it). Apply only the fixes that survive; record the dropped ones and why.
4. **Blind A/B between rounds**: before judging round N ≥ 2, compare it with round N-1 on `motionmaxxing/scripts/blind_review.py`, sides hidden. If the earlier round wins, the revision regressed: roll back that change, carry forward `vN-1`'s scores unchanged under Rule 2, and say so.
5. **Lesson**: the director appends the final verdict and the 1-3 highest-value fixes to the repo `LESSONS.md`.
6. **Three-pass fix lists** (one area per round, from the frame-review method motion designers use): the jury still reports all 8 dimensions every round (anchor-locked on `r2`/`r3`), so totals stay comparable, but the ranked fix list of round N covers only that round's pass. A mixed top-5 changes five things at once, and no one can tell which change helped or hurt.

   | Round | Pass | The jury looks for (on filmstrips around each move, not at full speed) | Evidence the maker brings first |
   |---|---|---|---|
   | r1 | **Weight**: does each thing feel like it has mass? | timing and spacing, anticipation before big moves and hits, follow-through and settle on landings, arcs instead of straight lines, the hero as one readable move | `motion_principles.mjs` follow_through + anticipation |
   | r2 | **Overlap**: does the frame move like one designed system? | stagger (no group starting on one frame), overlapping and secondary action, parts settling after the main mass, one motion grammar | `motion_principles.mjs` stagger |
   | r3 | **Staging**: is there one thing to look at? | one focus per moment ("make two things stop moving"), hierarchy, hero size and framing, legibility, light leading the eye, the end card | `motion_principles.mjs` focus + hero_size, `text_overlap.mjs` |

   Rules: Critical flags and FAIL checks are fixed in any round, whatever the pass. When a pass has nothing above Minor, the jury says so and moves to the next pass. Fixes from an earlier pass that the blind A/B shows regressed are rolled back before the next pass starts. At most 5 fixes per round, each in the Fix-Writing pattern below (timecode, what is wrong, the number that fixes it).

## Fix-Writing Patterns (concrete, numeric)
- Weak: "Make the ending better." → Strong: "`27.0s` logo fades in from nothing → no cause, reads as template → build the mark from the three strokes merging over 20 f expo-out, hold 1.1 s with a ±1 % W breathing edge."
- Weak: "Pacing feels slow." → Strong: "`8–16s` four beats at ~2.0 s each (`energy_cv` 0.09) → equal energy, no arrival → shorten to 2.6 / 2.0 / 1.4 / 1.0 s and move the hero drop to 63 %."
- Weak: "Add more polish." → Strong: "`4.0–7.6s` flat `#F4F1EA` ground → card-on-void → add 0.03 grain, a window key from top-left, and a 4 px-blurred back transcript plane at 0.6 opacity."
- Weak: "Fix the audio." → Strong: "`8.2–9.0s` (`audio.png`) breath dips only `-4.2 dB` to `-19 dBFS` and `hero_impact_db` is `+1.8 dB` → drop does not breathe or hit → automate `music` bus `-42 dB` over `8.2–8.95s` (keep `world`/`sfx` on their own groups) and add a `0 dB` sub-impact + riser ending `-0.04s` before `9.0s` so `hero_impact_db >= +10 dB`."
