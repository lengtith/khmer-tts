# iInvited Web + Sync ad, and motion style 7 `sync` (design, 2026-12-21)

## Intent
iInvited was mobile-only for event owners, and paying meant in-app purchase (App Store / Google Play).
Now event owners also have a **web version**. The ad announces it to young Cambodian couples / event hosts
(Gen Z first) and makes iInvited feel like high tech made in Cambodia.

Four messages, in order:
1. Before: phone only, pay through the store's in-app purchase.
2. Now: iInvited on the web for event owners.
3. Pay with ABA KHQR; slim, simple UI, no training needed - anyone in Gen Z can start.
4. Edit on the web and the phone updates in real time (and the other way round): high tech from Cambodia.

Success: a viewer gets "it's on the web now, I pay with KHQR, it's easy, and it syncs live" without sound
(on-screen Khmer titles carry the beats) and wants to try it.

## Decided by the user
- 9:16 only, ~40 s. Facebook.
- Voice: `jukeleang_ref` (locked template; never pitch-shift; audio via `vo_style.master.studio_mix`).
- New motion style 7 `sync`, unlike styles 1-6: the "two-screen" world - laptop + phone together, every edit
  visibly flows between them.
- Approach A: REAL screens (web app in a browser + phone app), recorded by the e-invitation session with its
  QA accounts, placed into laptop + phone drawn in code.

## Approaches considered
- **A. Real screens in drawn devices (picked).** Real product, distinct look, reuses our render engine.
  Cost: two recordings must be made at the same time on the same event and lined up.
- B. A + a 3-4 s generic AI lifestyle opener (fal.ai). Warmer hook, but costs money and adds a non-product shot. Not picked.
- C. Fully code-drawn UI. Fastest, but breaks the real-screens rule and makes "no training" unconvincing. Rejected.

## Goals / non-goals / anti-goals
- Goals: show the real web app, the real KHQR payment step, and a real live-sync moment on camera.
- Non-goals: 16:9 cut, subtitles bar, music (user adds music on their side, as in past iInvited ads - confirm in script review).
- Anti-goals (fail even if it renders):
  - faked sync (screens edited together in post to look live);
  - prices or amounts on screen (dev prices are not production - blur);
  - test data on screen: "Tour Test Wedding", blank designs, English demo rows, DEV hosts/links;
  - promising something not released (web app / KHQR / live sync must be live or have a date);
  - mocking Apple/Google: the IAP beat says "before, you paid through the app store", nothing negative about stores;
  - fade-in from black (frame 0 = first shot, fully visible).

