"""S4 Forge2C W3: The String Object (Seksaa Tech), motion style 4 `lab`, 16:9 only, Dara voice.

Real Tinkercad clips (design "Forge2C W3 String - Light Sensor Report", forge2c/rec.py):
  assets/sim/ops_screen.mp4     String member functions printed once (Hello, e, Hello Cambodia, ..., 513, 1)
  assets/sim/report_screen.mp4  photoresistor 5V->A0 + 7.67 kohm A0->GND; Dark (42) -> "Light 512 (Bright)" -> Dark
Member-function scenes are code + the result drawn beside it.
"""
import pathlib, sys

D = pathlib.Path(__file__).parent
sys.path[:0] = [str(D.parent / "forge2c")]
import f2  # noqa: E402
from f2 import (S, CYAN, AMBER, WHITE, MUTED, GREEN, RED, PURPLE, k_at, chip_at, label, box,  # noqa: E402
                code_scene, sim_scene, chips_scene, end_scene, cells_row)

L = f2.Lesson(D, "Forge2C W3 String - Light Sensor Report")
END_HOLD = f2.END_HOLD
REP_RECT = f2.circuit_rect(L, "report", t=2.0, pad=50, aspect=1.2)

SERIAL = ["Serial.begin(9600);", "Serial.println(\"Hello\");"]
NODOT = ["println(\"Hello\");          // error", "Serial.println(\"Hello\");   // OK"]
TWO = ["char name[] = \"Hello\";    // char array", "String name2 = \"Hello\";   // String object"]
CREATE = ["String myString = \"Hello\";", "Serial.println(myString);"]
CHARAT = ["String myString = \"Hello\";", "Serial.println(myString.charAt(1));"]
CONCAT = ["String myString = \"Hello\";", "myString.concat(\" Cambodia\");", "Serial.println(myString);"]
PLUS = ["int value = 512;", "String msg = \"Light \" + String(value);", "Serial.println(msg);"]
UPPER = ["myString.toUpperCase();", "myString.concat(\" Cambodia\");", "// HELLO Cambodia", "",
         "myString.concat(\" Cambodia\");", "myString.toUpperCase();", "// HELLO CAMBODIA"]
LENGTH = ["String myString = \"Hello Cambodia\";", "Serial.println(myString.length());   // 14"]
INDEXOF = ["Serial.println(myString.indexOf(' '));   // 5", "Serial.println(myString.indexOf('z'));   // -1"]
SUBSTR = ["Serial.println(myString.substring(6));   // Cambodia"]
TRIM = ["String num = \"  512\\n\";", "num.trim();              // \"512\"", "int n = num.toInt();     // 512",
        "Serial.println(n + 1);    // 513"]
CHALLENGE = ["String s = \"Hello Cambodia\";", "// e -> 3, a -> 4, i -> 1", "// ???", "Serial.println(s);   // H3llo C4mbod14"]
HC = "Hello Cambodia"


def _ed(code, y0=150, size=46, w=1780):
    return f2.ed_for(code, 70, y0, w, 120 + int(len(code) * size * 1.5), size)


def _out(scene, text, when, xy=(960, 900), col=GREEN, size=60):
    def fn(img, lt, dur):
        label(img, xy, text, size, col, k_at(lt, L.t(scene, when, dur)), name="out")
    return fn


def _both(*fns):
    def fn(img, lt, dur):
        for f in fns:
            f(img, lt, dur)
    return fn


def _chars(scene, word, y=640, hi=None, when=0.0, cw=100):
    """The string as numbered cells; hi = {index: (col, phrase)}."""
    def fn(img, lt, dur):
        n = len(word)
        x0 = (S.W - n * (cw + 10)) / 2
        vals = ["␣" if c == " " else c for c in word]
        cells_row(img, x0, y, vals, k_at(lt, L.t(scene, when, dur) if isinstance(when, str) else when), cw=cw, ch=100,
                  col=CYAN, size=40, hi={i: (c, k_at(lt, L.t(scene, w, dur))) for i, (c, w) in (hi or {}).items()},
                  name="ch")
    return fn


