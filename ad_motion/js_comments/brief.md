# Lesson 5: Comment Code

**Video Type:** Educational Motion Graphics / Programming Explainer  
**Target Audience:** Beginner (Age 12+)  
**Language:** Khmer Voice-over  
**Duration:** 6:45  
**Resolution:** 1920 × 1080 (16:9)  
**Frame Rate:** 30 FPS  
**Style:** Modern, colorful, clean educational motion graphics

---

## Scene 1 — Opening & Review

**Timeline:** 00:00–00:45 | **Duration:** 45 seconds

| Time        | Visual / Animation                                                      | Voice-over                                                                           | On-screen Text             |
| ----------- | ----------------------------------------------------------------------- | ------------------------------------------------------------------------------------ | -------------------------- |
| 00:00–00:05 | Animated JavaScript logo appears. Colorful shapes move into the center. | សួស្តីម្តងទៀតអ្នកទាំងអស់គ្នា!                                                        | LESSON 5                   |
| 00:05–00:17 | A variable box appears, containing the text `name = "Dara"`.            | វីដេអូមុន យើងបានរៀនពី DataType ដែលជាកន្លែងសម្រាប់រក្សាទុកទិន្នន័យនៅក្នុង JavaScript។ | Previous Lesson: Variables |
| 00:17–00:30 | A code editor appears. A comment line is typed above JavaScript code.   | ថ្ងៃនេះ យើងនឹងរៀនអំពីអ្វីមួយដែលខ្លី ប៉ុន្តែសំខាន់ខ្លាំងណាស់ គឺ Comment Code។         | COMMENT CODE               |
| 00:30–00:45 | Highlight the `//` symbol. Transition into the code editor.             | Programmer ប្រើ Comment ដើម្បីកត់ចំណាំ និងពន្យល់អំពីកូដ។ តោះចាប់ផ្តើមរៀនទាំងអស់គ្នា! | Let's Get Started!         |

## Scene 2 — What Is a Comment?

**Timeline:** 00:45–02:00 | **Duration:** 1 minute 15 seconds

| Time        | Visual / Animation                                                                    | Voice-over                                                                                                            | On-screen Text                     |
| ----------- | ------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------- | ---------------------------------- |
| 00:45–01:00 | Show a code editor with a sticky note appearing beside it.                            | Comment គឺជាអត្ថបទដែលយើងសរសេរនៅក្នុងកូដ ដើម្បីពន្យល់ ឬកត់ចំណាំអំពីកូដនោះ។                                             | What is a Comment?                 |
| 01:00–01:15 | JavaScript code appears. A comment line fades to grey while code remains highlighted. | JavaScript នឹងមិនប្រតិបត្តិ Comment ទាំងនោះទេ។ វាមានតួនាទីជាកំណត់ចំណាំសម្រាប់ Programmer ប៉ុណ្ណោះ។                    | Comments are ignored by JavaScript |
| 01:15–01:35 | Split screen: left shows code without comments; right shows code with comments.       | យើងមើលឧទាហរណ៍ទាំងពីរនេះ។ ខាងឆ្វេង គ្មាន Comment។ ចំណែកខាងស្ដាំ មាន Comment ដែលជួយពន្យល់ពីអត្ថន័យរបស់ Variable នីមួយៗ។ | Without Comment / With Comment     |
| 01:35–02:00 | Highlight `age` and `doubleAge`, then show a check mark on the right side.            | ឃើញទេ? កូដដែលមាន Comment ធ្វើឱ្យយើង និង Programmer ដទៃទៀត ងាយស្រួលអាន និងយល់ពីកូដជាងមុន។                              | Easier to Read & Understand        |

**Code displayed:**

```javascript
// Without Comment
let x = 18;
let y = x * 2;

// With Comment
let age = 18; // អាយុរបស់ User
let doubleAge = age * 2; // គុណពីរ
```

## Scene 3 — Single-Line Comment

**Timeline:** 02:00–03:15 | **Duration:** 1 minute 15 seconds

| Time        | Visual / Animation                                                             | Voice-over                                                                                        | On-screen Text                   |
| ----------- | ------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------- | -------------------------------- |
| 02:00–02:15 | Display the heading. The `//` symbol animates into the code editor.            | Comment ប្រភេទទីមួយ គឺ Single-line Comment។ យើងប្រើសញ្ញា Slash ពីរ ដើម្បីសរសេរ Comment ប្រភេទនេះ។ | Single-Line Comment              |
| 02:15–02:35 | Type `//` followed by a Khmer comment. The comment text turns grey.            | អ្វីក៏ដោយដែលយើងសរសេរបន្ទាប់ពីសញ្ញា Slash ពីរ នៅលើបន្ទាត់តែមួយ JavaScript នឹងមិនប្រតិបត្តិវាទេ។    | `//`                             |
| 02:35–02:55 | Highlight the first comment above the code and then the inline comment.        | យើងអាចសរសេរ Comment នៅលើបន្ទាត់ថ្មី មុនកូដ ឬសរសេរជាប់នឹងកូដនៅលើបន្ទាត់តែមួយក៏បាន។                 | Above the Code / Beside the Code |
| 02:55–03:15 | Show both examples side by side. Use arrows to point to the comment positions. | ដូច្នេះ Single-line Comment អាចប្រើបានទាំងពីររបៀប អាស្រ័យលើអ្វីដែលយើងចង់ពន្យល់។                   | Two Ways to Write Comments       |

