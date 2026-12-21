# Upvia — "What is Margin?" motion video (design)

## Intent
Facebook video posted by the founder of Upvia for SME owners in Cambodia. It teaches the
three margins an owner can actually use (**Gross, Contribution, Net**), says which business
question each one answers, and ends with: try Upvia, because it tracks your sales and costs and shows these margins.

Source content: `/Users/sareuon/Documents/Videos/what_is_margin.jpg` (used only for content; nothing is cropped from it).

## Goals / non-goals / anti-goals
- Goal: by the end, an owner knows what each margin means and when to check it, from one coffee-shop example.
- Goal: under 2 minutes (target ~95–110s), sound-on Khmer VO with Khmer captions so it still works muted.
- Non-goal: EBITDA and CLTV margins (left out on purpose).
- Anti-goal: an Upvia screen that shows a feature Upvia doesn't have. The mock shows only sales, costs and the 3 margins.
- Anti-goal: textbook-feeling definitions. Every margin is tied to a decision the owner makes.

## Constraints
- 4:5, 1080×1350, 30fps, H.264 + AAC.
- Look matches `Upvia_Just_Click_4x5_KH_voice_hype.mp4`: cream background with soft green/blue/coral glows,
  Upvia logo top-left, step dots top-right (1-2-3), English headline + Khmer subline,
  phone mockup in the center, dark-green caption bar with the Khmer VO text at the bottom.
- VO: Maly voice, generated as ONE take (`gen_vo_full.py maly`) then `split_vo.py`; never per-line.

## Approaches (picked: A)
- **A. New Python/PIL scene renderer in `ad_motion/` (picked).** Reuses the font, easing, caption bar and VO pipeline;
  scene timing comes from each VO clip. Animations that take more code (count-ups, bars) are written by hand.
- B. HTML/CSS animation recorded to MP4: smoother charts, but a new toolchain and more VO-sync and Khmer-rendering risk.
- C. Canva: the user can edit it, but VO/caption sync is manual and the house style is hard to match.

## The running example (coffee shop, one month)
| Line | $ | Margin |
|---|---|---|
| Sales (revenue) | 5,000 | |
| − Cost of goods (beans, milk, cups) | 1,750 | |
| = Gross profit | 3,250 | **Gross 65%** |
| − Other variable costs (delivery-app commission, packaging) | 500 | |
| = Contribution | 2,750 | **Contribution 55%** |
| − Fixed costs + interest + tax (rent, salaries, utilities) | 2,500 | |
| = Net profit | 250 | **Net 5%** |

Visual through-line: a single $5,000 bar that gets cut down scene by scene: 65% → 55% → 5%.

## Script (Khmer VO; captions show digits, VO spells numbers out in words for the TTS)

| # | Scene / visual | VO |
|---|---|---|
| 00 | Hook: cash register ringing, then empty wallet | ខែនេះលក់ដាច់ណាស់ ប៉ុន្តែហេតុអ្វីបានជា លុយនៅសល់តិចម្ល៉េះ? |
| 01 | "What is a Margin?" formula builds: Profit ÷ Revenue = % | ចម្លើយ គឺនៅក្នុង Margin។ Margin គឺជាភាគរយនៃចំណូល ដែលអ្នកពិតជាទុកបាន។ |
| 02 | Coffee shop card, $5,000 bar appears | ឧទាហរណ៍ ហាងកាហ្វេមួយ លក់បានប្រាំពាន់ដុល្លារ ក្នុងមួយខែ។ |
| 03 | Step 1 · Gross Margin: −$1,750 slice, counts up to 65% | ទីមួយ Gross Margin។ ដកថ្លៃគ្រាប់កាហ្វេ ទឹកដោះគោ និងកែវ មួយពាន់ប្រាំពីររយហាសិបដុល្លារ នៅសល់ ហុកសិបប្រាំភាគរយ។ |
| 04 | KPI tag: "Are my prices right?" | វាប្រាប់អ្នកថា តម្លៃលក់ គ្របដណ្តប់ថ្លៃដើមទំនិញឬទេ។ បើវាធ្លាក់ចុះ ត្រូវពិនិត្យថ្លៃដើម ឬតម្លៃលក់ឡើងវិញ។ |
| 05 | Step 2 · Contribution Margin: −$500 slice, 55% | ទីពីរ Contribution Margin។ ដកថ្លៃអថេរផ្សេងទៀត ដូចជាកម្រៃ App ដឹកជញ្ជូន និងថ្លៃវេចខ្ចប់ នៅសល់ ហាសិបប្រាំភាគរយ។ |
| 06 | KPI tag: "Is each sale / promo worth it?" | វាប្រាប់ថា ការលក់នីមួយៗ ពិតជាចំណេញឬអត់ ដូច្នេះត្រូវមើលវា មុនពេលធ្វើប្រូម៉ូសិន ឬបញ្ចុះតម្លៃ។ |
| 07 | Step 3 · Net Margin: −$2,500 slice, bar shrinks to 5% | ទីបី Net Margin។ ដកថ្លៃជួលហាង ប្រាក់ខែបុគ្គលិក ទឹកភ្លើង ការប្រាក់ និងពន្ធ នៅសល់តែពីររយហាសិបដុល្លារ គឺត្រឹមតែប្រាំភាគរយប៉ុណ្ណោះ។ |
| 08 | KPI tag: "Is my business healthy?" | នេះហើយ ជាសុខភាពពិតនៃអាជីវកម្មរបស់អ្នក។ |
| 09 | Recap: 3 cards side by side, each with its question | ដូច្នេះ ត្រូវតាមដានទាំងបី៖ Gross សម្រាប់តម្លៃលក់ Contribution សម្រាប់ការលក់នីមួយៗ និង Net សម្រាប់អាជីវកម្មទាំងមូល។ |
| 10 | Phone mockup: Upvia screen with Sales, Costs, 3 margin bars | ជាមួយ Upvia អ្នកកត់ត្រាការលក់ និងចំណាយ ហើយមើលឃើញ Margin ទាំងបី នៅកន្លែងតែមួយ។ |
| 11 | End card: Upvia logo + "Try Upvia today" | សាកល្បងប្រើ Upvia ថ្ងៃនេះ។ |

## Calls I made (correct any)
- Narrator is the Maly voice (not the founder's voice). The founder angle goes in the FB post caption, which I'll draft too.
- Margin names stay in English on screen and in the VO, as SMEs see them in apps and reports. Khmer explains them.
- Upvia logo: cropped from a full-res frame of the *Just Click* video unless you give me the logo file.
- No background music unless you have a track you used before.
- Output: `ad_motion/Upvia_Margin_4x5_KH.mp4` plus copy in `/Users/sareuon/Documents/Videos/upvia-aida/`.

## Left to the builder
Exact animation timings (driven by VO clip lengths), icon drawing, glow placement, and the count-up and bar easing.

## Revision 2 (2026-12-05, user request)
- All six margins. Waterfall: Sales 5,000 → −COGS 1,750 → Gross 3,250 (65%) → −variable 500 → Contribution 2,750 (55%)
  → −rent/salaries/utilities 2,200 → EBITDA 550 (11%) → −depreciation 100 → Operating 450 (9%) → −interest+tax 200 → Net 250 (5%).
  CLTV (separate, per customer): lifetime spend $300, CAC $30 → 90%. Upvia shows all six (confirmed by user).
- Voice: best-of-3 takes per section, picked by closest pitch/range/pace to the opening; confident-presenter style hint, cfg 2.5;
  per-line loudness match + compression + presence EQ. (Chained continuation was tried and rejected: flattened and drifted louder.)
