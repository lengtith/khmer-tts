# Video Motion Script — Lesson 8: Switch Statement

**Estimated duration:** 8:00 minutes  
**Scenes:** 9  
**Language:** Khmer  
**Format:** Educational motion graphics

## Production overview

This lesson introduces JavaScript `switch` statements, explains their syntax and behavior, compares them with `if/else`, and demonstrates practical examples.

## Scene timeline

| Time | Scene | Main visual |
|---|---|---|
| 00:00–00:45 | Opening & Review | Title animation and `if / else` recap |
| 00:45–01:45 | Problem with Too Many If/Else | Long conditional chain |
| 01:45–03:00 | Switch Statement Syntax | Progressive syntax reveal |
| 03:00–04:15 | Rewriting If/Else with Switch | Side-by-side code comparison |
| 04:15–05:15 | What Happens Without Break? | Fall-through animation |
| 05:15–06:00 | Combining Cases | Grouped cases |
| 06:00–06:45 | Switch vs If/Else | Comparison cards |
| 06:45–07:20 | Real-Life Example: Menu Selector | Application menu |
| 07:20–08:00 | Recap & Closing | Summary and next-lesson preview |

---

## Scene 1 — Opening & Review (00:00–00:45)

**Visual direction**

- **00:00–00:05:** Fade in a colorful programming-themed background. Add subtle moving code symbols.
- **00:05–00:12:** Animate the title **“Switch Statement”** with a scale-up and slight bounce.
- **00:12–00:20:** Reveal **“Lesson 8”** underneath the title.
- **00:20–00:35:** Display simple `if / else` code blocks. Animate a decision path to remind learners of the previous lesson.
- **00:35–00:45:** Transition from the `if / else` blocks to the new **Switch Statement** title.

**Voice-over (Khmer)**

សួស្តី អ្នកទាំងអស់គ្នា!

វីដេអូមុន យើងបានរៀនពី if / else — របៀបឱ្យ JavaScript ធ្វើការសម្រេចចិត្ត។

ថ្ងៃនេះ យើងនឹងរៀន Switch Statement — វិធីមួយទៀតដើម្បីធ្វើ Conditional ដែលកាន់តែស្អាត និងងាយអានជាង if / else if / else ។

---

## Scene 2 — The Problem with Too Many If/Else (00:45–01:45)

**Visual direction**

- **00:45–00:55:** Show a weekday calendar or a row of weekday labels. Introduce the idea of checking the current day.
- **00:55–01:15:** Reveal the `if / else if` code progressively, one condition at a time.
- **01:15–01:30:** Extend the code vertically as more conditions appear. Use a subtle clutter effect to communicate that the code is getting long.
- **01:30–01:45:** Hold on the complete code, then highlight the long chain and transition to a cleaner Switch layout.

**On-screen code**

```javascript
let day = "Monday";

if (day === "Monday") {
  console.log("ថ្ងៃចន្ទ — ចាប់ផ្តើមសប្ដាហ៍!");
} else if (day === "Tuesday") {
  console.log("ថ្ងៃអង្គារ");
} else if (day === "Wednesday") {
  console.log("ថ្ងៃពុធ — កណ្ដាលសប្ដាហ៍!");
} else if (day === "Thursday") {
  console.log("ថ្ងៃព្រហស្បតិ៍");
} else if (day === "Friday") {
  console.log("ថ្ងៃសុក្រ — ជិតដល់វិស្សមកាលហើយ!");
} else {
  console.log("ថ្ងៃឈប់សម្រាក!");
}
```

**Voice-over (Khmer)**

ស្រមៃថា យើងចង់ពិនិត្យថ្ងៃក្នុងសប្ដាហ៍ ហើយបង្ហាញសារខុសៗគ្នាសម្រាប់ម្ដាច់ថ្ងៃ។

Code នេះដំណើរការបានធម្មតា ប៉ុន្តែ មើលទៅវែង និងពិបាកអាន!

Switch Statement ជួយឱ្យ Code នេះ ស្អាត និងងាយយល់ជាងច្រើន។

---

## Scene 3 — Switch Statement Syntax (01:45–03:00)

**Visual direction**

