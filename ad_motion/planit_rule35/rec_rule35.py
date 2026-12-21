"""Record REAL PlanIt screens for the Rule of 3-5 story (Storybook of labs97/plan-it; no account, no backend).
Reuses planit_kaizen/rec_planit.py (CDP screencast recorder, touch dot, story-args injection).

Start Storybook first:  cd ~/Projects/labs97/plan-it/apps/storybook && yarn storybook dev -p 6106 --no-open --ci
cd ad_motion && ../.venv/bin/python planit_rule35/rec_rule35.py [overload|hover|focus|all]
-> planit_rule35/assets/rec/<name>/0001.png ... + <name>.json (event times)
PlanIt has no Backlog/Done columns: tasks move out of "Due Today" by getting tomorrow's due date ("Upcoming Tasks"),
and a ticked task goes to "Task History".
"""
import datetime as dt, pathlib, sys

D = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(D.parent / "planit_kaizen"))
import rec_planit as RP  # noqa: E402

RP.OUT = D / "assets" / "rec"
SID = "features-taskmanagement-tasks--default"


def iso(h, m=0, days=0):
    d = (dt.datetime.now() + dt.timedelta(days=days)).replace(hour=h, minute=m, second=0, microsecond=0)
    return d.astimezone(dt.timezone.utc).isoformat().replace("+00:00", "Z")


OVERLOAD = ["Reply to 32 emails", "Fix login bug", "Team meeting notes", "Update website banner", "Call the bank",
            "Plan next sprint", "Review pull requests", "Buy groceries", "Pay electricity bill", "Write blog post",
            "Prepare slides", "Clean the desk", "Book dentist", "Fix printer", "Read 3 articles", "Update CV",
            "Order new charger", "Answer Telegram messages"]
PRI = ["HIGH", "MEDIUM", "LOW"]
OVER_TASKS = [{"id": f"o{i}", "title": t, "status": False, "priority": PRI[i % 3], "dueDate": iso(9 + i % 9, 30)}
              for i, t in enumerate(OVERLOAD)]

FOCUS = ["Finish payment feature", "Edit lesson plan", "Workout 30 mins", "Call mom"]     # the 3-5 that matter
SECOND = ["Clean the desk", "Fix printer", "Update CV"]                                 # moved to tomorrow
FOCUS_TASKS = ([{"id": f"f{i}", "title": t, "status": False, "priority": "HIGH", "dueDate": iso(17 + i)}
                for i, t in enumerate(FOCUS)] +
               [{"id": f"s{i}", "title": t, "status": False, "priority": "LOW", "dueDate": iso(20)}
                for i, t in enumerate(SECOND)])


def set_tasks(pg, tasks):
    pg.evaluate("([sid, a]) => window.__STORYBOOK_PREVIEW__.channel.emit('updateStoryArgs', {storyId: sid, updatedArgs: a})",
                [SID, {"tasks": tasks}])


def card(pg, title):
    return pg.locator("div", has_text=title).filter(has=pg.get_by_label("Mark as complete")).last


def rec_overload(pg):
    RP.open_story(pg, SID, {"tasks": OVER_TASKS})
    R = RP.Rec(pg, "overload")
    R.wait(700); R.mark("scroll")
    for k in range(26):                                   # fast scroll down ...
        pg.mouse.move(195, 500); pg.mouse.wheel(0, 70); R.wait(45)
    R.wait(300)
    for k in range(26):                                   # ... and back up
        pg.mouse.wheel(0, -70); R.wait(45)
    R.wait(900)
    R.stop()


def rec_hover(pg):
    RP.open_story(pg, SID, {"tasks": OVER_TASKS})
    R = RP.Rec(pg, "hover")
    R.wait(600); R.mark("hover")
    titles = ["Fix login bug", "Plan next sprint", "Reply to 32 emails", "Prepare slides", "Fix login bug", "Call the bank"]
    for t in titles:                                      # finger floats over cards, never taps (can't decide)
        b = card(pg, t).bounding_box()
        if not b: continue
        x, y = b["x"] + b["width"] * 0.55, b["y"] + b["height"] / 2
        pg.evaluate("([x,y]) => window.__touchAt(x,y,true)", [x, y]); R.wait(650)
    pg.evaluate("() => window.__touchAt(-100,-100,false)"); R.wait(700)
    R.stop()


def rec_focus(pg):
    RP.open_story(pg, SID, {"tasks": FOCUS_TASKS})
    R = RP.Rec(pg, "focus")
    R.wait(1200)
    tasks = [dict(t) for t in FOCUS_TASKS]
    for i, t in enumerate(SECOND):                        # secondary tasks -> tomorrow ("Upcoming Tasks")
        b = card(pg, t).bounding_box(); x, y = b["x"] + b["width"] * 0.5, b["y"] + b["height"] / 2
        pg.evaluate("([x,y]) => window.__touchAt(x,y,true)", [x, y]); R.wait(350); R.mark(f"move_{i}")
        for d in tasks:
            if d["title"] == t: d["dueDate"] = iso(9, days=1)
        set_tasks(pg, tasks); pg.evaluate("([x,y]) => window.__touchAt(x,y,false)", [x, y]); R.wait(800)
    R.mark("focus_only"); R.wait(1800)
    for i, t in enumerate(FOCUS[:3]):                     # tick 3 -> "Task History"
        RP.tap(pg, R, card(pg, t).get_by_label("Mark as complete"), f"tick_{i}")
        R.wait(350)
        for d in tasks:
            if d["title"] == t: d["status"] = True
        set_tasks(pg, tasks); R.wait(1100)
    R.mark("done3"); R.wait(2500)
    R.stop()


def main(which):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": RP.VW, "height": RP.VH}, device_scale_factor=2)
        if which in ("overload", "all"): rec_overload(pg)
        if which in ("hover", "all"): rec_hover(pg)
        if which in ("focus", "all"): rec_focus(pg)
        b.close()


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "all")
