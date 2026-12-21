"""Minimal ComfyUI HTTP client (stdlib only): upload image, queue prompt, wait, download outputs."""
import json
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid

VIDEO_EXT = (".mp4", ".webm", ".mov", ".mkv", ".gif")


class ComfyError(RuntimeError):
    pass


class Comfy:
    def __init__(self, url="http://127.0.0.1:8188", timeout=30):
        self.url = url.rstrip("/")
        self.timeout = timeout
        self.client_id = uuid.uuid4().hex

    def _req(self, path, data=None, headers=None):
        req = urllib.request.Request(self.url + path, data=data, headers=headers or {})
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            raise ComfyError(f"{path}: HTTP {e.code}: {e.read().decode(errors='replace')[:2000]}") from None
        except urllib.error.URLError as e:
            raise ComfyError(f"cannot reach ComfyUI at {self.url} ({e.reason}). "
                             "Is it running with --listen? Is COMFY_URL right?") from None

    def ping(self):
        return json.loads(self._req("/system_stats"))

    def upload_image(self, path):
        """Upload a local image to ComfyUI's input folder; returns the name LoadImage needs."""
        import pathlib
        p = pathlib.Path(path)
        boundary = uuid.uuid4().hex
        body = b"".join([
            f"--{boundary}\r\n".encode(),
            f'Content-Disposition: form-data; name="image"; filename="{p.name}"\r\n'.encode(),
            b"Content-Type: application/octet-stream\r\n\r\n", p.read_bytes(), b"\r\n",
            f"--{boundary}\r\n".encode(),
            b'Content-Disposition: form-data; name="overwrite"\r\n\r\ntrue\r\n',
            f"--{boundary}--\r\n".encode(),
        ])
        out = json.loads(self._req("/upload/image", body,
                                   {"Content-Type": f"multipart/form-data; boundary={boundary}"}))
        return f"{out['subfolder']}/{out['name']}" if out.get("subfolder") else out["name"]

    def queue(self, workflow):
        data = json.dumps({"prompt": workflow, "client_id": self.client_id}).encode()
        out = json.loads(self._req("/prompt", data, {"Content-Type": "application/json"}))
        if out.get("node_errors"):
            raise ComfyError(f"workflow rejected: {json.dumps(out['node_errors'])[:2000]}")
        return out["prompt_id"]

    def wait(self, prompt_id, timeout=3600, poll=2.0, log=print):
        t0 = time.time()
        last = -1
        while time.time() - t0 < timeout:
            hist = json.loads(self._req(f"/history/{prompt_id}"))
            if prompt_id in hist:
                h = hist[prompt_id]
                st = h.get("status", {})
                if st.get("status_str") == "error":
                    msgs = [m for m in st.get("messages", []) if m[0] == "execution_error"]
                    raise ComfyError(f"generation failed: {json.dumps(msgs)[:2000]}")
                if st.get("completed", True):
                    return h
            el = int(time.time() - t0)
            if el // 30 != last:
                last = el // 30
                log(f"    ... rendering ({el}s)")
            time.sleep(poll)
        raise ComfyError(f"timed out after {timeout}s (prompt {prompt_id})")

    @staticmethod
    def videos(history):
        """[(filename, subfolder, type)] of video files in a finished history entry."""
        found = []
        for out in history.get("outputs", {}).values():
            for key in ("videos", "gifs", "images", "video"):
                for f in out.get(key, []) or []:
                    if isinstance(f, dict) and f.get("filename", "").lower().endswith(VIDEO_EXT):
                        found.append((f["filename"], f.get("subfolder", ""), f.get("type", "output")))
        return found

    def download(self, filename, subfolder="", type_="output"):
        q = urllib.parse.urlencode({"filename": filename, "subfolder": subfolder, "type": type_})
        return self._req(f"/view?{q}")
