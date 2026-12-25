# Lesson 6: Operators

**Video Type:** Educational Motion Graphics / Programming Explainer  
**Target Audience:** Beginner (Age 12+)  
**Language:** Khmer Voice-over  
**Duration:** 9:15  
**Resolution:** 1920 × 1080 (16:9)  
**Frame Rate:** 30 FPS  
**Visual Style:** Modern, colorful, clean educational motion graphics

---

## Scene 1 — Opening & Review

**Timeline:** 00:00–00:45 | **Duration:** 45 seconds

| Time        | Visual / Animation                                                                     | Voice-over                                                                                                  | On-screen Text              |
| ----------- | -------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------- | --------------------------- |
| 00:00–00:05 | JavaScript logo appears with colorful animated symbols: `+`, `-`, `*`, `/`.            | សួស្តីម្តងទៀតអ្នកទាំងអស់គ្នា!                                                                               | LESSON 6                    |
| 00:05–00:17 | Display five data type cards: String, Number, Boolean, Null, Undefined.                | វីដេអូមុន យើងបានរៀនអំពី Data Types ដូចជា String, Number, Boolean, Null និង Undefined។                       | Previous Lesson: Data Types |
| 00:17–00:32 | Calculator appears. Mathematical symbols fly toward the screen and arrange themselves. | ថ្ងៃនេះ យើងនឹងរៀនអំពី Operators ដែលជាសញ្ញាពិសេស ប្រើសម្រាប់គណនា ប្រៀបធៀប និងផ្សំលក្ខខណ្ឌនៅក្នុង JavaScript។ | OPERATORS                   |
| 00:32–00:45 | Calculator buttons animate. Transition into a code editor.                             | Operators ជួយឱ្យ JavaScript ធ្វើការជាមួយទិន្នន័យបានច្រើនបែប ដូចជាការប្រើម៉ាស៊ីនគិតលេខអ៊ីចឹង។ តោះចាប់ផ្ដើម!  | Let's Get Started!          |

## Scene 2 — What Is an Operator?

**Timeline:** 00:45–01:30 | **Duration:** 45 seconds

| Time        | Visual / Animation                                                                 | Voice-over                                                                                                             | On-screen Text                    |
| ----------- | ---------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------- | --------------------------------- |
| 00:45–01:00 | A calculator displays `10 + 5`. Highlight the plus symbol.                         | តើ Operator ជាអ្វី? Operator គឺជាសញ្ញា ឬពាក្យ ដែលប្រាប់ JavaScript ឱ្យធ្វើសកម្មភាពណាមួយជាមួយតម្លៃ ឬ Variable។          | What is an Operator?              |
| 01:00–01:15 | Show `let result = 10 + 5;`. Highlight each number and the plus symbol separately. | ឧទាហរណ៍ ក្នុងកូដនេះ លេខដប់ និងលេខប្រាំ គឺជាតម្លៃ។ ចំណែកសញ្ញាបូក គឺជា Operator ដែលប្រាប់ JavaScript ឱ្យបូកតម្លៃទាំងពីរ។ | Value + Operator + Value          |
| 01:15–01:30 | Three colorful cards appear one by one.                                            | នៅក្នុងមេរៀននេះ យើងនឹងស្គាល់ Operators សំខាន់ៗបីប្រភេទ គឺ Arithmetic, Comparison និង Logical Operators។                | Arithmetic / Comparison / Logical |

**Code displayed:**

```javascript
let result = 10 + 5;
```

## Scene 3 — Arithmetic Operators

**Timeline:** 01:30–03:15 | **Duration:** 1 minute 45 seconds

