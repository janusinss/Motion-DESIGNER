# Like this clip: the grammar to borrow

Measured from the clip (sha256 ad0756c4358e, 10 s) by scripts/like.py. These are targets for pace, rhythm, motion and proportion; the film
keeps its own idea sentence, its own direction from the deck, its own copy, colours and pictures.

## The rules

- Borrow grammar: shot lengths and cut rhythm, how often a cut lands on a sound, camera habits, the curve
  families of the main moves, how shots hand over, type scale and how much of the film carries text, motion
  density, the proportions of ground, ink and accent, the blur policy, the tempo.
- Never content: no shot retold one by one, no layout copied frame for frame, no text, no logo, no other
  company's colours (this file records ground tones and proportions, never the clip's hues), no footage, no
  music from the clip.
- The film keeps its own idea sentence and its own direction (python3 scripts/deck.py): the clip shapes the
  timing and the habits inside it, not the concept.
- Check the finished film: `python3 scripts/like.py guard --film out/film.mp4 --clip <clip>` must pass (the
  contact sheets at the same density must not read as a recreation).
- Score closeness to the clip instead of the house grammar: `node scripts/grammar-score.mjs --target out/like.json`.

## The grammar

- **Length and shots:** 10.0 s, 1 shots.
- **Picture changes:** 1 (every 5.0 s at the median, 0.1 a second), 100 % of them without a hard cut (a morph, a carried element, a move into the next layout): keep the rate with your own hand-overs.
- **Cuts and sound:** - of cuts within a frame of a sound.
- **Tempo:** 117.0 BPM (onsets).
- **Camera:** moving in 75 % of the film, zooming in 60 %; median camera speed 36.3 px/s at 1080p.
- **Main moves:** 2 moves; front-loaded 100 %, symmetric 0 %, accelerating 0 %, constant 0 %.
- **Hand-overs:** 0 hard cuts, 0 carried, 0 flashes, 0 dips, 1 soft (no cut).
- **Type:** text in 45 % of the film; the typical line 18 % of the frame height, the largest 21 %.
- **What the pictures show:** picture 2 (one frame of each picture; an estimate).
- **Density:** 2.0 starts a second, 1.513 running at once, idle 0 %.
- **Proportions:** ground 37 %, ink 5 %, accent 10 % of the frame; grounds light 40 %, mid 20 %, field 40 %.
- **Blur:** crisp (fast frames keep 126 % of the still sharpness).

## How to use it

1. Deal the direction as usual; read this grammar into it (shot lengths, the cut rhythm, the camera habits).
2. Write the timeline to the shot band and the cut placement above; set LOOK.blur to the blur policy.
3. Score each render against the clip: `node scripts/grammar-score.mjs --target out/like.json` (with look-audit.py's report).
4. Before delivery: `python3 scripts/like.py guard --film out/film.mp4 --clip <clip>` (with `--scaffold out/scaffold.mp4` when the
   film was made from a template): no frame retold, no composition re-skinned.
