"""Plain-assert tests for ai_video (no GPU: a fake ComfyUI server).   cd ad_motion && ../.venv/bin/python ai_video/test_ai_video.py"""
import http.server
import json
import pathlib
import shutil
import subprocess
import sys
import tempfile
import threading
import urllib.parse

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from ai_video import gen as G  # noqa: E402
from ai_video import workflow as W  # noqa: E402
from ai_video.comfy import Comfy  # noqa: E402

# Minimal API-format workflow shaped like the LTX-2 / Wan templates.
WF = {
    "1": {"class_type": "CLIPTextEncode", "inputs": {"text": "", "clip": ["9", 0]}, "_meta": {"title": "@prompt"}},
    "2": {"class_type": "CLIPTextEncode", "inputs": {"text": "", "clip": ["9", 0]}, "_meta": {"title": "@negative"}},
    "3": {"class_type": "EmptyLTXVLatentVideo", "inputs": {"width": 1, "height": 1, "length": 1, "batch_size": 1},
          "_meta": {"title": "@size"}},
    "4": {"class_type": "LTXVConditioning", "inputs": {"frame_rate": 1}, "_meta": {"title": "@fps"}},
    "5": {"class_type": "KSampler", "inputs": {"seed": 0, "steps": 20}, "_meta": {"title": "@seed"}},
    "6": {"class_type": "SaveVideo", "inputs": {"filename_prefix": "x", "format": "mp4"}, "_meta": {"title": "@save"}},
    "7": {"class_type": "LoadImage", "inputs": {"image": "x.png"}, "_meta": {"title": "@image"}},
}


def test_frames_and_sizes():
    assert W.frames_for(5, 24, 8) == 121      # LTX 8n+1
    assert W.frames_for(5, 16, 4) == 81       # Wan 2.2: the classic 81 frames
    assert W.frames_for(0.1, 24, 8) == 9      # never below step+1
    for model, m in W.MODELS.items():
        for aspect in m["sizes"]:
            w, h = W.size_for(model, aspect)
            assert w % m["size_multiple"] == 0 and h % m["size_multiple"] == 0
        assert set(m["workflows"]) == {"t2v", "i2v"}


def test_check_and_patch():
    assert W.check(WF, "i2v") == []
    bad = {k: v for k, v in WF.items() if k not in ("3", "7")}
    errs = W.check(bad, "i2v")
    assert any("@size" in e for e in errs) and any("@image" in e for e in errs)
    out = W.patch(WF, prompt="a robot car", negative="blurry", seed=42, width=1280, height=704, frames=121,
                  fps=24, image="ref.png", prefix="seksaa/p_s_t1")
    assert out["1"]["inputs"]["text"] == "a robot car" and out["2"]["inputs"]["text"] == "blurry"
    assert out["3"]["inputs"] == {"width": 1280, "height": 704, "length": 121, "batch_size": 1}
    assert out["4"]["inputs"]["frame_rate"] == 24 and out["5"]["inputs"]["seed"] == 42
    assert out["6"]["inputs"]["filename_prefix"] == "seksaa/p_s_t1" and out["7"]["inputs"]["image"] == "ref.png"
    assert WF["1"]["inputs"]["text"] == ""  # template untouched
    try:
        W.check(W.load(_write({"nodes": [], "links": []})), "t2v")
        raise AssertionError("UI-format workflow must be refused")
    except ValueError as e:
        assert "Export (API)" in str(e)


def _write(obj):
    f = tempfile.NamedTemporaryFile("w", suffix=".json", delete=False)
    json.dump(obj, f)
    f.close()
    return f.name


def test_validate():
    with tempfile.TemporaryDirectory() as td:
        d = pathlib.Path(td)
        ok = {"id": "city_dawn", "model": "ltx2", "aspect": "9:16", "seconds": 5,
              "prompt": "Slow aerial shot over Phnom Penh at dawn, warm light, river, cinematic"}
        assert G.validate([ok], d) == []
        errs = G.validate([
            dict(ok, id="Bad Id"), dict(ok), dict(ok), dict(ok, id="kh", prompt="ក្មេងៗ រៀនកូដ នៅក្នុងថ្នាក់រៀន ជាមួយគ្រូ"),
            dict(ok, id="long", model="wan22", seconds=8), dict(ok, id="img", image="nope.png"),
            dict(ok, id="m", model="sora"),
        ], d)
        joined = "\n".join(errs)
        for want in ("Bad Id: id", "city_dawn: duplicate", "kh: write prompts in English", "long: seconds",
                     "img: image", "m: model"):
            assert want in joined, (want, joined)