| Time        | Visual / Animation                                                                               | Voice-over                                                                                                                             | On-screen Text                                                     |
| ----------- | ------------------------------------------------------------------------------------------------ | -------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------ |
| 01:30–01:45 | Mathematical symbols appear with simple motion graphics.                                         | ប្រភេទទីមួយ គឺ Arithmetic Operators។ វាជា Operators ដែលយើងប្រើសម្រាប់ធ្វើការគណនាលេខ។                                                   | Arithmetic Operators                                               |
| 01:45–02:10 | Show a table. Reveal each operator and its example one by one.                                   | យើងមានសញ្ញាបូក សញ្ញាដក សញ្ញាគុណ សញ្ញាចែក និងសញ្ញាភាគសំណល់។ សញ្ញានីមួយៗមានតួនាទីខុសៗគ្នា។                                               | `+` Add · `-` Subtract · `*` Multiply · `/` Divide · `%` Remainder |
| 02:10–02:35 | Code editor types the two variables and each `console.log` line. Output appears beside the code. | យើងមើលឧទាហរណ៍។ យើងកំណត់ Variable a ស្មើនឹងដប់ និង Variable b ស្មើនឹងបី។ បន្ទាប់មក យើងប្រើ Operators ដើម្បីគណនាតម្លៃទាំងពីរ។            | Arithmetic in JavaScript                                           |
| 02:35–02:55 | Highlight the `%` symbol. Animate 10 objects divided into groups of 3, leaving one object.       | ចំណែកសញ្ញាភាគសំណល់ ដែលហៅថា Modulus ប្រហែលជាថ្មីសម្រាប់យើង។ វាបង្ហាញសំណល់ដែលនៅសល់ បន្ទាប់ពីការចែក។                                      | Modulus `%` = Remainder                                            |
| 02:55–03:15 | Show 10 divided by 3, then highlight the remaining 1. Follow with an even-number example.        | ឧទាហរណ៍ ដប់ចែកនឹងបី បានបីដង ហើយនៅសល់មួយ។ ដូច្នេះ ដប់ Modulus បី ស្មើនឹងមួយ។ យើងក៏អាចប្រើវាដើម្បីពិនិត្យថា លេខមួយជាលេខគូ ឬលេខសេសបានដែរ។ | `10 % 3 = 1` / `8 % 2 = 0`                                         |

**Code displayed:**

```javascript
let a = 10;
let b = 3;

console.log(a + b); // 13
console.log(a - b); // 7
console.log(a * b); // 30
console.log(a / b); // 3.333...
console.log(a % b); // 1
```

**Practical example:**

```javascript
let number = 8;

console.log(number % 2); // 0 → លេខគូ
```

## Scene 4 — Shorthand Operators

**Timeline:** 03:15–04:15 | **Duration:** 1 minute

| Time        | Visual / Animation                                                                         | Voice-over                                                                                               | On-screen Text                       |
| ----------- | ------------------------------------------------------------------------------------------ | -------------------------------------------------------------------------------------------------------- | ------------------------------------ |
| 03:15–03:30 | Code editor displays a longer assignment. The same code transforms into a shorter version. | បន្ទាប់មក យើងមកស្គាល់ Shorthand Operators។ វាជាវិធីសរសេរកូដឱ្យខ្លី និងងាយស្រួលជាងមុន។                    | Shorthand Operators                  |
| 03:30–03:45 | Side-by-side comparison of `score = score + 10` and `score += 10`.                         | ឧទាហរណ៍ ជំនួសឱ្យការសរសេរ Score ស្មើនឹង Score បូកដប់ យើងអាចសរសេរជា Score បូកស្មើដប់បាន។ លទ្ធផលគឺដូចគ្នា។  | `score = score + 10` → `score += 10` |
| 03:45–04:00 | Display `+=`, `-=`, `*=`, `/=`, `%=`. Each operator highlights as its meaning appears.     | យើងក៏មានសញ្ញាផ្សេងទៀត ដូចជា ដកស្មើ គុណស្មើ ចែកស្មើ និងភាគសំណល់ស្មើ។ វាជួយកាត់បន្ថយការសរសេរកូដដដែលៗ។      | `+=` `-=` `*=` `/=` `%=`             |
| 04:00–04:15 | Counter increases and decreases with animated plus and minus symbols.                      | ចំណែកសញ្ញាបូកពីរ និងដកពីរ ប្រើសម្រាប់បន្ថែម ឬដកតម្លៃចំនួនមួយភ្លាមៗ។ ឧទាហរណ៍ `count++` មានន័យថាបន្ថែមមួយ។ | `++` Add 1 / `--` Subtract 1         |

**Code displayed:**

```javascript
// Normal
let score = 0;
score = score + 10;

// Shorthand
let score2 = 0;
score2 += 10;
```

```javascript
let x = 10;

x += 5; // x = 15
x -= 3; // x = 12
x *= 2; // x = 24
x /= 4; // x = 6
x %= 4; // x = 2
```

```javascript
let count = 0;

count++; // count = 1
count++; // count = 2
count--; // count = 1

console.log(count); // 1
```

## Scene 5 — Comparison Operators

