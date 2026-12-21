# L298N Motor Driver: voice-text changes and fact notes

Source: `brief.json` (unchanged copy of the user's `temp/l293n_motor_driver/script.json`).
The folder is named "l293n", but the content is the **L298N** module, so the package and video stay L298N.
This video is **16:9 only** (user 2026-12-17).

## 1. Voice-only changes to the user's text (scenes 10.1 to 10.7, lines 00-15)
All Khmer wording is kept word for word. The only changes are English terms and digits respelled for Maly, plus the splits into lines.
English stays on screen only.

| User text | Voice text |
|---|---|
| DC Motor / ម៉ូទ័រ DC | ម៉ូទ័រ ឌីស៊ី |
| Arduino | អាឌុយណូ |
| GPIO Pin | ជីភីអាយអូ ព្រិន |
| Pin (Pin សំខាន់ៗ, Pin IN1) | ព្រិន (series spelling) |
| Motor Driver | ម៉ូទ័រ ដ្រាយវ័រ |
| L298N | អិល ពីរ ប្រាំបួន ប្រាំបី អិន |
| Microcontroller | មីក្រូកុងត្រូល័រ |
| H-Bridge / អក្សរ H | អេច ប្រ៊ីជ / អក្សរ អេច |
| Motor Power Supply | ម៉ូទ័រ ផៅវ័រ សាប់ផ្លាយ |
| GND | ជីអិនឌី |
| ៥ វ៉ុល / ៦ វ៉ុល | ប្រាំ វ៉ុល / ប្រាំមួយ វ៉ុល |
| IN1, IN2, IN3, IN4 | អ៊ិន មួយ, អ៊ិន ពីរ, អ៊ិន បី, អ៊ិន បួន |
| ENA, ENB | អ៊ីអិនអេ, អ៊ីអិនប៊ី |
| OUT1 ដល់ OUT4 | អៅ មួយ ដល់ អៅ បួន |
| PWM / Pulse Width Modulation | ភីដាប់បលយូអឹម / ផាល់ វីដ ម៉ូឌុយឡេសិន |
| Duty Cycle | ឌូធី សាយខល |
| HIGH / LOW | ហាយ / ឡូ |

Splits (one line = one picture): 10.1 -> 00 intro + 01 why; 10.2 -> 02 chip + 03 dual; 10.3 -> 04 power pins + 05 IN pins + 06 EN/OUT pins;
10.4 -> 07 + 08 + 09 (H-bridge intro / forward / reverse); 10.5 -> 10 + 11; 10.6 -> 12 PWM + 13 duty cycle; 10.7 -> 14 voltage drop + 15 heat.
The user's text had no ៖. `test_user_text_kept` checks that every Khmer word of the user's scenes is still in the VO.

## 2. NEW voice text: NOT in the user's script. Needs the user's OK
The brief has an `arduino_example` (wiring, setup notes, code, safety note) with no `voice_over_khmer`.
To show it, four short lines were written from those fields (Khmer is ours, not the user's). Each line is its own chunk, so any of them can be dropped:
- 16 `wiring`: ឥឡូវ យើងភ្ជាប់ម៉ូទ័រមួយ។ ព្រិន ប្រាំ របស់ អាឌុយណូ ភ្ជាប់ទៅ អ៊ីអិនអេ ... ជីអិនឌី របស់ អាឌុយណូ ក៏ត្រូវភ្ជាប់ជាមួយ ជីអិនឌី នេះដែរ។ (D5->ENA, D7->IN1, D8->IN2, motor->OUT1/OUT2, supply->12V/GND, common GND)
- 17 `setup_notes`: មុនពេលភ្ជាប់ ព្រិន ប្រាំ ទៅ អ៊ីអិនអេ ត្រូវដកជាំពឺរ អ៊ីអិនអេ ចេញ។ ... (setup_notes; "jumper" spoken ជាំពឺរ, new spelling: please confirm)
- 18 `code`: នៅក្នុងកូដ សេតអាប់ កំណត់ព្រិនទាំងបីជាទិន្នផល។ ... តម្លៃ មួយរយប៉ែតសិប កំណត់ល្បឿនម៉ូទ័រ។ (code walkthrough; សេតអាប់ / លូប / ទិន្នផល from prog_intro)
- 19 `end`: ចំណាំ ត្រូវទុកពេលឱ្យម៉ូទ័រឈប់សិន មុនពេលប្តូរទិសដៅ។ រយៈពេលនេះអាស្រ័យលើបន្ទុក និងនិចលភាពរបស់ម៉ូទ័រ។ (arduino_example.safety_note), then the Seksaa Tech end card
Without these lines the video ends after line 15, with no wiring, code or end card.

## 3. Facts: the user's script checked, plus numbers we added on screen
The user's facts all look right. Points to know:
- 10.3 "៥ វ៉ុល គឺជាតង់ស្យុងសម្រាប់សៀគ្វីបញ្ជា": true, but on most modules the 5V pin is an **output** from the onboard 78M05 when the
  5V-EN jumper is fitted, and an **input** when it is removed (the brief's pin_configuration says the same). The screen says "5V logic (in or out: jumper)".
- 10.7 + setup notes: with a **6 V** motor supply, the onboard 5V regulator gets too little input (it needs roughly 7 V or more), so a separate
  regulated 5 V logic supply is usually needed. This is on screen in the setup-notes checklist ("6 V may be too low for the onboard 5V regulator").
- Numbers **we** put on screen (not in the user's script), please confirm:
  - line 01: Arduino pin "≈ 20 mA (max 40 mA)", motor "needs 100s of mA" (ATmega328P: 20 mA recommended, 40 mA absolute max)
  - line 14: motor meter "≈4.2 V" from a 6.0 V supply, captioned "example at ~1 A (L298N typ. drop ≈ 1.8 V)" (L298 datasheet:
    total saturation drop 1.8 V typical, 3.2 V max at 1 A, so the real value depends on the current)
  - line 18: "Speed 180 of 255 (≈ 70%)"
- 10.4 safety note (never turn on both switches on one side) is on screen in line 09: "កុំបើក Q1 + Q3 (ឬ Q2 + Q4) ជាមួយគ្នា".
- 10.5 truth table: all five rows, including ENA = 0 -> output off, motor coasts (not spoken, shown dim in the table).
- 10.6 technical note: shown as "Speed is not exactly proportional to duty cycle".
- Not used: the brief's mention of TB6612FNG / DRV8833 as better low-voltage drivers (no voice text for it).
