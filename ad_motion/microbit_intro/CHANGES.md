# micro:bit intro (with MicroPython) - notes

Source = the user-approved `temp/microbit_intro/script.json` (13 sections), copied unchanged to `brief.json`.
`script.json` = the same Khmer text split into 26 lines (chunks 0-13, 1-2 lines per chunk, every chunk <= 400 chars),
made SPEAKABLE: no Latin letters, no digits, no ៖. Meaning and facts unchanged (checked by a diff: after the
substitutions below the voice text equals the approved text character for character, except item 3).
Voice: Dara (male, designed), style `explainer`:
`VOICE=dara ../.venv/bin/python -m vo_style.record microbit_intro microbit_intro explainer` (= `microbit_intro_vo.py`)
-> `voices/dara/microbit_intro/vo/<id>.wav`. The renderer reads that dir by default (VOICE / VO_DIR override it).
16:9 only (`render_microbit_intro.py` refuses VERTICAL=1) -> Video_Tutorials/Microbit_Intro_Video/Microbit_Intro_KH.mp4.

## Wording changes (voice text only; English stays on screen)
1. English words -> Khmer spelling, reusing the spellings of earlier packages (microcontroller/, prog_intro/,
   arduino_uno/, hc05_bluetooth/, l298n_driver/):
   - micro:bit -> មីក្រូប៊ីត · MicroPython -> មីក្រូផៃថុន · Python -> ផៃថុន · Microcontroller -> មីក្រូកុងត្រូល័រ
   - Microcontroller Development Board -> បន្ទះអភិវឌ្ឍន៍មីក្រូកុងត្រូល័រ (arduino_uno wording)
   - Arduino UNO -> អាឌុយណូ អ៊ូណូ · LED -> អិលអ៊ីឌី · Bluetooth -> ប៊្លូធូស · USB -> យូអេសប៊ី · GND -> ជីអិនឌី
   - Flash Memory -> អង្គចងចាំហ្វ្លាស · RAM -> រ៉េម · MHz -> មេហ្គាហឺត (already Khmer) · Digital -> ឌីជីថល · Analog -> អាណាឡូក
   - PWM -> ភីដាប់បលយូអឹម · Pin -> ភីន (never ព្រិន) · P0 / P1 / P2 -> ភីសូន្យ / ភីមួយ / ភីពីរ (microcontroller/)
   - Motor Driver -> ម៉ូទ័រ ដ្រាយវ័រ (l298n) · Radio -> វិទ្យុ (the source already says វិទ្យុ in section 3)
   NEW spellings (no earlier package had them; please listen):
   - nRF52833 -> អិនអាអេហ្វ ប្រាំ ពីរ ប្រាំបី បី បី (letter by letter, digits one by one, like អេធីមេហ្គា បី ពីរ ប្រាំបី ភី)
   - Arm Cortex-M4 -> អាម ខ័រតិច អឹមបួន
   - Input / Output / Processing -> អ៊ីនផុត / អោតផុត / ប្រូសេសស៊ីង (the source keeps them as English terms)
   - Accelerometer -> អាក់សេឡេរ៉ូម៉ែត្រ · Edge Connector -> អេជ ខុនណិចទ័រ · Breakout -> ប្រេកអោត
   - 3V (pin) -> បីវ៉ុល · AAA -> អេអេអេ · Web Browser -> វេបប្រោស័រ · Send (button) -> សេនដ៍
   - button A / B -> ប៊ូតុង អេ / ប៊ូតុង ប៊ី
   - code read aloud (section 10): from microbit import -> ហ្វ្រម មីក្រូប៊ីត អ៊ីមផត (ផ្កាយ kept), display ចុច scroll ->
     ឌីសផ្លេ ចុច ស្ក្រូល, Hello -> ហេឡូ, while True -> វ៉ាយល៍ ទ្រូ (វ៉ាយល៍ as in prog_loops)
2. Numbers -> words: ៣២ សាមសិបពីរ, ៦៤ ហុកសិបបួន, ៥១២ ប្រាំរយដប់ពីរ, ១២៨ មួយរយម្ភៃប្រាំបី, ២៥ ម្ភៃប្រាំ,
   ៥ គុណ ៥ -> ប្រាំ គុណ ប្រាំ, ០ ដល់ ១០២៣ -> សូន្យ ដល់ មួយពាន់ម្ភៃបី, ៣.៣ -> បីក្បៀសបី, ៣ / ៥ វ៉ុល -> បី / ប្រាំ វ៉ុល,
   ០ ដល់ ២៥៥ -> សូន្យ ដល់ ពីររយហាសិបប្រាំ, ៥០ -> ហាសិប, សញ្ញា ១ -> សញ្ញា មួយ.
3. Section 6: "យើងត្រូវប្រើ Edge Connector Breakout Board" -> "យើងត្រូវប្រើបន្ទះ អេជ ខុនណិចទ័រ ប្រេកអោត"
   ("Board" said as បន្ទះ in front of the name; the full English name is on screen).
4. Long sections split into lines at sentence ends (1 -> 00+01, 2 -> 02+03, 3 -> 04+05, 4 -> 06+07, 5 -> 08+09,
   6 -> 10+11+12, 7 -> 13+14, 8 -> 15+16, 9 -> 17+18, 10 -> 19+20, 11 -> 21+22, 12 -> 23, 13 -> 24+25).
   Section 6 is 3 lines over 2 chunks (5: 10+11, 6: 12) to stay <= 400 chars.

## Facts on screen (micro:bit V2; checked in test_microbit_intro.py)
- nRF52833, Arm Cortex-M4, 32-bit, 64 MHz, Flash 512 KB, RAM 128 KB, built-in Bluetooth radio.
- Front pads left -> right: 0, 1, 2, 3V, GND. Analog in: P0, P1, P2, P3, P4, P10 (VO names P0 P1 P2 "such as");
  analog 0-1023; PWM out. Logic ~3.3 V; 2 x AAA = 3 V; never 5 V on any pin.
- Light level via the LED screen 0-255, night-light threshold 50 (code from brief.json section 11, LED + resistor on P0).
- Back-of-board parts from the real V2 image's own silkscreen: processor = the left square, speaker = the centre
  square, accelerometer/compass = the small square bottom-left, microphone = next to the reset button, BLE antenna
  top-left. Light is measured by the LED matrix and temperature by the processor (chips only, no leader lines).

## Simplifications
- The front is drawn in code (5x5 LEDs, A/B buttons, touch logo, mic hole + LED, 5 rings + small strips); the
  number of small strips is reduced (3 per gap) so they read at video size.
- The editor scene is a generic drawing of python.microbit.org ("micro:bit Python Editor", Send to micro:bit,
  a simulator) - not a screen recording.
- Bank card is generic (no brand); the micro:bit (52 x 42 mm) is drawn to scale on it (85.6 x 54 mm).
