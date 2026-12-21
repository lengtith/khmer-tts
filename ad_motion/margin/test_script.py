import json, pathlib, re
D = pathlib.Path(__file__).parent
lines = json.loads((D / "script.json").read_text())
KEYS = ("hook formula shop gross gross_kpi contrib contrib_kpi ebitda operating net net_kpi cltv "
        "recap app endcard").split()
assert [l["scene"] for l in lines] == KEYS
assert [l["id"] for l in lines] == [f"{i:02d}" for i in range(len(KEYS))]
assert all(l["vo"].strip() and l["caption"].strip() for l in lines)
cap = {l["scene"]: l["caption"] for l in lines}
for k, p in {"gross": "65%", "contrib": "55%", "ebitda": "11%", "operating": "9%", "net": "5%", "cltv": "90%"}.items():
    assert p in cap[k], (k, p)
assert not any(re.search(r"[0-9]", l["vo"]) for l in lines), "VO must spell numbers out"
# every step shows the running total (waterfall), not just the amount cut
for k, p in {"gross": "$5,000 − $1,750 = $3,250", "contrib": "$3,250 − $500 = $2,750",
             "ebitda": "$2,750 − $2,200 = $550", "operating": "$550 −", "net": "$450 − $200 = $250"}.items():
    assert p in cap[k], (k, p, cap[k])
vo = {l["scene"]: l["vo"] for l in lines}
assert "ចំណាយប្រតិបត្តិការទាំងអស់" in vo["operating"], "Operating must say ALL operating costs"
assert "មុនពេលដកការប្រាក់ និងពន្ធ" in vo["operating"]
for k in ("contrib", "ebitda"):
    assert "ដកបន្ថែមទៀត" in vo[k], k
assert "ដកចុងក្រោយ" in vo["net"]
assert "ដែលនៅសល់ ក្រោយដកចំណាយ" in vo["formula"]
print("ok")
