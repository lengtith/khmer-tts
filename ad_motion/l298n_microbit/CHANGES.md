# L298N Motor Driver with micro:bit (MicroPython): voice-text changes and notes

Source: `brief.json` = unchanged copy of the approved `temp/l298n_microbit/script.json` (10 scenes, MicroPython).
`script_v1_makecode.json` is not used. 16:9 only (`render_l298n_microbit.py` refuses VERTICAL=1)
-> `Video_Tutorials/L298N_Microbit_Video/L298N_Microbit_KH.mp4` (OUT overrides).
Voice: Dara (male, designed), style `explainer`:
`VOICE=dara ../.venv/bin/python -m vo_style.record l298n_microbit l298n_microbit explainer` (= `l298n_microbit_vo.py`)
-> `voices/dara/l298n_microbit/vo/<id>.wav`. Not recorded yet.

## 1. Voice-only changes (meaning and facts unchanged)
All Khmer wording is kept; English terms and digits are respelled for the voice (English stays on screen only).
`test_user_text_kept` checks that every Khmer word of the 10 approved scenes is still in the VO.

| Approved text | Voice text | Spelling taken from |
|---|---|---|
| micro:bit | មីក្រូប៊ីត | microcontroller, circuits, prog_intro |
| MicroPython | មីក្រូផៃថុន | microcontroller, prog_intro |
| L298N | អិល ពីរ ប្រាំបួន ប្រាំបី អិន | l298n_driver |
| Motor Driver | ម៉ូទ័រ ដ្រាយវ័រ | l298n_driver |
| DC Motor | ម៉ូទ័រ ឌីស៊ី | l298n_driver |
| Pin | ភីន (never ព្រិន) | CLAUDE.md, dc_motor, l298n_driver |
| P0 / P1 / P2 | ភីសូន្យ / ភីមួយ / ភីពីរ | microcontroller |
| P8 / P16 | ភីប្រាំបី / ភីដប់ប្រាំមួយ | same pattern as microcontroller |
| 3V (pin) | បីវ៉ុល | circuits / ldr |
| ៣.៣ វ៉ុល / ២.៣ វ៉ុល / ៣.៦ វ៉ុល | បីចុចបី វ៉ុល / ពីរចុចបី វ៉ុល / បីចុចប្រាំមួយ វ៉ុល | circuits (បីចុចបីវ៉ុល) |
| ៥ វ៉ុល | ប្រាំ វ៉ុល | l298n_driver |
| GND | ជីអិនឌី | l298n_driver, mobile_to_arduino |
| IN1 / IN2 | អ៊ិន មួយ / អ៊ិន ពីរ | l298n_driver |
| ENA | អ៊ីអិនអេ | l298n_driver |
| OUT1 / OUT2 | អៅ មួយ / អៅ ពីរ | l298n_driver |
| HIGH | ហាយ | l298n_driver |
| Jumper | ជាំពឺរ | l298n_driver (marked there "please confirm") |
| Motor Power Supply | ម៉ូទ័រ ផៅវ័រ សាប់ផ្លាយ | l298n_driver |
| PWM | ភីដាប់បលយូអឹម | l298n_driver, dc_motor |
| Duty Cycle | ឌូធី សាយខល | l298n_driver |
| Arduino | អាឌុយណូ | l298n_driver |
| USB | យូអេសប៊ី | arduino_uno |
| write_digital / write_analog | រ៉ាយ ឌីជីថល / រ៉ាយ អាណាឡូក | NEW: "write" = រ៉ាយ (same sound as the series' "Right" in "រ៉ាយ ស្តាត"), ឌីជីថល / អាណាឡូក from microcontroller |
| pin8 / pin16 / pin2 (code names) | ភីន ប្រាំបី / ភីន ដប់ប្រាំមួយ / ភីន ពីរ | NEW (code identifiers, kept apart from the P8 / P16 board names) |
| ប៊ូតុង A / B, ចុច A | ប៊ូតុង អេ / ប៊ី, ចុច អេ | mk_logic (ប៊ូតុង អេ) |
| Edge Connector Breakout Board | បន្ទះ អេជ ខនណិចទ័រ ប្រេកអៅ | NEW spelling; "Board" said as បន្ទះ (in front, like "បន្ទះមីក្រូប៊ីត") |
| ១ / ០ | មួយ / សូន្យ | |
| ១០២៣ / ២៥៥ / ៥១២ | មួយពាន់ម្ភៃបី / ពីររយហាសិបប្រាំ / ប្រាំរយដប់ពីរ | |

Small joins: "Pin ធំៗ" -> "ភីន ធំៗ", "Pin តូចៗ" -> "ភីន តូចៗ", "IN1 IN2 និង ENA" -> "អ៊ិន មួយ អ៊ិន ពីរ និង អ៊ីអិនអេ".
No ៖ in the approved text. No sentence was added, dropped or reordered.

## 2. Splits (one line = one picture; 1-2 lines per recording chunk)
Scene 1 -> 00 intro + 01 python (chunk 0); 2 -> 02 + 03 (chunk 1); 3 -> 04 (chunk 2) + 05 (chunk 3, many terms: alone);
4 -> 06 + 07 (chunk 4); 5 -> 08 + 09 (chunk 5), 10 + 11 (chunk 6), 12 (chunk 7); 6 -> 13 (chunk 8) + 14 (chunk 9);
7 -> 15 (chunk 10), 16 (chunk 11), 17 (chunk 12): each alone, they are long and full of pin names;
8 -> 18 + 19 (chunk 13), 20 (chunk 14); 9 -> 21 + 22 (chunk 15), 23 (chunk 16); 10 -> 24 (chunk 17) + 25 (chunk 18, end card).
Longest chunk: 250 chars (limit 400).

## 3. On screen (checked in test_l298n_microbit.py)
- Wiring exactly as brief scene 5: breakout P2 -> ENA (ENA jumper drawn removed in every wiring frame; line 10 shows a
  close-up of the jumper lifting off), P8 -> IN1, P16 -> IN2, micro:bit GND (breakout GND row) -> L298N GND,
  motor -> OUT1 / OUT2, external supply + -> 12V (VS) terminal, supply - -> GND. Breakout pins measured on the photo.
- Warning (line 13): dashed red wire L298N 5V -> micro:bit 3V pad with a big red X, "L298N 5V X micro:bit 3V", "Max 3.6 V".
  Line 14: USB cable + battery pack on the real micro:bit photo (its printed USB / BATTERY labels).
- Truth table = brief scene 7: P8 1 / P16 0 Forward, 0 / 1 Reverse, P2 (ENA) 0 Stop ("–" = not changed by stop();
  "SPEED" = the code's pin2.write_analog(SPEED) in the drive rows).
- Code panel = brief microbit_example.code, all 38 lines, highlighted line by line with the voice
  (write_digital, button A / fwd, button B / rev, stop() + sleep(300), A+B / stop, write_analog).
- micro:bit LED screen uses MicroPython's real Image.ARROW_N / ARROW_S / NO patterns.
- Speed: micro:bit 0-1023 vs Arduino 0-255 bars; PWM at 512 ≈ 50% and 1023 = 100%.
- Line 05 adds a small chip "L298 datasheet · Input HIGH: min 2.3 V" (= the brief's technical_note).

## 4. Points to check
- The micro:bit photo is the BACK of a V2 board. Its five pads are not labelled on screen; where pad names matter
  (line 06 big pins, line 13 the 3V pad, code / test scenes) a code-drawn FRONT is used, with the printed order
  0 1 2 3V GND left to right as on a real board. (The microcontroller lesson labelled the back photo's left pad P0;
  on a real back view the left pad is GND, so we avoided labelling the photo.)
- The supply box says "Supply" (the brief gives no voltage for the external supply; "6V DC Motor" is only in the equipment list).
- Line 15-17: "button A/B" is spoken as ប៊ូតុង អេ / ប៊ី; "write" as រ៉ាយ: new spellings, listen once after recording.
- Edge Connector Breakout spoken អេជ ខនណិចទ័រ ប្រេកអៅ: new spelling, listen once.
