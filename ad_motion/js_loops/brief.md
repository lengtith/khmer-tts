# JavaScript – Loops

**Estimated Duration:** 3–4 Minutes

## Scene 01 – Introduction

**Time:** 00:00–00:12

**Visual / Motion:**

- បង្ហាញចំណងជើង JavaScript Loops ជាមួយ Animation។
- បង្ហាញរូបសញ្ញា Loop និង Code នៅផ្ទៃខាងក្រោយ។
- Title លេចឡើងដោយ Smooth Animation។

**Voice Over:**

សួស្តី អ្នកទាំងអស់គ្នា!

ក្នុងវីដេអូនេះ យើងនឹងរៀនអំពី Loops នៅក្នុង JavaScript។

---

## Scene 02 – What is a Loop?

**Time:** 00:12–00:35

**Visual / Motion:**

- បង្ហាញពាក្យ Loop។
- បង្ហាញ Animation នៃសកម្មភាពដដែលៗ។
- បង្ហាញ Code ដែលត្រូវបានសរសេរដដែលៗ បន្ទាប់មកបម្លែងទៅជា Loop។

**Voice Over:**

Loop គឺជារង្វិលជុំ ជាវិធីមួយដែលអនុញ្ញាតឱ្យ Program ធ្វើការដដែលៗ ដោយស្វ័យប្រវត្តិ ដោយមិនចាំបាច់ឱ្យយើងសរសេរ Code ដដែលៗច្រើនដង។

ឧទាហរណ៍៖ បើសង្សាររបស់យើងខឹង ហើយឱ្យយើងសរសេរសារ សុំទោស មួយរយដង។

បើយើងសរសេរម្ដងមួយៗ យើងត្រូវចំណាយពេលយូរ។

តែបើយើងប្រើ Loop យើងអាចឱ្យ JavaScript ធ្វើការនេះ ដោយសរសេរ Code តែប៉ុន្មានបន្ទាត់ប៉ុណ្ណោះ។

---

## Scene 03 – Types of Loops

**Time:** 00:35–00:45

**Visual / Motion:**

- បង្ហាញ JavaScript Logo។
- បង្ហាញ While Loop និង For Loop ជាពីរផ្នែក។
- ប្រើ Transition ដើម្បីចូលទៅមេរៀនដំបូង។

**Voice Over:**

នៅក្នុង JavaScript មាន Loop សំខាន់ៗពីរប្រភេទ គឺ While Loop និង For Loop។

---

## Scene 04 – While Loop

**Time:** 00:45–01:10

**Visual / Motion:**

- បង្ហាញចំណងជើង While Loop។
- បង្ហាញ Syntax ដោយ Highlight ផ្នែក Condition និង Code Block។

**Code on Screen:**

```javascript
while (condition) {
  // code to run
}
```

**Voice Over:**

ទីមួយ While Loop។

While Loop ប្រើនៅពេលដែល Loop ត្រូវដំណើរការ រហូតដល់លក្ខខណ្ឌក្លាយជា False។

នៅក្នុង Syntax នេះ Condition គឺជាលក្ខខណ្ឌដែល JavaScript នឹងពិនិត្យរាល់ពេល Loop ដំណើរការ។

បើលក្ខខណ្ឌនៅតែ True Loop នឹងបន្តដំណើរការ។

បើលក្ខខណ្ឌក្លាយជា False Loop នឹងឈប់។

---

## Scene 05 – While Loop Example

**Time:** 01:10–01:40

**Visual / Motion:**

- បង្ហាញ Code Editor។
- បង្ហាញ Code ម្ដងមួយបន្ទាត់។
- Highlight i = 1, Condition និង i++។
- បង្ហាញលេខ 1, 2, 3, 4, 5 នៅក្នុង Console។

**Code on Screen:**

```javascript
let i = 1;

while (i <= 5) {
  console.log(i);
  i++;
}
```

**Voice Over:**

ឥឡូវយើងមើលឧទាហរណ៍មួយ។

ដំបូង យើងបង្កើត Variable ឈ្មោះ i ហើយកំណត់តម្លៃដំបូងស្មើនឹងមួយ។

បន្ទាប់មក While Loop នឹងពិនិត្យលក្ខខណ្ឌ i តូចជាង ឬស្មើប្រាំ។

បើលក្ខខណ្ឌ True វានឹងបង្ហាញតម្លៃ i នៅក្នុង Console ហើយបន្ថែមតម្លៃ i មួយ។

ដំណើរការនេះនឹងបន្ត រហូតដល់ i ស្មើនឹងប្រាំមួយ។

នៅពេលនោះ Condition ក្លាយជា False ហើយ Loop នឹងឈប់។

ដូច្នេះ Code នេះនឹងបង្ហាញលេខមួយ ដល់ប្រាំ។

---

## Scene 06 – Infinite Loop

**Time:** 01:40–02:00

**Visual / Motion:**

- បង្ហាញ Loop ដែលវិលមិនឈប់។
- បង្ហាញ Warning Icon។
- បង្ហាញ Code ដែលគ្មាន i++ និង Highlight Condition។

