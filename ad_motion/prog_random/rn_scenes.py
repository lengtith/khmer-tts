"""S4 Forge2C W5: Random Numbers (Seksaa Tech), motion style 4 `lab`, 16:9 only, Dara voice.

Real Tinkercad clips (design "Forge2C W5 Random - Dice and Reaction Game", forge2c/rec.py):
  rand5 / rand5b      two real runs of random(1, 101) x5 -> the same "8 50 74 59 31"
  seed / seedb        two real runs with randomSeed(10) -> the same "71 44 2 93 66"
  dice                button on D2, three presses -> "You rolled 3 / 1 / 2"
  reaction            LED on D13; press after the LED -> "Reaction: 492 ms"
  reaction_early      press too soon -> "Too early!"
"""
import pathlib, sys

D = pathlib.Path(__file__).parent
sys.path[:0] = [str(D.parent / "forge2c")]
import f2  # noqa: E402
from f2 import (S, T, CYAN, AMBER, WHITE, MUTED, GREEN, RED, PURPLE, k_at, chip_at, label,  # noqa: E402
                code_scene, sim_scene, chips_scene, end_scene)

L = f2.Lesson(D, "Forge2C W5 Random - Dice and Reaction Game")
END_HOLD = f2.END_HOLD
DICE_RECT = f2.circuit_rect(L, "dice", t=2.0, pad=80, aspect=1.2)
REAC_RECT = f2.circuit_rect(L, "reaction", t=2.0, pad=80, aspect=1.2)

RAND = ["for (int i = 0; i < 5; i++) {", "  Serial.print(random(1, 101));", "  Serial.print(\" \");", "}"]
RANGE = ["random(1, 101)   // 1 ... 100", "random(10)       // 0 ... 9"]
SEED = ["randomSeed(10);"] + RAND
ANALOG = ["// leave A0 unconnected", "randomSeed(analogRead(A0));"]
HUMAN = ["Serial.println(\"Press the button\");", "while (digitalRead(BUTTON) == HIGH) {", "}",
         "randomSeed(micros());"]
LOGIC = ["a && b   // AND: true only if both are true", "a || b   // OR: true if at least one is true",
         "!a       // NOT: flips true and false"]
WAIT = ["while (millis() - start < waitTime) {", "  if (digitalRead(BUTTON) == LOW && !ledOn) {",
        "    Serial.println(\"Too early!\");", "    delay(1000);", "    return;", "  }", "}"]
CH = ["Serial.println(\"How many sides?\");", "// read n with parseInt()", "int roll = random(1, n + 1);",
      "// what if n is 0 or negative?"]


def _ed(code, y0=150, size=46, w=1780):
    return f2.ed_for(code, 70, y0, w, 120 + int(len(code) * size * 1.5), size)


def _both(*fns):
    def fn(img, lt, dur):
        for f in fns:
            f(img, lt, dur)
    return fn


def _chip(kh, en, xy, scene, when, size=38):
    return lambda img, lt, dur: chip_at(img, kh, en, xy, lt, L.t(scene, when, dur), size=size)


def _two_runs(scene, a, b, when_a, when_b, y0=620):
    """Two real runs of the same sketch side by side (the final Serial Monitor text of each)."""
    def fn(img, lt, dur):
        for i, (name, when, tag) in enumerate(((a, when_a, "Run 1"), (b, when_b, "Run 2 (after reset)"))):
            scr = L.screen(name)
            fr = f2.crop(L, name, scr.length - 0.2, f2.mon_rect(L, name, 2, 230), 3.3)
            x0 = 130 + i * 860
            t0 = L.t(scene, when, dur) if isinstance(when, str) else when
            T.monitor(img, (x0, y0, x0 + 800, y0 + fr.height + 60), fr, lt, delay=t0,
                      tag=("ផ្ទាំងសៀរៀល", tag))
    return fn


def _dice(img, lt, dur):
    """Two dice faces, on screen from frame 0."""
    from PIL import ImageDraw
    d = ImageDraw.Draw(img)
    pips = {3: [(-1, -1), (0, 0), (1, 1)], 5: [(-1, -1), (1, -1), (0, 0), (-1, 1), (1, 1)]}
    for cx, n in ((800, 3), (1120, 5)):
        d.rounded_rectangle((cx - 110, 500, cx + 110, 720), 28, fill=(236, 240, 244), outline=CYAN, width=5)
        for px, py in pips[n]:
            x, y = cx + px * 60, 610 + py * 60
            d.ellipse((x - 18, y - 18, x + 18, y + 18), fill=(20, 28, 36))
    T.note((690, 500, 1230, 720), "dice", 1.0)