- **01:45–01:55:** Clear the previous code and introduce the heading **“Switch Statement Syntax”**.
- **01:55–02:20:** Build the syntax line by line. Reveal `switch`, then each `case`, then `break`, and finally `default`.
- **02:20–02:35:** Highlight each keyword individually as it is explained.
- **02:35–03:00:** Show a simple visual guide: `case` = compare, `break` = stop, `default` = fallback.

**On-screen code**

```javascript
switch (តម្លៃ) {
  case តម្លៃ១:
    // Code run ពេល តម្លៃ === តម្លៃ១
    break;
  case តម្លៃ២:
    // Code run ពេល តម្លៃ === តម្លៃ២
    break;
  default:
    // Code run ពេលគ្មាន case ណាដូច
}
```

**Voice-over (Khmer)**

ទម្រង់ (Syntax) នៃ Switch Statement មើលទៅដូចនេះ៖

មាន ៣ ពាក្យគន្លឹះ (keyword) ត្រូវចាំ៖

case — ប្រៀបធៀបតម្លៃ។

break — បញ្ឈប់ switch បន្ទាប់ពី case ត្រឹមត្រូវ run។

default — ដូចជា else — run ពេលគ្មាន case ណាដូច។

---

## Scene 4 — Rewriting If/Else with Switch (03:00–04:15)

**Visual direction**

- **03:00–03:15:** Show the weekday `if / else if` example on the left. Keep the right side empty for the new version.
- **03:15–03:30:** Reveal the Switch version on the right. Use a morph or wipe transition to suggest the code has been rewritten.
- **03:30–03:55:** Animate the value `"Wednesday"` moving through the cases from top to bottom. Briefly highlight each checked case until the match is found.
- **03:55–04:15:** Highlight `case "Wednesday"` and show the corresponding console output.

**On-screen code**

```javascript
let day = "Wednesday";

switch (day) {
  case "Monday":
    console.log("ថ្ងៃចន្ទ — ចាប់ផ្តើមសប្ដាហ៍!");
    break;
  case "Tuesday":
    console.log("ថ្ងៃអង្គារ");
    break;
  case "Wednesday":
    console.log("ថ្ងៃពុធ — កណ្ដាលសប្ដាហ៍!");
    break;
  case "Thursday":
    console.log("ថ្ងៃព្រហស្បតិ៍");
    break;
  case "Friday":
    console.log("ថ្ងៃសុក្រ — ជិតដល់វិស្សមកាលហើយ!");
    break;
  default:
    console.log("ថ្ងៃឈប់សម្រាក! 😊");
}

// day = "Wednesday" → បង្ហាញ: ថ្ងៃពុធ — កណ្ដាលសប្ដាហ៍!
```

**Voice-over (Khmer)**

ឥឡូវតោះសរសេរ Code ថ្ងៃក្នុងសប្ដាហ៍ម្ដងទៀត ប៉ុន្តែប្រើ Switch ជំនួស!

JavaScript ប្រៀបធៀប day ជាមួយ case នីមួយៗ ពីលើចុះក្រោម រហូតដល់វារកឃើញ case ដែលដូច ហើយ run Code នោះ។

---

## Scene 5 — What Happens Without Break? (04:15–05:15)

**Visual direction**

- **04:15–04:25:** Display a warning symbol and the heading **“What happens without break?”**.
- **04:25–04:40:** Show the Switch code with the `break` statements missing after Monday and Tuesday. Mark the missing statements with warning indicators.
- **04:40–04:55:** Start execution at Monday. Animate a glowing path continuing down through Tuesday and Wednesday, like water flowing through open gates.
- **04:55–05:05:** Show all three console outputs. Mark the extra Tuesday and Wednesday outputs as unintended.
- **05:05–05:15:** Add `break` to the relevant cases and show execution stopping after Monday.

**On-screen code**

```javascript
let day = "Monday";

switch (day) {
  case "Monday":
    console.log("ថ្ងៃចន្ទ");
  // ⚠️ ភ្លេចដាក់ break!
  case "Tuesday":
    console.log("ថ្ងៃអង្គារ");
  // ⚠️ ភ្លេចដាក់ break!
  case "Wednesday":
    console.log("ថ្ងៃពុធ");
    break;
}

// បង្ហាញ:
// ថ្ងៃចន្ទ
// ថ្ងៃអង្គារ   ← ❌ មិនចង់បានបង្ហាញ
// ថ្ងៃពុធ     ← ❌ មិនចង់បានបង្ហាញ
```

