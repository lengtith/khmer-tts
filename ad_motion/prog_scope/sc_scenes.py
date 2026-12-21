"""S4 Forge2C W1: Scope, Data Types & Constants (Seksaa Tech), motion style 4 `lab`, 16:9 only, Dara voice.

Real Tinkercad clips (design "Forge2C W1 Scope - Button Counter", forge2c/rec.py): assets/sim/<name>_screen.mp4 for
global, local, same, add, counter (3 button presses), overflow_int, overflow_long. Code panels show the same sketches.
"""
import pathlib, sys

from PIL import ImageDraw

D = pathlib.Path(__file__).parent
sys.path[:0] = [str(D.parent / "forge2c")]
import f2  # noqa: E402
from f2 import (S, T, CYAN, AMBER, WHITE, MUTED, GREEN, RED, PURPLE, ease_out, ease_io, seg, k_at, chip_at, label,  # noqa: E402
                box, code_scene, sim_scene, chips_scene, end_scene, heading, draw_text, mono, paste_alpha)

L = f2.Lesson(D, "Forge2C W1 Scope - Button Counter")
END_HOLD = f2.END_HOLD
CIRCUIT = f2.circuit_rect(L, "counter", pad=20, aspect=1.15)   # Uno + button, measured from the clip

FOR_SCOPE = ["void loop() {", "  int b = 2;", "  for (int a = 0; a < 3; a++) {", "    Serial.println(b);", "  }",
             "  delay(1000);", "}"]
OUT_SCOPE = ["void loop() {", "  for (int a = 0; a < 3; a++) {", "    int b = 2;", "    Serial.println(b);", "  }",
             "  Serial.println(b);", "}"]
RENAMED = ["void loop() {", "  int b = 5;", "  for (int a = 0; a < 3; a++) {", "    int for_b = 2;",
           "    Serial.println(for_b);", "  }", "  Serial.println(b);", "}"]
CONST = ["const int LED_PIN = 13;", "", "void setup() {", "  pinMode(LED_PIN, OUTPUT);", "}", "", "void loop() {",
         "  LED_PIN = 12;", "}"]
DEFINE = ["#define LED_PIN 13", "", "void setup() {", "  pinMode(LED_PIN, OUTPUT);", "}"]
TYPES = [("byte", 1, "0 … 255", CYAN), ("int", 2, "−32,768 … 32,767", AMBER),
         ("long", 4, "≈ −2 … +2 billion", GREEN), ("unsigned long", 4, "0 … ≈ 4 billion", GREEN),
         ("float", 4, "3.14  (decimals)", PURPLE), ("bool", 1, "true / false", RED)]


# ================================================================ custom diagrams
def _global_bad(img, lt, dur):
    k = k_at(lt, L.t("global_bad", "ផ្នែកណាមួយ", dur))
    if k <= 0:
        return
    c = (S.W / 2, 560)
    b = (c[0] - 90, c[1] - 60, c[0] + 90, c[1] + 60)
    T.block(img, b, "i", None, k, AMBER, glow=0.4 * k, size=56)
    T.note(b, "gvar", k)
    for j, (name, dx) in enumerate((("setup()", -620), ("loop()", -300), ("motor()", 300), ("led()", 620))):
        kk = k_at(lt, L.t("global_bad", "ផ្នែកណាមួយ", dur) + 0.2 * j)
        bb = (c[0] + dx - 130, 800, c[0] + dx + 130, 890)
        box(img, bb, kk, RED if j >= 2 else MUTED)
        label(img, ((bb[0] + bb[2]) / 2, 845), name, 36, WHITE, kk)
        T.arrow(img, ((bb[0] + bb[2]) / 2, 795), (c[0] + dx * 0.18, c[1] + 66), kk, RED if j >= 2 else MUTED, 3, 14)


