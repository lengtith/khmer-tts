"""S4 Forge2C W6 mini-project: Color Memory Game (Seksaa Tech), motion style 4 `lab`, 16:9 only, Dara voice.

One real Tinkercad game (design "Forge2C W6 Color Memory Game", forge2c/rec.py simon:0.5:4):
  game   rounds 1-4 played from the Serial Monitor log, a wrong colour in round 4 -> "Game over! Score: 3"
LEDs red/green/blue/yellow on D5..D2, buttons on D11..D8 (INPUT_PULLUP), piezo on D12.
"""
import pathlib, sys

D = pathlib.Path(__file__).parent
sys.path[:0] = [str(D.parent / "forge2c")]
import f2  # noqa: E402
from f2 import (S, T, CYAN, AMBER, WHITE, MUTED, GREEN, RED, PURPLE, k_at, chip_at, label,  # noqa: E402
                code_scene, sim_scene, chips_scene, end_scene)

L = f2.Lesson(D, "Forge2C W6 Color Memory Game")
END_HOLD = f2.END_HOLD
GAME_RECT = f2.circuit_rect(L, "game", t=2.0, pad=40, aspect=1.2)

G = L.ino("game")


def _lines(a, b):
    """Lines a..b (1-based, inclusive) of game.ino."""
    return G[a - 1:b]


ARRAYS = _lines(1, 4)
SEQ = _lines(6, 7)
RAND = ["randomSeed(micros());   // setup(): after the first press", "", "sequence[level] = random(4);", "level++;"]
SHOW = _lines(49, 61)
WAIT = _lines(63, 74)
CHECK = _lines(35, 45)
OVER = _lines(76, 84)
LOG = _lines(23, 33)


def _ed(code, x0=60, y0=150, size=40, w=1250, max_h=900):
    return f2.ed_for(code, x0, y0, w, min(max_h, 120 + int(len(code) * size * 1.5)), size)


def _both(*fns):
    def fn(img, lt, dur):
        for f in fns:
            f(img, lt, dur)
    return fn


def _chip(kh, en, xy, scene, when, size=38):
    return lambda img, lt, dur: chip_at(img, kh, en, xy, lt, L.t(scene, when, dur), size=size)


def _colors(scene, when):
    """Index row 0..3 under the three arrays: red / green / blue / yellow."""
    cols = [(214, 64, 64), (70, 170, 90), (70, 130, 210), (220, 190, 60)]
    names = ["red", "green", "blue", "yellow"]

    def fn(img, lt, dur):
        k = k_at(lt, L.t(scene, when, dur))
        if k <= 0:
            return
        from PIL import ImageDraw
        d = ImageDraw.Draw(img)
        for i in range(4):
            cx = 360 + i * 260
            r = int(70 * k)
            d.ellipse((cx - r, 660 - r, cx + r, 660 + r), fill=cols[i], outline=(236, 240, 244), width=4)
            label(img, (cx, 660), str(i), 52, WHITE, k, name=f"idx{i}")
            label(img, (cx, 770), names[i], 32, MUTED, k, name=f"name{i}")
    return fn


def _live(name, offset, box=(60, 150, 1040, 960)):
    """The real game footage (circuit crop), on screen from frame 0."""
    def fn(img, lt, dur):
        fr = f2.crop(L, name, f2.clip_t(L, name, lt, 0.0, offset), GAME_RECT, 1.0)
        T.monitor(img, box, fr, lt, delay=-1.0)
    return fn


def _hook(img, lt, dur):
    _live("game", 5.0)(img, lt, dur)
    f1, f2_ = f2.font(64), f2.font(40, "Medium")
    f2.draw_text(img, (1460, 300), "ល្បែងចងចាំពណ៌", f1, WHITE, 1.0, anchor="mm")
    f2.draw_text(img, (1460, 380), "Color Memory Game", f2_, CYAN, 1.0, anchor="mm")
    T.note((1460 - f1.getlength("ល្បែងចងចាំពណ៌") / 2, 250, 1460 + f1.getlength("ល្បែងចងចាំពណ៌") / 2, 410), "title", 1.0)
    chip_at(img, "ត្រូវ → វែងជាងមុន", "Right: the sequence grows", (1460, 600), lt, -1.0, size=40)
    chip_at(img, "ខុស → ចប់", "Wrong: game over", (1460, 740), lt, L.t("hook", "ខុស ល្បែងចប់", dur), size=40)


