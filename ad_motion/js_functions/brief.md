# JavaScript – Functions

**Estimated Duration:** 4–5 Minutes

## Scene 01 – Introduction

**Time:** 00:00–00:12

**Visual / Motion:**

- បង្ហាញចំណងជើង JavaScript Functions។
- បង្ហាញ Animation នៃ Code Block ដែលដំណើរការ។
- ប្រើ Smooth Zoom In ទៅកាន់ចំណងជើង។

**Voice Over:**

ក្នុងវីដេអូមួយនេះ យើងនឹងរៀនអំពី Functions នៅក្នុង JavaScript។

សួស្តីម្តងទៀត អ្នកទាំងអស់គ្នា!

---

## Scene 02 – What is a Function?

**Time:** 00:12–00:35

**Visual / Motion:**

- បង្ហាញពាក្យ Function។
- បង្ហាញ Code មួយដែលអាចហៅប្រើបានច្រើនដង។
- បង្ហាញ Animation នៃ Code Reuse។

**Voice Over:**

Function គឺជាប្លុក Code មួយ ដែលយើងអាចសរសេរម្តង ហើយហៅប្រើបានច្រើនដង។

វាជួយឱ្យយើងជៀសវាងការសរសេរ Code ដដែលៗ ហើយធ្វើឱ្យ Code របស់យើងស្អាត និងងាយស្រួលគ្រប់គ្រង។

---

## Scene 03 – Creating a Function

**Time:** 00:35–01:00

**Visual / Motion:**

- បង្ហាញ Keyword function។
- Highlight Function Name, Parentheses និង Curly Braces។
- បង្ហាញ Code មួយបន្ទាត់ម្ដងៗ។

**Code on Screen:**

```javascript
function greeting() {
  console.log("Hello World");
}
```

**Voice Over:**

ដើម្បីបង្កើត Function យើងប្រើ Keyword Function បន្ទាប់មកដាក់ឈ្មោះ Function ជាប់នឹងវង់ក្រចក ហើយសរសេរ Code នៅខាងក្នុងសញ្ញាដង្កៀប។

Function ប្រភេទនេះត្រូវបានគេហៅថា Regular Function ឬ Classic Function ឬ Function ធម្មតា។

---

## Scene 04 – Calling a Function

**Time:** 01:00–01:25

**Visual / Motion:**

- បង្ហាញ Function greeting នៅក្នុង Code Editor។
- បង្ហាញការហៅ Function ដោយបន្ថែម ()។
- បង្ហាញ Console Output: Hello World។
- បង្ហាញការហៅ Function បីដង និង Output បីជួរ។

**Code on Screen:**

```javascript
greeting();

greeting();
greeting();
greeting();
```

**Voice Over:**

ប៉ុន្តែ Function មិនអាចដំណើរការបានដោយខ្លួនឯងទេ។

ដើម្បីឱ្យវាដំណើរការ យើងត្រូវហៅ Function ដោយសរសេរឈ្មោះ Function ហើយបន្ថែមវង់ក្រចក។

នៅពេល Code នេះដំណើរការ យើងនឹងឃើញ Hello World ដែលចេញពី Function នៅក្នុង Console។

យើងអាចហៅ Function នេះប៉ុន្មានដងក៏បាន។

---

## Scene 05 – Introducing Parameters

**Time:** 01:25–01:50

**Visual / Motion:**

- បង្ហាញបញ្ហា Function ដែលបង្ហាញ Hello World ដដែល។
- បង្ហាញសំណួរ: What if we want different messages?
- បង្ហាញ Parameter ជាមួយ Highlight នៅក្នុងវង់ក្រចក។

**Voice Over:**

ប៉ុន្តែ Function នេះមានបញ្ហាតូចមួយ។

វាបង្ហាញ Hello World ដដែលគ្រប់ពេល ហើយយើងមិនអាចផ្លាស់ប្តូរទិន្នន័យបានទេ។

