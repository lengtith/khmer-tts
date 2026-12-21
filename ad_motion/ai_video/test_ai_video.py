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
        assert m["backend"] in ("comfy", "fal"), model
        if m["backend"] == "fal":
            assert m["endpoints"] and set(m["verified"]) == set(m["endpoints"]), model
            assert set(m["endpoints"]) == ({"s2v"} if m.get("lipsync") else {"t2v", "i2v"}), model
            continue
        for aspect in m["sizes"]:
            w, h = W.size_for(model, aspect)
            assert w % m["size_multiple"] == 0 and h % m["size_multiple"] == 0
        assert set(m["workflows"]) == ({"s2v"} if m.get("lipsync") else {"t2v", "i2v"}), model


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


def _tone_wav(path, pattern):
    """pattern: list of (seconds, loud?) -> wav with tones and silences."""
    parts, filt = [], []
    for i, (sec, loud) in enumerate(pattern):
        src = f"sine=f=220:d={sec}" if loud else f"anullsrc=r=44100:cl=mono:d={sec}"
        parts += ["-f", "lavfi", "-i", src]
        filt.append(f"[{i}:a]aformat=sample_rates=44100:channel_layouts=mono[a{i}]")
    chain = ";".join(filt) + ";" + "".join(f"[a{i}]" for i in range(len(pattern))) + \
        f"concat=n={len(pattern)}:v=0:a=1[o]"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *parts, "-filter_complex", chain, "-map", "[o]",
                    str(path)], check=True)


def test_audio_split():
    from ai_video import audio as A
    with tempfile.TemporaryDirectory() as td:
        w = pathlib.Path(td) / "line.wav"
        _tone_wav(w, [(4, True), (0.5, False), (3, True), (0.5, False), (2, True)])
        total = A.duration(w)
        assert abs(total - 10.0) < 0.05
        cuts = A.split_points(A.rms_frames(w), total, 5)
        assert len(cuts) == 2 and 4.0 <= cuts[0] <= 4.5 and 7.5 <= cuts[1] <= 8.0, cuts   # cut in the pauses
        segs = A.segments(total, cuts)
        assert all(b - a <= 5 for a, b in segs) and segs[0][0] == 0 and segs[-1][1] == total
        assert A.split_points([0.0] * 100, 4.0, 5) == []
        p = pathlib.Path(td) / "pad.wav"
        A.pad_to(w, p, 12)
        assert abs(A.duration(p) - 12) < 0.05


def _openapi(endpoint, props, required):
    return {"paths": {f"/{endpoint}": {"post": {"requestBody": {"content": {"application/json": {
        "schema": {"$ref": "#/components/schemas/In"}}}}}}},
        "components": {"schemas": {"In": {"properties": props, "required": required}}}}


FAL_SCHEMAS = {
    "fal-ai/kling-video/v3/pro/text-to-video": _openapi("fal-ai/kling-video/v3/pro/text-to-video", {
        "prompt": {"type": "string"}, "negative_prompt": {"type": "string"},
        "duration": {"enum": [str(i) for i in range(3, 16)], "type": "string"},
        "aspect_ratio": {"enum": ["16:9", "9:16", "1:1"]}, "generate_audio": {"type": "boolean"}}, []),
    "minimax/h3-max/lip-sync/image-to-video": _openapi("minimax/h3-max/lip-sync/image-to-video", {
        "image_url": {"type": "string"}, "audio_url": {"type": "string"},
        "resolution": {"enum": ["480P", "768P", "1080P", "2K"]}, "enable_transcription": {"type": "boolean"},
        "seed": {"anyOf": [{"type": "integer"}, {"type": "null"}]}}, ["image_url", "audio_url"]),
}


def test_fal_fit_and_cost():
    from ai_video import fal as F
    props, req = F.parse_schema(FAL_SCHEMAS["minimax/h3-max/lip-sync/image-to-video"],
                                "minimax/h3-max/lip-sync/image-to-video")
    assert req == {"image_url", "audio_url"} and F.enum_of(props["resolution"]) == ["480P", "768P", "1080P", "2K"]
    args, dropped, missing = F.fit_args({"image_url": "u", "prompt": "x", "seed": "7", "resolution": "1080P"},
                                        props, req)
    assert args == {"image_url": "u", "seed": 7, "resolution": "1080P"} and dropped == ["prompt"]
    assert missing == ["audio_url"]
    assert F.fit_enum("7", ["6", "8", "10", "auto"]) == "8" and F.fit_enum(12, ["6", "8", "10"]) == "10"
    assert F.fit_enum(5, [2, 5, 15]) == 5
    m = W.MODELS["h3_lipsync"]
    assert F.cost(m, 10) == 1.6 and F.cost(m, 30) == round(0.16 * 30 * 1.2, 2)
    assert F.cost(W.MODELS["kling_avatar"], 10) is None and F.cost(W.MODELS["ltx2"], 10) == 0.0