def scene_local_why(img, lt, dur):
    code = L.ino("local")
    ed = f2.ed_for(code, 60, 170, 860, 820, 36)
    f2.editor(img, ed, code, lt, 0.0, hl=f2.resolve_hl(L, "local_why", code, [("int a = 0;", CYAN, 0.05)], dur, lt),
              title="local.ino")
    t_new, t_die, t_next = (L.t("local_why", p, dur) for p in ("អេ ថ្មីមួយ", "បំផ្លាញ", "ជុំក្រោយ"))
    starts = [t_new, t_die + 0.8, t_next]
    deaths = [t_die, (t_die + 0.8 + t_next) / 2 + 0.3, None]
    for j in range(3):
        x = 1000 + j * 290
        t0 = starts[j]
        kk = k_at(lt, t0)
        label(img, (x + 110, 300), f"loop #{j + 1}", 32, MUTED, kk)
        val = "1" if lt > t0 + 0.8 else "0"
        die = ease_out(seg(lt, deaths[j], deaths[j] + 0.5)) if deaths[j] else 0.0
        b = (x + 40, 380, x + 180, 500)
        T.block(img, b, f"a = {val}", None, kk * (1 - 0.75 * die), CYAN if die < 0.5 else MUTED, size=40)
        T.note(b, f"a{j}", kk)
        if die > 0:
            d = ImageDraw.Draw(lay := T.light_layer(img))
            d.line((b[0], b[1], b[2], b[3]), fill=RED + (255,), width=8)
            d.line((b[0], b[3], b[2], b[1]), fill=RED + (255,), width=8)
            paste_alpha(img, lay, (0, 0), die)
    chip_at(img, "បង្កើតថ្មី → បំផ្លាញ", "Created → destroyed, every loop", (1420, 680), lt, t_die, size=32)
    chip_at(img, "ចាប់ពីសូន្យម្តងទៀត", "Starts from 0 again", (1420, 820), lt, t_next, size=32)


def scene_nearest(img, lt, dur):
    rings = [("global", "int b = 1;", (260, 190, 1660, 960), MUTED, "បន្ទាប់មកខាងក្រៅ"),
             ("loop() { }", "int b = 5;", (420, 330, 1500, 900), AMBER, "បន្ទាប់មកខាងក្រៅ"),
             ("for ( ) { }", "int b = 2;", (600, 470, 1320, 840), CYAN, "រកក្នុង")]
    for i, (name, decl, b, col, ph) in enumerate(rings):
        k = k_at(lt, 0.2 + 0.25 * i)
        box(img, b, k, col, fill=tuple(int(c * 0.08) for c in col) + (200,), r=26, w=3)
        label(img, (b[0] + 30, b[1] + 40), name, 30, col, k, anchor="lm", name="ring" + name)
        label(img, (b[2] - 30, b[1] + 40), decl, 30, WHITE, k, anchor="rm", name="decl" + name)
    k = k_at(lt, L.t("nearest", "រកក្នុង", dur))
    label(img, (960, 700), "Serial.println(b);", 40, WHITE, k)
    p = ease_io(seg(lt, L.t("nearest", "បន្ទាប់មក", dur), L.t("nearest", "រហូតដល់", dur) + 0.6))
    if k > 0:
        y = 650 - p * 400
        T.arrow(img, (960, 660), (960, y), k, GREEN, 4, 18)
    chip_at(img, "ជិតបំផុតឈ្នះ", "The nearest b wins", (960, 1010), lt, 0.3, size=32)
    k_err = k_at(lt, L.t("nearest", "រកមិនឃើញ", dur))
    chip_at(img, "រកមិនឃើញ → កំហុស", "Not found → error", (1720, 100), lt, L.t("nearest", "រកមិនឃើញ", dur), size=28)
    _ = k_err
    heading(img, "អថេរជិតបំផុត", "Nearest variable", lt)


