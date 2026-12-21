# ai_video: AI B-roll from ComfyUI (LTX-2, Wan 2.2)

The GPU PC (RTX 4090 24 GB) runs ComfyUI. The Mac (or the PC) runs `ai_video.gen`, which sends each shot to ComfyUI,
downloads the clip, strips its audio and logs it. Code is stdlib only, so it needs just Python 3.10+ and ffmpeg.

| key | model | license | runs locally? |
|---|---|---|---|
| `ltx2` | LTX-2 (Lightricks), 24 fps, up to 10 s | LTX-2 Community License (check before paid ads) | yes |
| `wan22` | Wan 2.2 14B, 16 fps, up to 5 s | Apache-2.0 | yes (fp8) |
| `wan22_5b` | Wan 2.2 TI2V 5B, 24 fps, faster | Apache-2.0 | yes |
| later | Wan 2.7, Kling, Veo | paid API | no: API backends, not ComfyUI |

Wan 2.7 has no public weights (API only), so the newest Wan you can download is 2.2.

## 1. Set up the GPU PC (once)

1. Install ComfyUI (portable or Desktop) and update it to the latest version.
2. Start it on the LAN: `python main.py --listen 0.0.0.0 --port 8188`. In the Desktop app, set
   Settings > Server Config > Listen to `0.0.0.0`. Allow port 8188 in the Windows firewall for the **private
   network only**. Never forward it to the internet: ComfyUI has no login.
3. Workflow > Browse Templates > Video: open **LTX-2 text to video**, **LTX-2 image to video**,
   **Wan 2.2 14B text to video**, **Wan 2.2 14B image to video** (and the Wan 2.2 5B one if you want it).
   Let ComfyUI download the missing models. On 24 GB pick the fp8 or distilled versions.
4. Run each template once in ComfyUI by hand to make sure it works.

## 2. Tag the nodes and export (once per workflow)

Rename these node titles (right click > Title):

| title | node |
|---|---|
| `@prompt` | positive prompt text encoder |
| `@negative` | negative prompt text encoder (optional) |
| `@size` | the latent / image-to-video node with width, height, length |
| `@fps` | any node with `frame_rate` or `fps` (optional, may repeat) |
| `@seed` | sampler / RandomNoise node (Wan 2.2 14B: the first, high-noise sampler) |
| `@image` | LoadImage (image-to-video only) |
| `@save` | the Save Video node |

Then **Workflow > Export (API)** into `ad_motion/ai_video/workflows/` with the names from `models.json`:
`ltx2_t2v.json`, `ltx2_i2v.json`, `wan22_t2v.json`, `wan22_i2v.json`, `wan22_5b_ti2v.json`.
Check each one:

```
cd ad_motion
../.venv/bin/python -m ai_video.gen --check ltx2_t2v.json
../.venv/bin/python -m ai_video.gen --check ltx2_i2v.json --mode i2v
```

These JSON files are config: commit them.

## 3. Generate shots for a package

`<pkg>/ai_shots.json` (see `example_ai_shots.json`):

```json
{"shots": [
  {"id": "city_dawn", "model": "ltx2", "aspect": "9:16", "seconds": 5, "takes": 2,
   "prompt": "Slow aerial shot over a river city at dawn, warm golden light, soft haze, cinematic",
   "negative": "text, watermark, logo, blurry, distorted hands"},
  {"id": "car_desk", "model": "wan22", "image": "assets/ref/robot_car.jpg", "seconds": 5,
   "prompt": "The small robot car drives slowly forward across the wooden desk, camera tracks beside it"}
]}
```

- `image` set = image-to-video (animates our own photo); no `image` = text-to-video.
- `aspect`: `16:9`, `9:16` or `1:1`. Render each format separately if both are needed.
- `seed` is optional (it defaults to a fixed number per id, so takes can be reproduced). Take n uses seed+n-1.

```
cd ad_motion
echo "COMFY_URL=http://<pc-ip>:8188" >> ../.env      # once; .env is never committed
../.venv/bin/python -m ai_video.gen --ping
../.venv/bin/python -m ai_video.gen <pkg> --dry        # check the plan
../.venv/bin/python -m ai_video.gen <pkg>              # all shots
../.venv/bin/python -m ai_video.gen <pkg> --only city_dawn --takes 3 --force
```

Output: `<pkg>/assets/ai/<id>_t<n>.mp4`, always silent. Each clip is logged in `assets/ai/ai_log.json` and
`assets/SOURCES.txt` (model, license, seed, prompt). Clips are not committed to git.

## Rules (same as stock B-roll)

- Prompts in English. No Khmer, prices or logos inside AI clips: our renderer adds all text and the brand.
- Use clips as B-roll only: ads, mood shots and intros. Never use them for circuits, pins or code in lessons (real kit
  photos and Tinkercad instead). Never use them as "what happened" at a real event.
- Never generate a real, recognizable person (no names or celebrity look-alikes), and never fake our real staff
  or students.
- Look at every take: hands, faces, warped objects, fake text or logos. Keep the good take, delete the rest.

Tests: `cd ad_motion && ../.venv/bin/python ai_video/test_ai_video.py` (fake ComfyUI, no GPU needed).