**Voice-over (Khmer)**

ចំណុចសំខាន់ — break ត្រូវតែដាក់!

បើយើងភ្លេចដាក់ break JavaScript នឹង "ហូរ" ចុះក្រោម ហើយ run case ទាំងអស់ដែលនៅខាងក្រោម ទោះបី case ទាំងនោះ មិនដូច ក៏ដោយ!

JavaScript run ថ្ងៃចន្ទ ហើយ "ហូរ" ចុះក្រោម ព្រោះគ្មាន break — ហើយ run case ទាំងបីទៀត!

ច្បាប់ — ដាក់ break នៅចុង case នីមួយៗ តែងតែ!

---

## Scene 6 — Combining Cases (05:15–06:00)

**Visual direction**

- **05:15–05:25:** Introduce the idea that multiple cases can share one code block.
- **05:25–05:40:** Reveal Monday through Friday as stacked labels. Draw a bracket or connector linking them to one shared output.
- **05:40–05:50:** Reveal Saturday and Sunday as a second group linked to a different output.
- **05:50–06:00:** Highlight Saturday as the selected value and show the weekend message.

**On-screen code**

```javascript
let day = "Saturday";

switch (day) {
  case "Monday":
  case "Tuesday":
  case "Wednesday":
  case "Thursday":
  case "Friday":
    console.log("ថ្ងៃធ្វើការ — ខំប្រឹងរៀន! 📚");
    break;
  case "Saturday":
  case "Sunday":
    console.log("ថ្ងៃឈប់សម្រាក — សម្រាក! 😊");
    break;
  default:
    console.log("ថ្ងៃមិនស្គាល់");
}

// day = "Saturday" → បង្ហាញ: ថ្ងៃឈប់សម្រាក — សម្រាក!
```

**Voice-over (Khmer)**

ពេលខ្លះ case ច្រើនអាចចែករំលែក Code តែមួយ។ យើងអាច stack (ជង់) case ជាមួយគ្នាបាន!

ពេល case ច្រើនមាន Code ដូចគ្នា យើង stack ពួកវា ដើម្បីជៀសវាងការសរសេរ Code ដដែលៗ។

---

## Scene 7 — Switch vs If/Else: When to Use Which? (06:00–06:45)

**Visual direction**

- **06:00–06:10:** Show the heading **“Switch vs If/Else”**.
- **06:10–06:30:** Reveal a two-column comparison table. Animate each row into view.
- **06:30–06:45:** Highlight the suitable use case on each side: matching one value against several cases for Switch, and complex logical conditions for `if/else`.

**On-screen comparison**

| ប្រើ switch ពេល... | ប្រើ if/else ពេល... |
|---|---|
| ប្រៀបធៀបតម្លៃ ១ Variable ជាមួយ case ច្រើន | លក្ខខណ្ឌខុសៗគ្នា (`>`, `<`, `&&`, `||`) |
| case ច្រើនជាង ៤ ឬ ៥ | case តិច (២ ឬ ៣ ប៉ុណ្ណោះ) |
| ចង់ Code មើលទៅស្អាត | ត្រូវការ Logical Operators |

**On-screen code**

```javascript
// ✅ ល្អប្រើ switch — ប្រៀបធៀប value តែមួយ
switch (userRole) { ... }

// ✅ ល្អប្រើ if/else — លក្ខខណ្ឌស្មុគស្មាញ
if (age >= 18 && hasID) { ... }
```

**Voice-over (Khmer)**

ប្រើ Switch ឬ if / else? — នេះជាសំណួរដែលអ្នករៀន Programming ច្រើនសួរ។

---

## Scene 8 — Real-Life Example: Menu Selector (06:45–07:20)

**Visual direction**

- **06:45–06:55:** Show a clean application menu with four options: Home, Account, Settings, and Exit.
- **06:55–07:10:** Highlight option 2. Transition to the code and animate the matching case being selected.
- **07:10–07:20:** Show the console output **“👤 ព័ត៌មានគណនី”** and return briefly to the menu.

