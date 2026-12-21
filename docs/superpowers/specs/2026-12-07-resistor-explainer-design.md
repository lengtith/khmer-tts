# Resistor explainer video (KH) — short design

**Approved:** 2026-12-07 (flow table approved in chat).

## Intent
A Khmer explainer of "What is a resistor?" (under 2 minutes) for Seksaa students aged 7–15, built from the Resistor page on https://kit.seksaatech.com/. It is rendered from one script and one voiceover as two files:
- a 16:9 lesson;
- a 9:16 Facebook post.

## Goals / non-goals
- Goals:
  - Explain what a resistor is.
  - The water-pipe comparison.
  - What resistors are for, with the LED-protection use as the focus.
  - The kit's Tinkercad experiment: 1 kΩ vs 10 kΩ, 3.11 mA vs 323 µA, 1.89 V vs 1.77 V.
- Non-goals for this video (could be a part 2):
  - Series and parallel.
  - The Rt formulas.
  - Ohm's Law.
- Anti-goals:
  - A slideshow look.
  - Any picture cropped so it breaks the original.
  - Full subtitles.

## Constraints
- Total length under 2:00 (target about 1:45).
- Voice: Maly voice clone, ≤400 chars per chunk, takes above 15 cps rejected (see the LDR pipeline).
- Wording: resistor = រេស៊ីស្ទ័រ, resistance = រេស៊ីស្តង់.
- The contact end card comes from ad_motion/contact.py.
- Kit figures are shown whole on white plates (photo_plate) and never cropped.

## Approaches
- **A (chosen):** a new `ad_motion/resistor/` package that reuses the LDR engine:
  - style;
  - vertical switch;
  - VO chunking and cues;
  - music;
  - audio mix.
  Scenes are animated, and the kit figures are used as real assets.
- B: a Ken Burns slideshow over the kit figures. Cheaper, but rejected because it doesn't look cinematic.

## Flow (approved)
1. Hook: an LED on a battery with no resistor burns out. "Why?"
2. Title.
3. Definition: electrons slow down through the resistor ("tiny gate"); heat glow.
4. Water pipe: kit Figure 2, then an animated tap.
5. Uses: four cards, with the camera holding on LED protection.
6. Experiment: kit Figure 4; meters count from 1 kΩ to 10 kΩ; the LED dims.
7. Recap, then the end card.

## Left to the builder
- Scene art and timing.
- 9:16 layouts.
- Music bed.
