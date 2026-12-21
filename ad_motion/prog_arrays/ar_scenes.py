"""S4 Forge2C W2: Arrays & Strings (Seksaa Tech), motion style 4 `lab`, 16:9 only, Dara voice.

Real Tinkercad clips (design "Forge2C W2 Arrays - LED Bar and Melody", forge2c/rec.py): assets/sim/<name>_screen.mp4 for
fill, oob, bar (six LEDs on D7..D2), melody (piezo on D8), chars. Diagrams draw the array as numbered cells.
"""
import pathlib, random, sys

from PIL import ImageDraw

D = pathlib.Path(__file__).parent
sys.path[:0] = [str(D.parent / "forge2c")]
import f2  # noqa: E402
from f2 import (S, T, CYAN, AMBER, WHITE, MUTED, GREEN, RED, PURPLE, ease_out, seg, k_at, chip_at, label,  # noqa: E402
                box, code_scene, sim_scene, chips_scene, end_scene, heading, cells_row, paste_alpha)

L = f2.Lesson(D, "Forge2C W2 Arrays - LED Bar and Melody")
END_HOLD = f2.END_HOLD
BAR_RECT = f2.circuit_rect(L, "bar", t=3.0, pad=20, aspect=1.25)
MEL_RECT = f2.circuit_rect(L, "melody", t=2.0, pad=20, aspect=1.25)

DECL = ["int myArray[10];"]
READ = ["int myArray[10];", "", "Serial.println(myArray[3] + 3);"]
LENC = ["const int LEN = 10;", "int myArray[LEN];", "", "for (int i = 0; i < LEN; i++) {", "  myArray[i] = i * 5;", "}"]
INIT = ["int myArray[10] = {5, 10, 15, 20, 25};"]
AUTO = ["int myArray[] = {5, 10, 15, 20, 25};", "const int LEN = 10;", "", "for (int i = 0; i < LEN; i++) {",
        "  Serial.println(myArray[i]);", "}"]
SIZEOF = ["int myArray[] = {5, 10, 15, 20, 25};", "", "sizeof(myArray)      // 10 bytes", "sizeof(myArray[0])   // 2 bytes",
          "", "const int LEN = sizeof(myArray) / sizeof(myArray[0]);", "// LEN = 5"]
PASS = ["void printArray(int a[], int len) {", "  for (int i = 0; i < len; i++) {", "    Serial.print(a[i]);",
        "    Serial.print(\" \");", "  }", "  Serial.println();", "}", "", "printArray(myArray, LEN);"]
STR = ["char myArray[] = \"Hello\";"]
ROBOT = ["char name[] = \"Robot\";", "", "Serial.println(name);"]
FIVES = [str(i * 5) for i in range(10)]
CX = 165                                   # x of the first array cell (10 cells of 150 px)


def _cells_at(scene, values, y=600, hi=None, when=0.0, cw=140, x0=CX, idx=True, name="cell", col=CYAN):
    def draw(img, lt, dur):
        cells_row(img, x0, y, values, k_at(lt, L.t(scene, when, dur)), cw=cw, ch=110, col=col,
                  hi={i: (c, k_at(lt, L.t(scene, w, dur))) for i, (c, w) in (hi or {}).items()}, idx=idx, name=name)
    return draw


def _both(*fns):
    def fn(img, lt, dur):
        for f in fns:
            f(img, lt, dur)
    return fn


def _small_ed(code, y0=150, size=46):
    return f2.ed_for(code, 70, y0, 1780, 120 + int(len(code) * size * 1.5), size)


# ================================================================ custom
def _fifty_leds(img, lt, dur):
    rnd = random.Random(7)
    lay = T.light_layer(img)
    d = ImageDraw.Draw(lay)
    k = 1.0                                   # on screen from frame 0 (no fade-in)
    for r in range(5):
        for c in range(10):
            x, y = 510 + c * 100, 450 + r * 70
            on = rnd.random() < 0.5
            col = (255, 90, 70) if on else (70, 40, 40)
            d.ellipse((x - 20, y - 20, x + 20, y + 20), fill=col + (255,), outline=(20, 20, 20, 255), width=2)
    paste_alpha(img, lay, (0, 0), k)
    T.note((480, 420, 1440, 760), "leds", k)