**Code displayed:**

```javascript
// នេះគឺជា Comment — JavaScript នឹងមិនអានទេ
let name = "Dara"; // ឈ្មោះរបស់ User
let age = 18; // អាយុរបស់ User
```

```javascript
// ពន្យល់មុនកូដ
let score = 0;

let lives = 3; // ពន្យល់ជាប់កូដ
```

## Scene 4 — Multi-Line Comment

**Timeline:** 03:15–04:15 | **Duration:** 1 minute

| Time        | Visual / Animation                                                               | Voice-over                                                                                                                               | On-screen Text                           |
| ----------- | -------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------- |
| 03:15–03:30 | Show the heading. The `/*` and `*/` symbols appear and move apart.               | Comment ប្រភេទទីពីរ គឺ Multi-line Comment។ យើងប្រើសញ្ញា Slash និងសញ្ញាផ្កាយ ដើម្បីបើក និងបិទ Comment។                                    | Multi-Line Comment                       |
| 03:30–03:50 | Animate several lines of text appearing between the opening and closing symbols. | ប្រភេទនេះអនុញ្ញាតឱ្យយើងសរសេរ Comment បានច្រើនបន្ទាត់។ អត្ថបទដែលស្ថិតនៅចន្លោះសញ្ញាបើក និងសញ្ញាបិទ នឹងមិនត្រូវបាន JavaScript ប្រតិបត្តិទេ។ | `/* ... */`                              |
| 03:50–04:15 | Show a file header example. Highlight the name, author, and date one by one.     | Multi-line Comment មានប្រយោជន៍សម្រាប់ពន្យល់កូដដែលស្មុគស្មាញ ដាក់ព័ត៌មានអំពីឯកសារ ឬបិទកូដជាបណ្ដោះអាសន្នពេលយើងធ្វើតេស្ត។                   | Explain / Document / Temporarily Disable |

**Code displayed:**

```javascript
/*
  នេះគឺជា Multi-line Comment
  យើងអាចសរសេរបានច្រើនបន្ទាត់
  JavaScript នឹងរំលងអត្ថបទទាំងនេះ
*/
let name = "Dara";
```

```javascript
/*
  ឈ្មោះ: Quiz Game
  អ្នកសរសេរ: Dara
  កាលបរិច្ឆេទ: 2025
*/
let score = 0;
let playerName = "Dara";
```

## Scene 5 — Why Use Comments?

**Timeline:** 04:15–05:15 | **Duration:** 1 minute

| Time        | Visual / Animation                                                           | Voice-over                                                                                           | On-screen Text        |
| ----------- | ---------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------- | --------------------- |
| 04:15–04:30 | Show a developer looking at old code with a confused expression.             | ហេតុអ្វីបានជា Comment មានសារៈសំខាន់? ស្រមៃថា យើងសរសេរកូដនៅថ្ងៃនេះ ហើយមួយខែក្រោយ យើងត្រឡប់មកមើលវាវិញ។ | Why Use Comments?     |
| 04:30–04:45 | Show unclear variable names. Add a question mark above the developer.        | បើគ្មាន Comment យើងអាចភ្លេចថាកូដនោះមានតួនាទីអ្វី។                                                    | Hard to Understand    |
| 04:45–05:00 | Replace `x` and `p` with `discount` and `price`. Add an explanatory comment. | ប៉ុន្តែបើយើងប្រើឈ្មោះ Variable ដែលមានន័យ និងបន្ថែម Comment យើងនឹងងាយយល់ពីកូដនោះជាងមុន។               | Clear Code + Comments |
| 05:00–05:15 | Show two developers looking at the same code and giving a thumbs-up.         | Comment ក៏ជួយឱ្យ Programmer ផ្សេងទៀត ងាយស្រួលយល់ និងបន្តការងារលើកូដរបស់យើងផងដែរ។                     | Better Teamwork       |

**Code displayed:**

```javascript
// Without clear naming
let x = p * 0.1;

// With clear naming and comment
let discount = price * 0.1; // គណនាបញ្ចុះតម្លៃ 10%
```