**Timeline:** 04:15–05:45 | **Duration:** 1 minute 30 seconds

| Time        | Visual / Animation                                                                 | Voice-over                                                                                                                                              | On-screen Text                    |
| ----------- | ---------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------- |
| 04:15–04:30 | Two number cards appear on screen with a comparison symbol between them.           | ប្រភេទទីពីរ គឺ Comparison Operators។ យើងប្រើវាដើម្បីប្រៀបធៀបតម្លៃពីរ ថាតើវាស្មើគ្នា ធំជាង ឬតូចជាងគ្នា។                                                  | Comparison Operators              |
| 04:30–04:45 | Show `true` and `false` cards. A comparison produces one of the two results.       | ចំណុចសំខាន់គឺ លទ្ធផលនៃការប្រៀបធៀប គឺជា Boolean ដែលមានតម្លៃតែពីរប៉ុណ្ណោះ គឺ True ឬ False។                                                                | Result: `true` / `false`          |
| 04:45–05:10 | Reveal the comparison table row by row. Animate the symbols as they are explained. | យើងមានសញ្ញាស្មើ មិនស្មើ ធំជាង តូចជាង ធំជាង ឬស្មើ និងតូចជាង ឬស្មើ។ ឧទាហរណ៍ ដប់ធំជាងប្រាំ គឺ True។                                                        | `==` `===` `!=` `>` `<` `>=` `<=` |
| 05:10–05:30 | Show `5 == "5"` and `5 === "5"` side by side. Highlight the different data types.  | សូមចាប់អារម្មណ៍លើសញ្ញាស្មើពីរប្រភេទនេះ។ សញ្ញាស្មើពីរ ពិនិត្យតម្លៃ ដោយអាចបម្លែងប្រភេទទិន្នន័យជាមុន។ ចំណែកសញ្ញាស្មើបី ពិនិត្យទាំងតម្លៃ និងប្រភេទទិន្នន័យ។ | `==` vs `===`                     |
| 05:30–05:45 | Highlight `===` with a recommendation marker. Show the output `false`.             | ដូច្នេះ ក្នុងការសរសេរ JavaScript យើងគួរប្រើសញ្ញាស្មើបី នៅពេលចង់ប្រៀបធៀបដោយមិនឱ្យ JavaScript បម្លែងប្រភេទទិន្នន័យដោយស្វ័យប្រវត្តិ។                       | Prefer `===`                      |

**Comparison table:**

| Operator | Meaning             | Example     | Result |
| -------- | ------------------- | ----------- | ------ |
| `==`     | ស្មើតម្លៃ           | `5 == 5`    | true   |
| `===`    | ស្មើតម្លៃ និងប្រភេទ | `5 === "5"` | false  |
| `!=`     | មិនស្មើ             | `5 != 3`    | true   |
| `>`      | ធំជាង               | `10 > 5`    | true   |
| `<`      | តូចជាង              | `3 < 8`     | true   |
| `>=`     | ធំជាង ឬស្មើ         | `5 >= 5`    | true   |
| `<=`     | តូចជាង ឬស្មើ        | `3 <= 2`    | false  |

**Code displayed:**

```javascript
let age = 18;

console.log(age == 18); // true
console.log(age > 20); // false
console.log(age >= 18); // true
console.log(age < 10); // false
```

```javascript
console.log(5 == "5"); // true
console.log(5 === "5"); // false
```

## Scene 6 — Logical Operators

**Timeline:** 05:45–07:00 | **Duration:** 1 minute 15 seconds

