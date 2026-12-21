"""S4 Forge2C W6: Finding and Fixing Bugs (Seksaa Tech), motion style 4 `lab`, 16:9 only, Dara voice.

Real Tinkercad material (design "Forge2C W6 Debugging - Broken Counter", 4 LEDs on D2-D5):
  err_broken / err_fix1 / err_fix2 .png   the real compiler error screens of the first three stages
  fix3      compiles: Total ms -25536, "Count: 6 / Halfway" every round
  printdbg  + Serial.print of each pin -> "pin 0" at index 4
  fix4      == fixed: Count 1 ... 10, still "pin 0"
  fix5      <= fixed: pins 2-5 only, Total still -25536
  fixed     all six bugs fixed: Total ms 40000, Count 1 ... 10, Halfway once
  ledtest   a 3-line sketch that only lights the LED on pin 4
"""
import pathlib, sys

from PIL import Image

D = pathlib.Path(__file__).parent
sys.path[:0] = [str(D.parent / "forge2c")]
import f2  # noqa: E402
from f2 import (S, T, CYAN, AMBER, WHITE, MUTED, GREEN, RED, PURPLE, k_at, chip_at, label,  # noqa: E402
                code_scene, sim_scene, chips_scene, end_scene)

L = f2.Lesson(D, "Forge2C W6 Debugging - Broken Counter")
END_HOLD = f2.END_HOLD
DBG_RECT = f2.circuit_rect(L, "fix3", t=2.0, pad=60, aspect=1.2)

SIM = D / "assets" / "sim"
BROKEN = L.ino("broken")
FIX1, FIX2, FIX3 = L.ino("fix1"), L.ino("fix2"), L.ino("fix3")
GOAL = ["// What this sketch should do:", "//  1. count from 1 to 10", "//  2. light 4 LEDs in order",
        "//  3. print the total time: 40000 ms"]
PRINT = ["for (int i = 0; i <= 4; i++) {", "  Serial.print(\"pin \");", "  Serial.println(LEDS[i]);",
         "  digitalWrite(LEDS[i], HIGH);", "  delay(150);", "  digitalWrite(LEDS[i], LOW);", "}"]
EQ = ["if (count < 10) {", "  count++;", "  Serial.print(\"Count: \");", "  Serial.println(count);",
      "  if (count = 5) {", "    Serial.println(\"Halfway\");", "  }", "}"]
OBO = ["const int LEDS[] = {2, 3, 4, 5};", "", "for (int i = 0; i <= 4; i++) {", "  Serial.print(\"pin \");",
       "  Serial.println(LEDS[i]);", "  ...", "}"]
OVF = ["int total = 0;", "for (int step = 0; step < 4; step++) {", "  total = total + 10000;", "}",
       "Serial.print(\"Total ms: \");", "Serial.println(total);"]
LEDTEST = L.ino("ledtest")

_BANNERS = {}