def scene_garbage(img, lt, dur):
    rnd = random.Random(3)
    junk = [str(rnd.choice([0, 17, -213, 4091, 255, -1, 88, 3072, 9, 512])) for _ in range(10)]
    e = _small_ed(DECL)
    f2.editor(img, e, DECL, lt, 0.0, title="arrays.ino")
    cells_row(img, CX, 600, junk, k_at(lt, 0.1), cw=140, col=AMBER, size=34, name="junk")
    chip_at(img, "លេខចៃដន្យ", "Random leftovers in memory", (960, 860), lt, L.t("garbage", "លេខចៃដន្យ", dur), size=38)
    chip_at(img, "កុំអានមុនដាក់តម្លៃ", "Don't read before you write", (960, 990), lt, L.t("garbage", "កុំអានអារេ", dur),
            size=38)


def scene_fill(img, lt, dur):
    code = L.ino("fill")[:9]
    e = f2.ed_for(code, 70, 150, 1100, 430, 36)
    f2.editor(img, e, code, lt, 0.0, title="fill.ino",
              hl=f2.resolve_hl(L, "fill", code, [("for (int i = 0; i < 10; i++) {", CYAN, "រង្វិលជុំ"),
                                                 ("myArray[i] = i * 5;", AMBER, "ដាក់ អាយ")], dur, lt))
    t0, t1 = L.t("fill", "សូន្យ ប្រាំ", dur), L.t("fill", "សែសិបប្រាំ", dur) + 0.4
    n = int(10 * max(0.0, min(1.0, (lt - t0) / max(0.1, t1 - t0)))) if lt >= t0 else 0
    vals = [FIVES[i] if i < n else "" for i in range(10)]
    cells_row(img, CX, 700, vals, k_at(lt, 0.0), cw=140, hi={n - 1: (AMBER, 1.0)} if n else {}, name="fill")
    chip_at(img, "i × 5", "myArray[i] = i * 5", (1520, 320), lt, L.t("fill", "គុណប្រាំ", dur), size=40)


def scene_read(img, lt, dur):
    e = _small_ed(READ)
    f2.editor(img, e, READ, lt, 0.0, title="fill.ino",
              hl=f2.resolve_hl(L, "read", READ, [("myArray[3]", AMBER, "ធាតុលេខរៀងបី")], dur, lt))
    cells_row(img, CX, 620, FIVES, k_at(lt, 0.0), cw=140, hi={3: (AMBER, k_at(lt, L.t("read", "ធាតុលេខរៀងបី", dur)))},
              name="read")
    label(img, (960, 900), "15 + 3 = 18", 64, GREEN, k_at(lt, L.t("read", "បូកបី", dur)), name="sum")


def scene_oob_danger(img, lt, dur):
    label(img, (CX + 5 * 125, 520), "myArray", 34, CYAN, k_at(lt, 0.0), name="arr")
    cells_row(img, CX, 580, FIVES, k_at(lt, 0.0), cw=115, size=34, name="d")
    x = CX + 10 * 125
    k = k_at(lt, 0.2)
    hit = k_at(lt, L.t("oob_danger", "ជាន់លើអថេរផ្សេង", dur))
    b = (x + 20, 580, x + 270, 690)
    box(img, b, k, RED if hit > 0.5 else MUTED, r=14)
    label(img, ((b[0] + b[2]) / 2, 635), "score = 99" if hit < 0.5 else "score = 50", 30, WHITE, k, name="other")
    label(img, ((b[0] + b[2]) / 2, 725), "another variable", 26, MUTED, k, name="otherlbl")
    label(img, (960, 360), "myArray[10] = 50;", 52, RED, k_at(lt, L.t("oob_danger", "សរសេរលើសព្រំដែន", dur)), name="w")
    chip_at(img, "ជាន់លើអថេរផ្សេង", "Overwrites another variable", (700, 900), lt,
            L.t("oob_danger", "ជាន់លើអថេរផ្សេង", dur), size=38)
    chip_at(img, "កម្មវិធីគាំង", "The program can crash", (1260, 900), lt, L.t("oob_danger", "គាំង", dur), size=38)


