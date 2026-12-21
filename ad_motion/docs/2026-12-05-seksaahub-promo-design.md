# SeksaaHub: "Your tools don't work together" promo video (design)

## Intent
A Facebook promo video for decision-makers at NGOs, universities, schools and training centres who want one
system instead of separate LMS and learning tools. The goal is to get them to **Book a Demo**. The tone is credible and calm
(talk to us), not hype.

Source: https://seksaahub.com/ (headlines, four capabilities, proof stats). Claims are limited to what the site lists
No CRM: the CRM has moved to Upvia (user, 2026-12-05), so the video shows only the LMS and learning tools.

## Goals / non-goals / anti-goals
- Goal: in about 70s a director understands (1) the pain of five disconnected tools, (2) SeksaaHub = one platform with
  Teach / Assess / Track / Collaborate, plus AI that teaches with the teacher (not instead of them), (3) it's built for their kind of organisation, (4) book a demo.
- Non-goal: pricing and plan details (Free/PRO/PREMIUM), or explaining every feature.
- Anti-goal: a feature the site or user didn't confirm. A kid-oriented look (this is B2B, unlike Seksaa Tech kids ads).

## Constraints
- 4:5, 1080×1350, 30fps. Maly voice, best-of-3 per section, loudness-matched + mastered (same as Upvia v3).
- Khmer voice; on screen, English headlines with a Khmer subline, plus a dark caption bar with the Khmer voice text.
- In the voice, the brand is spelled "សិក្សាហាប់" so the TTS says it right; on screen it's "SEKSAAHUB".
- Logo from seksaahub.com (`logo-mark.webp`), with the palette sampled from it. Contacts on the end card: seksaahub.com ·
  info@seksaatech.com · +855 12 555 080.

## Approach
One sensible way: reuse the Upvia margin pipeline (Python/PIL scene renderer + Maly best-of-3 VO + mastering).
It's proven, already matches the VO workflow, and is fast to change. HTML or Canva were ruled out for the same reasons as before
(VO sync, Khmer shaping, a new toolchain). New package `ad_motion/seksaahub/` imports the shared primitives from
`margin/scenes.py` (background, header, caption bar, cards, phone, easing), with SeksaaHub colours and logo injected.

## Script

| # | Scene / visual | Khmer VO |
|---|---|---|
| 00 | Five app icons (Video Calls, Chat, Spreadsheets, Email, Files) scattered, notification badges pinging | វីដេអូនៅកន្លែងមួយ ឆាតនៅកន្លែងមួយ ពិន្ទុនៅក្នុង Excel អ៊ីមែល និងឯកសារ នៅកន្លែងផ្សេងទៀត។ |
| 01 | Headline "Your tools don't work together." Icons drift apart, red broken links between them | ឧបករណ៍របស់អ្នក មិនដំណើរការជាមួយគ្នាទេ។ ព័ត៌មានសិស្ស បែកខ្ញែកនៅគ្រប់កន្លែង។ |
| 02 | "SEKSAAHUB does." Icons fly in and lock into one SeksaaHub screen; "One platform. Four capabilities." 4 tiles | ប៉ុន្តែ សិក្សាហាប់ ធ្វើបាន។ វេទិកាតែមួយ ដែលមានសមត្ថភាពបួន។ |
| 03 | 1 · Teach (HERO: user says live video is the most important feature): full-width live class window: teacher tile, student grid, LIVE · HD · REC badges, then "Recorded, rewatch anytime" card; the longest capability scene | ទីមួយ Teach។ បង្រៀនផ្ទាល់ តាមវីដេអូកម្រិត HD នៅក្នុង សិក្សាហាប់ តែម្តង មិនចាំបាច់ប្រើកម្មវិធីផ្សេងទៀតទេ។ ថ្នាក់អាចថតទុក ឲ្យសិស្សមើលឡើងវិញបានគ្រប់ពេល។ |
| 04 | 2 · Assess: lesson file → AI sparkle → quiz questions appear, auto-graded ticks | ទីពីរ Assess។ AI បង្កើតសំណួរក្នុងពេលប៉ុន្មានវិនាទី ហើយដាក់ពិន្ទុឲ្យដោយស្វ័យប្រវត្តិ។ |
| 05 | 3 · Track: grade book rows + progress bars filling | ទីបី Track។ ដឹងថាសិស្សម្នាក់ៗ នៅត្រឹមណា តាមរយៈសៀវភៅពិន្ទុ និងផ្ទាំងវឌ្ឍនភាព។ |
| 06 | 4 · Collaborate: AI tutor chat bubbles "24/7" + push notification drops in | ទីបួន Collaborate។ គ្រូជំនួយ AI ជួយសិស្ស ម្ភៃបួនម៉ោង ហើយការជូនដំណឹង ធ្វើឲ្យគ្រប់គ្នាដឹងទាន់ពេល។ |
| 07 | Plus: "AI that teaches with you — not instead of you." Split screen: left "AI handles" (auto-grading, quiz drafts), right "You focus on" (teaching, your students); AI-tutor bubble gives a hint, not the answer | បូករួមទាំង AI ដែលបង្រៀនជាមួយអ្នក មិនមែនជំនួសអ្នកទេ។ AI ជួយដាក់ពិន្ទុ និងរៀបចំសំណួរ ឲ្យគ្រូមានពេលផ្តោតលើការបង្រៀន ហើយគ្រូជំនួយ AI ណែនាំសិស្សឲ្យគិតម្តងមួយជំហាន ដោយមិនប្រាប់ចម្លើយ។ |
| 08 | "Built for you": NGO · University · School · Training Center tiles; chips "ខ្មែរ + English", "iOS + Android" | សម្រាប់អង្គការ NGO សាកលវិទ្យាល័យ សាលារៀន និងមជ្ឈមណ្ឌលបណ្តុះបណ្តាល ជាភាសាខ្មែរ និងអង់គ្លេស។ |
| 09 | Proof counters: 500+ students · 50+ educators · 10+ partner orgs | សិស្សជាងប្រាំរយនាក់ និងអ្នកអប់រំជាងហាសិបនាក់ កំពុងប្រើប្រាស់រួចហើយ។ |
| 10 | End card: logo, "Book a Demo" button pulsing, contacts | កក់ការបង្ហាញផលិតផល ជាមួយ សិក្សាហាប់ ថ្ងៃនេះ។ |

## Calls I made (correct any)
- Length about 70s: a promo is shorter than the explainer.
- Product screens are simple mock UIs in SeksaaHub colours, not real screenshots (none provided).
- No music, same as the Upvia videos.
- Output: `ad_motion/SeksaaHub_Promo_4x5_KH.mp4`, copied to `/Users/sareuon/Documents/Videos/seksaahub/`.
- A Facebook post caption in Khmer + English, aimed at Book a Demo.

## Revision 2 (user): the opening names their stack (Zoom, Google Meet, Telegram, Excel, Google Drive, generic icons only), asks 'hard to track & set up, right?', then 'why not one solution?' → SEKSAAHUB does.