def _banner(name, width=880):
    """The red error area of a real Tinkercad screenshot (3840x2160, DPR 2), scaled to `width`."""
    if name not in _BANNERS:
        im = Image.open(SIM / f"err_{name}.png").convert("RGB")
        import numpy as np
        a = np.asarray(im).astype(int)
        red = (abs(a[..., 0] - 238) < 14) & (abs(a[..., 1] - 108) < 20) & (abs(a[..., 2] - 86) < 20)
        rows = np.where(red[im.height // 2:].sum(1) > 600)[0] + im.height // 2
        y0, y1 = rows.min(), rows.max()
        cols = np.where(red[y0:y1 + 1].sum(0) > (y1 - y0) * 0.8)[0]
        im = im.crop((cols.min(), y0, cols.max() + 1, min(im.height, y1 + 150)))
        _BANNERS[name] = im.resize((width, int(im.height * width / im.width)), Image.LANCZOS)
    return _BANNERS[name]


def _err_shot(scene, name, when, x0=980, y0=760, width=880):
    def fn(img, lt, dur):
        fr = _banner(name, width)
        t0 = L.t(scene, when, dur) if isinstance(when, str) else when
        T.monitor(img, (x0, y0, x0 + width + 40, y0 + fr.height + 40), fr, lt, delay=t0,
                  tag=("Tinkercad", "Real compiler message"))
    return fn


def _ed(code, x0=60, y0=150, size=34, w=880, max_h=900):
    return f2.ed_for(code, x0, y0, w, min(max_h, 120 + int(len(code) * size * 1.5)), size)


def _both(*fns):
    def fn(img, lt, dur):
        for f in fns:
            f(img, lt, dur)
    return fn


def _chip(kh, en, xy, scene, when, size=38):
    return lambda img, lt, dur: chip_at(img, kh, en, xy, lt, L.t(scene, when, dur), size=size)


def _circuit_still(scene, name, when):
    def fn(img, lt, dur):
        scr = L.screen(name)
        fr = f2.crop(L, name, scr.length - 0.3, DBG_RECT, 1.0)
        T.monitor(img, (1000, 150, 1870, 960), fr, lt, delay=L.t(scene, when, dur))
    return fn


def _search(img, lt, dur):
    k = k_at(lt, L.t("search_tip", "លើអ៊ីនធឺណិត", dur))
    if k <= 0:
        return
    f2.box(img, (360, 300, 1560, 400), k, col=CYAN, r=50)
    label(img, (960, 350), "error: '___' was not declared in this scope", 40, WHITE, k, name="search")


def _bug(img, lt, dur):
    """A simple code-drawn bug, on screen from frame 0."""
    from PIL import ImageDraw
    d = ImageDraw.Draw(img)
    cx, cy = 960, 540
    for sx in (-1, 1):
        for dy in (-40, 0, 40):
            d.line((cx + sx * 50, cy + dy, cx + sx * 115, cy + dy + 25), fill=(236, 240, 244), width=8)
        d.line((cx + sx * 18, cy - 95, cx + sx * 45, cy - 135), fill=(236, 240, 244), width=6)
    d.ellipse((cx - 62, cy - 80, cx + 62, cy + 90), fill=(214, 64, 64), outline=(236, 240, 244), width=5)
    d.line((cx, cy - 60, cx, cy + 88), fill=(30, 20, 20), width=5)
    d.ellipse((cx - 38, cy - 118, cx + 38, cy - 58), fill=(40, 44, 52), outline=(236, 240, 244), width=4)
    for x, y in ((-30, -20), (28, 10), (-26, 45), (30, 52)):
        d.ellipse((cx + x - 11, cy + y - 11, cx + x + 11, cy + y + 11), fill=(30, 20, 20))
    T.note((cx - 120, cy - 140, cx + 120, cy + 120), "bug", 1.0)


# ================================================================ scenes
SCENES = {
    "hook": chips_scene(L, "hook", [("ប៊ិក = កំហុសក្នុងកូដ", "A bug is a mistake in the code", -1.0),
                                    ("មិនដំណើរការ ឬខុស", "It does not run, or it runs wrong", "ធ្វើការខុសពីការរំពឹង")],
                        y=820, size=44, extra=_both(f2.big_title("ប៊ិក", "Finding and Fixing Bugs", y=240), _bug)),
    "two_types": chips_scene(L, "two_types",
                             [("កំហុសវាក្យសម្ព័ន្ធ", "Syntax error: the compiler stops", "កំហុសវាក្យសម្ព័ន្ធ"),
                              ("កំហុសតក្កវិជ្ជា", "Logic error: it runs, but wrong", "កំហុសតក្កវិជ្ជា")], size=46),
    "broken_sketch": code_scene(L, "broken_sketch", GOAL, "broken.ino", ed=_ed(GOAL, size=44, w=1250),
                                chips=[("ប៊ិក 6", "Six hidden bugs", "ប៊ិកលាក់ប្រាំមួយ"),
                                       ("1 … 10", "Count to ten", "រាប់ពីមួយ"),
                                       ("LED 4", "Four LEDs in order", "ភ្លឺអំពូលបួន")], chip_x=1590),
    "bug1_semicolon": code_scene(L, "bug1_semicolon", BROKEN[:6], "broken.ino", ed=_ed(BROKEN[:6], size=40, w=1300),
                                 hl=[("int count = 0", AMBER, "កំហុសពិត")],
                                 err=(3, "4:3: error: expected ',' or ';' before 'void'", "សារកំហុសដំបូង"),
                                 extra=_both(_err_shot("bug1_semicolon", "broken", "សារកំហុសដំបូង", x0=60, y0=700),
                                             _chip("បន្ទាត់ 4", "The message says line 4", (1250, 700),
                                                   "bug1_semicolon", "វាប្រាប់លេខបន្ទាត់"),
                                             _chip("បន្ទាត់ 2", "The real bug: line 2, no ;", (1250, 840),
                                                   "bug1_semicolon", "កំហុសពិត"))),
    "one_at_a_time": chips_scene(L, "one_at_a_time",
                                 [("កែម្តងមួយ", "Fix one error at a time", "កែម្តងមួយកំហុស"),
                                  ("កុំផាយម្តងទៀត", "Then compile again", "កុំផាយម្តងទៀត")], y=300, size=42,
                                 extra=_err_shot("one_at_a_time", "fix1", "សារកំហុសច្រើនទៀត", x0=480, y0=480)),
    "bug2_type": code_scene(L, "bug2_type", FIX1[:10], "broken.ino", ed=_ed(FIX1[:10], size=32, w=1300),
                            hl=[("int name = \"Robot\";", AMBER, "យើងដាក់ពាក្យ")],
                            err=(8, "9:14: error: invalid conversion from 'const char*' to 'int'", "កុំផាយល័រប្រាប់ថា"),
                            extra=_both(_err_shot("bug2_type", "fix1", "កុំផាយល័រប្រាប់ថា", x0=60, y0=800),
                                        _chip("String name", "Fix: change the type to String", (1250, 840),
                                              "bug2_type", "ប្តូរប្រភេទទៅ"))),
    "bug3_scope": code_scene(L, "bug3_scope", FIX2[3:16], "broken.ino", ed=_ed(FIX2[3:16], size=30, w=880),
                             hl=[("int total = step * 10000 + 10000;", CYAN, "ប្រកាសក្នុងរង្វិលជុំ"),
                                 ("Serial.println(total);", RED, "បោះពុម្ពវានៅខាងក្រៅ")],
                             err=(11, "15:18: error: 'total' was not declared in this scope", "សារកំហុសប្រាប់ថា"),
                             extra=_both(_err_shot("bug3_scope", "fix2", "សារកំហុសប្រាប់ថា", x0=960, y0=150,
                                                   width=900),
                                         _chip("int total = 0;", "Fix: declare it above the loop", (1450, 760),
                                               "bug3_scope", "ផ្លាស់វាទៅខាងលើ"))),
    "search_tip": chips_scene(L, "search_tip",
                              [("ចម្លងសារ", "Copy the message", "ចម្លងវាទៅស្វែងរក"),
                               ("ស្វែងរក", "Search online", "លើអ៊ីនធឺណិត"),
                               ("កុំដាក់ឈ្មោះអថេរ", "Leave out your own variable names", "ដោយកុំដាក់ឈ្មោះ")],
                              y=700, size=40, extra=_search),
    "compiles": sim_scene(L, "compiles", "fix3", circuit=DBG_RECT, mon_lines=8, mon_w=260,
                          chips=[("កុំផាយបាន", "It compiles", "ឥឡូវ កុំផាយបានហើយ"),
                                 ("តែធ្វើការខុស", "But it works wrong", "តែកម្មវិធីនៅតែធ្វើការខុស"),
                                 ("កំហុសតក្កវិជ្ជា", "Logic error: no message", "នេះជាកំហុសតក្កវិជ្ជា")]),
    "print_tool": code_scene(L, "print_tool", PRINT, "broken.ino", ed=_ed(PRINT, size=40, w=1250),
                             hl=[("Serial.print(\"pin \");", GREEN, "បោះពុម្ពតម្លៃអថេរ"),
                                 ("Serial.println(LEDS[i]);", GREEN, "បោះពុម្ពតម្លៃអថេរ")],
                             chips=[("Serial.println()", "The best debugging tool", "ឧបករណ៍ល្អបំផុត"),
                                    ("រំពឹង ↔ ពិត", "Compare with what you expect", "ប្រៀបធៀប")], chip_x=1590),
    "bug4_eq": sim_scene(L, "bug4_eq", "fix3", code=EQ, title="broken.ino", establish=False, mon_lines=8, mon_w=260,
                         offset=1.0, hl=[("if (count = 5) {", RED, "ដែលមានសញ្ញាស្មើតែមួយ")],
                         chips=[("Halfway រាល់ជុំ", "Halfway every round", "ពាក់កណ្តាលផ្លូវ រាល់ជុំ"),
                                ("count == 5", "== compares, = assigns", "ប្តូរទៅ ស្មើស្មើ")]),
    "bug5_offbyone": sim_scene(L, "bug5_offbyone", "fix4", code=OBO, title="broken.ino", establish=False, mon_lines=8,
                               mon_w=260, offset=0.5, hl=[("i <= 4", RED, "តូចជាងឬស្មើបួន"),
                                                          ("{2, 3, 4, 5}", CYAN, "លេខរៀងពីសូន្យ")],
                               chips=[("pin 0", "LEDS[4] does not exist", "ភីនចម្លែក"),
                                      ("i < 4", "Indexes 0 … 3", "ប្តូរទៅ តូចជាងបួន")]),
    "bug6_overflow": sim_scene(L, "bug6_overflow", "fix5", code=OVF, title="broken.ino", establish=False,
                               mon_lines=8, mon_w=260, hold=0.6,
                               hl=[("int total = 0;", AMBER, "ចំនួនគត់ អូវ៉ើហ្លូ")],
                               chips=[("-25536", "Expected 40000", "លេខអវិជ្ជមាន"),
                                      ("long total", "Fix: use long", "ប្តូរទៅ ឡុង")]),
    "test_parts": code_scene(L, "test_parts", LEDTEST, "ledtest.ino", ed=_ed(LEDTEST, size=40, w=880),
                             hl=[("digitalWrite(4, HIGH);", GREEN, "កម្មវិធីខ្លីមួយ")],
                             extra=_both(_circuit_still("test_parts", "ledtest", "កម្មវិធីខ្លីមួយ"),
                                         _chip("សាកផ្នែកនីមួយៗ", "Test each part alone", (480, 790), "test_parts",
                                               "សាកល្បងផ្នែកនីមួយៗ"),
                                         _chip("ខ្សែត្រូវ?", "Is the wiring right?", (480, 920), "test_parts",
                                               "ខ្សែភ្លើងត្រូវឬអត់"))),
    "fixed_run": sim_scene(L, "fixed_run", "fixed", circuit=DBG_RECT, establish=False, mon_lines=8, mon_w=260,
                           speed=1.5, chips=[("Count 1 … 10", "Counts to ten", "ការរាប់ដល់ដប់"),
                                             ("LED 1 → 4", "LEDs light in order", "អំពូលភ្លឺតាមលំដាប់"),
                                             ("Total ms: 40000", "Correct total time", "រយៈពេលសរុបត្រឹមត្រូវ")]),
    "outro": end_scene(L, "outro", [("រកតម្រុយ", "Look for clues", "រកតម្រុយ"),
                                    ("បង្រួមកន្លែង", "Narrow down where it can be", "បង្រួមកន្លែង"),
                                    ("Serial.print()", "Your best friend", "ព្រីន គឺជាមិត្ត")]),
}
OWN_KEYWORDS = set(SCENES)
GROUP_OF = {}
HARD_CUT_INTO = set()