**Voice Over:**

ចំណុចសំខាន់មួយទៀត គឺយើងត្រូវប្រាកដថា Variable នៅក្នុង Loop ត្រូវបានប្តូរតម្លៃ។

នៅក្នុងឧទាហរណ៍នេះ i បូកមួយ ធ្វើឱ្យតម្លៃ i កើនឡើងមួយ រាល់ជុំ។

បើ Variable មិនត្រូវបានប្តូរតម្លៃ លក្ខខណ្ឌអាចនៅតែ True ជានិច្ច ហើយ Loop នឹងមិនឈប់ទេ។

បញ្ហានេះគេហៅថា Infinite Loop។

---

## Scene 07 – For Loop

**Time:** 02:00–02:25

**Visual / Motion:**

- Transition ទៅចំណងជើង For Loop។
- បង្ហាញ Syntax។
- Highlight ផ្នែក Initialization, Condition និង Increment ដោយឡែកពីគ្នា។

**Code on Screen:**

```javascript
for (initialization; condition; increment) {
  // code to run
}
```

**Voice Over:**

ទីពីរ For Loop។

For Loop ត្រូវបានប្រើនៅពេលដែលយើងដឹងចំនួនដងនៃការរង្វិលជុំជាមុន។

For Loop មានផ្នែកសំខាន់បី។

ទីមួយ Initialization គឺជាកន្លែងដែលយើងបង្កើត Variable និងកំណត់តម្លៃដំបូងសម្រាប់ការរាប់។

ទីពីរ Condition គឺជាលក្ខខណ្ឌកំណត់ថា Loop ត្រូវដំណើរការដល់ពេលណា។

ទីបី Increment គឺជាការប្តូរតម្លៃ Variable បន្ទាប់ពី Loop ដំណើរការម្តង។

---

## Scene 08 – For Loop Example

**Time:** 02:25–02:50

**Visual / Motion:**

- បង្ហាញ Code Editor។
- Highlight Initialization, Condition និង Increment។
- បង្ហាញលេខ 1 ដល់ 5 នៅក្នុង Console។
- បង្ហាញ i = 6 និង Condition False ដើម្បីបញ្ជាក់ការឈប់។

**Code on Screen:**

```javascript
for (let i = 1; i <= 5; i++) {
  console.log(i);
}
```

**Voice Over:**

ឧទាហរណ៍នេះ Loop ចាប់ផ្តើមពីលេខមួយ ហើយបន្តដំណើរការដរាបណា i តូចជាង ឬស្មើប្រាំ។

រាល់ពេល Loop ដំណើរការម្តង វានឹងបង្ហាញតម្លៃ i ហើយបន្ថែមតម្លៃ i មួយ។

នៅពេល i ស្មើនឹងប្រាំមួយ លក្ខខណ្ឌក្លាយជា False ដូច្នេះ Loop នឹងឈប់។

លទ្ធផលដែលយើងទទួលបាន គឺលេខមួយ ដល់ប្រាំ។

For Loop ក៏អាចប្រើសម្រាប់រាប់ចុះក្រោមផងដែរ ដូចជា ប្រាំ បួន បី ពីរ និងមួយ។

---

## Scene 09 – Break and Continue

**Time:** 02:50–03:15

**Visual / Motion:**

- បង្ហាញ Keyword break និង continue។
- Break: Animation បង្ហាញ Loop ត្រូវបានបញ្ឈប់។
- Continue: Animation បង្ហាញលេខមួយត្រូវបានរំលង ហើយទៅជុំបន្ទាប់។

**Voice Over:**

នៅក្នុង Loop ក៏មាន Keyword សំខាន់ពីរទៀត។

ទីមួយ Break ប្រើសម្រាប់បញ្ឈប់ Loop ភ្លាមៗ ទោះបីលក្ខខណ្ឌនៅតែ True ក៏ដោយ។

ទីពីរ Continue ប្រើសម្រាប់រំលងជុំបច្ចុប្បន្ន ហើយបន្តទៅជុំបន្ទាប់។

---

## Scene 10 – Summary and Ending

**Time:** 03:15–03:35

**Visual / Motion:**

- បង្ហាញ Summary ជា Animation។
- While Loop និង For Loop បង្ហាញនៅលើអេក្រង់។
- បង្ហាញ Logo ឬ End Screen។

**Voice Over:**

សរុបមក Loop ជួយឱ្យ JavaScript អាចធ្វើការដដែលៗ ដោយស្វ័យប្រវត្តិ ហើយធ្វើឱ្យ Code របស់យើងខ្លី និងមានប្រសិទ្ធភាពជាងមុន។

For Loop ប្រើនៅពេលដែលយើងដឹងចំនួនដងជាមុន។

ចំណែក While Loop ប្រើនៅពេលដែល Loop ត្រូវដំណើរការ រហូតដល់លក្ខខណ្ឌណាមួយកើតឡើង។

ជួបគ្នានៅវីដេអូក្រោយ!

---

**END**