## Scene 6 — Commenting Out Code

**Timeline:** 05:15–06:00 | **Duration:** 45 seconds

| Time        | Visual / Animation                                                                             | Voice-over                                                                                                                      | On-screen Text                    |
| ----------- | ---------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------- | --------------------------------- |
| 05:15–05:30 | Show a code editor. A line of code becomes grey after adding `//`.                             | Comment ក៏មានការប្រើប្រាស់ពិសេសមួយទៀត។ យើងអាចប្រើវាដើម្បីបិទកូដជាបណ្ដោះអាសន្នបាន។                                               | Commenting Out Code               |
| 05:30–05:45 | Highlight `let score = 100;` and show it being commented out. Then animate console output `0`. | ឧទាហរណ៍ កូដខាងក្រោមនេះ ត្រូវបានបិទដោយប្រើ Comment។ ដូច្នេះ JavaScript នឹងមិនប្រតិបត្តិបន្ទាត់នោះទេ ហើយលទ្ធផលនៅតែបង្ហាញលេខសូន្យ។ | Output: `0`                       |
| 05:45–06:00 | Show keyboard shortcut keys being pressed.                                                     | វិធីនេះមានប្រយោជន៍ពេលយើង Test កូដ។ យើងមិនចាំបាច់លុបកូដចោលទេ គ្រាន់តែ Comment វា ហើយអាចបើកវាវិញនៅពេលក្រោយ។                       | Windows: Ctrl + / \| Mac: Cmd + / |

**Code displayed:**

```javascript
let score = 0;
// let score = 100;   // Code នេះត្រូវបានបិទ
console.log(score); // បង្ហាញ 0
```

## Scene 7 — Recap & Closing

**Timeline:** 06:00–06:45 | **Duration:** 45 seconds

| Time        | Visual / Animation                                      | Voice-over                                                                                                                   | On-screen Text                             |
| ----------- | ------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------ |
| 06:00–06:15 | Show a summary card. Each key point appears one by one. | សរុបមក ថ្ងៃនេះយើងបានរៀនអំពី Comment ដែលជាកំណត់ចំណាំនៅក្នុងកូដ ហើយ JavaScript មិនប្រតិបត្តិវាទេ។                              | What We Learned                            |
| 06:15–06:30 | Show `//` and `/* ... */` with their labels.            | យើងបានស្គាល់ Single-line Comment ដែលប្រើសញ្ញា Slash ពីរ និង Multi-line Comment ដែលប្រើសញ្ញា Slash និងផ្កាយសម្រាប់បើក និងបិទ។ | `//` Single-line \| `/* ... */` Multi-line |
| 06:30–06:38 | Display the final code example. Highlight each comment. | Comment ជួយឱ្យកូដងាយអាន ងាយយល់ និងអាចប្រើបិទកូដជាបណ្ដោះអាសន្នបាន។                                                            | Write Clean & Understandable Code          |
| 06:38–06:45 | Fade into the next lesson title with a JavaScript logo. | វីដេអូបន្ទាប់ យើងនឹងរៀនអំពី Data Types។ ជួបគ្នាវីដេអូក្រោយ!                                                                  | NEXT: DATA TYPES                           |

**Final code displayed:**

```javascript
/*
  Lesson 4: Comment Code
  Example Code
*/

// ផ្ទុកព័ត៌មាន User
let name = "Dara"; // ឈ្មោះ
let age = 18; // អាយុ
const PI = 3.14; // តម្លៃ PI

console.log(name); // បង្ហាញ Dara
console.log(age); // បង្ហាញ 18
```

---

## Production Notes

### Visual Style

- Use a modern code-editor interface.
- Use syntax highlighting for JavaScript.
- Display comments in grey or muted colors.
- Use smooth zoom-in and highlight animations.
- Keep text and code large enough to read on mobile screens.

### Audio

- Use a friendly, energetic Khmer voice.
- Speak clearly and naturally.
- Keep the narration pace comfortable for beginner learners.
- Use subtle background music at low volume.
- Add light sound effects for typing, highlighting, and transitions.

### Editing

- Use smooth transitions between scenes.
- Avoid displaying too much code at once.
- Reveal code line by line as the narration explains it.
- Keep the important code symbols (`//`, `/*`, `*/`) visually prominent.
- Ensure the code remains visible long enough for learners to read.

### Technical Accuracy Notes

- JavaScript ignores comments during execution; comments are intended for people reading the source code.
- `//` comments continue to the end of the current line.
- `/* ... */` comments can span multiple lines. Avoid placing another `/* ... */` block inside one block comment.
- The keyboard shortcut `Ctrl + /` or `Cmd + /` depends on the code editor and keyboard layout.
