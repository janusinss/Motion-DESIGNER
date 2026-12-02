# Driftwood "Sundial": Director's Treatment & Production Plan

## 0. Concept Pitch
| # | Film Kind | One sentence that predicts the screen | Cover-logo | Mute | Specific | Score /15 |
|---|---|---|---|---|---|---|
| Discarded first idea | category costume | Slow-motion ice splash into a beaded, sweating bottle on a mountain trail, logo. | ✗ | ✓ | ✗ | – |
| A | Single held subject, light changes (sundial) | The bottle stands still on a stone ledge for a whole day; the sun swings its shadow round like a sundial and melts the one cube that missed, and next morning the cap opens on ice. | ✓ | ✓ | ✓ | 13 |
| B | Joke with a character | A cube that bounced off the rim spends the day trying to get back in while it melts. | ✓ | ✓ | ✓ | 10 (character rig too costly for 15 s; reads as a cartoon, not as cold) |
| C | Counter as spine | An hour figure ticks 0→24 over a bottle while everything around it wilts. | ✗ | ✓ | ✗ | 7 (counter = HUD in motionmaxxing; any bottle brand could run it) |

**Chosen: A**, because the bottle never moves for 24 hours (only light moves), so the idea is performed by the sun and needs no claim beyond one line; buildable with hero3d real light + cast shadow. **Grafted from B:** the cube that misses the mouth in the first second and is the day's casualty (the foil).

**Engine lock (Move 4b)**: primary engine `motionmaxxing` (HTML/GSAP + `M.hero3d` for the bottle, cube and real sun shadow) · engine-ban check: PASS vs motionmaxxing Never-ship 1-12 (no time-of-day labels, counters or chrome; no driftwood log on a beach, the name's first association, banned → the wood lives only in the cap; no web-footer end: name + URL only, no button or tagline; end mark built from the hero's frost; no colour floods between beats) · conflicts resolved in favour of motionmaxxing: words 4-6 f apart, centred lines only as one short claim, mgaudio CC0 score.

## 1. Director's Treatment
- **PAGE**: Problem every drink taken out in the morning is warm by noon · Audience muted vertical feed on a hot day · Goal remember "still ice the next morning" · Emotion sweaty → refreshed
- **The one true thing**: vacuum wall keeps ice 24 h; outside it never sweats.
- **Idea** (≤ 8 words): The sun gets a whole day. Ice wins.
- **Device**: the bottle's own cast shadow, a sundial hand → path: long blue dawn shadow → swings under the bottle at noon → long amber dusk shadow → gone at night → back at dawn as the cap opens.
- **Grammar** (the rule the form obeys): the bottle never moves; only the light moves, until the cap turns once at the hero.
- **Logline** (≤ 15 words, seen): a bottle's shadow sweeps a full day, melts its neighbour, then breathes frost.
- **Idea sentence**: In this film, **24 hours of cold** becomes **a sundial the sun cannot melt**.
- **Hero moment** (the screenshot frame): 10.2 s (68 %), hero window 9.4-12.0 s. Macro of the cap after a 1.5-turn twist (anticipation -8° over 3 f, then 540° over 16 f, lift 0.25 units); a cold fog plume rolls over the lip and down the body over 45 f; the warm dawn key (2600 K) is answered by a cold #8FD3F4 bounce from the open mouth that lifts the scene's blue channel; camera push 1.00 → 1.12 over 78 f.
- **System decisions**: Clock smooth 30 · Motion grammar real light + crisp (no smear except the one twist) · Type Inter 500, claim 6.5 % H, hero line 4.5 % H, wordmark 0.70 W · Accent #8FD3F4 = "cold" (ice, fog, frost; never on type except the frost wordmark) · Carrier the shadow (never pinned: its angle and length change every shot) · Cursor n/a · Overshoot spent on the cap landing back after the twist · Scale spent on the hero macro and the frost wordmark
- **World per act**:
  | Act | Ground | Light (+ light event) | Depth | Texture | Sound |
  |---|---|---|---|---|---|
  | 1 dawn | pale limestone ledge, haze sky | cold pre-dawn skylight; event: first sun crests and rims the cap at 2.0 s | macro, sky defocused | stone grain, frosted ice | air, three ice clinks, one skitter, thread ratchet |
  | 2 day | same ledge wide, sky blue → white → amber | sun arcs 160° in 6 s; event: white noon burn (exposure 1.0 → 1.35) | bottle sharp, horizon soft | stone grain, wet puddle sheen | rising heat pad, drips on the melt |
  | 3 night | ledge in moonlight | event: blackout dip (PR-A12) to a moon glint | flat | none on purpose | held near-silence (the breath) |
  | 4 dawn 2 | macro cap, warm dawn | event: cold blue bloom from the opened mouth | macro, ledge defocused | fog, frost | cap crack, hiss, clink, the downbeat |
  | 5 morning | ledge wide, low sun | frost catches the sunrise; key brightens 10 % in the hold | bottle + stain + word | frost crystals | music subtracts to one bell tail |
