# ai_video: AI B-roll and lip-synced presenters

`yarn ai:gen <pkg>` reads `<pkg>/ai_shots.json` and sends each shot to the backend of its model:
the **4090 PC** (ComfyUI: free and private) or **fal.ai** (paid cloud). Clips come back silent into
`<pkg>/assets/ai/`, because our Khmer VO is the only voice and our renderer adds all text.

| model | where | what | price (Dec 2026) |
|---|---|---|---|
| `ltx2` | 4090 | LTX-2, text/image to video, ≤10 s | free |
| `wan22` / `wan22_5b` | 4090 | Wan 2.2 14B / 5B, ≤5 s | free |
| `ltxv2b` | local GPU | LTXV 2B 0.9.8 distilled: fast drafts, text/image to video, ≤10 s (fits 12 GB) | free |
| `wan22_s2v` | 4090 | **lip-sync**: photo + VO line → talking video (long lines are split at pauses) | free |
| `kling3` | fal | Kling 3.0 Pro, text/image to video, 3–15 s | $0.112/s |
| `wan27` | fal | Wan 2.7, text/image to video, 2–15 s | $0.10 (720p) / $0.15 (1080p) /s |
| `ltx25` | fal | LTX-2.5 Pro, 6/8/10 s | $0.12 / $0.17 /s |
| `ltx25_fast` | fal | LTX-2.5 Fast: cheaper/faster tier, 6–20 s | $0.09 (720p) / $0.13 (1080p) /s |
| `h3_lipsync` | fal | **lip-sync** MiniMax H3: photo + VO line (5 s – 15 min) | $0.08 (768P) / $0.16 (1080P) /s, ×1.2 over 15 s |
| `kling_avatar` | fal | **lip-sync** Kling AI Avatar v2 Pro | price not published to us: needs `--yes` |

Commands (from the project root):

```
yarn ai:gen <pkg> --dry          # plan: where each take runs, its length, its cost; nothing is generated
yarn ai:gen <pkg>                # run; stops first if the estimate is over AI_BUDGET_USD (default $5)
yarn ai:gen <pkg> --only host_intro --takes 2 --force
yarn ai:gen <pkg> --model ltx2   # draft every shot free on the 4090, then re-run the best ones on fal
yarn ai:gen <pkg> --yes          # allow spending over the budget / unknown price
yarn ai:probe kling3             # the live input fields of a fal model (no key needed)
yarn ai:ping                     # is the 4090 ComfyUI reachable?
yarn ai:check wan22_s2v.json --mode s2v
```

## Shot list `<pkg>/ai_shots.json`

See `example_ai_shots.json`.

```json
{"vo": "voices/dara/potentiometer/vo",
 "shots": [
  {"id": "host_intro", "model": "h3_lipsync", "image": "assets/host.png", "line": "00"},
  {"id": "radio_knob", "model": "kling3", "line": "01", "aspect": "16:9", "takes": 2,
   "prompt": "Close-up of a hand turning the volume knob of an old radio, warm light"}
 ]}
```

- `line`: a VO line id. A **lip-sync** model speaks exactly that line, and the clip is as long as the line. A
  **B-roll** model uses the line's length (capped at the model maximum; `--dry` says when a line needs more shots).
- `vo`: the VO folder, found by itself when there is exactly one `voices/*/<pkg>/vo`.
- `audio`: any wav in the package instead of `line`.
- `image`: image-to-video (B-roll) or the presenter photo (lip-sync, required).
- `seconds` (no `line`), `aspect` (`16:9`, `9:16`, `1:1`), `resolution` (fal), `takes`, `seed`, `negative`.
- Prompts in English. Lip-sync prompts are optional.

Output: `<id>_t<n>.mp4` (silent). Lip-sync shots also get `<id>_t<n>_preview.mp4` with the VO, so you can check the
mouth by eye. Everything is logged in `assets/ai/ai_log.json` and `assets/SOURCES.txt`. Clips are not in git.

## fal.ai setup (once, by you)

1. Create the account and an API key at fal.ai and add credit. Claude never handles the login or payment.
2. Put the key in the project `.env`: `FAL_KEY=...`. Optionally set `AI_BUDGET_USD=5`.
3. `yarn ai:gen <pkg> --dry`, then run.

Privacy settings on every call: `X-Fal-Store-IO: 0` (fal keeps no request history), outputs expire from fal's
CDN after 1 hour, and our uploaded photo/audio are deleted after the job. fal still passes the input to the
model maker (Kuaishou, Alibaba, MiniMax, Lightricks). **Generic content only on fal**: no student photos,
private faces, or client/unreleased screens. Those go to the 4090 only.

## 4090 PC setup (ComfyUI, once)

1. Install ComfyUI, update it, and start it with `--listen 0.0.0.0 --port 8188`. Allow port 8188 on the **private
   network only**. ComfyUI has no login, so never expose it to the internet. On the Mac, set
   `COMFY_URL=http://<pc-ip>:8188` in `.env`.
2. Workflow > Browse Templates > Video: open **LTX-2** (t2v, i2v), **Wan 2.2 14B** (t2v, i2v) and **Wan 2.2 S2V**
   (speech-to-video). Let ComfyUI download the models (fp8 on 24 GB) and run each once by hand.
3. Rename these node titles (right click > Title):

| title | node |
|---|---|
| `@prompt` / `@negative` | positive / negative prompt text encoders |
| `@size` | the latent / image-to-video node (width, height, length) |
| `@fps` | any node with `frame_rate` / `fps` (optional) |
| `@seed` | sampler / noise node (Wan 14B: the first sampler) |
| `@image` | LoadImage (i2v and s2v) |
| `@audio` | LoadAudio (s2v) |
| `@save` | Save Video |

4. Use **Workflow > Export (API)** to save each into `ad_motion/ai_video/workflows/` as `ltx2_t2v.json`,
   `ltx2_i2v.json`, `wan22_t2v.json`, `wan22_i2v.json`, `wan22_5b_t2v.json`, `wan22_5b_i2v.json` and `wan22_s2v.json`. Check each with
   `yarn ai:check <file> --mode t2v|i2v|s2v`, then commit them.

On the PC itself, `SETUP=light yarn install` is enough (ai_video needs only Python and ffmpeg).

## Rules

- B-roll is for ads, mood shots and intros. Never use it in place of real circuits, pins or code, or as "what
  happened" at a real event.
- **Presenters (lip-sync)**: use an invented face (an AI-made portrait) or a person who has agreed in writing.
  Never a real person without consent: the same rule as for voices.
- No Khmer text, logos or prices inside clips.
- Look at every take: hands, faces, mouth sync on the preview, warped objects, fake text or logos.

Tests: `yarn test:ai` (fake ComfyUI and fake fal servers; no GPU, no key, no cost).

## Linux PC (RTX 3060 12 GB, 2026-12-21)
ComfyUI is the `aiv-comfy` service of `labs97/ai-video` (models on `/media/mylabs/Data/ai-video/models`). Installed:
`wan22_5b` (about 35 min per 5 s clip) and `ltxv2b` (`checkpoints/ltxv-2b-0.9.8-distilled.safetensors` +
`text_encoders/t5xxl_fp8_e4m3fn_scaled.safetensors`, 8 steps, cfg 1). LTXV license: LTXV Open Weights License 0.X
(free for organizations under $10M/yr revenue). Not installed here: `ltx2`, `wan22`, `wan22_s2v` (too big for 12 GB).
