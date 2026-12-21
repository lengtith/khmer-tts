# HC-05 lesson: changes from the user's script (brief.json)

30 lines / 19 chunks, 5,441 voice characters (~6.5 min at 13.9 chars/s; the brief estimated 7:00).
Each of the 13 user scenes is split into 1-3 lines (`user_scene` in script.json). The text is the user's, word for word, except for these changes.

## Voice-only spellings (English stays on screen)
| user text | voice text |
|---|---|
| HC-05 | អេចស៊ី សូន្យប្រាំ |
| Bluetooth / Bluetooth Module | ប៊្លូធូស / ប៊្លូធូស ម៉ូឌុល (Module alone: ម៉ូឌុល) |
| Arduino / Arduino UNO | អាឌុយណូ / អាឌុយណូ អ៊ូណូ (series spelling) |
| Microcontroller | មីក្រូកុងត្រូល័រ (series spelling) |
| Bluetooth Classic | ប៊្លូធូស ក្លាសិក |
| Serial Port Profile | ស៊ែរៀល ផត ប្រូហ្វាយ |
| UART | យូអាត |
| LED | អិលអ៊ីឌី (CLAUDE.md) |
| Pin | ព្រិន (series spelling) |
| VCC / GND / TXD / RXD | វីស៊ីស៊ី / ជីអិនឌី / ធីអិចឌី / អាអិចឌី |
| TX / RX | ធីអិច / អាអិច |
| KEY / EN / STATE | ឃី / អ៊ីអិន / ស្ទេត |
| F / Forward | អែហ្វ / ហ្វរវើដ |
| Transmit / Receive | ត្រានស្មីត / រីស៊ីវ |
| Baud Rate / Baud | បូដ រេត / បូដ |
| Bluetooth Pairing | ប៊្លូធូស ភែរីង |
| Data Mode / AT Mode | ដាតា មូដ / អេធី មូដ |
| Master / Slave | ម៉ាស្ទ័រ / ស្លេវ |
| Logic | ឡូជីក |
| Voltage Divider | វ៉ុលធេច ឌីវាយឌ័រ |
| L298N Motor Driver | អិល ពីរ ប្រាំបួន ប្រាំបី អិន ម៉ូទ័រ ដ្រាយវ័រ |
| Bluetooth Low Energy | ប៊្លូធូស ឡូ អេនើជី |
| iPhone | អាយហ្វូន |
| Seksaa Tech Academy — Right Start, Right Future។ | សិក្សាថិច អាខាដឹមី រ៉ាយ ស្តាត រ៉ាយ ហ្វ្យូចឺ។ (dash removed) |

## Numbers written as words
- ២.៤ ជីហ្គាហឺត -> ពីរចុចបួន ជីហ្គាហឺត
- ៩៦០០ (twice) -> ប្រាំបួនពាន់ប្រាំមួយរយ
- ៥ វ៉ុល -> ប្រាំ វ៉ុល; ៣.៣ វ៉ុល -> បីចុចបី វ៉ុល
- លេខ ១ / លេខ ០ -> លេខ មួយ / លេខ សូន្យ

## Term rule (CLAUDE.md)
- Scene 9: "យើងអាចប្រើរេស៊ីស្តង់ពីរ" (two resistances) -> "យើងអាចប្រើរេស៊ីស្ទ័រពីរ" (two resistors).

## Small wording changes for the split
- Scene 5: "នៅលើ HC-05 Bluetooth Module" -> "នៅលើ អេចស៊ី សូន្យប្រាំ ប៊្លូធូស ម៉ូឌុល" (spelling only).
- No ៖ in the user's text, so none was removed. Nothing was shortened or reworded otherwise.

## Facts to check (not changed in the voice)
1. **The reference photos show the wrong header.** Every module image the user sent shows 5 pins (one shows 4); the common HC-05 (ZS-040) board has 6: EN/KEY, VCC, GND, TXD, RXD, STATE. The pin scenes use the top-down photo with its header rebuilt to 6 pins (assets/hc05_6pin.png, make_assets.py). The design-sheet pictures (still 5 pins) appear only as the title and end cards.
2. **TXD straight to Arduino RX (scene 9).** This usually works. HC-05 TXD is about 3.3 V, and an ATmega328P at 5 V reads HIGH from 3.0 V, so the margin is small. "ជាទូទៅ" in the voice covers this. In the brief's wiring, "Arduino RX" is D10 (SoftwareSerial RX), not pin 0; the screen says "D10 (RX)".
3. **The divider is correct.** D11 -> R1 1 kΩ -> RXD, with R2 2 kΩ to GND: 5 × 2/3 = 3.33 V. On screen, R2 goes to the Uno GND pin next to pin 13.
4. **VCC to 5 V** is only fine on breakout boards that have a regulator (most ZS-040 boards are rated 3.6-6 V). The screen says "VCC → 5 V (regulated breakout)".
5. **LED blink patterns are not in the user's text.** I added them on screen in the pairing and pin scenes. They are the common firmware behaviour: a fast blink means waiting to pair, two short blinks every ~2 s mean connected, and a slow blink every ~2 s means AT mode (that last one is not shown). Firmware can differ.
6. **AT commands in the AT-mode panel:** AT, AT+NAME=SEKSAA_ROBOT, AT+PSWD?, AT+UART?, AT+ROLE=0. The reply formats shown (+PSWD:1234, +UART:9600,0,0) are from the common 2.0 firmware; some boards answer +PIN or use quoted values. The panel title says "38400 baud", which is the full AT mode with KEY held HIGH, as in the brief.
7. **The 9600 baud default** (brief note): it is common, but firmware can differ. The screen says "9600 baud (common default)".
8. **L298N (production note):** it drops about 2 V, so a 6 V motor supply gives the motors about 4 V. The voice does not cover this; it may be worth a later mention.
9. **Range ≈ 10 m** is shown as approximate and "depends on walls & obstacles", following the voice.
10. **The timeout code is mine.** The safety scene shows an example sketch (`millis() - lastCommand > 500` -> `stopMotors()`) that is not in the brief. It only illustrates "stop when commands stop".