ចុះបើយើងចង់បង្ហាញពាក្យផ្សេង ក្រៅពី Hello World បានអត់?

ដើម្បីដោះស្រាយបញ្ហានេះ JavaScript បានផ្តល់ឱ្យយើងនូវរបស់ពិសេសមួយ គឺ Parameter។

Parameter គឺជា Variable នៅក្នុងវង់ក្រចករបស់ Function ដែលប្រើសម្រាប់ទទួលទិន្នន័យ។

---

## Scene 06 – Parameters and Arguments

**Time:** 01:50–02:20

**Visual / Motion:**

- បង្ហាញ Function greeting(name)។
- Highlight name ជា Parameter។
- បង្ហាញការហៅ greeting("Dara")។
- Highlight "Dara" ជា Argument។
- បង្ហាញ Console Output: Hello Dara។

**Code on Screen:**

```javascript
function greeting(name) {
  console.log("Hello " + name);
}

greeting("Dara");
```

**Voice Over:**

ឧទាហរណ៍នេះ យើងបានបង្កើត Function greeting ដែលមាន Parameter ឈ្មោះ name។

នៅពេលដែលយើងហៅ Function យើងអាចផ្តល់តម្លៃទៅឱ្យវាបាន។

នៅក្នុងកន្លែងនេះ Dara គឺជា Argument មិនមែន Parameter ទេ។

Argument គឺជាតម្លៃពិតប្រាកដដែលយើងផ្តល់ទៅឱ្យ Function។

ដូច្នេះលទ្ធផលដែលយើងទទួលបាន គឺ Hello Dara។

យើងក៏អាចផ្តល់តម្លៃផ្សេងៗទៀតបាន ដូចជា Sokha ឬ Lina។

---

## Scene 07 – Multiple Parameters

**Time:** 02:20–02:45

**Visual / Motion:**

- បង្ហាញ Function introduce។
- Highlight Parameter name និង age។
- បង្ហាញ Argument "Dara" និង 20 ភ្ជាប់ទៅ Parameter នីមួយៗ។
- បង្ហាញ Output។

**Code on Screen:**

```javascript
function introduce(name, age) {
  console.log("My name is " + name + " and I am " + age + " years old.");
}

introduce("Dara", 20);
```

**Voice Over:**

Function មួយអាចមាន Parameter ជាច្រើន។

ឧទាហរណ៍ នៅក្នុង Function introduce មួយនេះ យើងមាន Parameter ពីរ គឺ name និង age។

ពេលដែលយើងហៅ Function មកប្រើ យើងក៏ត្រូវផ្តល់តម្លៃទៅឱ្យ Parameter ទាំងពីរដូចគ្នា។

នៅទីនេះ យើងផ្តល់ឈ្មោះ Dara និងអាយុ 20។

---

## Scene 08 – Default Parameters

**Time:** 02:45–03:15

**Visual / Motion:**

- បង្ហាញពាក្យ Default Parameter។
- Highlight age = 18។
- បង្ហាញការហៅ Function ដោយមិនផ្តល់ age។
- បង្ហាញ Output អាយុ 18។
- បន្ទាប់មកបង្ហាញការផ្តល់អាយុ 25 និង Output ថ្មី។

**Code on Screen:**

```javascript
function introduce(name, age = 18) {
  console.log("My name is " + name + " and I am " + age + " years old.");
}

introduce("Dara");

introduce("Dara", 25);
```

**Voice Over:**

ប៉ុន្តែពេលខ្លះ យើងអាចនឹងមិនចង់ផ្តល់តម្លៃឱ្យ Parameter ទាំងអស់។

នៅក្នុង JavaScript យើងអាចកំណត់តម្លៃស្រាប់ឱ្យ Parameter បាន ដែលគេហៅថា Default Parameter។

Default Parameter គឺជាតម្លៃដើម ដែល Function នឹងប្រើ ប្រសិនបើយើងមិនផ្តល់ Argument។

