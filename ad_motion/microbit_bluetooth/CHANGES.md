# micro:bit built-in Bluetooth - notes

Source: the user-approved script `temp/microbit_bluetooth/script.json` (copied unchanged to `brief.json`, 12 scenes).
`script.json` = our package format (23 lines, chunks 0-11 = the 12 approved scenes, 1-2 lines per chunk, longest chunk
311 chars). Meaning and facts unchanged; nothing added or removed. Each approved scene was split at a sentence end into
at most two lines (dense 2-line chunks made the voice skip sentences before).
Voice: Dara (male, designed), style `explainer`:
`VOICE=dara ../.venv/bin/python -m vo_style.record microbit_bluetooth microbit_bluetooth explainer` (= `microbit_bluetooth_vo.py`)
-> `voices/dara/microbit_bluetooth/vo/<id>.wav`. 16:9 only (`render_microbit_bluetooth.py` refuses VERTICAL=1)
-> Video_Tutorials/Microbit_Bluetooth_Video/Microbit_Bluetooth_KH.mp4 (OUT overrides).

## Wording changes in the voice text (English / digits / symbols -> speakable Khmer; English stays on screen)
Spellings reused from hc05_bluetooth, mobile_to_arduino, l298n_driver, microcontroller, mk_logic:
- HC-05 -> អេចស៊ី សូន្យប្រាំ (hc05_bluetooth)
- Arduino -> អាឌុយណូ
- micro:bit -> មីក្រូប៊ីត (microcontroller, mk_logic); BBC micro:bit -> ប៊ីប៊ីស៊ី មីក្រូប៊ីត
- Bluetooth / bluetooth (extension) -> ប៊្លូធូស
- Bluetooth Low Energy -> ប៊្លូធូស ឡូ អេនើជី (hc05_bluetooth)
- Android -> អេនដ្រយ (mobile_to_arduino); iPhone -> អាយហ្វូន (hc05_bluetooth)
- MicroPython -> មីក្រូផៃថុន (microcontroller); MakeCode -> មេកខូដ (mk_logic)
- UART -> យូអាត (hc05_bluetooth); "UART Service" -> យូអាត សឺវិស
- button A -> ប៊ូតុង អេ (mk_logic)
- L298N -> អិល ពីរ ប្រាំបួន ប្រាំបី អិន (l298n_driver)
- Pin -> ភីន (CLAUDE.md, never ព្រិន); ENA -> អ៊ីអិនអេ; IN1 / IN2 -> អ៊ិន មួយ / អ៊ិន ពីរ (l298n_driver)
- P2 / P8 / P16 -> ភី ពីរ / ភី ប្រាំបី / ភី ដប់ប្រាំមួយ (microcontroller says ភីសូន្យ ភីមួយ ភីពីរ)
- F / B / S -> អែហ្វ / ប៊ី / អេស (F as in hc05_bluetooth)
New transliterations (no earlier package had them; please listen to these):
- Extensions -> អ៊ិចស្ទែនសិន
- Radio (the MakeCode radio feature) -> រ៉ាដ្យូ (kept as the feature name, not វិទ្យុ)
- Project Settings -> ប្រូជែក សិតធីង
- No Pairing Required -> ណូ ភែរីង រីខ្វាយ (ភែរីង as in hc05_bluetooth)
- on start -> អន ស្តាត
- bluetooth uart service -> ប៊្លូធូស យូអាត សឺវិស
- on bluetooth connected / disconnected -> អន ប៊្លូធូស ខនណិកធីត / អន ប៊្លូធូស ឌីសខនណិកធីត
- on bluetooth uart data received -> អន ប៊្លូធូស យូអាត ដាតា រីស៊ីវ (ដាតា, រីស៊ីវ as in hc05_bluetooth)
- bluetooth uart write string -> ប៊្លូធូស យូអាត រ៉ាយ ស្ទ្រីង
- Bluefruit Connect -> ប៊្លូហ្វ្រូត ខនណិច
- the # sign -> សញ្ញាហាស ("សញ្ញា #" -> "សញ្ញាហាស"; "១#" -> "មួយ សញ្ញាហាស"; "F#" -> "អែហ្វ សញ្ញាហាស" ...)
- digits: "លេខ ១" -> "លេខ មួយ", "លេខ ០" -> "លេខ សូន្យ"
Other small edits (no meaning change):
- scene 1 split: "...នៅលើបន្ទះស្រាប់។" | "ក្នុងវីដេអូនេះ ..."
- scene 10: "យើងប្រើ Pin ដូច..." -> "យើងប្រើ ភីន ដូច..."; "P2 ទៅ ENA, P8 ទៅ IN1" -> the comma dropped (spoken list)

## On screen (our drawings, assets/SOURCES.txt)
- micro:bit back photo (microcontroller/assets/microbit.png, printed "BLE ANTENNA") for the BLE scene; the FRONT
  (5x5 LEDs, buttons A/B, edge connector) is code-drawn. LED images = MakeCode IconNames/ArrowNames (Heart, Yes, No,
  North, South). Edge order follows the real front: P8 right after pad 1, P2 = middle pad, P16 just before 3V.
- MakeCode-style editor (simulator | toolbox | workspace), blocks drawn in MakeCode shapes and colours with the block
  text of the approved code: on start + bluetooth uart service; on bluetooth connected -> show icon Yes; disconnected ->
  show icon No; on bluetooth uart data received [#] -> set cmd to bluetooth uart read until [#] -> if "1" show icon Heart /
  else if "0" clear screen; on button A pressed -> bluetooth uart write string "A". (The approved code's disconnected
  handler also calls stopMotor(); the status scene shows only the show-icon part the voice describes.)
- Extensions dialog: search "bluetooth", the bluetooth tile picked; then "Some extensions will be removed" dialog
  (our generic wording: bluetooth and radio can't be used together in one program, so radio will be removed) -> OK;
  toolbox Radio struck out, Bluetooth category added.
- Project Settings page with the three pairing choices (No Pairing Required / JustWorks pairing (default) / Passkey
  pairing), No Pairing Required selected.
- Phones: Android (punch-hole camera) and iPhone (pill camera) drawn by us; generic BLE UART app screens: scanner list
  (BBC micro:bit + Connect), modules (Info, UART, Plotter, Controller), UART console (sent / recv + Send). "Bluefruit
  Connect" is plain text only - no app logo, no screenshots.
- Motor: L298N + kit motor; P2 -> ENA, P8 -> IN1, P16 -> IN2 (same as the L298N video); F# = arrow North + forward
  spin, B# = arrow South + reverse spin, S# = icon No + stop (as in the approved code).
- Hook shows the previous setup (phone + HC-05 + Arduino Uno) from frame 0, then the micro:bit (no extra module).
- End card: Seksaa Tech logo + contact.py (PHONE_LABEL_KH, PHONE, EMAIL_TECH). No subtitles (lab rule).