| Time        | Visual / Animation                                                                           | Voice-over                                                                                                                                          | On-screen Text    |
| ----------- | -------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------- | --- | --- |
| 05:45–06:00 | Display two condition cards joining together. Introduce the AND, OR and NOT symbols.         | ប្រភេទទីបី គឺ Logical Operators។ យើងប្រើវាដើម្បីផ្សំលក្ខខណ្ឌពីរ ឬច្រើនជាមួយគ្នា ហើយពិនិត្យលទ្ធផល។                                                   | Logical Operators |
| 06:00–06:20 | Two green check marks appear for AND. If one condition changes to false, the result changes. | ដំបូង គឺ AND ដែលប្រើសញ្ញា Ampersand ពីរ។ លទ្ធផលនឹងជា True លុះត្រាតែលក្ខខណ្ឌទាំងពីរជា True។                                                          | AND `&&`          |
| 06:20–06:35 | Two condition cards appear. One true condition makes the result true.                        | បន្ទាប់មក គឺ OR ដែលប្រើសញ្ញាបន្ទាត់ពីរ។ លទ្ធផលនឹងជា True ប្រសិនបើមានយ៉ាងហោចណាស់មួយក្នុងចំណោមលក្ខខណ្ឌទាំងពីរជា True។                                 | OR `              |     | `   |
| 06:35–07:00 | A true/false switch flips when the NOT symbol appears. Show a simple code example.           | ចុងក្រោយ គឺ NOT ដែលប្រើសញ្ញាឧទាន។ វាមានតួនាទីបញ្ច្រាសតម្លៃ Boolean។ បើតម្លៃដើមជា False នោះលទ្ធផលនឹងក្លាយជា True ហើយបើដើមជា True វានឹងក្លាយជា False។ | NOT `!`           |

**AND example:**

```javascript
let age = 20;
let hasID = true;

console.log(age >= 18 && hasID == true);
// true
```

**OR example:**

```javascript
let isWeekend = false;
let isHoliday = true;

console.log(isWeekend || isHoliday);
// true
```

**NOT example:**

```javascript
let isLoggedIn = false;

console.log(!isLoggedIn);
// true
```

## Scene 7 — Real-Life Example

**Timeline:** 07:00–07:55 | **Duration:** 55 seconds

| Time        | Visual / Animation                                                          | Voice-over                                                                                                                                    | On-screen Text          |
| ----------- | --------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------- |
| 07:00–07:10 | A simple game interface appears with score, high score and remaining lives. | ឥឡូវនេះ យើងមកមើលឧទាហរណ៍មួយ ដែលប្រើ Operators ច្រើនប្រភេទជាមួយគ្នា។                                                                            | Real-Life Example: Game |
| 07:10–07:25 | Display the initial game values. Score increases from 85 to 95.             | ស្រមៃថា យើងកំពុងបង្កើត Game មួយ។ អ្នកលេងមានពិន្ទុ ៨៥ ពិន្ទុ ហើយយើងបន្ថែម ១០ ពិន្ទុទៀត។ ពិន្ទុសរុបក្លាយជា ៩៥។                                  | Score: 85 → 95          |
| 07:25–07:40 | Show comparison checks for score and high score.                            | បន្ទាប់មក យើងប្រើ Comparison Operators ដើម្បីពិនិត្យថា ពិន្ទុអ្នកលេងបានដល់ ៩០ ឬនៅ និងថាបានស្មើពិន្ទុខ្ពស់បំផុតឬនៅ។                            | Score ≥ 90?             |
| 07:40–07:55 | Show `isGameOver` and `livesLeft` conditions. Both are highlighted green.   | ចុងក្រោយ យើងប្រើ Logical Operators ដើម្បីពិនិត្យថា Game មិនទាន់ចប់ ហើយអ្នកលេងនៅមានជីវិតសល់។ បើលក្ខខណ្ឌទាំងពីរត្រឹមត្រូវ អ្នកលេងអាចបន្តលេងបាន។ | Continue Playing? YES   |

**Code displayed:**

```javascript
// Game information
let playerScore = 85;
let highScore = 100;
let livesLeft = 3;
let isGameOver = false;

// Arithmetic
playerScore += 10;
console.log(playerScore); // 95

// Comparison
console.log(playerScore >= 90); // true
console.log(playerScore === highScore); // false

// Logical
console.log(!isGameOver && livesLeft > 0); // true
```

## Scene 8 — String Concatenation

**Timeline:** 07:55–08:30 | **Duration:** 35 seconds

| Time        | Visual / Animation                                                                         | Voice-over                                                                                                          | On-screen Text       |
| ----------- | ------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------- | -------------------- |
| 07:55–08:10 | Two text boxes containing `Dara` and `Chan` move together with a plus symbol between them. | ចំណាំមួយទៀត គឺសញ្ញាបូក មិនមែនប្រើសម្រាប់គណនាលេខតែប៉ុណ្ណោះទេ។ យើងក៏អាចប្រើវាដើម្បីភ្ជាប់ String ពីរចូលគ្នាបានដែរ។    | String Concatenation |
| 08:10–08:20 | Display the full name after joining the two strings.                                       | ឧទាហរណ៍ យើងអាចយក First Name និង Last Name មកភ្ជាប់គ្នា ដើម្បីបង្កើត Full Name។                                      | `Dara Chan`          |
| 08:20–08:30 | Show backticks and `${}`. Animate variables being inserted into a sentence.                | យើងក៏អាចប្រើ Template Literal ដោយប្រើសញ្ញា Backtick និង `${}` ដើម្បីបញ្ចូល Variable ទៅក្នុង String បានយ៉ាងងាយស្រួល។ | Template Literal     |