class FakeComfy(http.server.BaseHTTPRequestHandler):
    clip = b""
    queued = []

    def log_message(self, *a):
        pass

    def _json(self, obj):
        b = json.dumps(obj).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def do_POST(self):
        body = self.rfile.read(int(self.headers["Content-Length"]))
        if self.path == "/upload/image":
            assert b'name="image"' in body
            return self._json({"name": "ref.png", "subfolder": "", "type": "input"})
        if self.path == "/prompt":
            FakeComfy.queued.append(json.loads(body)["prompt"])
            return self._json({"prompt_id": f"p{len(FakeComfy.queued)}", "node_errors": {}})
        self.send_error(404)

    def do_GET(self):
        u = urllib.parse.urlparse(self.path)
        if u.path.startswith("/history/"):
            pid = u.path.rsplit("/", 1)[1]
            return self._json({pid: {"status": {"status_str": "success", "completed": True},
                                     "outputs": {"6": {"images": [{"filename": f"{pid}.mp4", "subfolder": "seksaa",
                                                                   "type": "output"}], "animated": [True]}}}})
        if u.path == "/view":
            self.send_response(200)
            self.send_header("Content-Length", str(len(FakeComfy.clip)))
            self.end_headers()
            self.wfile.write(FakeComfy.clip)
            return
        self.send_error(404)


def _has_audio(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index",
                        "-of", "csv=p=0", str(path)], capture_output=True, text=True)
    return bool(r.stdout.strip())


def test_end_to_end_fake_server():
    with tempfile.TemporaryDirectory() as td:
        td = pathlib.Path(td)
        src = td / "src.mp4"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "testsrc=s=128x72:d=1",
                        "-f", "lavfi", "-i", "sine=d=1", "-shortest", "-pix_fmt", "yuv420p", str(src)], check=True)
        assert _has_audio(src)
        FakeComfy.clip = src.read_bytes()
        FakeComfy.queued = []
        srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), FakeComfy)
        threading.Thread(target=srv.serve_forever, daemon=True).start()

        pkg = "_ai_video_test_pkg"
        pkg_dir = G.AD_MOTION / pkg
        wf_dir = td / "workflows"
        wf_dir.mkdir()
        (wf_dir / "ltx2_t2v.json").write_text(json.dumps(WF))
        (wf_dir / "ltx2_i2v.json").write_text(json.dumps(WF))
        old = W.WORKFLOWS
        try:
            W.WORKFLOWS = wf_dir
            (pkg_dir / "assets").mkdir(parents=True)
            shutil.copy(src, pkg_dir / "assets" / "ref.png")  # any bytes do for the fake upload
            (pkg_dir / "ai_shots.json").write_text(json.dumps({"shots": [
                {"id": "dawn", "model": "ltx2", "aspect": "9:16", "seconds": 5, "takes": 2,
                 "prompt": "Slow aerial shot over a river city at dawn, warm light, cinematic"},
                {"id": "kit", "model": "ltx2", "image": "assets/ref.png", "seconds": 3,
                 "prompt": "The robot car slowly drives forward on a wooden desk, shallow depth of field"}]}))
            client = Comfy(f"http://127.0.0.1:{srv.server_address[1]}")
            made = G.generate(pkg, client=client, log=lambda *a: None)
            assert [p.name for p in made] == ["dawn_t1.mp4", "dawn_t2.mp4", "kit_t1.mp4"]
            assert all(not _has_audio(p) for p in made), "AI clips must be silent"
            q = FakeComfy.queued
            assert q[0]["3"]["inputs"]["width"] == 704 and q[0]["3"]["inputs"]["length"] == 121
            assert q[1]["5"]["inputs"]["seed"] == q[0]["5"]["inputs"]["seed"] + 1
            assert q[2]["7"]["inputs"]["image"] == "ref.png" and q[2]["3"]["inputs"]["length"] == 73
            log = json.loads((pkg_dir / "assets" / "ai" / "ai_log.json").read_text())
            assert [e["file"] for e in log] == ["dawn_t1.mp4", "dawn_t2.mp4", "kit_t1.mp4"]
            sources = (pkg_dir / "assets" / "SOURCES.txt").read_text()
            assert sources.count("AI-generated, LTX-2") == 3
            assert G.generate(pkg, client=client, log=lambda *a: None) == []  # existing takes are skipped
        finally:
            W.WORKFLOWS = old
            srv.shutdown()
            shutil.rmtree(pkg_dir, ignore_errors=True)


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
    print("ALL PASS")
