"""S4 Forge2C W4: Reading Serial Input (Seksaa Tech), motion style 4 `lab`, 16:9 only, Dara voice.

Real Tinkercad clips (design "Forge2C W4 Serial Input - Command Console", forge2c/rec.py with typed input):
  assets/sim/echo_screen.mp4      type "Hello" -> echoed back
  assets/sim/parseint_screen.mp4  type "21" -> "21 x 2 = 42"
  assets/sim/console_screen.mp4   LED on D13, piezo on D8; ? / 1 / 0 / b3 / hi
"""
import pathlib, sys

D = pathlib.Path(__file__).parent
sys.path[:0] = [str(D.parent / "forge2c")]
import f2  # noqa: E402
from f2 import (S, CYAN, AMBER, WHITE, MUTED, GREEN, RED, PURPLE, k_at, chip_at, label, box,  # noqa: E402
                code_scene, sim_scene, chips_scene, end_scene, cells_row)

L = f2.Lesson(D, "Forge2C W4 Serial Input - Command Console")
END_HOLD = f2.END_HOLD
CON_RECT = f2.circuit_rect(L, "console", t=2.0, pad=40, aspect=1.2)

AVAIL = ["if (Serial.available() > 0) {", "  // bytes are waiting", "}"]
READLN = ["String line = Serial.readStringUntil('\\n');", "line.trim();"]
LOOPS = ["while (condition) {", "  // check first, then run", "}", "", "do {", "  // run once, then check",
         "} while (condition);"]
DOW = ["int n;", "do {", "  Serial.println(\"Enter a number 1-9\");", "  while (Serial.available() == 0) { }",
       "  n = Serial.parseInt();", "} while (n < 1 || n > 9);"]
BC = ["while (Serial.available() > 0) {", "  char c = Serial.read();", "  if (c == '\\n') {", "    break;", "  }",
      "  if (c == ' ') {", "    continue;", "  }", "  Serial.print(c);", "}"]
SW = ["switch (cmd) {", "  case '1':", "    // LED on", "    break;", "  case '0':", "    // LED off", "    break;",
      "  default:", "    // unknown command", "}"]
BEEP = ["switch (cmd.charAt(0)) {", "  // case '1', '0', '?' ...", "  case 'b': {", "    int n = cmd.substring(1).toInt();",
        "    for (int i = 0; i < n; i++) {", "      tone(BUZZER, 880, 150);", "      delay(300);", "    }",
        "    Serial.println(\"Beep x\" + String(n));", "    break;", "  }", "}"]
UNK = ["switch (cmd.charAt(0)) {", "  case '1': ... break;", "  case '0': ... break;", "  case '?': ... break;",
       "  case 'b': ... break;", "  default:", "    Serial.println(\"Unknown: \" + cmd);", "}"]
CH = ["Serial.println(\"First name?\");", "// read the first name", "Serial.println(\"Last name?\");",
      "// read the last name", "// print: Sophea Chan"]


def _ed(code, y0=150, size=46, w=1780):
    return f2.ed_for(code, 70, y0, w, 120 + int(len(code) * size * 1.5), size)


def _both(*fns):
    def fn(img, lt, dur):
        for f in fns:
            f(img, lt, dur)
    return fn


def _chip(kh, en, xy, scene, when, size=38):
    return lambda img, lt, dur: chip_at(img, kh, en, xy, lt, L.t(scene, when, dur), size=size)


# ================================================================ custom
def scene_buffer(img, lt, dur):
    k = k_at(lt, 0.0)
    label(img, (300, 560), "Serial Monitor", 36, CYAN, k, name="pc")
    label(img, (1640, 560), "Arduino", 36, GREEN, k, name="ard")
    kb = k_at(lt, L.t("buffer", "ហៅថា បាបហ្វើ", dur))
    box(img, (540, 440, 1380, 680), kb, AMBER, r=18)
    label(img, (960, 400), "buffer", 36, AMBER, kb, name="buf")
    vals = ["H", "e", "l", "l", "o", "\\n"]
    out = k_at(lt, L.t("buffer", "យកវាចេញម្តងមួយបៃ", dur))
    cells_row(img, 600, 510, vals, k_at(lt, 0.2), cw=110, ch=100, col=CYAN, size=40,
              hi={0: (GREEN, out)}, idx=False, name="bytes")
    label(img, (1480, 560), "→", 60, GREEN, out, name="arrow")
    chip_at(img, "បាបហ្វើ", "Bytes wait in the buffer", (700, 880), lt, L.t("buffer", "ហៅថា បាបហ្វើ", dur), size=40)
    chip_at(img, "មួយបៃម្តង", "Read one byte at a time", (1220, 880), lt, L.t("buffer", "យកវាចេញម្តងមួយបៃ", dur), size=40)