**String concatenation:**

```javascript
let firstName = "Dara";
let lastName = "Chan";

let fullName = firstName + " " + lastName;

console.log(fullName); // Dara Chan
```

**Template literal:**

```javascript
let name = "Sophea";
let age = 20;

console.log(`ឈ្មោះ: ${name}, អាយុ: ${age}`);
// ឈ្មោះ: Sophea, អាយុ: 20
```

## Scene 9 — Recap & Closing

**Timeline:** 08:30–09:15 | **Duration:** 45 seconds

| Time        | Visual / Animation                                                       | Voice-over                                                                                                                              | On-screen Text                   |
| ----------- | ------------------------------------------------------------------------ | --------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------- |
| 08:30–08:45 | Three large cards appear, each representing one operator category.       | សរុបមក ថ្ងៃនេះយើងបានរៀនអំពី Operators សំខាន់ៗបីប្រភេទ។ ទីមួយ Arithmetic សម្រាប់គណនា។                                                    | Arithmetic Operators             |
| 08:45–08:55 | Comparison symbols appear, followed by true/false cards.                 | ទីពីរ Comparison សម្រាប់ប្រៀបធៀបតម្លៃ និងទីបី Logical សម្រាប់ផ្សំលក្ខខណ្ឌ។                                                              | Comparison / Logical             |
| 08:55–09:05 | Show a short code summary. Highlight operators as they are mentioned.    | យើងក៏បានស្គាល់ Shorthand Operators និងវិធីភ្ជាប់ String ដោយប្រើសញ្ញាបូក និង Template Literal ផងដែរ។                                     | Shorthand / String Concatenation |
| 09:05–09:15 | Transition to the next lesson title. JavaScript logo appears at the end. | Operators គឺជាឧបករណ៍សំខាន់សម្រាប់ Programmer។ វីដេអូបន្ទាប់ យើងនឹងរៀនអំពី Conditional Statements ដូចជា If និង Else។ ជួបគ្នាវីដេអូក្រោយ! | NEXT: CONDITIONAL STATEMENTS     |

**Final recap code:**

```javascript
let x = 10;
let y = 3;

// Arithmetic
console.log(x + y); // 13
console.log(x % y); // 1

// Comparison
console.log(x > y); // true
console.log(x === 10); // true

// Logical
console.log(x > 5 && y < 5); // true
console.log(x > 20 || y < 5); // true
console.log(!(x === y)); // true
```

---

# Production Notes

## 1. Visual Style

- Use a modern JavaScript code editor interface.
- Use consistent syntax highlighting.
- Use separate visual colors for Arithmetic, Comparison and Logical Operators.
- Animate each operator when it is introduced.
- Use large, readable code examples.
- Avoid displaying too many lines of code at once.

## 2. Voice-over & Audio

- Use a friendly and energetic Khmer voice.
- Speak clearly with a natural pace.
- Keep English technical terms understandable and consistent.
- Add short pauses after explaining important concepts.
- Use subtle background music at low volume.
- Add light sound effects for typing, calculations and transitions.

## 3. Editing & Animation

- Reveal code line by line as the narration explains it.
- Highlight the exact operator being discussed.
- Animate calculation results beside the code.
- Use simple visual examples to explain True and False.
- Keep code visible long enough for beginner learners to read.
- Use smooth transitions between scenes.

## 4. Technical Accuracy Notes

- `10 / 3` returns approximately `3.3333333333333335`, not `3.33` exactly.
- `==` compares values after possible type conversion; `===` compares without type conversion.
- Prefer `===` for most equality comparisons when learning JavaScript.
- `++` and `--` each change a variable by one.
- In the shorthand example, use a different variable name (`score2`) to avoid declaring `score` twice with `let` in the same scope.
- `&&` means AND, `||` means OR, and `!` means NOT.
- The `+` operator can perform numeric addition or String concatenation depending on the values.
- Template literals use backticks (`` ` ``), not ordinary quotation marks.