## Facts to confirm with e-invitation (before the script is final)
1. Event-owner web version: released? URL to show (production host, not DEV)?
2. ABA KHQR payment on web: live? What does the owner see (QR sheet, success screen)?
3. Real-time sync: which edits sync live (text, photo, guest list?), no refresh needed, typical delay?
4. IAP: phone payments still go through IAP (so the "before" beat is accurate today)?
5. Feature names in the Khmer UI to use in titles.
Answers from e-invitation (2026-12-21, checked origin/main + origin/sprint):
1. Web version NOT released: only on `sprint` (PR #447, merged 2026-12-21). No prod URL yet; will be app.iinvited.io
   after sprint -> main + deploy (owner decides the date).
   USER 2026-12-21: web goes live this evening. The end card shows only **iinvited.io** (it links to the login),
   never the app. subdomain, plus App Store / Google Play badges. Web screens are recorded on localhost:3000
   (dev) -> the address bar / any localhost text must be hidden or blurred.
2. ABA KHQR NOT live, not even in dev: ABA generate-qr refuses the merchant (403 code 21) since 2026-12-13; the owner
   is talking to ABA. The sheet says "Payment is temporarily unavailable". Nothing to record; never fake it.
3. Live sync IS released (prod since 2026-12-09): WebSocket per open invitation, design edits (text, styles,
   position, photos, layers, pages) reach the other editor in ~1 s, no refresh; last edit wins. Guests/budget are
   not live-synced. The new desktop web editor (OwnerStudioPage, sprint) is NOT verified to join the sync.
   Phone<->phone and partner console<->phone sync are released and recordable.
4. The store app keeps Apple/Google IAP; KHQR is web-only. Apple rule: the store app never mentions or links to the
   web version or its prices, and the ad must NOT say "pay less on the web".
5. These screens are English-only in the code; the Khmer names in the script are ours, not on-screen text.
Recordings: none yet. w2 impossible; s1 web-editor sync unproven; w1/p1 doable in dev after the user OKs starting
dev servers (blur localhost, sandbox prices, QA account names).

## Style 7 `sync` (new theme `ad_motion/sync/sync_theme.py`)
- Canvas 1080x1920. Soft light background in the iInvited pink family (pale blush -> white gradient,
  very faint dot grid), not cream (style 2), not dark (1/3/4/6).
- Two devices drawn in code, flat-modern with a thin rim and soft shadow: laptop (browser frame with the real
  web recording inside) and phone (real phone recording inside). Layouts: side by side (laptop top, phone
  bottom-right overlapping), laptop alone, phone alone; devices glide between layouts (no hard cuts in beats 2-4).
- Signature effect: the **sync link** - a thin line/arc between the devices; when an edit happens on one screen a
  light pulse travels along it and lands on the other screen at the moment the change appears there, with a small
  ring highlight on the changed element in both screens.
- Typography: big Khmer titles (2 lines max) in the top area, keywords in iInvited pink; small "Web" / "Mobile"
  tags on the devices. Safe area clear of FB bars.
- Motion: smooth ease-in-out glides and gentle scale; no bounce/squash (2), no grain/letterbox (3).
- Logo via `R.OVERLAY` only (never in a scene).
- KHQR: show the real KHQR sheet from the recording; amount blurred.

## Beat sheet (~40 s, timing follows the VO)
| t | beat | screen |
|---|------|--------|
| 0-6 s | hook + "before": phone only, store pay sheet (amount blurred), slightly greyed | phone alone |
| 6-14 s | "now on the web": laptop slides in, web app dashboard | laptop + phone |
| 14-24 s | simple UI + KHQR: quick real edit flow on web, KHQR sheet, success | laptop close-up |
| 24-35 s | live sync: edit on web -> pulse -> phone updates; then phone edit -> laptop | side by side |
| 35-40 s | end card: iInvited logo, iinvited.io, App Store / Google Play badges only (no phone/Telegram, user 2026-12-21) | both devices |

## Footage request (to e-invitation, when online)
- Use the project's QA accounts (partner console + app test accounts); no new accounts, no passwords.
- Real-looking event (not test placeholders), Khmer content.
- w1: web dashboard + one simple edit flow (1920x1080 browser, 60 s).
- w2: KHQR payment on web up to the success screen (sandbox/QA; amount may show - we blur).
- s1: SIMULTANEOUS recording, same event: web (browser) + phone (simulator or device) on one clock, edits on web
  then on phone, 3-4 edits, 60 s; give the start offset between the two files.
- p1: phone "before" shot: the IAP pay sheet (amount blurred).

## Package and workflow
- Package `ad_motion/iinvited_web/`: `script.json` (Khmer VO, jukeleang_ref), `web_scenes.py`, `render_web.py`,
  `iinvited_web_vo.py`, `test_iinvited_web.py`; footage in `assets/rec/` (via `git add -f`/manifest, not stock).
- Workflow (CLAUDE.md): script.json first -> user accepts -> `lab/review.py iinvited_web` PASS -> VO
  (`VOICE=jukeleang_ref`, read vo_report.txt) -> render 9:16 -> check first frame + sync timing.
- Output `~/Documents/Videos/iInvited/ads/iInvited_Web_Sync_9x16_KH.mp4`.
- Brand spoken អាយអ៊ីនវ៉ៃធីត, app = កម្មវិធី, KHQR spoken as on screen in the script review (to settle with user).

## Left to the builder
- Device drawing details, pulse look, exact glide paths, title sizes.
- Exact cut points inside the recordings (pick the cleanest edits).
