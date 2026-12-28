# Lesson 7: Conditional Statements (if / else)

**Video Type:** Educational Motion Graphics / Programming Explainer  
**Target Audience:** Beginner (Age 12+)  
**Language:** Khmer Voice-over  
**Duration:** 7:45  
**Resolution:** 1920 × 1080 (16:9)  
**Frame Rate:** 30 FPS  
**Visual Style:** Modern, colorful, clean educational motion graphics

---

## Scene 1 — Opening & Review

**Timeline:** 00:00–00:45 | **Duration:** 45 seconds

| Time        | Visual / Animation                                                                                | Voice-over                                                                           | On-screen Text             |
| ----------- | ------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------ | -------------------------- |
| 00:00–00:05 | JavaScript logo appears with animated symbols.                                                    | សួស្តីម្តងទៀតអ្នកទាំងអស់គ្នា!                                                        | LESSON 7                   |
| 00:05–00:17 | Display Arithmetic, Comparison and Logical operator symbols.                                      | វីដេអូមុន យើងបានរៀនអំពី Operators ដែលប្រើសម្រាប់គណនា ប្រៀបធៀប និងផ្សំលក្ខខណ្ឌ។       | Previous Lesson: Operators |
| 00:17–00:32 | A character stands at a fork in the road. One path has a green check mark, the other a red cross. | ថ្ងៃនេះ យើងនឹងយកចំណេះដឹងទាំងនោះ មកប្រើដើម្បីឱ្យ JavaScript អាចធ្វើការសម្រេចចិត្តបាន។ | CONDITIONAL STATEMENTS     |
| 00:32–00:45 | Show `if`, `else` appearing in a code editor. Add a brain animation.                              | នេះហើយគឺជា Conditional Statements ឬ If និង Else។ តោះមករៀនទាំងអស់គ្នា!                | if / else                  |

## Scene 2 — What Is a Conditional Statement?

**Timeline:** 00:45–01:45 | **Duration:** 1 minute

| Time        | Visual / Animation                                                                          | Voice-over                                                                                                                                             | On-screen Text                                                   |
| ----------- | ------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------ | ---------------------------------------------------------------- |
| 00:45–01:00 | Show a character looking outside at rainy weather and picking up an umbrella.               | នៅក្នុងជីវិតប្រចាំថ្ងៃ យើងតែងតែធ្វើការសម្រេចចិត្ត ដោយផ្អែកលើស្ថានភាព ឬលក្ខខណ្ឌណាមួយ។                                                                   | Everyday Decisions                                               |
| 01:00–01:20 | Three small scenarios appear: rain → umbrella, hot weather → water, exam score → pass/fail. | ឧទាហរណ៍ បើភ្លៀង យើងយកឆ័ត្រ។ បើអាកាសធាតុក្តៅ យើងផឹកទឹក។ ហើយបើយើងទទួលបានពិន្ទុចាប់ពីហាសិបឡើងទៅ យើងប្រឡងជាប់។                                             | IF Rain → Umbrella / IF Hot → Drink Water / IF Score ≥ 50 → Pass |
| 01:20–01:45 | Show a road splitting into two paths. A condition box directs the character to either path. | Conditional Statement ធ្វើឱ្យ JavaScript អាចសម្រេចចិត្តតាមរបៀបដូចគ្នា។ បើលក្ខខណ្ឌជា True វានឹងដំណើរការកូដមួយ។ បើមិនដូច្នោះទេ វាអាចដំណើរការកូដផ្សេងទៀត។ | TRUE → Execute Code A / FALSE → Execute Code B                   |

## Scene 3 — If Statement

**Timeline:** 01:45–03:00 | **Duration:** 1 minute 15 seconds

| Time        | Visual / Animation                                                                     | Voice-over                                                                                                                                        | On-screen Text                 |
| ----------- | -------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------ |
| 01:45–02:00 | Display the `if` keyword. A code block appears underneath.                             | យើងចាប់ផ្តើមពី If Statement។ វាជាទម្រង់ Conditional Statement សាមញ្ញបំផុត ដែលប្រើដើម្បីដំណើរការកូដ នៅពេលលក្ខខណ្ឌត្រឹមត្រូវ។                       | IF Statement                   |
| 02:00–02:20 | Reveal the syntax line by line. Highlight condition and curly braces.                  | ទម្រង់របស់វាគឺ យើងសរសេរ If បន្ទាប់មកដាក់លក្ខខណ្ឌនៅក្នុងវង់ក្រចក ហើយដាក់កូដដែលចង់ដំណើរការនៅក្នុងសញ្ញាវង់ក្រចកដែក។                                  | `if (condition) { ... }`       |
| 02:20–02:40 | Show `age = 20`. A green TRUE indicator appears, then the message is displayed.        | ឧទាហរណ៍ យើងមានអាយុស្មើនឹងម្ភៃឆ្នាំ។ JavaScript ពិនិត្យថា អាយុធំជាង ឬស្មើដប់ប្រាំបីឬអត់។ ព្រោះលក្ខខណ្ឌនេះជា True ដូច្នេះកូដនៅក្នុង If នឹងដំណើរការ។ | `20 >= 18` → TRUE              |
| 02:40–03:00 | Change age to 15. The condition turns red and the code block fades out without output. | ប៉ុន្តែបើយើងប្តូរអាយុទៅដប់ប្រាំឆ្នាំវិញ លក្ខខណ្ឌនឹងក្លាយជា False។ ដូច្នេះ JavaScript នឹងរំលងកូដនៅក្នុង If ហើយមិនបង្ហាញលទ្ធផលអ្វីទេ។               | `15 >= 18` → FALSE / No Output |