def scene_init(img, lt, dur):
    e = _small_ed(INIT)
    f2.editor(img, e, INIT, lt, 0.0, title="arrays.ino",
              hl=f2.resolve_hl(L, "init_list", INIT, [("{5, 10, 15, 20, 25}", AMBER, "ក្នុងវង់ក្រចកអង្កាញ់")], dur, lt))
    vals = ["5", "10", "15", "20", "25"] + ["0"] * 5
    rest = k_at(lt, L.t("init_list", "ធាតុដែលនៅសល់", dur))
    cells_row(img, CX, 620, vals[:5], k_at(lt, L.t("init_list", "ដាក់ប្រាំតម្លៃ", dur)), cw=140, col=AMBER, name="a")
    cells_row(img, CX + 5 * 150, 620, vals[5:], rest, cw=140, col=MUTED, idx=False, name="b")
    for i in range(5):
        label(img, (CX + (5 + i) * 150 + 70, 765), str(5 + i), 30, MUTED, rest, name=f"bi{i}")
    chip_at(img, "ច្រើនតែ 0 · កុំពឹងលើវា", "Usually 0 · don't rely on it", (960, 920), lt,
            L.t("init_list", "កុំពឹងលើវា", dur), size=38)


def scene_auto(img, lt, dur):
    e = f2.ed_for(AUTO, 70, 150, 1780, 420, 36)
    f2.editor(img, e, AUTO, lt, 0.0, title="arrays.ino",
              hl=f2.resolve_hl(L, "auto_size", AUTO, [("[]", AMBER, "តង្កៀបការ៉េទទេ"),
                                                      ("const int LEN = 10;", RED, "ឡេន នៅតែដប់")], dur, lt))
    cells_row(img, CX, 700, ["5", "10", "15", "20", "25"], k_at(lt, L.t("auto_size", "បង្កើតអារេប្រាំធាតុ", dur)), cw=140,
              col=AMBER, name="a")
    bad = k_at(lt, L.t("auto_size", "យើងអានលើសព្រំដែន", dur))
    cells_row(img, CX + 5 * 150, 700, ["?"] * 5, bad, cw=140, col=RED, idx=False, name="b")
    label(img, (CX + 7.5 * 150, 880), "outside the array", 30, RED, bad, name="out")


def scene_sizeof(img, lt, dur):
    e = f2.ed_for(SIZEOF, 70, 150, 1780, 560, 38)
    f2.editor(img, e, SIZEOF, lt, 0.0, title="arrays.ino",
              hl=f2.resolve_hl(L, "sizeof", SIZEOF, [("sizeof(myArray)      // 10 bytes", CYAN, "ប្រាប់ចំនួនបៃ"),
                                                     ("sizeof(myArray[0])   // 2 bytes", CYAN, "ទំហំធាតុមួយ"),
                                                     ("const int LEN = sizeof(myArray) / sizeof(myArray[0]);", GREEN,
                                                      "យើងបានចំនួនធាតុ")], dur, lt))
    label(img, (960, 860), "10 ÷ 2 = 5", 64, GREEN, k_at(lt, L.t("sizeof", "យើងបានចំនួនធាតុ", dur)), name="div")
    chip_at(img, "ស្វ័យប្រវត្តិ", "Always the right length", (960, 990), lt, L.t("sizeof", "ដោយស្វ័យប្រវត្តិ", dur), size=38)


def _str_cells(scene, word, null_when=None, x0=None):
    def fn(img, lt, dur):
        vals = list(word)
        n = len(vals) + 1
        x = x0 if x0 is not None else (S.W - n * 150) / 2
        cells_row(img, x, 640, vals, k_at(lt, 0.15), cw=140, col=CYAN, size=48, name="ch")
        if null_when is not None:
            k = k_at(lt, L.t(scene, null_when, dur))
            cells_row(img, x + len(vals) * 150, 640, ["\\0"], k, cw=140, col=RED, idx=False, size=40, name="nul")
            label(img, (x + len(vals) * 150 + 70, 785), str(len(vals)), 30, MUTED, k, name="nuli")
    return fn


def scene_string(img, lt, dur):
    e = _small_ed(STR)
    f2.editor(img, e, STR, lt, 0.0, title="chars.ino",
              hl=f2.resolve_hl(L, "string", STR, [("\"Hello\"", AMBER, "ស្មើ ហេឡូ")], dur, lt))
    _str_cells("string", "Hello")(img, lt, dur)
    chip_at(img, "តួអក្សរ = ធាតុ", "Each character is one element", (960, 930), lt, L.t("string", "តួអក្សរនីមួយៗ", dur),
            size=38)


