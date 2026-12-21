# DC Motor 6V - changes from the user's script (temp/dc_motor/script.json = brief.json)

The voice text is the user's `voice_over_khmer`, word for word, with only these voice-only changes
(checked by `test_voice_is_the_users_text`). English stays on screen.

## 1. English words spelled in Khmer (voice only)
| before | after |
|---|---|
| DC Motor | ឌីស៊ី ម៉ូទ័រ |
| Direct Current Motor | ដាយរ៉េក ខើរ៉ិន ម៉ូទ័រ |
| Brushed DC Motor | ប្រ៊ាស ឌីស៊ី ម៉ូទ័រ |
| Stator / Rotor | ស្តាទ័រ / រ៉ូទ័រ |
| Brushes | ប្រ៊ាស |
| Commutator | កុំមុយតាទ័រ |
| Shaft | ស្ហាហ្វ |
| Torque | ថក |
| Arduino | អាឌុយណូ (series spelling) |
| GPIO Pin | ជីភីអាយអូ ព្រិន (ព្រិន = series spelling of pin) |
| Motor Driver | ម៉ូទ័រ ដ្រាយវ័រ |
| PWM ឬ Pulse Width Modulation | ភីដាប់បលយូអឹម ឬ ផលស៍ វីដ ម៉ូឌុយឡេសិន |
| H-Bridge | អេច ប្រ៊ីជ |
| Microcontroller | មីក្រូកុងត្រូល័រ (series spelling) |
| Seksaa Tech Academy — Right Start, Right Future។ | សិក្សាថិច អាខាដឺមី រ៉ាយ ស្តាត រ៉ាយ ហ្វ្យូចឺ។ (dash and comma dropped) |

## 2. Numbers as words (voice only)
៦ វ៉ុល -> ប្រាំមួយ វ៉ុល · ៦ អំពែ -> ប្រាំមួយ អំពែ · ១.៥ វ៉ុល -> មួយក្បៀសប្រាំ វ៉ុល · ៣ វ៉ុល -> បី វ៉ុល ·
៤.៥ វ៉ុល -> បួនក្បៀសប្រាំ វ៉ុល · ០.៥ អំពែ -> សូន្យក្បៀសប្រាំ អំពែ · ៣ វ៉ាត់ -> បី វ៉ាត់.
The user's spelling អំពែ is kept (other videos in this project write អំពែរ; either reads the same).

## 3. Split into lines
12 brief scenes -> 38 lines (one picture each), 21 voice chunks (<= 2 lines, <= 400 chars each). No ៖ in the text.
Brief scene -> lines: 1 -> 00-02, 2 -> 03-04, 3 -> 05-10, 4 -> 11-15, 5 -> 16-18, 6 -> 19-21, 7 -> 22-23, 8 -> 24-27,
9 -> 28-30, 10 -> 31-33, 11 -> 34-35, 12 -> 36-37.

## 4. Facts: doubtful or wrong (nothing rewritten in the voice - please decide)
1. **Reference image 7ae4f304 (motor cross-section) has wrong physics.** Its green "force" arrows point up/down along
   the coil sides, parallel to the current arrows. The force on a wire is F = I L × B, at right angles to both the
   current and the field, so it can't point along the current. The image is **not used**. Lines 11-15 use a
   code-drawn end-on view where the force is drawn correctly (current out of the page on the N side gets pushed up,
   current into the page gets pushed down, so the rotor turns clockwise).
2. Scene 5, "មិនមែនមានន័យថា ម៉ូទ័រនេះផ្ទុកថាមពល ៦ វ៉ុល": volts aren't a unit of energy, and a motor doesn't
   store energy. The sentence denies the idea, so it's still correct, but the wording is a little odd. On screen:
   "It does not store '6 volts' of energy".
3. Scene 5 / equipment, "four 1.5V AA = 6V": true for alkaline cells, nominally. Rechargeable NiMH AA cells are 1.2 V,
   so 4 of them give about 4.8 V. Under load, fresh alkalines also sag below 6 V.
4. Scene 9, "6V × 0.5A = 3W": the brief marks this as illustrative. The screen says "Illustrative example".
   The current readings in reference image 8b9c72f6 (0.12 / 0.27 / 0.41 / 0.56 A) are also illustrative.
   The load scenes use needle meters with no numbers, so they don't add any made-up values.
5. Scene 10: the brief names TB6612FNG **or** DRV8833. The wiring shown (PWM + IN1 + IN2 from pins ~9, 8, 7) is
   TB6612FNG-style. DRV8833 has no separate PWM pin (you PWM its IN1/IN2 inputs instead). On screen: "Motor Driver
   (e.g. TB6612FNG)". The GPIO limit shown is the Uno R3's: about 20 mA recommended, 40 mA absolute maximum.
   The motor is shown as "often hundreds of mA" (a typical small 6 V motor; the stall current is higher).
6. Scene 11, "សៀគ្វីការពារ ... អាំងឌុចស្យុង": correct in general. Per the brief's own safety rules, a flyback diode
   is right for one-direction switching (tile 4 shows a diode across the motor, cathode to +), while H-bridge drivers
   use their built-in recirculation diodes. The tile says "Inductive Voltage Protection (flyback diode)".
7. Scene 3 calls Commutator, Brushes and Shaft by English names, which are spoken in Khmer spelling.
   "Copper Winding" (text overlay) is shown with the rotor, as in the voice.
8. Scene 12 brand: "Seksaa Tech Academy — Right Start, Right Future" is the user's own text and is shown on the end
   card under "សិក្សាថិច". Contact info comes from contact.py (PHONE, PHONE_LABEL_KH, EMAIL_TECH).

## 5. On-screen additions (all correct, small)
- τ = F × r (N·m) on the torque line; "conceptual graph" labels on the voltage-speed and load-speed/current graphs.
- "viewed from the shaft end" under clockwise/counterclockwise (the brief's own note: direction depends on viewpoint).