class FakeFal(http.server.BaseHTTPRequestHandler):
    clip, base, submitted, headers = b"", "", [], []

    def log_message(self, *a):
        pass

    def _send(self, b, ctype="application/json"):
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        FakeFal.headers.append(dict(self.headers))
        FakeFal.submitted.append((self.path.strip("/"), body))
        rid = f"r{len(FakeFal.submitted)}"
        self._send(json.dumps({"request_id": rid, "status_url": f"{FakeFal.base}/status/{rid}",
                               "response_url": f"{FakeFal.base}/result/{rid}",
                               "cancel_url": f"{FakeFal.base}/cancel/{rid}"}).encode())

    def do_GET(self):
        u = urllib.parse.urlparse(self.path)
        if u.path == "/openapi":
            ep = urllib.parse.parse_qs(u.query)["endpoint_id"][0]
            return self._send(json.dumps(FAL_SCHEMAS[ep]).encode())
        if u.path.startswith("/status/"):
            return self._send(b'{"status": "COMPLETED"}')
        if u.path.startswith("/result/"):
            return self._send(json.dumps({"video": {"url": f"{FakeFal.base}/media/out.mp4"}}).encode())
        if u.path == "/media/out.mp4":
            return self._send(FakeFal.clip, "video/mp4")
        self.send_error(404)


def test_fal_end_to_end_and_budget():
    from ai_video import audio as A
    from ai_video import fal as F
    with tempfile.TemporaryDirectory() as td:
        td = pathlib.Path(td)
        src = td / "src.mp4"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "testsrc=s=128x72:d=8",
                        "-f", "lavfi", "-i", "sine=d=8", "-shortest", "-pix_fmt", "yuv420p", str(src)], check=True)
        FakeFal.clip, FakeFal.submitted, FakeFal.headers = src.read_bytes(), [], []
        srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), FakeFal)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        FakeFal.base = f"http://127.0.0.1:{srv.server_address[1]}"
        old = F.QUEUE, F.OPENAPI, F.CACHE

        class LocalFal(F.Fal):
            def upload(self, path):
                assert pathlib.Path(path).exists()
                self.uploaded.append(f"https://cdn.test/{pathlib.Path(path).name}")
                return self.uploaded[-1]

            def cleanup(self):
                self.cleaned = list(self.uploaded)
                self.uploaded = []

        pkg = "_ai_video_test_fal"
        pkg_dir = G.AD_MOTION / pkg
        try:
            F.QUEUE, F.OPENAPI, F.CACHE = FakeFal.base, FakeFal.base + "/openapi?endpoint_id={}", td / "cache"
            (pkg_dir / "assets").mkdir(parents=True)
            (pkg_dir / "vo").mkdir()
            shutil.copy(src, pkg_dir / "assets" / "host.png")
            _tone_wav(pkg_dir / "vo" / "03.wav", [(3, True)])
            _tone_wav(pkg_dir / "vo" / "04.wav", [(20, True)])
            (pkg_dir / "ai_shots.json").write_text(json.dumps({"vo": f"{pkg}/vo", "shots": [
                {"id": "host_03", "model": "h3_lipsync", "image": "assets/host.png", "line": "03",
                 "resolution": "1080P"},
                {"id": "city", "model": "kling3", "line": "04", "aspect": "9:16",
                 "prompt": "Slow aerial shot over a river city at dawn, warm light, cinematic"}]}))
            fal = LocalFal(key="test-key", log=lambda *a: None)
            logs = []
            assert G.generate(pkg, dry=True, fal_client=fal, log=logs.append) == []
            assert not FakeFal.submitted, "dry run must not call fal"
            assert any("$0.80" in l for l in logs) and any("$1.68" in l for l in logs), logs  # 5 s min, 15 s cap
            assert any("line is 20.0s" in l for l in logs)
            try:
                G.generate(pkg, fal_client=fal, budget=1.0, log=lambda *a: None)
                raise AssertionError("must stop over budget")
            except SystemExit as e:
                assert "over budget" in str(e)
            assert not FakeFal.submitted

            made = G.generate(pkg, fal_client=fal, budget=5.0, log=lambda *a: None)
            assert [p.name for p in made] == ["host_03_t1.mp4", "city_t1.mp4"]
            (ep1, a1), (ep2, a2) = FakeFal.submitted
            assert ep1 == "minimax/h3-max/lip-sync/image-to-video"
            assert a1["image_url"].endswith("host.png") and a1["audio_url"].endswith("padded.wav")  # 3 s -> 5 s
            assert a1["enable_transcription"] is False and a1["resolution"] == "1080P"
            assert ep2 == "fal-ai/kling-video/v3/pro/text-to-video"
            assert a2 == {"prompt": a2["prompt"], "aspect_ratio": "9:16", "duration": "15", "generate_audio": False}
            assert all(h.get("X-Fal-Store-Io") == "0" or h.get("X-Fal-Store-IO") == "0" for h in FakeFal.headers)
            assert all(h.get("Authorization") == "Key test-key" for h in FakeFal.headers)
            ai = pkg_dir / "assets" / "ai"
            assert abs(A.duration(ai / "host_03_t1.mp4") - 3.0) < 0.15, "talking clip = VO line length"
            assert not _has_audio(ai / "host_03_t1.mp4") and _has_audio(ai / "host_03_t1_preview.mp4")
            assert not _has_audio(ai / "city_t1.mp4")
            src_txt = (pkg_dir / "assets" / "SOURCES.txt").read_text()
            assert "AI lip-sync of our VO line 03" in src_txt and "Kling 3.0" in src_txt
        finally:
            F.QUEUE, F.OPENAPI, F.CACHE = old
            srv.shutdown()
            shutil.rmtree(pkg_dir, ignore_errors=True)