def scene_null(img, lt, dur):
    e = _small_ed(STR)
    f2.editor(img, e, STR, lt, 0.0, title="chars.ino")
    _str_cells("null", "Hello", "បន្ថែមតួអក្សរទទេ")(img, lt, dur)
    label(img, (960, 470), "5 characters → 6 elements", 44, WHITE, k_at(lt, L.t("null", "តែត្រូវការប្រាំមួយធាតុ", dur)),
          name="n6")
    chip_at(img, "តួអក្សរទទេ '\\0'", "Null character: the string ends here", (960, 930), lt,
            L.t("null", "ដើម្បីប្រាប់ថា", dur), size=38)


def scene_auto_str(img, lt, dur):
    e = f2.ed_for(ROBOT, 70, 150, 1780, 330, 44)
    f2.editor(img, e, ROBOT, lt, 0.0, title="chars.ino",
              hl=f2.resolve_hl(L, "auto_str", ROBOT, [("[]", AMBER, "ដោយទុកតង្កៀបទទេ")], dur, lt))
    _str_cells("auto_str", "Robot", "រួមទាំងតួអក្សរទទេ")(img, lt, dur)
    chip_at(img, "៦ ធាតុ", "6 elements, \\0 included", (960, 930), lt, L.t("auto_str", "កុំផាយល័របង្កើត", dur), size=38)