def _chip(kh, en, xy, scene, when, size=38):
    return lambda img, lt, dur: chip_at(img, kh, en, xy, lt, L.t(scene, when, dur), size=size)


# ================================================================ custom
def scene_object(img, lt, dur):
    k = k_at(lt, 0.0)
    box(img, (560, 260, 1360, 760), k, CYAN, r=22)
    label(img, (960, 320), "Object", 52, CYAN, k, name="obj")
    kd = k_at(lt, L.t("object", "ផ្ទុកទិន្នន័យ", dur))
    box(img, (620, 400, 940, 700), kd, AMBER, r=16)
    label(img, (780, 450), "Data", 40, AMBER, kd, name="data")
    for i, v in enumerate(["\"Hello\"", "14", "9600"]):
        label(img, (780, 530 + i * 55), v, 34, WHITE, kd, name=f"d{i}")
    kf = k_at(lt, L.t("object", "ហៅថា អនុគមន៍សមាជិក", dur))
    box(img, (980, 400, 1300, 700), kf, GREEN, r=16)
    label(img, (1140, 450), "Functions", 40, GREEN, kf, name="fns")
    for i, v in enumerate(["print()", "length()", "concat()"]):
        label(img, (1140, 530 + i * 55), v, 34, WHITE, kf, name=f"f{i}")
    chip_at(img, "ទិន្នន័យ", "Data in memory", (700, 900), lt, L.t("object", "ផ្ទុកទិន្នន័យ", dur), size=40)
    chip_at(img, "អនុគមន៍សមាជិក", "Member functions", (1220, 900), lt, L.t("object", "ហៅថា អនុគមន៍សមាជិក", dur), size=40)


def scene_memory(img, lt, dur):
    k = k_at(lt, 0.0)
    label(img, (960, 260), "Arduino UNO · RAM 2 KB", 52, WHITE, k, name="ram")
    x0, x1, y0, y1 = 260, 1660, 380, 500
    box(img, (x0, y0, x1, y1), k, MUTED, r=12)
    kf = k_at(lt, L.t("memory", "ខ្ចាត់ខ្ចាយ", dur))
    blocks = [(0.00, 0.10, CYAN), (0.14, 0.22, AMBER), (0.27, 0.31, GREEN), (0.38, 0.50, CYAN), (0.55, 0.58, AMBER),
              (0.64, 0.73, GREEN), (0.80, 0.84, CYAN), (0.90, 0.95, AMBER)]
    for i, (a, b, col) in enumerate(blocks):
        ki = k_at(lt, L.t("memory", "ការបង្កើត", dur) + i * 0.15)
        box(img, (x0 + 8 + a * (x1 - x0 - 16), y0 + 10, x0 + 8 + b * (x1 - x0 - 16), y1 - 10), ki, col,
            fill=col + (200,), r=6, w=2)
    label(img, (960, 560), "free memory in small holes", 34, RED, kf, name="holes")
    chip_at(img, "2 KB", "Arduino UNO RAM", (520, 840), lt, L.t("memory", "ត្រឹមពីរគីឡូបៃ", dur), size=40)
    chip_at(img, "អង្គចងចាំខ្ចាត់ខ្ចាយ", "Memory fragmentation", (960, 840), lt, L.t("memory", "ខ្ចាត់ខ្ចាយ", dur), size=40)
    chip_at(img, "កម្មវិធីគាំង", "The program can crash", (1400, 840), lt, L.t("memory", "កម្មវិធីគាំង", dur), size=40)


