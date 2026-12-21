# LED explainer video (KH) — short design

**Approved:** 2026-12-08 (flow table and Khmer script approved in chat).

## Intent
A Khmer explainer of "What is an LED?" for Seksaa students aged 7–15. It runs under 2 minutes and is built from the LED page on https://kit.seksaatech.com/. It is the second video in the series, after the Resistor video. Two files come from one script and one voiceover:
- a 16:9 lesson;
- a 9:16 Facebook post.

## Scope
- In scope:
  - LEDs are everywhere.
  - Name: Light-Emitting Diode.
  - Current flows one way only.
  - Long leg = anode (+), short leg = cathode (−).
  - Backwards = dark, right way round = light.
  - Electrons meet holes and give off light (electroluminescence).
  - The material decides the color: blue has more energy, red has less. White = blue + yellow phosphor.
  - Parts: the photo (Fig 25) and the flat spot (Fig 27).
  - Why LEDs are great.
  - Recap: "always use a resistor".
- Out of scope:
  - The energy-band diagram (Fig 26 B).
  - The formula E = hc/λ.
  - LED vs LCD.

## Constraints
These are the same rules as the Resistor video:
- Maly voice clone, ≤400 chars per chunk, CANDS picking.
- No ៖ in the voice text.
- LED is spoken as អិលអ៊ីឌី.
- Keywords only on screen.
- Kit figures are shown whole on plates.
- Every LED is the user's LED picture.

## Approach
- `ad_motion/led/` reuses the Resistor package:
  - res_scenes provides the parts, wires with gaps, plates and the user's LED;
  - the LDR engine renders;
  - res_vo records the voice (now parameterised by package).

## Builder calls
- The kit figure's legs are the same length. The long anode leg is made by stretching the picture's own leg pixels below the tip; the picture itself is not cropped.
- Anode is on the left, as in kit Fig 27.