def types_scene(scene, show, ranges_at):
    """Memory size bars (1 byte = 1 block) for each type; `show` = rows highlighted, ranges appear at phrase."""
    def fn(img, lt, dur):
        for i, (name, nbytes, rng, col) in enumerate(TYPES):
            y = 200 + i * 130
            on = name in show
            k = k_at(lt, 0.1 + 0.08 * i)
            a = 1.0 if on or not show else 0.35
            label(img, (380, y + 40), name, 40, col if a == 1.0 else MUTED, k * a, anchor="rm")
            for j in range(nbytes):
                b = (420 + j * 130, y, 540 + j * 130, y + 80)
                box(img, b, k * a, col, fill=tuple(int(c * 0.25) for c in col) + (240,), r=10)
                T.note(b, f"byte{name}{j}", k * a)
            if j == nbytes - 1:
                label(img, (420 + nbytes * 130 + 10, y + 40), f"{nbytes} byte" + ("s" if nbytes > 1 else ""), 26,
                      MUTED, k * a, anchor="lm", name="nb" + name)
            if on:
                kr = k_at(lt, L.t(scene, ranges_at.get(name, 0.2), dur))
                label(img, (1880, y + 40), rng, 38, WHITE, kr, anchor="rm", name="rng" + name)
        heading(img, "ប្រភេទទិន្នន័យ", "Data types", lt)
    return fn


