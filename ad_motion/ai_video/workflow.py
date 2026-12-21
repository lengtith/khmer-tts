"""ComfyUI API-format workflows: load a template, patch the tagged nodes, compute sizes/frames.

Tag nodes in ComfyUI by renaming their title (right click > Title), then Export (API):
  @prompt    text encoder for the positive prompt (input `text` or `prompt`)
  @negative  text encoder for the negative prompt (optional)
  @image     LoadImage for image-to-video (input `image`)              - required for i2v and s2v
  @audio     LoadAudio with the voice line (input `audio`)              - required for s2v (lip-sync)
  @seed      sampler / noise node (input `seed` or `noise_seed`)         (optional, may repeat)
  @size      latent / i2v node (inputs width, height, length|num_frames)
  @fps       node with frame_rate|fps (optional, may repeat)
  @save      the node that saves the video (SaveVideo / VHS_VideoCombine)
"""
import copy
import json
import pathlib

HERE = pathlib.Path(__file__).parent
WORKFLOWS = HERE / "workflows"
MODELS = json.loads((HERE / "models.json").read_text())

REQUIRED = {"t2v": ["@prompt", "@size", "@save"], "i2v": ["@prompt", "@size", "@save", "@image"],
            "s2v": ["@prompt", "@size", "@save", "@image", "@audio"]}
FRAME_KEYS = ("length", "num_frames", "frame_count", "frames")
FPS_KEYS = ("frame_rate", "fps")
SEED_KEYS = ("seed", "noise_seed")
TEXT_KEYS = ("text", "prompt")


def frames_for(seconds, fps, step):
    """Frame count the models accept: step*n + 1 (LTX 8n+1, Wan 4n+1), at least step+1."""
    n = max(1, round(seconds * fps / step))
    return n * step + 1


def size_for(model, aspect):
    m = MODELS[model]
    if "sizes" not in m:
        raise ValueError(f"{model} is not a ComfyUI model")
    if aspect not in m["sizes"]:
        raise ValueError(f"{model}: aspect {aspect!r} not in {sorted(m['sizes'])}")
    w, h = m["sizes"][aspect]
    k = m["size_multiple"]
    assert w % k == 0 and h % k == 0, (model, aspect, "size must be a multiple of", k)
    return w, h


def load(path):
    wf = json.loads(pathlib.Path(path).read_text())
    if "nodes" in wf and "links" in wf:
        raise ValueError(f"{path}: this is the UI format. In ComfyUI use Workflow > Export (API).")
    return wf


def tagged(wf, tag):
    return [nid for nid, n in wf.items() if (n.get("_meta", {}).get("title", "").strip() == tag)]


def check(wf, mode):
    """List of problems (empty = ok)."""
    errs = []
    for tag in REQUIRED[mode]:
        if not tagged(wf, tag):
            errs.append(f"no node titled {tag}")
    for nid in tagged(wf, "@prompt") + tagged(wf, "@negative"):
        if not any(k in wf[nid]["inputs"] for k in TEXT_KEYS):
            errs.append(f"node {nid} ({wf[nid]['class_type']}) has no text/prompt input")
    for nid in tagged(wf, "@size"):
        inp = wf[nid]["inputs"]
        if not ({"width", "height"} <= inp.keys() or any(k in inp for k in FRAME_KEYS)):
            errs.append(f"node {nid} ({wf[nid]['class_type']}) has no width/height/length input")
    for nid in tagged(wf, "@seed"):
        if not any(k in wf[nid]["inputs"] for k in SEED_KEYS):
            errs.append(f"node {nid} ({wf[nid]['class_type']}) has no seed/noise_seed input")
    return errs


def _set_text(node, value):
    for k in TEXT_KEYS:
        if k in node["inputs"]:
            node["inputs"][k] = value
            return


def patch(wf, *, prompt, negative="", seed=0, width, height, frames, fps, image=None, audio=None, prefix="ai"):
    """Return a patched copy of the workflow."""
    wf = copy.deepcopy(wf)
    for nid in tagged(wf, "@prompt"):
        _set_text(wf[nid], prompt)
    for nid in tagged(wf, "@negative"):
        _set_text(wf[nid], negative)
    for nid in tagged(wf, "@seed"):
        for k in SEED_KEYS:
            if k in wf[nid]["inputs"]:
                wf[nid]["inputs"][k] = int(seed)
    for nid in tagged(wf, "@size"):
        inp = wf[nid]["inputs"]
        if "width" in inp:
            inp["width"] = width
        if "height" in inp:
            inp["height"] = height
        for k in FRAME_KEYS:
            if k in inp:
                inp[k] = frames
    for nid in tagged(wf, "@size") + tagged(wf, "@fps"):
        for k in FPS_KEYS:
            if k in wf[nid]["inputs"]:
                wf[nid]["inputs"][k] = fps
    if image is not None:
        for nid in tagged(wf, "@image"):
            wf[nid]["inputs"]["image"] = image
    if audio is not None:
        for nid in tagged(wf, "@audio"):
            wf[nid]["inputs"]["audio"] = audio
    for nid in tagged(wf, "@save"):
        inp = wf[nid]["inputs"]
        if "filename_prefix" in inp:
            inp["filename_prefix"] = prefix
        for k in FPS_KEYS:
            if k in inp:
                inp[k] = fps
    return wf


def template_path(model, mode):
    return WORKFLOWS / MODELS[model]["workflows"][mode]
