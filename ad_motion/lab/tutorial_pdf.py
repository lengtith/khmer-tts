"""English tutorial PDF for a lesson package, saved next to its videos.

  ../.venv/bin/python lab/tutorial_pdf.py prog_loops [prog_if ...]   (or `all`)

Content comes from <pkg>/handout.json (English, written per lesson):
  {"lesson": 10, "title": "Loops", "subtitle": "...", "objectives": [...],
   "sections": [{"h": "Heading", "blocks": [
       {"p": "text with `code` and **bold**"},
       {"code": "literal C"}  |  {"ino": "sim/loops.ino", "lines": [first, last]}  (1-based, inclusive),
       {"output": ["Serial Monitor line", ...]},          optional "label": "Compiler message" (default Serial Monitor)
       {"img": "sim/loops.mp4", "t": 3.2, "crop": "w:h:x:y", "caption": "..."}  (frame from an asset video)
       {"img": "uno.png", "caption": "..."},
       {"table": [[header...], [row...], ...]}, {"list": [...]}, {"tip": "..."}]}],
   "summary": [...], "exercises": [...]}
Output: <video dir>/<Name>_EN.pdf, e.g. Programming_Loops_Video/Programming_Loops_EN.pdf.
Printed with Playwright Chromium (already used for Tinkercad).
"""
import html as _html, json, pathlib, re, subprocess, sys, tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import contact  # noqa: E402

KHMER = re.compile(r"[ក-៿]")
NAVY, GOLD = "#082B51", "#E9A230"
LOGO = ROOT / "assets" / "seksaa_logo.jpg"


def _render_file(pkg):
    return ROOT / pkg / f"render_{pkg}.py"


def pdf_path(pkg):
    src = _render_file(pkg).read_text()
    d = pathlib.Path(re.search(r'_DIR = pathlib\.Path\("([^"]+)"\)', src).group(1))
    kh = re.search(r'"([A-Za-z_]+)_KH\.mp4"', src).group(1)
    return d / f"{kh}_EN.pdf"


def inline(s):
    s = _html.escape(s, quote=False)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    return re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", s)


def code_text(pkg, b):
    if "code" in b:
        return b["code"]
    lines = (ROOT / pkg / "assets" / b["ino"]).read_text().splitlines()
    a, z = b.get("lines", [1, len(lines)])
    part = lines[a - 1:z]
    ind = min((len(l) - len(l.lstrip()) for l in part if l.strip()), default=0)
    return "\n".join(l[ind:] for l in part)


def _texts(h):
    yield h.get("title", ""); yield h.get("subtitle", "")
    yield from h.get("objectives", []); yield from h.get("summary", []); yield from h.get("exercises", [])
    for s in h.get("sections", []):
        yield s.get("h", "")
        for b in s.get("blocks", []):
            for k in ("p", "tip", "caption", "code"):
                if k in b:
                    yield b[k]
            for k in ("list", "output"):
                yield from b.get(k, [])
            for row in b.get("table", []):
                yield from row


def validate(pkg, h):
    errs = [f"missing {k}" for k in ("lesson", "title", "objectives", "sections", "summary") if not h.get(k)]
    if any(KHMER.search(t) for t in _texts(h)):
        errs.append("Khmer text in an English handout")
    for s in h.get("sections", []):
        for b in s.get("blocks", []):
            for k in ("img", "ino"):
                if k in b and not (ROOT / pkg / "assets" / b[k]).exists():
                    errs.append(f"{s.get('h')}: asset {b[k]} not found")
            if "img" in b and b["img"].endswith(".mp4") and "t" not in b:
                errs.append(f"{s.get('h')}: {b['img']} needs t")
    return errs


def _frame(pkg, b, tmp, n):
    src = ROOT / pkg / "assets" / b["img"]
    if not src.suffix == ".mp4":
        return src
    out = tmp / f"f{n}.png"
    vf = f"crop={b['crop']}" if b.get("crop") else "null"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(b["t"]), "-i", str(src), "-frames:v", "1",
                    "-vf", vf, str(out)], check=True)
    return out


def _block(pkg, b, tmp, n):
    if "p" in b:
        return f"<p>{inline(b['p'])}</p>"
    if "code" in b or "ino" in b:
        return f'<pre class="code">{_html.escape(code_text(pkg, b))}</pre>'
    if "output" in b:
        rows = "\n".join(_html.escape(x) for x in b["output"])
        head = _html.escape(b.get("label", "Serial Monitor"))
        return f'<div class="mon"><div class="mon-h">{head}</div><pre>{rows}</pre></div>'
    if "img" in b:
        cap = f"<figcaption>{inline(b['caption'])}</figcaption>" if b.get("caption") else ""
        w = b.get("width", "70%")
        return f'<figure><img src="{_frame(pkg, b, tmp, n).as_uri()}" style="width:{w}">{cap}</figure>'
    if "table" in b:
        head, *rows = b["table"]
        th = "".join(f"<th>{inline(c)}</th>" for c in head)
        tr = "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in rows)
        return f"<table><tr>{th}</tr>{tr}</table>"
    if "list" in b:
        return "<ul>" + "".join(f"<li>{inline(x)}</li>" for x in b["list"]) + "</ul>"
    if "tip" in b:
        return f'<div class="tip"><b>Tip</b> {inline(b["tip"])}</div>'
    raise ValueError(f"unknown block {b}")