# ================================================================ scenes
SCENES = {
    "hook": _hook,
    "parts": sim_scene(L, "parts", "game", circuit=GAME_RECT, establish=False, hold=0.3, mon_lines=6, mon_w=260,
                       chips=[("LED 4 ពណ៌", "Four colour LEDs", "អំពូលបួនពណ៌"),
                              ("ប៊ូតុង 4", "Four buttons", "ប៊ូតុងបួន"),
                              ("Piezo", "One buzzer", "ឧបករណ៍បន្លឺសំឡេងមួយ")]),
    "arrays": code_scene(L, "arrays", ARRAYS, "game.ino", ed=_ed(ARRAYS, size=38, w=1800),
                         hl=[("const int LEDS[] = {5, 4, 3, 2};", CYAN, "ភីនអំពូល"),
                             ("const int BUTTONS[] = {11, 10, 9, 8};", AMBER, "ភីនប៊ូតុង"),
                             ("const int NOTES[] = {262, 330, 392, 523};", GREEN, "ណោតភ្លេង")],
                         extra=_both(_colors("arrays", "លេខរៀងដូចគ្នា"),
                                     _chip("លេខរៀង 0", "Index 0: LED, button and note of one colour", (1500, 900),
                                           "arrays", "ពណ៌លេខសូន្យ"))),
    "sequence": code_scene(L, "sequence", SEQ, "game.ino", ed=_ed(SEQ, size=48, w=1300),
                           hl=[("int sequence[100];", CYAN, "អារេមួយរយធាតុ"), ("int level = 0;", AMBER, "ឡេវែល ប្រាប់ថា")],
                           extra=lambda img, lt, dur: f2.cells_row(
                               img, 260, 620, ["0", "2", "0", "0", "", ""], k_at(lt, L.t("sequence", "អារេមួយរយធាតុ", dur)),
                               hi={i: (AMBER, 1.0) for i in range(4)} if lt >= L.t("sequence", "ឡេវែល ប្រាប់ថា", dur) else None)),
    "random_add": code_scene(L, "random_add", RAND, "game.ino", ed=_ed(RAND, size=42, w=1300),
                             hl=[("random(4)", AMBER, "រេនដម បួន"), ("level++;", CYAN, "ឡេវែល កើនមួយ"),
                                 ("randomSeed(micros());", GREEN, "គ្រាប់ពូជ")],
                             chips=[("0 … 3", "A random colour", "រេនដម បួន"),
                                    ("micros()", "Seed from the first press", "គ្រាប់ពូជ")], chip_x=1590),
    "show": code_scene(L, "show", SHOW, "game.ino", ed=_ed(SHOW, size=34, w=1250),
                       hl=[("void showSequence() {", CYAN, "បង្ហាញលំដាប់"),
                           ("digitalWrite(LEDS[c], HIGH);", AMBER, "បើកអំពូល និងសំឡេង"),
                           ("tone(BUZZER, NOTES[c], 300);", AMBER, "បើកអំពូល និងសំឡេង"),
                           ("i < level", GREEN, "រហូតតូចជាង ឡេវែល")],
                       chips=[("playColor()", "Light + sound of one colour", "បើកអំពូល និងសំឡេង"),
                              ("i < level", "Only the colours used so far", "រហូតតូចជាង ឡេវែល")], chip_x=1590),
    "wait_button": code_scene(L, "wait_button", WAIT, "game.ino", ed=_ed(WAIT, size=34, w=1250),
                              hl=[("for (int i = 0; i < 4; i++) {", CYAN, "ពិនិត្យប៊ូតុងទាំងបួន"),
                                  ("return i;", GREEN, "ផ្តល់លេខពណ៌")],
                              chips=[("while (true)", "Check again and again", "ម្តងហើយម្តងទៀត"),
                                     ("return i", "The colour number pressed", "ផ្តល់លេខពណ៌")], chip_x=1590),
    "check": code_scene(L, "check", CHECK, "game.ino", ed=_ed(CHECK, size=36, w=1250),
                        hl=[("if (pressed != sequence[i]) {", AMBER, "ប្រៀបធៀបប៊ូតុងនីមួយៗ"),
                            ("break;", RED, "ប្រេក")],
                        chips=[("!=", "Not the same colour", "ប្រៀបធៀបប៊ូតុងនីមួយៗ"),
                               ("break", "Leave the loop at once", "ប្រេក")], chip_x=1590),
    "game_over": sim_scene(L, "game_over", "game", code=OVER, title="game.ino", establish=False, offset=13.0,
                           mon_lines=6, mon_w=260,
                           hl=[("tone(BUZZER, 110, 800);", RED, "សំឡេងទាប"),
                               ("Serial.println(level - 1);", AMBER, "ឡេវែល ដកមួយ")],
                           chips=[("Score: 3", "Lost in round 4", "បោះពុម្ពពិន្ទុ"),
                                  ("level − 1", "Rounds completed", "ឡេវែល ដកមួយ")]),
    "serial_log": sim_scene(L, "serial_log", "game", code=LOG, title="game.ino", establish=False, offset=6.0,
                            mon_lines=6, mon_w=260,
                            hl=[("Serial.print(sequence[i]);", CYAN, "បង្ហាញជុំនីមួយៗ")],
                            chips=[("Round 3: 0 2 0", "Each round in the log", "បង្ហាញជុំនីមួយៗ"),
                                   ("Debug", "Easy to debug", "ងាយបំបាត់ប៊ិក")]),
    "play": sim_scene(L, "play", "game", circuit=GAME_RECT, establish=False, offset=3.0, speed=2.4, mon_lines=6,
                      mon_w=260, chips=[("វែងឡើងៗ", "Longer every round", "លំដាប់វែងឡើងៗ"),
                                        ("Score", "Your score at the end", "បង្ហាញពិន្ទុរបស់អ្នក")]),
    "ideas": chips_scene(L, "ideas", [("លឿនជាងមុន", "Faster every round", "លឿនជាងមុនរាល់ជុំ"),
                                      ("ពិន្ទុខ្ពស់បំផុត", "Keep the high score", "រក្សាពិន្ទុខ្ពស់បំផុត")],
                         size=46, head=("បន្ថែមខ្លួនឯង", "Your ideas")),
    "outro": end_scene(L, "outro", [("millis()", "Next: many things at once", "មីលីស៍"),
                                    ("delay()", "Without delay()", "ឌីឡេ"),
                                    ("Seksaa Tech", "See you next lesson", "សិក្សាថិច")]),
}
OWN_KEYWORDS = set(SCENES)
GROUP_OF = {}
HARD_CUT_INTO = set()