# ================================================================ scenes
SCENES = {
    "hook": chips_scene(L, "hook", [("1 … 6", "Like rolling a die", -1.0),
                                    ("លេខចៃដន្យ", "Random numbers", "យើងត្រូវការលេខចៃដន្យ")], y=880, size=44,
                        extra=_both(f2.big_title("លេខចៃដន្យ", "Random Numbers", y=260), _dice)),
    "code": sim_scene(L, "code", "rand5", "rand5", mon_lines=3, mon_w=260,
                      hl=[("for (int i = 0; i < 5; i++) {", CYAN, "ហ្វ័រ ប្រាំដង"),
                          ("random(1, 101)", AMBER, "រេនដម មួយ ក្បៀស មួយរយមួយ"),
                          ("Serial.print(\" \");", GREEN, "តាមដោយដកឃ្លា")],
                      chips=[("random(1, 101)", "Five random numbers", "រេនដម មួយ ក្បៀស មួយរយមួយ")]),
    "range": code_scene(L, "range", RANGE, "random.ino", ed=_ed(RANGE),
                        hl=[("random(1, 101)", AMBER, "រេនដម ទទួលលេខពីរ"), ("random(10)", CYAN, "រេនដម ដប់")],
                        extra=_both(_chip("min: in · max: out", "The second number is never drawn", (520, 720), "range",
                                          "លេខទីមួយ អាចចេញ"),
                                    _chip("1 … 100", "random(1, 101)", (960, 720), "range", "លេខពីមួយ ដល់មួយរយ"),
                                    _chip("0 … 9", "random(10)", (1400, 720), "range", "រេនដម ដប់"))),
    "reset_same": code_scene(L, "reset_same", RAND, "rand5.ino", ed=_ed(RAND, size=42),
                             extra=_both(_two_runs("reset_same", "rand5", "rand5b", 0.2, "តែចាប់ផ្តើមឡើងវិញ"),
                                         _chip("លេខដដែល", "The same five numbers", (960, 960), "reset_same",
                                               "លេខដដែលទាំងប្រាំ"))),
    "pseudo": chips_scene(L, "pseudo", [("ចៃដន្យក្លែង", "Pseudo-random", "លេខចៃដន្យក្លែង"),
                                        ("រូបមន្ត", "Made by a math formula", "រូបមន្តគណិតវិទ្យា"),
                                        ("លំដាប់ដដែល", "Same order at every start", "លំដាប់ដដែល")], y=700, size=42,
                          extra=lambda img, lt, dur: label(img, (960, 380), "next = (a × previous + c) mod m", 52,
                                                           CYAN, k_at(lt, L.t("pseudo", "រូបមន្តគណិតវិទ្យា", dur)),
                                                           name="formula")),
    "seed": code_scene(L, "seed", SEED, "seed.ino", ed=_ed(SEED, size=40, w=1250),
                       hl=[("randomSeed(10);", AMBER, "រេនដមស៊ីដ ដប់")],
                       extra=_both(_two_runs("seed", "seed", "seedb", "លេខប្តូរមែន", "តែចាប់ផ្តើមឡើងវិញ", y0=660),
                                   _chip("randomSeed(10)", "Another fixed sequence", (1500, 230), "seed",
                                         "រេនដមស៊ីដ ដប់"))),
    "need_random_seed": chips_scene(L, "need_random_seed",
                                    [("គ្រាប់ពូជថេរ → លំដាប់ថេរ", "Fixed seed, fixed sequence", "គ្រាប់ពូជថេរ"),
                                     ("គ្រាប់ពូជថ្មី រាល់ពេល", "A new seed at every start", "រាល់ពេលបើកអាឌុយណូ")],
                                    size=44),
    "analog": code_scene(L, "analog", ANALOG, "random.ino", ed=_ed(ANALOG),
                         hl=[("// leave A0 unconnected", MUTED, "ដែលគ្មានអ្វីភ្ជាប់"),
                             ("analogRead(A0)", AMBER, "អាណាឡូករីដ អេសូន្យ")],
                         extra=_both(_chip("A0 អណ្តែត", "A floating pin: unpredictable", (640, 720), "analog",
                                           "ភីននោះអណ្តែត"),
                                     _chip("0 … 1023", "A number we cannot guess", (1280, 720), "analog",
                                           "ពីសូន្យ ដល់មួយពាន់ម្ភៃបី"))),
    "analog_run": chips_scene(L, "analog_run",
                              [("បន្ទះអាឌុយណូពិត", "Real board: new numbers after every reset", "លើបន្ទះអាឌុយណូពិត"),
                               ("A0 ទំនេរ", "Only when nothing is connected to A0", "វិធីនេះដំណើរការ")], size=44,
                              head=("randomSeed(analogRead(A0))", "On a real Arduino")),
    "human_time": code_scene(L, "human_time", HUMAN, "random.ino", ed=_ed(HUMAN, size=44),
                             hl=[("while (digitalRead(BUTTON) == HIGH) {", AMBER, "វាស់រយៈពេល"),
                                 ("randomSeed(micros());", GREEN, "គ្រាប់ពូជល្អ")],
                             extra=_both(_chip("micros()", "Time in microseconds", (640, 800), "human_time",
                                               "វាស់រយៈពេល"),
                                         _chip("មនុស្ស", "Nobody presses at the same moment", (1280, 800),
                                               "human_time", "មនុស្សមិនដែលចុច"))),
    "dice_build": sim_scene(L, "dice_build", "dice", circuit=DICE_RECT, mon_lines=5, mon_w=260,
                            chips=[("random(1, 7)", "1 … 6", "រេនដម មួយ ក្បៀស ប្រាំពីរ"),
                                   ("ចុច → គប់", "Press to roll", "ចុចប៊ូតុង")],
                            head=("គ្រាប់ឡុកឡាក់អេឡិចត្រូនិច", "Electronic dice")),
    "logic_intro": code_scene(L, "logic_intro", LOGIC, "logic.ino", ed=_ed(LOGIC, size=44),
                              hl=[("a && b", CYAN, "និង ពិតតែពេលទាំងពីរពិត"),
                                  ("a || b", AMBER, "ឬ ពិតពេលយ៉ាងហោចណាស់មួយពិត"),
                                  ("!a", PURPLE, "មិន ប្តូរពិតទៅមិនពិត")],
                              extra=_both(_chip("&&  និង", "AND", (500, 760), "logic_intro", "និង ពិតតែពេលទាំងពីរពិត"),
                                          _chip("||  ឬ", "OR", (960, 760), "logic_intro",
                                                "ឬ ពិតពេលយ៉ាងហោចណាស់មួយពិត"),
                                          _chip("!  មិន", "NOT", (1420, 760), "logic_intro", "មិន ប្តូរពិតទៅមិនពិត"))),
    "reaction_build": sim_scene(L, "reaction_build", "reaction", circuit=REAC_RECT, mon_lines=4, mon_w=300,
                                chips=[("1 … 5 s", "A random wait", "ពីមួយ ដល់ប្រាំវិនាទី"),
                                       ("ចុចឲ្យលឿន", "Press as fast as you can", "ឲ្យលឿនបំផុត")],
                                head=("ល្បែងវាស់ល្បឿនប្រតិកម្ម", "Reaction game")),
    "too_early": code_scene(L, "too_early", WAIT, "reaction.ino", ed=_ed(WAIT, size=42, w=1250),
                            hl=[("digitalRead(BUTTON) == LOW && !ledOn", AMBER, "បើប៊ូតុងត្រូវបានចុច"),
                                ("Serial.println(\"Too early!\");", RED, "យើងបោះពុម្ព លឿនពេក"),
                                ("return;", CYAN, "ចាប់ផ្តើមម្តងទៀត")],
                            chips=[("&&", "Pressed AND LED not on", "បើប៊ូតុងត្រូវបានចុច"),
                                   ("Too early!", "Then start again", "យើងបោះពុម្ព លឿនពេក")], chip_x=1590),
    "not_op": sim_scene(L, "not_op", "reaction_early", circuit=REAC_RECT, establish=False, mon_lines=4, mon_w=300,
                        chips=[("!ledOn", "The LED is not on yet", "មិន អំពូលភ្លឺ"),
                               ("Too early!", "Pressed before the LED", "អំពូលមិនទាន់ភ្លឺ")]),
    "reaction_run": sim_scene(L, "reaction_run", "reaction", circuit=REAC_RECT, establish=False, offset=4.6,
                              mon_lines=4, mon_w=300,
                              chips=[("Reaction: 492 ms", "Measured with millis()", "គិតជាមិល្លីវិនាទី"),
                                     ("លឿនប៉ុណ្ណា?", "How fast are you?", "តើអ្នកលឿនប៉ុណ្ណា")]),
    "dice": code_scene(L, "dice", CH, "challenge.ino", ed=_ed(CH, size=44),
                       hl=[("int roll = random(1, n + 1);", AMBER, "ហើយគប់ឲ្យបានលេខពីមួយ"),
                           ("// what if n is 0 or negative?", RED, "ចុះបើគេវាយសូន្យ")],
                       extra=_both(_chip("លំហាត់", "Challenge", (700, 820), "dice", "លំហាត់សម្រាប់អ្នក"),
                                   _chip("n ≤ 0 ?", "Check the input", (1220, 820), "dice", "ចុះបើគេវាយសូន្យ"))),
    "outro": end_scene(L, "outro", [("random(min, max)", "max is not included", "លេខចៃដន្យ"),
                                    ("randomSeed()", "A new seed at each start", "ល្បែង"),
                                    ("&&  ||  !", "Logic operators", "គម្រោងរបស់អ្នក")]),
}
OWN_KEYWORDS = set(SCENES)
GROUP_OF = {}
HARD_CUT_INTO = set()