**Code displayed:**

```javascript
let age = 20;

if (age >= 18) {
  console.log("អ្នកពេញវ័យហើយ!");
}
```

**False condition example:**

```javascript
let age = 15;

if (age >= 18) {
  console.log("អ្នកពេញវ័យហើយ!");
}
```

## Scene 4 — If / Else Statement

**Timeline:** 03:00–04:15 | **Duration:** 1 minute 15 seconds

| Time        | Visual / Animation                                                                              | Voice-over                                                                                                                          | On-screen Text           |
| ----------- | ----------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------- | ------------------------ |
| 03:00–03:15 | Return to the forked road. Add a second path for the FALSE condition.                           | ពេលខ្លះ យើងមិនចង់ឱ្យ JavaScript ឈប់ត្រឹមតែមិនធ្វើអ្វីទេ។ យើងចង់ឱ្យវាមានជម្រើសទីពីរ នៅពេលលក្ខខណ្ឌមិនត្រឹមត្រូវ។                      | IF / ELSE                |
| 03:15–03:35 | Show the `if / else` syntax. Highlight the two code blocks in different colors.                 | ដើម្បីធ្វើបែបនេះ យើងប្រើ Else។ If ប្រើសម្រាប់ពេលលក្ខខណ្ឌជា True ហើយ Else ប្រើសម្រាប់ពេលលក្ខខណ្ឌជា False។                            | TRUE → if / FALSE → else |
| 03:35–03:55 | Display the age example with age 15. Highlight the false condition and activate the else block. | ឧទាហរណ៍ បើយើងមានអាយុដប់ប្រាំឆ្នាំ លក្ខខណ្ឌអាយុធំជាង ឬស្មើដប់ប្រាំបី គឺជា False។ ដូច្នេះ JavaScript នឹងរំលង If ហើយដំណើរការ Else វិញ។ | Age = 15 / Execute ELSE  |
| 03:55–04:15 | Show the two possible outputs on separate paths.                                                | ដូចនេះ If និង Else អនុញ្ញាតឱ្យ JavaScript ជ្រើសរើសដំណើរការកូដតែមួយ ក្នុងចំណោមជម្រើសទាំងពីរ។                                         | Two Possible Paths       |

**Code displayed:**

```javascript
let age = 15;

if (age >= 18) {
  console.log("អ្នកពេញវ័យហើយ!");
} else {
  console.log("អ្នកមិនទាន់ពេញវ័យទេ។");
}
```

## Scene 5 — If / Else If / Else

**Timeline:** 04:15–05:30 | **Duration:** 1 minute 15 seconds

| Time        | Visual / Animation                                                                    | Voice-over                                                                                                                                                                   | On-screen Text                    |
| ----------- | ------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------- |
| 04:15–04:30 | Show a road splitting into multiple paths, each with a different label.               | ចុះបើយើងមានលក្ខខណ្ឌច្រើនជាងពីរ? យើងអាចប្រើ Else If ដើម្បីបន្ថែមលក្ខខណ្ឌផ្សេងៗបាន។                                                                                            | IF / ELSE IF / ELSE               |
| 04:30–04:45 | Reveal the syntax structure. Each condition appears in sequence.                      | យើងអាចដាក់ If ជាលក្ខខណ្ឌដំបូង បន្ទាប់មកដាក់ Else If សម្រាប់លក្ខខណ្ឌបន្ទាប់ៗ ហើយចុងក្រោយប្រើ Else សម្រាប់ករណីដែលគ្មានលក្ខខណ្ឌណាមួយត្រឹមត្រូវ។                                 | Multiple Conditions               |
| 04:45–05:10 | Display a grade scale from A to D and Fail. Highlight the score 75.                   | ឧទាហរណ៍ យើងប្រើពិន្ទុដើម្បីកំណត់កម្រិតនៃលទ្ធផលប្រឡង។ ពិន្ទុចាប់ពីកៅសិបឡើងទៅបានថ្នាក់ A ចាប់ពីប៉ែតសិបបានថ្នាក់ B ចាប់ពីចិតសិបបានថ្នាក់ C និងចាប់ពីហាសិបបានថ្នាក់ D។           | A ≥ 90 / B ≥ 80 / C ≥ 70 / D ≥ 50 |
| 05:10–05:30 | Highlight conditions from top to bottom. Stop at `score >= 70`, then display Grade C. | បើពិន្ទុស្មើចិតសិបប្រាំ JavaScript នឹងពិនិត្យលក្ខខណ្ឌពីលើចុះក្រោម។ វានឹងរំលងលក្ខខណ្ឌដែលជា False រហូតដល់ជួបលក្ខខណ្ឌ True គឺពិន្ទុធំជាង ឬស្មើចិតសិប។ ដូច្នេះ លទ្ធផលគឺថ្នាក់ C។ | Score: 75 → Grade C               |

