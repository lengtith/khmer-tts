"""Map script lines to footage (style 5 `screencast`).

Each `build` line plays the part of the one-take recording that belongs to it (from just before its first action to
just before the next line's first action). Footage longer than the voice line plays up to 2x faster; if even 2x is
too long the line lasts longer (voice then silence, the next line waits). Shorter footage plays at 1x and holds its
last frame. `intro` lines play the intro clip; `outro` (and any other scene) has no footage.
"""
PRE = 0.8            # a line's footage starts this long before its first action (cursor + camera move)
SPEED_MAX = 2.0


def plan(lines, vo_secs, events, footage_len, intro_len=None):
    firsts = {}
    for e in events:
        firsts.setdefault(e["line"], e["t0"])
    build = [l["id"] for l in lines if l.get("scene") == "build"]
    starts = {}
    nxt = footage_len
    for i in range(len(build) - 1, -1, -1):        # backwards: a line without events starts where the next starts
        lid = build[i]
        if i == 0:
            starts[lid] = 0.0
        elif lid in firsts:
            starts[lid] = max(0.0, firsts[lid] - PRE)
        else:
            starts[lid] = nxt
        nxt = starts[lid]
    for i in range(1, len(build)):                  # keep order even if PRE overlaps the previous line's first action
        starts[build[i]] = max(starts[build[i]], starts[build[i - 1]])
    out = []
    for l, vo in zip(lines, vo_secs):
        lid, sc = l["id"], l.get("scene")
        if sc == "build":
            j = build.index(lid)
            src0 = starts[lid]
            src1 = starts[build[j + 1]] if j + 1 < len(build) else footage_len
            span = max(0.0, src1 - src0)
            speed = min(SPEED_MAX, max(1.0, span / vo)) if vo > 0 else SPEED_MAX
            dur = max(vo, span / speed)
            out.append({"line": lid, "clip": "build", "src0": src0, "src1": src1, "dur": dur, "speed": speed})
        elif sc == "intro":
            out.append({"line": lid, "clip": "intro", "src0": 0.0, "src1": intro_len or 0.0, "dur": vo, "speed": 1.0})
        else:
            out.append({"line": lid, "clip": None, "src0": 0.0, "src1": 0.0, "dur": vo, "speed": 1.0})
    return out


def src_time(slot, lt):
    return min(slot["src0"] + max(0.0, lt) * slot["speed"], slot["src1"])
