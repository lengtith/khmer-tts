# Make a Khmer lesson video with Claude Code and Google Colab

This project turns a lesson text into a finished video with a Khmer voice, in 16:9 (lesson) and 9:16 (Facebook).
You do not need a GPU in your computer:

| Step | Where | Who does it |
|---|---|---|
| 1. Write the script and the scenes | Your PC | Claude Code, you approve |
| 2. Record the voice | Google Colab (free GPU) | You run the notebook |
| 3. Render the videos | Your PC | Claude Code |

Working example: [`ad_motion/html_tags`](ad_motion/html_tags) (HTML lesson 2, 1:45 long).

## Set up your PC (once)

These steps are for Windows, in PowerShell. For Mac and Linux, see [below](#mac-and-linux).

**1. Install the tools.** Close PowerShell and open it again afterwards.

```powershell
winget install Git.Git
winget install Python.Python.3.11
winget install Gyan.FFmpeg
```

Also install [Claude Code](https://code.claude.com/docs).

**2. Get the project and the Python packages.**

```powershell
git clone https://github.com/lengtith/khmer-tts.git
cd khmer-tts
py -3.11 -m venv .venv
.venv\Scripts\python -m pip install pillow==13.0.0 numpy==2.4.6 soundfile==0.14.0 matplotlib==3.11.2
```

These four packages are enough to review and render a lesson like `html_tags`. You do not need `yarn install` for this: it
installs everything (voice model, browser recording, AI video) and is a very large download.

**3. Get FriBiDi.** Without it, Khmer vowels and subscripts are drawn in the wrong place.

```powershell
$t = "$HOME\khmer-tools\fribidi"
New-Item -ItemType Directory -Force $t | Out-Null
curl.exe -L -o "$t\fribidi.zip" https://conda.anaconda.org/conda-forge/win-64/fribidi-1.0.18-hfd05255_0.conda
(Get-FileHash "$t\fribidi.zip").Hash -eq "beb4dad871f0e1fcfb088698ec08898bca9f4b0b385053aafafe4eee352654b5"
tar.exe -xf "$t\fribidi.zip" -C $t
tar.exe -xf (Get-Item "$t\pkg-*.tar.zst").FullName -C $t
```

The hash line must print `True`. If it prints `False`, delete the file and do not use it.

**4. Run this in every new PowerShell window**, before you start Claude Code or render:

```powershell
$env:PATH = "$HOME\khmer-tools\fribidi\Library\bin;$env:PATH"
$env:PYTHONUTF8 = "1"
```

**5. Test it.**

```powershell
cd ad_motion
..\.venv\Scripts\python lab\review.py html_tags
```

The last line must be `RESULT: PASS`. This can take a few minutes.

### Mac and Linux

Install Python 3.11, ffmpeg and FriBiDi (`brew install fribidi`, or `sudo apt install libfribidi0`). Then use
`.venv/bin/python` in place of `.venv\Scripts\python`, and `VERTICAL=1 command` in place of `$env:VERTICAL`. Skip steps 3
and 4.

## Make a video

Use one short name for your lesson everywhere, for example `html_headings`. This is the **package** name, and its folder is
`ad_motion/html_headings`.

### Step 1. Script and scenes (Claude Code)

Put your lesson text in `temp/`, for example `temp/lesson_3.md`. Git ignores this folder. Start `claude` in the project
folder and ask:

> Read temp/lesson_3.md and write the script for a new lesson package called html_headings. Use html_tags as the example:
> Maly voice, tutorial style, motion style 1 clean, 16:9 and 9:16. Show me the script and wait for my approval.

Claude reads the project rules in [`CLAUDE.md`](CLAUDE.md) by itself. Check the Khmer text carefully, then say:

> I approve the script. Build the scenes and run the review.

Go on only when the review says `RESULT: PASS`. Look at the pictures in `ad_motion/html_headings/out/sheet/` yourself too.

What the script looks like (`script.json`):

| Field | Meaning |
|---|---|
| `id` | Line number: `00`, `01`, `02`… |
| `chunk` | Lines with the same number are recorded together. At most 400 characters per chunk. |
| `vo` | What the voice says. Khmer letters only, no `៖`. |
| `scene` | The scene shown during this line |
| `screen`, `keywords` | What is shown on screen. English is fine here. |

Write English words the way they sound in Khmer, for example HTML = `អេចធីអឹមអិល`, Tag = `ថេក`. More are in `CLAUDE.md`.

> **If you change a word in `script.json` later, tell Claude.** The scenes are timed to the exact words, so the render can
> fail if only the script changes.

### Step 2. Push to GitHub

Colab records the script that is on GitHub, not the one on your PC.

```powershell
git add ad_motion/html_headings
git commit -m "Add HTML lesson 3: headings"
git push
```

You need write access to this repo. If you use your own fork, change `URL` in cell 2 of the notebook to your repo.

### Step 3. Record the voice (Google Colab)

Open the notebook:
**https://colab.research.google.com/github/lengtith/khmer-tts/blob/main/colab/khmer_vo.ipynb**

1. Choose **Runtime > Change runtime type > T4 GPU**.
2. Run **cell 1** and allow Google Drive.
3. Run **cell 2**. It downloads the project and the packages.
4. In **cell 3**, set `PACKAGE` = `html_headings`, `VOICE` = `maly`, `STYLE` = `tutorial`. Leave `NAME` and `ONLY` empty.
5. Run cell 3 with `TAKES` = `1` as a quick test, then listen in **cell 4**.
6. If a word sounds wrong, change its spelling in the script, push, and run cell 2 again.
7. When it sounds right, run cell 3 with `TAKES` = `6`, then run cell 4 and read the report.

Every run is saved in Google Drive, in `My Drive/khmer-tts/vo_runs/`.

**Read the report before you go on:**

| Report says | What to do |
|---|---|
| `all lines say their whole text` | Good. Still listen to every line. |
| `MISSING WORDS` | Listen to that line. If words are missing, record its chunk again. |
| `STILL OFF` | The tone is different in that chunk. Listen, and record it again if you hear it. |
| `NOT RECORDED` | Record that chunk again. |

To record one chunk again, put its number in `ONLY` (for example `2`) and **change `SEED`**. With the same seed you get the
same result.

### Step 4. Copy the voice to your PC

In Google Drive, open `khmer-tts/vo_runs/html_headings__maly__html_headings/` and download the newest folder. Copy:

- its `vo` folder to `ad_motion/voices/maly/html_headings/vo`
- the files in its `out` folder to `ad_motion/html_headings/out`

If a `vo` folder is already there, rename it to `vo_v1` first.

### Step 5. Render (Claude Code)

> I copied the voice into ad_motion/voices/maly/html_headings/vo. Check that every line is complete, then render both videos
> and check them.

Or run it yourself, in `ad_motion`:

```powershell
$env:VERTICAL = "0"; ..\.venv\Scripts\python html_headings\render_html_headings.py   # 16:9
$env:VERTICAL = "1"; ..\.venv\Scripts\python html_headings\render_html_headings.py   # 9:16
```

The videos are saved in `Documents\Videos\seksaahub\Video_Tutorials\`. The folder stays empty until a video is finished.
On a 14-core laptop without a graphics card, both videos of a 1:45 lesson took about 15 minutes together.

**Watch the whole video with sound before you post it.** Automatic checks cannot judge Khmer pronunciation.

## Problems and fixes

| Problem | Fix |
|---|---|
| Khmer letters are in the wrong place, or `Raqm is not available` | FriBiDi is not found. Run step 4 of the setup in this window. |
| `UnicodeDecodeError` or `charmap` error | Run `$env:PYTHONUTF8 = "1"`. |
| `ModuleNotFoundError` | You are not using `.venv`, or this package needs more. Install the version listed in `requirements.txt`. |
| Colab: `No GPU` | Choose T4 GPU (step 3.1) and run cell 1 again. |
| Colab clones an old repo, or shows old cells | You have an old copy of the notebook. Close it and use the link above. |
| Colab records the old script | Push first, then run cell 2 again. |
| Colab: `GH_TOKEN` message | Normal for a public repo. For a private repo, follow the notes at the top of the notebook. |
| End of one line is heard at the start of the next | The recording was cut in the wrong place. Ask Claude to move the cut. No new recording is needed. |
| `yarn install` fails | Run `yarn setup` to see the real error. The usual cause is that Python 3.11 is missing. |

## Rules

- Record only after the script is approved and the review says `RESULT: PASS`.
- Never commit voice recordings, videos, `.env` or tokens. A GitHub token goes only in Colab **Secrets**, never in a cell.
- Never clone a real person's voice without their consent.