- **Energy curve**: 2.4 s → 3.0 s → 2.0 s → 1.2 s → 0.8 s breath → 2.6 s hero → 3.0 s resolve
- **Sound arc**: world sound ice clinks + air → first hit sun crest 2.0 s → silence 8.6-9.4 s (night, the designed breath) → drop on the cap opening 10.0 s → subtraction into the frost wordmark → tail to digital silence
- **Ending**: the mark arrives by the fog settling into frost on the stone, resolving left → right with a solid front over 13 f (PR-D20), built from the hero's fog; hold 1.0 s with the sunrise key brightening and a 1 % breathe; final frame = poster
- **Banned for this film**: ice splash slow-mo, condensation beads on the product, mountain hiker, thermometer, sunglasses sun + Part B tells

## 2. Format & Specs
- `1080x1920` (`9:16`), `30 fps`, `15.0 s (450 f)`, deliverable MP4
- Palette: limestone #CFC6B6 (ground, 55 %), sky haze #E9E2D6 → #9BB4C6, bottle #23413F satin powder coat (hero), cap driftwood #8B7A66, ink #1C1B19, accent #8FD3F4 cold (≤ 5 %)
- Typography: Inter 500, sentence case, safe zone x 90-990, y 260-1560
- Audio: mgaudio CC0 synth + SFX at `-14 LUFS`, `≤ -2.5 dBTP` before AAC
- Constraints: no HUD, no time labels, no counters; one hero3d scene (camera cuts are state changes)

## 3. Exact Ordered Skill Chain
1. `.agents/skills/motionmaxxing/SKILL.md`: bespoke ad, seek-safe runtime, hero3d real light, `look.py` + `lint.mjs`
2. `.agents/skills/motion-design/SKILL.md`: easing tables for the twist and exits
3. `resources/mg-styles-15/lib/audio/mgaudio`: CC0 score + SFX
4. `motionmaxxing/references/world.md`, `close.md`
5. `video-director/scripts/text_overlap.mjs`, `motion_principles.mjs`, `motion-critic/scripts/critic_scan.py --cues`

## 4. Shot-by-Shot Timeline
| Range | Role | Imp | Buys: the viewer… | Picture (text covered) | Cause → Action → Result | Motion | Copy | Seam out | Sound |
|---|---|---|---|---|---|---|---|---|---|
| 0.0-2.4 s | hook | 2 | sees ice go into a dark bottle at dawn; one cube misses | macro 3/4 down on the open mouth, cold skylight, cubes already falling at f0, one clips the rim and skitters onto the stone; cap drops on and screws | gravity → ice in → cap sealed | cubes fall gentleIn, skitter softLand 14 f; cap twist 12 f | "Cold all day." words rise 5 f apart from 0.8 s, holds 2.6 s across the cut | camera pull-back in progress on the cut | clink ×3, skitter, ratchet, sun-crest swell 2.0 s |
| 2.4-5.4 s | turn | 2 | watches the morning sun swing the shadow round the still bottle | wide: bottle centred on the ledge, stray cube beside it, haze sky; sun climbs, shadow swings and shortens | sun moves → shadow rotates → cube starts to bead | key light orbit glide; camera drift 1 % | claim exits at 3.4 s (rise, wind-up 3 f) | the cube, framed bottom-right | heat pad rises, soft tick on the noon peak |
| 5.4-7.4 s | proof | 2 | sees the cube melt while the bottle behind stays dry | macro on the cube shrinking into a spreading puddle, bottle soft behind; white noon burn | heat → cube melts → puddle | cube scale y 1 → 0.15 softInOut, puddle radius 0 → 1 | none | puddle sheen, cut on its spread | two drips, hiss |
| 7.4-8.6 s | proof | 1 | sees the day end: the puddle dries to a ring, the shadow goes long and amber | wide again, amber low sun, shadow long to the right, puddle evaporates to a dark ring | sun sets → puddle dries → stain | key orbit accelerates into the dip | none | light falls into the dip | pad filters down |
| 8.6-9.4 s | breath | 1 | holds a beat of night; the bottle is still there | blackout dip then moonlight, a single glint travels the bottle's shoulder | night → glint travels | glint 24 f linear-free (softInOut) | none | glint carries to the cap | near-silence (held) |
| 9.4-12.0 s | hero | 3 | feels the cold: next morning the cap opens and fog pours out | macro on the cap at warm dawn; cap winds back, twists 1.5 turns, lifts; fog rolls over the lip and down; cold blue bounce lights the scene | twist → seal breaks → fog + clink | anticipation -8° 3 f, twist 16 f whip, lift snapSettle, fog 45 f | "Next morning, still ice." 4.5 % H, words 5 f apart from 10.5 s | fog drifts down out of frame onto the ledge | crack, hiss, clink, downbeat 10.0 s |
| 12.0-15.0 s | cta | 1 | knows the name and where to find it | wide: open bottle, dry stain ring, fog settled into frost on the stone resolving "Driftwood", small URL below | fog settles → frost writes the name | frost front left → right 13 f, breathe 1.00 → 1.01 | "Driftwood" / "driftwood.example" | end hold 1.0 s, key brightening | bell tail, music subtracts, silence |