**Code displayed:**

```javascript
let score = 75;

if (score >= 90) {
  console.log("ថ្នាក់ A — ល្អប្រសើរ!");
} else if (score >= 80) {
  console.log("ថ្នាក់ B — ល្អ!");
} else if (score >= 70) {
  console.log("ថ្នាក់ C — មធ្យម");
} else if (score >= 50) {
  console.log("ថ្នាក់ D — ត្រូវការខំប្រឹងបន្ថែម");
} else {
  console.log("ធ្លាក់ — សូមព្យាយាមម្ដងទៀត");
}
```

## Scene 6 — Using Logical Operators in Conditions

**Timeline:** 05:30–06:15 | **Duration:** 45 seconds

| Time        | Visual / Animation                                                                           | Voice-over                                                                                                                                                   | On-screen Text              |
| ----------- | -------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------ | --------------------------- | -------------------------------------------------------------------------------------------------- | ------------------------------- |
| 05:30–05:40 | Show `&&` and `                                                                              |                                                                                                                                                              | ` entering an if condition. | យើងក៏អាចប្រើ Logical Operators នៅក្នុង If Condition ដើម្បីពិនិត្យលក្ខខណ្ឌច្រើនក្នុងពេលតែមួយបានដែរ។ | Logical Operators in Conditions |
| 05:40–05:58 | Show two requirements for entering an event: age 18+ and a valid ticket. Both must be green. | ដំបូង គឺ AND។ ឧទាហរណ៍ ដើម្បីចូលរួមកម្មវិធីមួយ យើងត្រូវមានអាយុចាប់ពីដប់ប្រាំបីឆ្នាំឡើងទៅ ហើយត្រូវមានសំបុត្រផងដែរ។ លក្ខខណ្ឌទាំងពីរត្រូវតែជា True ទើបអាចចូលបាន។ | `age >= 18 && hasTicket`    |
| 05:58–06:15 | Show weekend and holiday cards. Either one activates the result.                             | ចំណែក OR វិញ យើងប្រើនៅពេលមានលក្ខខណ្ឌយ៉ាងហោចណាស់មួយត្រឹមត្រូវ។ ឧទាហរណ៍ បើថ្ងៃនេះជាចុងសប្ដាហ៍ ឬជាថ្ងៃបុណ្យ នោះវាជាថ្ងៃឈប់សម្រាក។                               | `isWeekend                  |                                                                                                    | isHoliday`                      |

**AND example:**

```javascript
let age = 20;
let hasTicket = true;

if (age >= 18 && hasTicket) {
  console.log("ចូលបានទេ!");
} else {
  console.log("ចូលមិនបានទេ។");
}
```

**OR example:**

```javascript
let isWeekend = false;
let isHoliday = true;

if (isWeekend || isHoliday) {
  console.log("ថ្ងៃឈប់សម្រាក!");
} else {
  console.log("ថ្ងៃធ្វើការ។");
}
```

## Scene 7 — Real-Life Example: Login Checker

**Timeline:** 06:15–07:00 | **Duration:** 45 seconds