def scene_reference(img, lt, dur):
    k = k_at(lt, L.t("reference", "ឯកសារយោងរបស់អាឌុយណូ", dur))
    box(img, (460, 250, 1460, 640), k, CYAN, r=20)
    label(img, (960, 320), "Arduino Language Reference", 44, WHITE, k, name="ref")
    label(img, (960, 390), "arduino.cc/reference", 32, MUTED, k, name="url")
    ks = k_at(lt, L.t("reference", "អក្សរ អេស ធំ", dur))
    box(img, (760, 450, 1160, 580), ks, AMBER, r=14)
    label(img, (960, 515), "String  →  object", 42, AMBER, ks, name="S")
    chip_at(img, "ឯកសារយោង", "Look up any object here", (700, 860), lt, L.t("reference", "ឯកសារយោងរបស់អាឌុយណូ", dur),
            size=40)
    chip_at(img, "String (S ធំ)", "Capital S", (1240, 860), lt, L.t("reference", "អក្សរ អេស ធំ", dur), size=40)


# ================================================================ scenes
SCENES = {
    "hook": chips_scene(L, "hook", [("C → C++", "A step towards C++", -1.0),
                                    ("អូប៊ជិច", "Objects", "យើងរៀនពី")], y=820, size=44,
                        extra=f2.big_title("អូប៊ជិច ស្ទ្រីង", "The String Object", y=360)),
    "object": scene_object,
    "serial_obj": code_scene(L, "serial_obj", SERIAL, "serial.ino", ed=_ed(SERIAL),
                             hl=[("Serial", CYAN, "គឺ សៀរៀល", 1), (".println", AMBER, "ចំណុចក្រោយពាក្យ")],
                             extra=_both(_chip("Serial", "An object", (700, 760), "serial_obj", "គឺ សៀរៀល"),
                                         _chip("object.member()", "The dot calls a member", (1220, 760), "serial_obj",
                                               "ចំណុចក្រោយពាក្យ"))),
    "no_dot": code_scene(L, "no_dot", NODOT, "serial.ino", ed=_ed(NODOT),
                         err=(0, "error: 'println' was not declared in this scope", "កូដកុំផាយមិនកើតទេ"),
                         hl=[("Serial.println(\"Hello\");", GREEN, "ជាកម្មសិទ្ធិ")],
                         extra=_chip("ជាកម្មសិទ្ធិរបស់ Serial", "println belongs to Serial", (960, 760), "no_dot",
                                     "ជាកម្មសិទ្ធិ")),
    "reference": scene_reference,
    "big_vs_small": code_scene(L, "big_vs_small", TWO, "strings.ino", ed=_ed(TWO, size=44),
                               hl=[("char name[]", CYAN, "អារេតួអក្សរ"), ("String name2", AMBER, "ជាអូប៊ជិច")],
                               extra=_both(_chip("អង្គចងចាំច្រើនជាង", "Uses more memory", (700, 760), "big_vs_small",
                                                 "ប្រើអង្គចងចាំច្រើនជាង"),
                                           _chip("ធ្វើការបានច្រើន", "Many member functions", (1220, 760), "big_vs_small",
                                                 "ធ្វើការបានច្រើនជាង"))),
    "create": code_scene(L, "create", CREATE, "ops.ino", ed=_ed(CREATE),
                         hl=[("String myString = \"Hello\";", AMBER, "ស្ទ្រីង ម៉ាយស្ទ្រីង ស្មើ ហេឡូ"),
                             ("Serial.println(myString);", CYAN, "ហើយ ព្រីនឡាញ ម៉ាយស្ទ្រីង")],
                         extra=_both(_out("create", "Hello", "ហើយ ព្រីនឡាញ ម៉ាយស្ទ្រីង", (960, 640)),
                                     _chip("println ស្គាល់ String", "println knows String objects", (960, 860),
                                           "create", "ស្គាល់អូប៊ជិចស្ទ្រីង"))),
    "charat": code_scene(L, "charat", CHARAT, "ops.ino", ed=_ed(CHARAT),
                         hl=[("charAt(1)", AMBER, "ឆារអែត មួយ")],
                         extra=_both(_chars("charat", "Hello", y=560, hi={1: (AMBER, "ឆារអែត មួយ")}, cw=130),
                                     _out("charat", "→  e", "ផ្តល់អក្សរ អ៊ី", (960, 880)))),
    "concat": code_scene(L, "concat", CONCAT, "ops.ino", ed=_ed(CONCAT),
                         hl=[("myString.concat(\" Cambodia\");", AMBER, "យើងបន្ថែមពាក្យ ខេមបូឌា")],
                         extra=_both(_out("concat", "Hello Cambodia", "យើងបន្ថែមពាក្យ ខេមបូឌា", (960, 700)),
                                     _chip("ប្តូរ myString ផ្ទាល់", "Changes the object itself", (960, 900), "concat",
                                           "តែវាប្តូរ ម៉ាយស្ទ្រីង ផ្ទាល់"))),
    "plus": code_scene(L, "plus", PLUS, "ops.ino", ed=_ed(PLUS),
                       hl=[("\"Light \" + String(value)", AMBER, "ពាក្យ ពន្លឺ បូកលេខ")],
                       extra=_both(_chip("សញ្ញា +", "Joins strings and numbers", (960, 700), "plus",
                                         "ភ្ជាប់ខ្សែអក្សរបានដែរ"),
                                   _out("plus", "Light 512", "ពាក្យ ពន្លឺ បូកលេខ", (960, 880)))),
    "upper": code_scene(L, "upper", UPPER, "ops.ino", ed=_ed(UPPER, size=42, w=1150),
                        hl=[("myString.toUpperCase();", RED, "បើហៅវាមុន"), ("// HELLO Cambodia", RED, "បើហៅវាមុន"),
                            ("myString.toUpperCase();", GREEN, "ប្តូរលំដាប់", 1),
                            ("// HELLO CAMBODIA", GREEN, "ប្តូរលំដាប់")],
                        extra=_chip("toUpperCase()", "Makes the letters capital", (1500, 260), "upper",
                                    "ប្តូរទៅជាអក្សរធំ")),
    "length": code_scene(L, "length", LENGTH, "ops.ino", ed=_ed(LENGTH),
                         hl=[("myString.length()", AMBER, "ប្រាប់ចំនួនតួអក្សរ")],
                         extra=_both(_chars("length", HC, y=560, hi={5: (AMBER, "រួមទាំងដកឃ្លា")}),
                                     _out("length", "14", "មានដប់បួនតួ", (960, 860)))),
    "indexof": code_scene(L, "indexof", INDEXOF, "ops.ino", ed=_ed(INDEXOF),
                          hl=[("myString.indexOf(' ')", AMBER, "ដកឃ្លា នៅលេខរៀងប្រាំ"),
                              ("myString.indexOf('z')", RED, "បើរកមិនឃើញ")],
                          extra=_both(_chars("indexof", HC, y=560, hi={5: (AMBER, "ដកឃ្លា នៅលេខរៀងប្រាំ")}),
                                      _chip("រកមិនឃើញ → -1", "Not found gives -1", (960, 860), "indexof", "បើរកមិនឃើញ"))),
    "substring": code_scene(L, "substring", SUBSTR, "ops.ino", ed=_ed(SUBSTR),
                            hl=[("myString.substring(6)", AMBER, "ចាប់ពីលេខរៀងប្រាំមួយ")],
                            extra=_both(_chars("substring", HC, y=520,
                                               hi={i: (GREEN, "ចាប់ពីលេខរៀងប្រាំមួយ") for i in range(6, 14)}),
                                        _out("substring", "Cambodia", "យើងបានពាក្យ ខេមបូឌា", (960, 820)))),
    "trim_toint": code_scene(L, "trim_toint", TRIM, "ops.ino", ed=_ed(TRIM, size=44),
                             hl=[("num.trim();", CYAN, "ទ្រីម លុបដកឃ្លា"), ("num.toInt();", AMBER, "ធូអ៊ីន ប្តូរខ្សែអក្សរ"),
                                 ("Serial.println(n + 1);", GREEN, "ដែលយើងគណនាបាន")],
                             extra=_both(_chip("trim()", "Removes spaces and newlines", (640, 860), "trim_toint",
                                               "ទ្រីម លុបដកឃ្លា"),
                                         _chip("toInt()", "Text to a number", (1280, 860), "trim_toint",
                                               "ធូអ៊ីន ប្តូរខ្សែអក្សរ"))),
    "equals": sim_scene(L, "equals", "ops", "ops",
                        hl=[("Serial.println(myString == \"HELLO CAMBODIA\");", GREEN, "ដោយសញ្ញា ស្មើស្មើ")],
                        chips=[("==", "Compare two strings", "ដោយសញ្ញា ស្មើស្មើ"),
                               ("A ≠ a", "Capitals count", "រួមទាំងអក្សរធំ")], mon_lines=7, mon_w=260),
    "memory": scene_memory,
    "report_build": sim_scene(L, "report_build", "report", circuit=REP_RECT, mon_lines=7, mon_w=260,
                              chips=[("A0", "Photoresistor on A0", "ភីន អេសូន្យ"),
                                     ("1 s", "A new line every second", "រាល់មួយវិនាទី")],
                              head=("របាយការណ៍សេនស័រ", "Sensor report")),
    "report_logic": code_scene(L, "report_logic", "report", "report.ino",
                               hl=[("if (value > 500) {", AMBER, "ធំជាងប្រាំរយ"),
                                   ("label = \"Bright\";", GREEN, "ស្លាកគឺ ភ្លឺ"),
                                   ("label = \"Dark\";", CYAN, "ស្លាកគឺ ងងឹត"),
                                   ("\"Light \" + String(value) + \" (\" + label + \")\"", PURPLE, "សញ្ញាបូក ភ្ជាប់")],
                               chips=[("> 500 → Bright", "Otherwise Dark", "ធំជាងប្រាំរយ"),
                                      ("+ ភ្ជាប់", "Joins the report line", "សញ្ញាបូក ភ្ជាប់")]),
    "report_run": sim_scene(L, "report_run", "report", circuit=REP_RECT, establish=False, offset=2.6, mon_lines=7,
                            mon_w=260, chips=[("Light 512 (Bright)", "More light, higher number", "ផ្ទាំងសៀរៀលបង្ហាញ"),
                                              ("Dark", "Less light, the label changes", "ស្លាកប្តូរទៅ")]),
    "challenge": code_scene(L, "challenge", CHALLENGE, "challenge.ino", ed=_ed(CHALLENGE, size=44),
                            hl=[("// e -> 3, a -> 4, i -> 1", AMBER, "ប្តូរអក្សរ អ៊ី ទៅលេខបី"),
                                ("// ???", CYAN, "ក្នុងឯកសារយោង")],
                            extra=_both(_chip("លំហាត់", "Challenge", (960, 820), "challenge", "លំហាត់សម្រាប់អ្នក"),
                                        _chip("ឯកសារយោង", "Find the function in the reference", (960, 950), "challenge",
                                              "ក្នុងឯកសារយោង"))),
    "outro": end_scene(L, "outro", [("អូប៊ជិច", "Data + member functions", "ឥឡូវ អ្នកស្គាល់អូប៊ជិច"),
                                    ("Serial · String", "Two objects you know", "សៀរៀល និង ស្ទ្រីង"),
                                    ("ឯកសារយោង", "Look it up in the reference", "កន្លែងរកព័ត៌មានបន្ថែម")]),
}
OWN_KEYWORDS = set(SCENES)
GROUP_OF = {}
HARD_CUT_INTO = set()
