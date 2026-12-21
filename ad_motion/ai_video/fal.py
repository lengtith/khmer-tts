"""fal.ai backend (stdlib REST queue API; uploads via the official fal-client package).

Privacy defaults on every request: X-Fal-Store-IO: 0 (no request history), outputs expire on fal's CDN after 1 h,
our uploads are deleted after the job (best effort). Before a paid call the model's published OpenAPI schema is
read (no key needed) and our arguments are checked against it, so a changed field fails before it costs money.
"""
import json
import os
import pathlib
import time
import urllib.error
import urllib.parse
import urllib.request

QUEUE = "https://queue.fal.run"
OPENAPI = "https://fal.ai/api/openapi/queue/openapi.json?endpoint_id={}"
DELETE = "https://rest.fal.ai/storage/files/delete"
CACHE = pathlib.Path(__file__).parent / "_schema_cache"
CACHE_DAYS = 3


class FalError(RuntimeError):
    pass


def _http(url, data=None, headers=None, method=None, timeout=60):
    req = urllib.request.Request(url, data=data, headers=headers or {}, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.read()
    except urllib.error.HTTPError as e:
        raise FalError(f"{url.split('?')[0]}: HTTP {e.code}: {e.read().decode(errors='replace')[:1500]}") from None
    except urllib.error.URLError as e:
        raise FalError(f"cannot reach {url.split('?')[0]} ({e.reason})") from None


# ---------- schema ----------
def input_schema(endpoint, fetch=None):
    """(properties, required) of the endpoint's input, from fal's OpenAPI (cached a few days)."""
    CACHE.mkdir(exist_ok=True)
    f = CACHE / (endpoint.replace("/", "__") + ".json")
    if f.exists() and time.time() - f.stat().st_mtime < CACHE_DAYS * 86400:
        spec = json.loads(f.read_text())
    else:
        spec = json.loads((fetch or _http)(OPENAPI.format(urllib.parse.quote(endpoint, safe=""))))
        f.write_text(json.dumps(spec))
    return parse_schema(spec, endpoint)


def parse_schema(spec, endpoint):
    comps = spec.get("components", {}).get("schemas", {})

    def deref(s):
        while isinstance(s, dict) and "$ref" in s:
            s = comps[s["$ref"].rsplit("/", 1)[1]]
        return s

    schema = None
    for path, ops in spec.get("paths", {}).items():
        body = ops.get("post", {}).get("requestBody", {}).get("content", {}).get("application/json", {})
        if body and path.strip("/") == endpoint.strip("/"):
            schema = deref(body.get("schema"))
    if schema is None:  # fall back: the one *Input schema
        ins = [v for k, v in comps.items() if k.endswith("Input")]
        if len(ins) != 1:
            raise FalError(f"{endpoint}: cannot find the input schema in fal's OpenAPI")
        schema = ins[0]
    props = {k: deref(v) for k, v in schema.get("properties", {}).items()}
    return props, set(schema.get("required", []))


def enum_of(prop):
    if "enum" in prop:
        return prop["enum"]
    for alt in prop.get("anyOf", []) + prop.get("allOf", []):
        if isinstance(alt, dict) and "enum" in alt:
            return alt["enum"]
    return None


def fit_enum(value, choices):
    """Value if allowed; for numbers the smallest allowed >= value (else the largest)."""
    if value in choices:
        return value
    if str(value) in [str(c) for c in choices]:
        return next(c for c in choices if str(c) == str(value))
    try:
        v = float(value)
        nums = sorted((float(c), c) for c in choices if str(c).replace(".", "", 1).isdigit())
    except (TypeError, ValueError):
        nums = []
    if nums:
        return next((c for f, c in nums if f >= v - 1e-6), nums[-1][1])
    raise FalError(f"value {value!r} not allowed; choices {choices}")


def _types(prop):
    ts = [prop.get("type")] + [a.get("type") for a in prop.get("anyOf", []) if isinstance(a, dict)]
    return {t for t in ts if t}


def coerce(value, prop):
    """Match the schema's type (e.g. duration "5" -> 5 when the field is an integer)."""
    ts = _types(prop)
    try:
        if "string" not in ts and "integer" in ts:
            return int(round(float(value)))
        if "string" not in ts and "number" in ts:
            return float(value)
        if "string" in ts and not isinstance(value, str) and not isinstance(value, bool):
            return str(value)
    except (TypeError, ValueError):
        pass
    return value


def fit_args(wanted, props, required):
    """Keep only fields the endpoint has, fit enums, report what was dropped / missing."""
    args, dropped = {}, []
    for k, v in wanted.items():
        if v is None:
            continue
        if k not in props:
            dropped.append(k)
            continue
        ch = enum_of(props[k])
        args[k] = fit_enum(v, ch) if ch else coerce(v, props[k])
    missing = sorted(r for r in required if r not in args)
    return args, dropped, missing


# ---------- client ----------
class Fal:
    def __init__(self, key=None, expire_s=3600, log=print):
        self.key = key or os.environ.get("FAL_KEY", "")
        self.expire_s = expire_s
        self.log = log
        self.uploaded = []

    def _headers(self):
        if not self.key:
            raise FalError("FAL_KEY is not set (put it in the project .env, never in git)")
        return {"Authorization": f"Key {self.key}", "Content-Type": "application/json",
                "X-Fal-Store-IO": "0",
                "X-Fal-Object-Lifecycle-Preference": json.dumps({"expiration_duration_seconds": self.expire_s})}

    def upload(self, path):
        try:
            import fal_client
        except ImportError:
            raise FalError("pip package fal-client missing: run yarn setup:force") from None
        os.environ.setdefault("FAL_KEY", self.key)
        url = fal_client.upload_file(str(path))
        self.uploaded.append(url)
        return url

    def cleanup(self):
        for url in self.uploaded:
            try:
                _http(DELETE, json.dumps({"file_url": url}).encode(), self._headers(), timeout=20)
            except FalError as e:
                self.log(f"    (could not delete upload {url.rsplit('/', 1)[-1]}: {str(e)[:80]}; it expires on its own)")
        self.uploaded = []

    def submit(self, endpoint, args):
        out = json.loads(_http(f"{QUEUE}/{endpoint}", json.dumps(args).encode(), self._headers()))
        return out

    def wait(self, job, timeout=3600, poll=3.0):
        t0, last = time.time(), -1
        while time.time() - t0 < timeout:
            st = json.loads(_http(job["status_url"], headers=self._headers()))
            if st.get("status") == "COMPLETED":
                if st.get("error"):
                    raise FalError(f"generation failed: {st['error']}")
                return json.loads(_http(job["response_url"], headers=self._headers()))
            el = int(time.time() - t0)
            if el // 30 != last:
                last = el // 30
                self.log(f"    ... {st.get('status', '?').lower()} ({el}s)")
            time.sleep(poll)
        try:
            _http(job["cancel_url"], headers=self._headers(), method="PUT")
        except FalError:
            pass
        raise FalError(f"timed out after {timeout}s; job cancelled")

    @staticmethod
    def video_url(result):
        v = result.get("video")
        if isinstance(v, dict) and v.get("url"):
            return v["url"]
        vids = result.get("videos")
        if isinstance(vids, list) and vids and vids[0].get("url"):
            return vids[0]["url"]
        raise FalError(f"no video in result: {json.dumps(result)[:500]}")

    @staticmethod
    def download(url):
        return _http(url, timeout=600)


# ---------- cost ----------
def price_per_second(m, resolution=None):
    p = m.get("price_per_second", {})
    if not p:
        return None
    return p.get(resolution or m.get("resolution", "default"), p.get("default", max(p.values())))


def cost(m, seconds, resolution=None):
    """USD estimate, or None when the price is not known."""
    if m["backend"] != "fal":
        return 0.0
    pps = price_per_second(m, resolution)
    if pps is None:
        return None
    c = pps * seconds
    if seconds > 15 and m.get("price_multiplier_over_15s"):
        c *= m["price_multiplier_over_15s"]
    return round(c, 2)