# ================================================================ scenes
SCENES = {
    "hook": chips_scene(L, "hook", [("Arduino → PC", "print: what we did so far", -1.0),
                                    ("PC → Arduino", "read: today", "ធ្វើផ្ទុយវិញ")], y=820, size=44,
                        extra=f2.big_title("អានទិន្នន័យពីសៀរៀល", "Reading Serial Input", y=360)),
    "buffer": scene_buffer,
    "available": code_scene(L, "available", AVAIL, "echo.ino", ed=_ed(AVAIL),
                            hl=[("Serial.available()", CYAN, "សៀរៀល អាវ៉េឡាប៊ល"), ("> 0", AMBER, "បើធំជាងសូន្យ")],
                            extra=_both(_chip("available()", "How many bytes are waiting", (640, 760), "available",
                                              "សៀរៀល អាវ៉េឡាប៊ល"),
                                        _chip("> 0", "Data has arrived", (1280, 760), "available", "មានទិន្នន័យចូល"))),
    "read": code_scene(L, "read", "echo", "echo.ino",
                       hl=[("char c = Serial.read();", AMBER, "សៀរៀល រីដ"), ("Serial.print(c);", GREEN, "កម្មវិធីបន្ទរ")],
                       chips=[("read()", "Takes one byte out", "សៀរៀល រីដ"),
                              ("បន្ទរ", "Echo: print what came in", "កម្មវិធីបន្ទរ")]),
    "echo_run": sim_scene(L, "echo_run", "echo", "echo", offset=-1.0, mon_lines=4, mon_w=300,
                          hl=[("char c = Serial.read();", AMBER, "វាយពាក្យ ហេឡូ"), ("Serial.print(c);", GREEN,
                                                                                     "និយាយវាឡើងវិញ")],
                          chips=[("Hello → Hello", "Arduino says it back", "និយាយវាឡើងវិញ")]),
    "readuntil": code_scene(L, "readuntil", READLN, "serial.ino", ed=_ed(READLN),
                            hl=[("Serial.readStringUntil('\\n')", AMBER, "រីដស្ទ្រីងអាន់ធីល"),
                                ("'\\n'", RED, "តួអក្សរចុះបន្ទាត់"), ("line.trim();", GREEN, "ហើយ ទ្រីម")],
                            extra=_both(_chip("មួយបន្ទាត់ពេញ", "A whole line as a String", (500, 760), "readuntil",
                                              "រីដស្ទ្រីងអាន់ធីល"),
                                        _chip("'\\n'", "Stops at the newline", (960, 760), "readuntil",
                                              "តួអក្សរចុះបន្ទាត់"),
                                        _chip("trim()", "Removes leftover spaces", (1420, 760), "readuntil", "ហើយ ទ្រីម"))),
    "parseint": sim_scene(L, "parseint", "parseint", "parseint", mon_lines=4, mon_w=300,
                          hl=[("int n = Serial.parseInt();", AMBER, "សៀរៀល ផាសអ៊ីន"),
                              ("Serial.println(n * 2);", GREEN, "គុណពីរ")],
                          chips=[("parseInt()", "Skips non-digits, reads a number", "រំលងតួអក្សរដែលមិនមែនលេខ"),
                                 ("21 × 2 = 42", "Now it is a real number", "បានសែសិបពីរ")]),
    "loops_recap": code_scene(L, "loops_recap", LOOPS, "loops.ino", ed=_ed(LOOPS, size=44, w=1150),
                              hl=[("while (condition) {", CYAN, "វ៉ាយល៍ ពិនិត្យមុន"),
                                  ("do {", AMBER, "ដូ វ៉ាយល៍ ធ្វើម្តងសិន"),
                                  ("} while (condition);", AMBER, "ដូ វ៉ាយល៍ ធ្វើម្តងសិន")],
                              chips=[("while", "Checks first", "វ៉ាយល៍ ពិនិត្យមុន"),
                                     ("do … while", "Runs once, then checks", "ដូ វ៉ាយល៍ ធ្វើម្តងសិន")]),
    "dowhile_menu": code_scene(L, "dowhile_menu", DOW, "menu.ino",
                               hl=[("Serial.println(\"Enter a number 1-9\");", CYAN, "សូមបញ្ចូលលេខ"),
                                   ("} while (n < 1 || n > 9);", AMBER, "ដរាបណាលេខមិននៅចន្លោះ")],
                               chips=[("យ៉ាងហោចណាស់ម្តង", "The question shows at least once", "យ៉ាងហោចណាស់ម្តង"),
                                      ("1 … 9", "Asks again until valid", "ដរាបណាលេខមិននៅចន្លោះ")]),
    "break_continue": code_scene(L, "break_continue", BC, "serial.ino",
                                 hl=[("break;", RED, "ប្រេក ចេញពីរង្វិលជុំភ្លាម"),
                                     ("continue;", AMBER, "ខនធីនីវ រំលងជុំនេះ")],
                                 chips=[("break", "Leaves the loop now", "ប្រេក ចេញពីរង្វិលជុំភ្លាម"),
                                        ("continue", "Skips to the next round", "ខនធីនីវ រំលងជុំនេះ")]),
    "switch_intro": code_scene(L, "switch_intro", SW, "console.ino",
                               hl=[("switch (cmd) {", CYAN, "ស្វីច ពិនិត្យអថេរមួយ"),
                                   ("case '1':", AMBER, "លោតទៅ ខេស"), ("case '0':", AMBER, "លោតទៅ ខេស")],
                               chips=[("if … else if …", "Too long for many choices", "វែងពេក"),
                                      ("switch / case", "Jumps to the matching case", "លោតទៅ ខេស")]),
    "switch_parts": code_scene(L, "switch_parts", SW, "console.ino",
                               hl=[("break;", GREEN, "បញ្ចប់ដោយ ប្រេក"), ("break;", GREEN, "បញ្ចប់ដោយ ប្រេក", 1),
                                   ("default:", PURPLE, "ឌីហ្វលត៍ ដំណើរការ")],
                               chips=[("break", "Ends each case", "បញ្ចប់ដោយ ប្រេក"),
                                      ("ភ្លេច break", "Falls into the next case", "បើភ្លេច ប្រេក"),
                                      ("default", "When no case matches", "ឌីហ្វលត៍ ដំណើរការ")]),
    "console": sim_scene(L, "console", "console", circuit=CON_RECT, mon_lines=7, mon_w=330,
                         chips=[("1 / 0", "LED on / off", "ផ្ញើលេខមួយ"), ("?", "Shows the help", "ផ្ញើសញ្ញាសួរ")],
                         head=("ផ្ទាំងបញ្ជាពាក្យបញ្ជា", "Command console")),
    "beep": code_scene(L, "beep", BEEP, "console.ino",
                       hl=[("switch (cmd.charAt(0)) {", CYAN, "ស្វីច ពិនិត្យតួអក្សរទីមួយ"),
                           ("case 'b': {", AMBER, "ខេស ប៊ី"),
                           ("int n = cmd.substring(1).toInt();", GREEN, "សាប់ស្ទ្រីង និង ធូអ៊ីន"),
                           ("tone(BUZZER, 880, 150);", PURPLE, "បន្លឺសំឡេងតាមចំនួននោះ")],
                       chips=[("b3", "Beep 3 times", "ខេស ប៊ី"),
                              ("substring(1).toInt()", "The number after b", "សាប់ស្ទ្រីង និង ធូអ៊ីន")]),
    "unknown": code_scene(L, "unknown", UNK, "console.ino",
                          hl=[("default:", RED, "ទៅដល់ ឌីហ្វលត៍"),
                              ("Serial.println(\"Unknown: \" + cmd);", RED, "បោះពុម្ពសារកំហុស")],
                          chips=[("default", "Any other command", "ទៅដល់ ឌីហ្វលត៍"),
                                 ("Unknown: …", "An error message", "បោះពុម្ពសារកំហុស")]),
    "console_run": sim_scene(L, "console_run", "console", circuit=CON_RECT, establish=False, offset=3.0, speed=1.6,
                             mon_lines=7, mon_w=330,
                             chips=[("LED on · LED off", "1 and 0", "អំពូលភ្លឺ"), ("Beep x3", "b3", "ប៊ីប បី"),
                                    ("Unknown: hi", "Not a command", "មិនស្គាល់")]),
    "bt_tease": chips_scene(L, "bt_tease", [("Bluetooth = Serial", "A Bluetooth module is serial too",
                                             "ម៉ូឌុលប៊្លូធូស"),
                                            ("សប្តាហ៍ទី 11", "Week 11: a robot from your phone", "សប្តាហ៍ទីដប់មួយ")],
                            size=44, head=("កូដដដែល", "The same code")),
    "challenge": code_scene(L, "challenge", CH, "challenge.ino", ed=_ed(CH, size=44),
                            hl=[("// print: Sophea Chan", AMBER, "បោះពុម្ពឈ្មោះពេញ")],
                            extra=_both(_chip("លំហាត់", "Challenge", (700, 860), "challenge", "លំហាត់សម្រាប់អ្នក"),
                                        _chip("first + \" \" + last", "Space in between", (1220, 860), "challenge",
                                              "បោះពុម្ពឈ្មោះពេញ"))),
    "outro": end_scene(L, "outro", [("read()", "Read what the user sends", "ការអានទិន្នន័យពីអ្នកប្រើ"),
                                    ("switch", "One case per command", "ផ្ទាំងបញ្ជា"),
                                    ("ផ្ទាំងបញ្ជា", "Better than a few buttons", "ជួបគ្នានៅមេរៀនក្រោយ")]),
}
OWN_KEYWORDS = set(SCENES)
GROUP_OF = {}
HARD_CUT_INTO = set()