def test_comfy_lipsync_pieces():
    WF_S2V = dict(WF)
    WF_S2V["8"] = {"class_type": "LoadAudio", "inputs": {"audio": "x.wav"}, "_meta": {"title": "@audio"}}
    with tempfile.TemporaryDirectory() as td:
        td = pathlib.Path(td)
        src = td / "src.mp4"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "testsrc=s=128x72:d=6",
                        "-pix_fmt", "yuv420p", str(src)], check=True)
        FakeComfy.clip, FakeComfy.queued = src.read_bytes(), []
        srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), FakeComfy)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        pkg = "_ai_video_test_s2v"
        pkg_dir = G.AD_MOTION / pkg
        wf_dir = td / "workflows"
        wf_dir.mkdir()
        (wf_dir / "wan22_s2v.json").write_text(json.dumps(WF_S2V))
        old = W.WORKFLOWS
        try:
            W.WORKFLOWS = wf_dir
            (pkg_dir / "assets").mkdir(parents=True)
            (pkg_dir / "vo").mkdir()
            shutil.copy(src, pkg_dir / "assets" / "host.png")
            _tone_wav(pkg_dir / "vo" / "07.wav", [(4, True), (0.5, False), (3, True), (0.5, False), (2, True)])
            (pkg_dir / "ai_shots.json").write_text(json.dumps({"vo": f"{pkg}/vo", "shots": [
                {"id": "host_07", "model": "wan22_s2v", "image": "assets/host.png", "line": "07",
                 "prompt": "A friendly teacher talks to the camera in a bright classroom"}]}))
            client = Comfy(f"http://127.0.0.1:{srv.server_address[1]}")
            made = G.generate(pkg, client=client, log=lambda *a: None)
            assert [p.name for p in made] == ["host_07_t1.mp4"]
            q = FakeComfy.queued
            assert len(q) == 3, "10 s line -> 3 pieces of <= 5 s"
            assert all(j["8"]["inputs"]["audio"] == "ref.png" for j in q)  # the fake upload name
            assert all(j["3"]["inputs"]["length"] <= 81 for j in q)
            from ai_video import audio as A
            assert abs(A.duration(made[0]) - 10.0) < 0.3
            assert _has_audio(pkg_dir / "assets" / "ai" / "host_07_t1_preview.mp4")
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