| Time        | Visual / Animation                                                                                        | Voice-over                                                                                                                                           | On-screen Text                                  |
| ----------- | --------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------- |
| 06:15–06:25 | Display a simple login form with username and password fields.                                            | ឥឡូវនេះ យើងមកមើលឧទាហរណ៍មួយដែលប្រើ If, Else If និង Logical Operators ជាមួយគ្នា គឺប្រព័ន្ធពិនិត្យ Login។                                               | Login Checker                                   |
| 06:25–06:40 | Show the code and highlight the username and password conditions.                                         | ក្នុងឧទាហរណ៍នេះ យើងកំណត់ Username ជា Dara និង Password ជា 1234។ បើ Username និង Password ត្រឹមត្រូវទាំងពីរ ប្រព័ន្ធនឹងបង្ហាញសារថា Login បានជោគជ័យ។   | Username: Dara / Password: 1234                 |
| 06:40–07:00 | Show successful login with a green check. Then briefly show incorrect password and unknown user messages. | ប៉ុន្តែបើ Username ត្រឹមត្រូវ តែ Password ខុស ប្រព័ន្ធនឹងបង្ហាញថា Password មិនត្រឹមត្រូវ។ ហើយបើរកមិនឃើញ Username នោះ វានឹងបង្ហាញថា User នេះមិនមានទេ។ | Login Success / Wrong Password / User Not Found |

**Code displayed:**

```javascript
let username = "Dara";
let password = "1234";

if (username === "Dara" && password === "1234") {
  console.log("Login បានជោគជ័យ! សូមស្វាគមន៍, Dara!");
} else if (username === "Dara" && password !== "1234") {
  console.log("Password មិនត្រឹមត្រូវ!");
} else {
  console.log("រកមិនឃើញ User នេះទេ។");
}
```

## Scene 8 — Recap & Closing

**Timeline:** 07:00–07:45 | **Duration:** 45 seconds

| Time        | Visual / Animation                                              | Voice-over                                                                                                       | On-screen Text             |
| ----------- | --------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------- | -------------------------- | -------------------------------------------------------------- | -------- | --- | --- |
| 07:00–07:15 | Show a summary card. The four concepts appear one by one.       | សរុបមក ថ្ងៃនេះយើងបានរៀនអំពី Conditional Statements។ If ប្រើសម្រាប់ដំណើរការកូដពេលលក្ខខណ្ឌជា True។                 | IF                         |
| 07:15–07:25 | Display two paths for if/else, then multiple paths for else if. | If និង Else ប្រើសម្រាប់ជ្រើសរើសរវាងពីរជម្រើស។ ចំណែក Else If អាចបន្ថែមលក្ខខណ្ឌច្រើនបាន។                           | IF / ELSE / ELSE IF        |
| 07:25–07:35 | Show `&&` and `                                                 |                                                                                                                  | ` joining condition cards. | យើងក៏អាចប្រើ AND និង OR ដើម្បីផ្សំលក្ខខណ្ឌច្រើនជាមួយគ្នាផងដែរ។ | `&&` / ` |     | `   |
| 07:35–07:45 | Display next lesson title and JavaScript logo.                  | ឥឡូវនេះ កូដរបស់យើងអាចធ្វើការសម្រេចចិត្តបានហើយ! វីដេអូបន្ទាប់ យើងនឹងរៀនអំពី Switch Statement។ ជួបគ្នាវីដេអូក្រោយ! | NEXT: SWITCH STATEMENT     |

**Final code displayed:**

```javascript
let score = 85;

if (score >= 90) {
  console.log("ថ្នាក់ A");
} else if (score >= 80) {
  console.log("ថ្នាក់ B");
} else {
  console.log("ត្រូវការខំប្រឹងបន្ថែម");
}
```

---

# Production Notes

## 1. Visual Style

- Use a modern JavaScript code editor interface.
- Use a consistent color for each condition state:
  - Green: True
  - Red: False
  - Yellow: Condition being evaluated
- Use road/fork animations to explain decision-making.
- Use simple real-life scenarios to make abstract concepts easier to understand.
- Keep code and on-screen text large enough for mobile viewing.

## 2. Voice-over

- Use a friendly and energetic Khmer voice.
- Maintain a natural speaking pace.
- Pronounce English programming terms clearly.
- Pause briefly when showing code outputs.
- Avoid reading every line of code aloud; explain the important logic instead.

## 3. Animation & Editing

- Reveal code line by line.
- Highlight each condition while the voice-over explains it.
- Animate the decision flow from condition to the correct code block.
- Show the actual console output after each example.
- Keep transitions smooth and consistent.
- Avoid showing too many code lines simultaneously.

## 4. Technical Accuracy Notes

- An `if` block executes only when its condition evaluates to a truthy value.
- An `else` block executes when the preceding `if` condition is falsy.
- In an `if / else if / else` chain, JavaScript executes the first matching branch and skips the remaining branches.
- `&&` requires both conditions to be truthy for the combined condition to be truthy.
- `||` requires at least one condition to be truthy.
- The login example is for learning conditional logic only. Real applications must validate credentials securely on a server and must never store real passwords in frontend JavaScript.
- The grade example checks conditions from highest to lowest, so the order is important.
