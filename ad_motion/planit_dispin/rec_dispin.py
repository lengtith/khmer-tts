"""Record REAL PlanIt screens for "The Bridge of Discipline" (Storybook of labs97/plan-it; no account, no backend).
Reuses planit_kaizen/rec_planit.py (CDP screencast recorder, touch dot, story-args injection).

Start Storybook first:  cd ~/Projects/labs97/plan-it/apps/storybook && yarn storybook dev -p 6106 --no-open --ci
cd ad_motion && ../.venv/bin/python planit_dispin/rec_dispin.py [tasks|pomodoro|review|all]
-> planit_dispin/assets/rec/<name>/0001.png ... + <name>.json (event times)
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


# the character's day: 3 important tasks (script scene 3 "write down three important daily tasks")
TODAY = ["Plan today's 3 tasks", "Finish project report", "Read 20 pages"]
TASKS = ([{"id": f"t{i}", "title": t, "status": False, "priority": "HIGH", "dueDate": iso(8 + 3 * i)}
          for i, t in enumerate(TODAY)] +
         [{"id": "u0", "title": "Weekly review", "status": False, "priority": "MEDIUM", "dueDate": iso(9, days=1)},
          {"id": "h0", "title": "Morning workout", "status": True, "priority": "MEDIUM", "dueDate": iso(6, days=-1)}])


def set_tasks(pg, tasks):
    pg.evaluate("([sid, a]) => window.__STORYBOOK_PREVIEW__.channel.emit('updateStoryArgs', {storyId: sid, updatedArgs: a})",
                [SID, {"tasks": tasks}])


def card(pg, title):
    return pg.locator("div", has_text=title).filter(has=pg.get_by_label("Mark as complete")).last


def rec_tasks(pg):
    RP.open_story(pg, SID, {"tasks": TASKS})
    R = RP.Rec(pg, "tasks")
    R.wait(2600); R.mark("list")
    tasks = [dict(t) for t in TASKS]
    for i, t in enumerate(TODAY[:2]):                     # tick 2 -> they move to "Task History"
        RP.tap(pg, R, card(pg, t).get_by_label("Mark as complete"), f"tick_{i}")
        R.wait(350)
        for d in tasks:
            if d["title"] == t: d["status"] = True
        set_tasks(pg, tasks); R.wait(1300)
    R.mark("done"); R.wait(2500)
    R.stop()


def rec_pomodoro(pg):
    RP.open_story(pg, "features-taskmanagement-timerdetail--default")
    el = pg.get_by_text("min work").first; el.scroll_into_view_if_needed(); pg.mouse.wheel(0, -250); pg.wait_for_timeout(600)
    R = RP.Rec(pg, "pomodoro")
    R.wait(1200)
    btn = pg.get_by_label("Start").first
    RP.tap(pg, R, btn, "start")
    R.wait(6500); R.mark("end")
    R.stop()


def rec_review(pg):
    RP.open_story(pg, "features-achievement-productivityreview--high-streak")
    R = RP.Rec(pg, "review")
    R.wait(1400)
    star_row = [b for b in pg.locator("button").all() if (bb := b.bounding_box()) and 360 < bb["y"] < 430]
    for i, b in enumerate(star_row[:5]):
        RP.tap(pg, R, b, f"star_{i}"); R.wait(120)
    R.wait(500)
    RP.tap(pg, R, pg.get_by_role("button", name="Yes").first, "yes")
    R.wait(2600)
    R.stop()


def main(which):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": RP.VW, "height": RP.VH}, device_scale_factor=2)
        if which in ("tasks", "all"): rec_tasks(pg)
        if which in ("pomodoro", "all"): rec_pomodoro(pg)
        if which in ("review", "all"): rec_review(pg)
        b.close()


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "all")
