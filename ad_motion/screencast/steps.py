"""steps.json: what the editor does during each script line (style 5 `screencast`).

{"tool": "makecode", "expect_js": "<program as MakeCode JavaScript>",
 "steps": [{"line": "03", "do": "drag", "args": {"block": "if true then else", "to": "forever.body"},
            "show": {"zoom": true, "circle": true, "sticker": "thinking"}}, ...]}
"""
import json, pathlib, re

COMMON = {
    "new_project": [],
    "category": ["name"],
    "drag": ["block", "to"],
    "set_field": ["block", "field", "value"],
    "point": ["block"],
    "run": [],
    "press": ["input"],
    "wait": ["s"],
}
TOOL = {    # per tool: extra actions, drag inputs, press inputs, expected-program key
    "makecode": {"actions": {"add_else": ["block"]}, "inputs": {"body", "condition", "then", "else"},
                 "press": {"A", "B", "logo", "shake"}, "expect": "expect_js"},
    "scratch": {"actions": {"backdrop": ["name"], "sprite_add": ["name"], "sprite_select": ["name"],
                            "sprite_delete": ["name"]},
                "inputs": {"next", "body", "condition"}, "workspace": True,
                "press": {"space", "up", "down", "left", "right"} | set("abcdefghijklmnopqrstuvwxyz0123456789"),
                "expect": "expect_code"},
    "tinkercad": {"actions": {}, "inputs": set(), "press": set(), "expect": "expect_code"},
}
ACTIONS = dict(COMMON, **TOOL["makecode"]["actions"])        # back-compat (makecode)
INPUTS = TOOL["makecode"]["inputs"]
PRESS = TOOL["makecode"]["press"]
STICKERS = {"thinking", "wow", "idea", "oops", "check"}
TOOLS = set(TOOL)


def load_steps(path):
    d = json.loads(pathlib.Path(path).read_text())
    for s in d["steps"]:
        s.setdefault("args", {})
        s.setdefault("show", {})
    return d


def validate(doc, script_lines):
    """-> list of error strings (empty = ok)."""
    errs = []
    tool = doc.get("tool", "makecode")
    if tool not in TOOLS:
        return [f"unknown tool {tool}"]
    spec = TOOL[tool]
    actions = dict(COMMON, **spec["actions"])
    if not doc.get(spec["expect"]):
        errs.append(f"{spec['expect']} missing")
    ids = [l["id"] for l in script_lines]
    used = set()
    for i, s in enumerate(doc.get("steps", [])):
        where = f"step {i} (line {s.get('line')})"
        if s.get("line") not in ids:
            errs.append(f"{where}: line {s.get('line')} not in script")
        used.add(s.get("line"))
        do = s.get("do")
        if do not in actions:
            errs.append(f"{where}: unknown action {do} for {tool}")
            continue
        args = s.get("args", {})
        for k in actions[do]:
            if k not in args:
                errs.append(f"{where}: {do} needs {k}")
        if do == "drag" and "to" in args:
            to = str(args["to"])
            if not (spec.get("workspace") and re.fullmatch(r"workspace@-?\d+(\.\d+)?,-?\d+(\.\d+)?", to)):
                blk, _, inp = to.rpartition(".")
                if not blk or inp not in spec["inputs"]:
                    errs.append(f"{where}: drag target {to} must be '<block>.<{'|'.join(sorted(spec['inputs']))}>'"
                                + (" or 'workspace@x,y'" if spec.get("workspace") else ""))
        if do == "press" and args.get("input") not in spec["press"]:
            errs.append(f"{where}: press input {args.get('input')} not valid for {tool}")
        st = s.get("show", {}).get("sticker")
        if st is not None and st not in STICKERS:
            errs.append(f"{where}: sticker {st} not in {sorted(STICKERS)}")
    free = {l["id"] for l in script_lines if l.get("scene") in ("intro", "outro")}
    rec = {s.get("line") for s in doc.get("steps", []) if s.get("do") != "new_project"}
    for l in script_lines:
        if l.get("scene") == "build" and l["id"] in used and l["id"] not in rec:
            errs.append(f"line {l['id']} has nothing recorded (new_project only): add a point/wait step")
    for i in ids:
        if i not in used and i not in free:
            errs.append(f"line {i} has no step (add at least a wait)")
    return errs