# ================================================================ scenes
SCENES = {
    "hook": chips_scene(L, "hook", [("វិសាលភាព", "Scope", -1.0),
                                    ("ប្រភេទទិន្នន័យ", "Data types", "ជ្រើសប្រភេទ"),
                                    ("តម្លៃថេរ", "Constants", "ដាក់ឈ្មោះភីន")],
                        head=("សប្តាហ៍ទី១", "Week 1"), size=46, y=680,
                        extra=f2.big_title("វិសាលភាព ប្រភេទទិន្នន័យ និងតម្លៃថេរ", "Scope, Data Types & Constants")),
    "scope_def": code_scene(L, "scope_def", "global", "scope.ino",
                            hl=[("int i = 3;", AMBER, "ផ្នែកណាខ្លះ"), ("Serial.println(i);", CYAN, "មើលឃើញ"),
                                ("Serial.println(i);", CYAN, "មើលឃើញ", 1)],
                            chips=[("មិនមែនកែវយឹត", "Not a telescope", 0.1),
                                   ("វិសាលភាព", "Scope: where a variable can be seen", "វាមានន័យថា")],
                            head=("វិសាលភាព", "Scope")),
    "two_kinds": chips_scene(L, "two_kinds", [("អថេរសកល", "Global · outside every function", "អថេរសកល"),
                                              ("អថេរមូលដ្ឋាន", "Local · inside { }", "អថេរមូលដ្ឋាន")], size=44),
    "global": code_scene(L, "global", "global", "global.ino",
                         hl=[("int i = 3;", AMBER, "ប្រកាស"), ("Serial.println(i);", CYAN, "សេតអាប់"),
                             ("i++;", CYAN, "លូប"), ("Serial.println(i);", CYAN, "លូប", 1)],
                         chips=[("អថេរសកល", "Global variable", "ជាអថេរសកល"),
                                ("setup() និង loop() ប្រើបាន", "setup() and loop() can use it", "សេតអាប់")]),
    "global_run": sim_scene(L, "global_run", "global", "global", hl=[("i++;", CYAN, "បង្កើន")],
                            chips=[("3, 4, 5, 6 …", "Counts up every second", "បួន ប្រាំ")]),
    "global_bad": chips_scene(L, "global_bad", [("ពិបាកចាំ", "Hard to remember", "ពិបាកចាំ"),
                                                ("ប្តូរដោយមិនដឹង", "Changed without you knowing", "មិនដឹងខ្លួន")],
                              y=300, extra=_global_bad, head=("អថេរសកលច្រើនពេក", "Too many globals")),
    "local": code_scene(L, "local", "local", "local.ino",
                        hl=[("int a = 0;", CYAN, 0.1), (6, 12, 13, MUTED, "វង់ក្រចកអង្កាញ់"),
                            (11, 0, 1, MUTED, "វង់ក្រចកអង្កាញ់")],
                        chips=[("អថេរមូលដ្ឋាន", "Local variable", 0.1),
                               ("រស់តែក្នុង { }", "Lives only inside its { }", "រស់នៅតែ")]),
    "local_a": sim_scene(L, "local_a", "local", "local",
                         hl=[("int a = 0;", CYAN, 0.1), ("a++;", AMBER, "បង្កើន"), ("Serial.println(a);", GREEN, "បោះពុម្ព")],
                         chips=[("តែ 1 ម្តងហើយម្តងទៀត", "Always 1", "វាបង្ហាញតែ")]),
    "local_why": scene_local_why,
    "for_scope": code_scene(L, "for_scope", FOR_SCOPE, "for_scope.ino",
                            hl=[("int b = 2;", CYAN, 0.1), ("Serial.println(b);", GREEN, "អាចប្រើ"),
                                (2, None, None, MUTED, "ព្រោះ")],
                            chips=[("b ប្រកាសក្នុង loop()", "b is declared in loop()", 0.1),
                                   ("for នៅក្នុង loop()", "for is inside loop()", "ព្រោះ")]),
    "out_of_scope": code_scene(L, "out_of_scope", OUT_SCOPE, "for_scope.ino",
                               hl=[("int b = 2;", CYAN, "ប្រកាស"), ("Serial.println(b);", RED, "នៅខាងក្រៅ", 1)],
                               err=(5, "error: 'b' was not declared in this scope", "កុំផាយល័រ"),
                               chips=[("b រស់តែក្នុង for", "b lives only inside the for loop", "ប្រកាស"),
                                      ("ក្រៅវិសាលភាព", "Out of scope", "មិនទាន់បាន")]),
    "same_name": sim_scene(L, "same_name", "same", "same",
                           hl=[("int b = 5;", AMBER, "ប៊ី ក្នុងលូប"), ("int b = 2;", CYAN, "ប៊ី ក្នុង ហ្វ័រ")],
                           chips=[("2 2 2 → 5", "Two different b variables", "លទ្ធផល")]),
    "nearest": scene_nearest,
    "naming_tip": code_scene(L, "naming_tip", RENAMED, "same.ino",
                             hl=[("int for_b = 2;", GREEN, "ដូចជា"), ("Serial.println(for_b);", GREEN, "ដូចជា")],
                             chips=[("ឈ្មោះដូចគ្នា → ច្រឡំ", "Same names confuse readers", 0.1),
                                    ("ដាក់ឈ្មោះខុសគ្នា", "Use different names: for_b", "ល្អជាងគេ")]),
    "params": sim_scene(L, "params", "add", "add",
                        hl=[("int x, int y", GREEN, 0.1), ("return x + y;", AMBER, "រួចបញ្ជូន")],
                        chips=[("ប៉ារ៉ាម៉ែត្រ = អថេរមូលដ្ឋាន", "Parameters are local variables", 0.1),
                               ("3 + 5 → 8", "add(a, b)", "បោះពុម្ព")]),
    "params_see": code_scene(L, "params_see", "add", "add.ino",
                             hl=[("int a = 3;", RED, 0.15), ("int x, int y", GREEN, "ប៉ារ៉ាម៉ែត្ររបស់វា"),
                                 ("int i = 3;", GREEN, "អថេរសកល")],
                             chips=[("មើលមិនឃើញ a", "add() can't see a", 0.15),
                                    ("ឃើញ x, y និង i", "It sees x, y and the global i", "វាឃើញតែ")]),
    "static": code_scene(L, "static", "counter", "counter.ino",
                         hl=[("static int count = 0;", AMBER, "ស្តាទិច នៅខាងមុខ"), ("count++;", CYAN, "បង្កើតតែម្តង")],
                         chips=[("អថេរស្តាទិច", "static local variable", "ស្តាទិច នៅខាងមុខ"),
                                ("បង្កើតតែម្តង", "Created once, never destroyed", "បង្កើតតែម្តង")]),
    "counter_build": sim_scene(L, "counter_build", "counter", circuit=CIRCUIT, mon_lines=5,
                               chips=[("countPress()", "static int count = 0;", "អនុគមន៍"),
                                      ("ចុច → count + 1", "Press → count + 1", "រាល់ពេលចុច")],
                               head=("ប៊ូតុងរាប់ចុច", "Button press counter"), hold=1.0),
    "counter_run": sim_scene(L, "counter_run", "counter", circuit=CIRCUIT, mon_lines=5, establish=False,
                             offset=1.0, start=0.3,
                             chips=[("1, 2, 3", "Three presses", 0.2),
                                    ("count ជារបស់ countPress()", "count belongs to countPress()", "នៅតែជារបស់")]),
    "types_intro": types_scene("types_intro", set(), {}),
    "byte_int": types_scene("byte_int", {"byte", "int"}, {"byte": "ផ្ទុកពីសូន្យ", "int": "ផ្ទុកពី ដក"}),
    "long_types": types_scene("long_types", {"long", "unsigned long", "float", "bool"},
                              {"long": "ផ្ទុកបានប្រហែលពីរ", "unsigned long": "អាន់សាញ", "float": "ហ្វ្លូត",
                               "bool": "ប៊ូលីន"}),
    "overflow": sim_scene(L, "overflow", "overflow_int", "overflow_int",
                          hl=[("int n = 32760;", AMBER, 0.1), ("n++;", CYAN, "យើងរាប់")],
                          chips=[("32767 → −32768", "int overflow", "វាលោតទៅ")], mon_lines=8),
    "overflow_fix": sim_scene(L, "overflow_fix", "overflow_long", "overflow_long",
                              hl=[("long n = 32760;", GREEN, "ប្តូរទៅ")],
                              chips=[("អូវ៉ើហ្លូ", "Overflow: no warning", 0.1),
                                     ("long → 32768 …", "Keeps counting", "ការរាប់បន្ត")], mon_lines=8),
    "const": code_scene(L, "const", CONST, "constants.ino",
                        hl=[("const int LED_PIN = 13;", GREEN, "ខនស្ត"), ("LED_PIN = 12;", RED, "ព្យាយាមប្តូរ")],
                        err=(7, "error: assignment of read-only variable 'LED_PIN'", "កុំផាយល័រប្រាប់"),
                        chips=[("const", "Constant: can't change", "ខនស្ត"),
                               ("ឈ្មោះច្បាស់ជាងលេខ", "LED_PIN is clearer than 13", "ឈ្មោះច្បាស់")]),
    "define": code_scene(L, "define", DEFINE, "constants.ino",
                         hl=[("#define LED_PIN 13", AMBER, "ហាស ដេហ្វាញ")],
                         chips=[("ជំនួសមុនកុំផាយ", "Replaced before compiling", "ជំនួសឈ្មោះ"),
                                ("គ្មានប្រភេទ · គ្មាន ;", "No type · no semicolon", "គ្មានប្រភេទ"),
                                ("ប្រើ const ល្អជាង", "Prefer const", "ភាគច្រើន")]),
    "outro": end_scene(L, "outro", [("អថេរមូលដ្ឋាន", "Local first", "អថេរមូលដ្ឋាន"),
                                    ("ប្រភេទធំល្មម", "Big-enough type", "ជ្រើសប្រភេទ"),
                                    ("const", "Name your pins", "ដាក់ឈ្មោះភីន")]),
}
OWN_KEYWORDS = set(SCENES)
GROUP_OF = {"types_intro": "types", "byte_int": "types", "long_types": "types", "counter_build": "cnt",
            "counter_run": "cnt"}
HARD_CUT_INTO = set()