ឧទាហរណ៍ នៅទីនេះ age ស្មើនឹង 18 មានន័យថា បើគ្មានតម្លៃ age ផ្តល់មក Function នឹងប្រើ 18 ជាតម្លៃដើម។

ប៉ុន្តែបើយើងផ្តល់តម្លៃ age ផ្ទាល់ វានឹងប្រើតម្លៃដែលយើងបានផ្តល់។

---

## Scene 09 – Return Statement

**Time:** 03:15–03:50

**Visual / Motion:**

- បង្ហាញ Keyword return។
- បង្ហាញ Function add(a, b)។
- Animate លេខ 5 និង 3 បញ្ចូលគ្នា។
- បង្ហាញលទ្ធផល 8 ត្រឡប់ទៅ Variable result។
- បង្ហាញ Console Output: 8។

**Code on Screen:**

```javascript
function add(a, b) {
  return a + b;
}

let result = add(5, 3);
console.log(result);
```

**Voice Over:**

ក្រៅពីការបង្ហាញលទ្ធផលដោយ console.log Function ក៏អាចត្រឡប់តម្លៃមកក្រៅវិញបានផងដែរ។

យើងប្រើ Keyword Return ដើម្បីផ្តល់តម្លៃត្រឡប់ទៅឱ្យ Code ដែលបានហៅ Function វិញ។

ឧទាហរណ៍ Function add នេះ នឹងគណនាផលបូករបស់ a និង b ហើយផ្តល់លទ្ធផលត្រឡប់មកវិញ។

ពេលដែលយើងហៅ Function add ដោយផ្តល់លេខប្រាំ និងបី យើងនឹងទទួលបានតម្លៃប្រាំបី។

តម្លៃនេះត្រូវបានរក្សាទុកនៅក្នុង Variable result។

បន្ទាប់មក console.log នឹងបង្ហាញលទ្ធផលប្រាំបី។

ចំណាំ៖ នៅពេល Function ដំណើរការដល់ Return វានឹងបញ្ឈប់ការដំណើរការ ហើយ Code ដែលនៅក្រោម Return នឹងមិនដំណើរការទៀតទេ។

---

## Scene 10 – Arrow Function

**Time:** 03:50–04:15

**Visual / Motion:**

- បង្ហាញចំណងជើង Arrow Function។
- Highlight សញ្ញា =>។
- បង្ហាញការប្រៀបធៀប Regular Function និង Arrow Function។

**Code on Screen:**

```javascript
// Regular Function
function add(a, b) {
  return a + b;
}

// Arrow Function
const add = (a, b) => {
  return a + b;
};
```

**Voice Over:**

នៅក្នុង JavaScript ទំនើប ក៏មានវិធីសរសេរ Function មួយទៀត ហៅថា Arrow Function ដែលប្រើសញ្ញា Equal Greater Than។

Arrow Function និង Function ធម្មតា អាចធ្វើការដូចគ្នា ប៉ុន្តែខុសគ្នាត្រឹមតែទម្រង់សរសេរប៉ុណ្ណោះ។

---

## Scene 11 – Summary and Ending

**Time:** 04:15–04:40

**Visual / Motion:**

- បង្ហាញពាក្យ Function ជាចំណុចកណ្តាល។
- បង្ហាញ Parameter, Argument, Default Parameter និង Return ជុំវិញ។
- បង្ហាញ Regular Function និង Arrow Function។
- Fade Out ទៅ End Screen។

**Voice Over:**

សរុបមក Function គឺជាប្លុក Code ដែលអាចហៅប្រើបានម្តងហើយម្តងទៀត។

Parameter គឺជាកន្លែងទទួលទិន្នន័យ ខណៈដែល Argument គឺជាតម្លៃដែលយើងផ្តល់ទៅ Function នៅពេលហៅប្រើ។

យើងក៏បានស្គាល់ Default Parameter, Return និង Arrow Function ផងដែរ។

ជួបគ្នានៅវីដេអូក្រោយ!

---

**END**