CSS = f"""
@page {{ size: A4; margin: 16mm 16mm 18mm 16mm; }}
body {{ font-family: -apple-system, "Helvetica Neue", Arial, sans-serif; color:#1d2733; font-size:10.5pt; line-height:1.5; }}
.cover {{ background:{NAVY}; color:white; border-radius:10px; padding:18px 22px; display:flex; align-items:center; gap:18px; }}
.cover img {{ width:64px; height:64px; border-radius:50%; background:white; }}
.cover .k {{ color:{GOLD}; font-weight:700; letter-spacing:.08em; font-size:9pt; text-transform:uppercase; }}
.cover h1 {{ margin:2px 0; font-size:24pt; }}
.cover .s {{ opacity:.85; }}
h2 {{ color:{NAVY}; border-bottom:2px solid {GOLD}; padding-bottom:3px; margin:20px 0 8px; font-size:14pt; break-after:avoid; }}
.obj {{ background:#f4f7fb; border-left:4px solid {NAVY}; padding:8px 14px; margin-top:14px; }}
.obj b {{ color:{NAVY}; }}
code {{ font-family: Menlo, Consolas, monospace; background:#eef1f5; padding:0 3px; border-radius:3px; font-size:9.5pt; }}
pre {{ font-family: Menlo, Consolas, monospace; font-size:9.2pt; margin:0; white-space:pre-wrap; }}
pre.code {{ background:#0f1b2b; color:#e6edf6; padding:10px 14px; border-radius:6px; border-left:4px solid {GOLD}; margin:8px 0; break-inside:avoid; }}
.mon {{ border:1px solid #c9d2dc; border-radius:6px; margin:8px 0; break-inside:avoid; overflow:hidden; }}
.mon-h {{ background:#e6ebf1; font-size:8.5pt; font-weight:700; color:#4a5868; padding:3px 10px; }}
.mon pre {{ padding:8px 12px; }}
figure {{ text-align:center; margin:10px 0; break-inside:avoid; }}
figure img {{ border-radius:6px; border:1px solid #d5dbe2; }}
figcaption {{ font-size:9pt; color:#5a6775; margin-top:3px; }}
table {{ border-collapse:collapse; margin:8px 0; break-inside:avoid; }}
th, td {{ border:1px solid #cfd6de; padding:4px 10px; text-align:left; font-size:9.8pt; }}
th {{ background:{NAVY}; color:white; }}
.tip {{ background:#fff6e6; border-left:4px solid {GOLD}; padding:6px 12px; margin:8px 0; break-inside:avoid; }}
.tip b {{ color:#a76a00; margin-right:4px; }}
.foot {{ margin-top:22px; padding-top:8px; border-top:1px solid #d5dbe2; font-size:9pt; color:#5a6775; }}
"""


def build_html(pkg, h, tmp):
    n = 0
    body = []
    for s in h["sections"]:
        body.append(f"<h2>{inline(s['h'])}</h2>")
        for b in s["blocks"]:
            n += 1
            body.append(_block(pkg, b, tmp, n))
    obj = "".join(f"<li>{inline(x)}</li>" for x in h["objectives"])
    summ = "".join(f"<li>{inline(x)}</li>" for x in h["summary"])
    ex = "".join(f"<li>{inline(x)}</li>" for x in h.get("exercises", []))
    logo = f'<img src="{LOGO.as_uri()}">' if LOGO.exists() else ""
    return f"""<!doctype html><html><head><meta charset="utf-8"><title>{inline(h['title'])}</title>
<style>{CSS}</style></head><body>
<div class="cover">{logo}<div><div class="k">Programming Basics C/C++ &middot; Lesson {h['lesson']}</div>
<h1>{inline(h['title'])}</h1><div class="s">{inline(h.get('subtitle', ''))}</div></div></div>
<div class="obj"><b>In this lesson you will learn</b><ul>{obj}</ul></div>
{''.join(body)}
<h2>Summary</h2><ul>{summ}</ul>
{f'<h2>Try it yourself</h2><ol>{ex}</ol>' if ex else ''}
<div class="foot">Seksaa Tech &middot; Watch the video lesson (Khmer) for this handout &middot;
Phone / Telegram {contact.PHONE} &middot; {contact.EMAIL_TECH}</div>
</body></html>"""


def build(pkg):
    h = json.loads((ROOT / pkg / "handout.json").read_text())
    errs = validate(pkg, h)
    if errs:
        raise SystemExit(f"{pkg}: " + "; ".join(errs))
    out = pdf_path(pkg)
    out.parent.mkdir(parents=True, exist_ok=True)
    from playwright.sync_api import sync_playwright
    with tempfile.TemporaryDirectory() as td:
        tmp = pathlib.Path(td)
        page_html = tmp / "handout.html"
        page_html.write_text(build_html(pkg, h, tmp))
        with sync_playwright() as p:
            br = p.chromium.launch()
            pg = br.new_page()
            pg.goto(page_html.as_uri(), wait_until="load")
            pg.pdf(path=str(out), format="A4", print_background=True, display_header_footer=True,
                   header_template="<span></span>",
                   footer_template=f'<div style="font-size:8px;width:100%;text-align:center;color:#888">'
                                   f'Seksaa Tech &middot; Lesson {h["lesson"]}: {_html.escape(h["title"])} &middot; '
                                   f'page <span class="pageNumber"></span> / <span class="totalPages"></span></div>',
                   margin={"top": "16mm", "bottom": "18mm", "left": "16mm", "right": "16mm"})
            br.close()
    print("PDF", out)
    return out


if __name__ == "__main__":
    pkgs = sys.argv[1:]
    if pkgs == ["all"]:
        pkgs = ["prog_intro", "prog_syntax", "prog_vars", "prog_math", "prog_if", "prog_loops", "prog_fn", "prog_project"]
    for p in pkgs:
        build(p)