**On-screen code**

```javascript
let menuChoice = 2;

switch (menuChoice) {
  case 1:
    console.log("🏠 ទំព័រដើម");
    break;
  case 2:
    console.log("👤 ព័ត៌មានគណនី");
    break;
  case 3:
    console.log("⚙️ ការកំណត់");
    break;
  case 4:
    console.log("🚪 ចាកចេញ");
    break;
  default:
    console.log("❌ ជម្រើសមិនត្រឹមត្រូវ");
}

// menuChoice = 2 → បង្ហាញ: 👤 ព័ត៌មានគណនី
```

**Voice-over (Khmer)**

តោះមើលឧទាហរណ៍ Menu Selector ដូចដែលប្រើក្នុង App ពិតៗ!

Switch ធ្វើឱ្យ Menu Selector Code ស្អាត ងាយអាន និងងាយបន្ថែម case ថ្មី!

---

## Scene 9 — Recap & Closing (07:20–08:00)

**Visual direction**

- **07:20–07:35:** Show a summary card. Reveal each key point one by one, using a small icon or keyword highlight.
- **07:35–07:50:** Transition to the final season example. Highlight the matching case and show its console output.
- **07:50–08:00:** Show **“Next Lesson: Loops”** with a looping arrow animation. Finish with a friendly fade-out.

**On-screen recap**

1. `switch` ប្រៀបធៀបតម្លៃ Variable ជាមួយ `case` នីមួយៗ។
2. `break` បញ្ឈប់ switch មិនឱ្យ "ហូរ" ចុះក្រោម។
3. `default` ដូចជា `else` — run ពេលគ្មាន case ណាដូច។
4. Stack case ច្រើនជាមួយគ្នា ពេល Code ដូចគ្នា។
5. ប្រើ `switch` ពេល case ច្រើន — ប្រើ `if/else` ពេលលក្ខខណ្ឌស្មុគ។

**Final on-screen code**

```javascript
let season = "រដូវវស្សា";

switch (season) {
  case "រដូវក្ដៅ":
    console.log("ក្ដៅ! ផឹកទឹកច្រើន 🥤");
    break;
  case "រដូវវស្សា":
    console.log("ភ្លៀង! យកឆ័ត្រ ☂️");
    break;
  case "រដូវរងា":
    console.log("ត្រជាក់! ពាក់អាវវែង 🧥");
    break;
  default:
    console.log("រដូវមិនស្គាល់");
}

// បង្ហាញ: ភ្លៀង! យកឆ័ត្រ ☂️
```

**Voice-over (Khmer)**

សរុបមក ថ្ងៃនេះយើងបានរៀន៖

switch ប្រៀបធៀបតម្លៃ Variable ជាមួយ case នីមួយៗ។

break បញ្ឈប់ switch មិនឱ្យ "ហូរ" ចុះក្រោម។

default ដូចជា else — run ពេលគ្មាន case ណាដូច។

Stack case ច្រើនជាមួយគ្នា ពេល Code ដូចគ្នា។

ប្រើ switch ពេល case ច្រើន — ប្រើ if/else ពេលលក្ខខណ្ឌស្មុគ។

ឥឡូវ អ្នកចេះប្រើ Switch Statement ដើម្បីសរសេរ Conditional Code ដ៏ស្អាត និងមានលំដាប់!

ត្រៀមខ្លួនរួចហើយឬនៅ?

នៅវីដេអូបន្ទាប់ យើងនឹងរៀនពី Loops — របៀបឱ្យ JavaScript ធ្វើការដដែលៗ ដោយស្វ័យប្រវត្តិ។

ជួបគ្នាវីដេអូក្រោយ!

---

## Production notes

- Keep the code font large enough to read on mobile screens.
- Highlight only the line or keyword currently being explained.
- Synchronize code reveals and console outputs with the Khmer narration.
- Use consistent colors for `switch`, `case`, `break`, and `default` throughout the lesson.
- Keep transitions simple so they do not distract from the programming concepts.
- Preserve the original lesson's examples and teaching order.