# ================================================================ scenes
SCENES = {
    "hook": chips_scene(L, "hook", [("៥០ អថេរ?", "50 variables?", "ប្រកាសអថេរហាសិប"),
                                    ("អារេ", "Array", "យើងប្រើ")], y=900, size=44,
                        extra=_both(f2.big_title("អារេ និងខ្សែអក្សរ", "Arrays & Strings", y=200), _fifty_leds)),
    "declare": code_scene(L, "declare", DECL, "arrays.ino", ed=_small_ed(DECL),
                          hl=[("int", CYAN, "ប្រភេទដូចគ្នា"), ("myArray", AMBER, "ម៉ាយអារេ"), ("[10]", GREEN, "តង្កៀបការ៉េ")],
                          chips=[], extra=_both(
                              _cells_at("declare", [""] * 10, when="ហើយដាក់លេខដប់"),
                              lambda img, lt, dur: chip_at(img, "ធាតុ ១០", "10 elements, one name", (960, 900), lt,
                                                           L.t("declare", "គឺអារេមានដប់ធាតុ", dur), size=40))),
    "index": code_scene(L, "index", DECL, "arrays.ino", ed=_small_ed(DECL), extra=_both(
        _cells_at("index", [""] * 10, hi={0: (GREEN, "ធាតុទីមួយ"), 9: (AMBER, "ធាតុចុងក្រោយ")}),
        lambda img, lt, dur: (label(img, (CX + 70, 820), "myArray[0]", 30, GREEN, k_at(lt, L.t("index", "ធាតុទីមួយ", dur)),
                                    name="i0"),
                              label(img, (CX + 9 * 150 + 70, 820), "myArray[9]", 30, AMBER,
                                    k_at(lt, L.t("index", "ធាតុចុងក្រោយ", dur)), name="i9"),
                              chip_at(img, "ចាប់ពីសូន្យ", "Index starts at 0", (960, 960), lt,
                                      L.t("index", "លេខរៀងចាប់ពីសូន្យ", dur), size=40)))),
    "garbage": scene_garbage,
    "fill": scene_fill,
    "read": scene_read,
    "print_all": sim_scene(L, "print_all", "fill", "fill",
                           hl=[("Serial.print(myArray[i]);", CYAN, "បោះពុម្ពធាតុនីមួយៗ"), ("Serial.print(\" \");", AMBER,
                                                                                               "តាមដោយដកឃ្លា"),
                               ("Serial.println();", GREEN, "ចុះបន្ទាត់")],
                           chips=[("អារេទាំងមូល", "The whole array", "ផ្ទាំងសៀរៀលបង្ហាញ")], mon_w=330, mon_lines=6),
    "out_of_bounds": sim_scene(L, "out_of_bounds", "oob", "oob",
                               hl=[("myArray[-1]", RED, "ដកមួយ"), ("myArray[10]", RED, "ឬធាតុទីដប់")],
                               chips=[("លើសព្រំដែន", "Index out of bounds", "កុំផាយល័រមិនប្រាប់ទេ"),
                                      ("គ្មានការព្រមាន", "No error, just junk", "យើងទទួលលេខចៃដន្យ")], mon_lines=4),
    "oob_danger": scene_oob_danger,
    "const_len": code_scene(L, "const_len", LENC, "fill.ino",
                            hl=[("const int LEN = 10;", GREEN, "ខនស្ត"), ("LEN", GREEN, "ប្រើ ឡេន គ្រប់កន្លែង", 1),
                                ("LEN", GREEN, "ប្រើ ឡេន គ្រប់កន្លែង", 2)],
                            chips=[("តម្លៃថេរ", "const int LEN = 10;", "ខនស្ត"),
                                   ("ប្តូរតែមួយកន្លែង", "Change the size in one place", "ចង់ប្តូរទំហំ")]),
    "init_list": scene_init,
    "auto_size": scene_auto,
    "sizeof": scene_sizeof,
    "bar_graph": sim_scene(L, "bar_graph", "bar", circuit=BAR_RECT, mon_lines=6,
                           chips=[("PINS[] = {7, 6, 5, 4, 3, 2}", "Six LED pins in one array", "ភីនអំពូលប្រាំមួយ"),
                                  ("របារអំពូល", "LED bar graph", "ដូចរបារកម្រិតសំឡេង")],
                           head=("របារអំពូល", "LED bar graph")),
    "pass_fn": code_scene(L, "pass_fn", PASS, "arrays.ino",
                          hl=[("int a[]", AMBER, "បញ្ជូនអារេ"), ("int len", GREEN, "បញ្ជូនប្រវែង"),
                              ("printArray(myArray, LEN);", CYAN, "ជាប៉ារ៉ាម៉ែត្រមួយទៀត")],
                          chips=[("បញ្ជូនអារេ", "Pass the array…", "បញ្ជូនអារេទៅអនុគមន៍"),
                                 ("+ ប្រវែង", "…and its length", "មិនដឹងប្រវែងអារេទេ")]),
    "melody": code_scene(L, "melody", "melody", "melody.ino",
                         hl=[("int notes[]", AMBER, "ជួរណោតភ្លេង"), ("int durations[]", CYAN, "ជួររយៈពេល"),
                             ("void playMelody(int n[], int d[], int len) {", GREEN, "ប្លេមេឡូឌី"),
                             ("tone(BUZZER, n[i], d[i]);", PURPLE, "ប្រើ ថូន")],
                         chips=[("notes[] · durations[]", "Two arrays", "អារេពីរ"),
                                ("tone()", "Plays each note in order", "ប្រើ ថូន")]),
    "melody_run": sim_scene(L, "melody_run", "melody", circuit=MEL_RECT, mon_lines=7,
                            chips=[("ឧបករណ៍បន្លឺសំឡេង", "Piezo on pin 8", "ឧបករណ៍បន្លឺសំឡេង"),
                                   ("ប្តូរតែលេខ", "New tune = new numbers", "ចង់ប្តូរបទ")]),
    "string": scene_string,
    "null": scene_null,
    "break_null": sim_scene(L, "break_null", "chars", "chars",
                            hl=[("if (myArray[i] == '\\0') {", AMBER, "បើជួបតួអក្សរទទេ"), ("break;", RED, "ប្រេក"),
                                ("Serial.print(myArray[i]);", CYAN, "ពេលបោះពុម្ព")],
                            chips=[("6 · Hello", "sizeof = 6, then Hello", "ឃើញពាក្យ")], mon_lines=4),
    "println_str": code_scene(L, "println_str", "chars", "chars.ino",
                              hl=[("Serial.println(myArray);", GREEN, "ព្រីនឡាញ")],
                              chips=[("println(myArray)", "Prints up to the \\0 by itself", "ព្រីនឡាញ"),
                                     ("ងាយជាង", "Easier", "វាបោះពុម្ពតួអក្សរ")]),
    "auto_str": scene_auto_str,
    "outro": end_scene(L, "outro", [("អារេ", "Many values, one name", "អារេ"),
                                    ("ចាប់ពីសូន្យ", "Index 0 … LEN − 1", "ប្រភេទដូចគ្នា"),
                                    ("'\\0'", "Strings end with null", "ទិន្នន័យពីផ្ទាំងសៀរៀល")]),
}
OWN_KEYWORDS = set(SCENES)
GROUP_OF = {"declare": "arr", "index": "arr", "garbage": "arr", "string": "str", "null": "str"}
HARD_CUT_INTO = set()
