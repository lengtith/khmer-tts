# JavaScript – Strings & Text

**Lesson:** 11  
**Estimated Duration:** 6–7 Minutes  
**Format:** Motion Graphics + Code Demonstration

---

## Scene 01 – Opening & Review

**Time:** 00:00–00:25

**Visual / Motion:**

- បង្ហាញ Title Card: "Strings & Text – Lesson 11"។
- បង្ហាញ Animation អក្សរ និង String ដែលមាន Quote Marks។
- បង្ហាញ Function Icon ពីមេរៀនមុន ហើយ Transition ទៅ String។

**Voice Over:**

សួស្តីម្តងទៀត អ្នកទាំងអស់គ្នា!

នៅក្នុងវីដេអូមុន យើងបានរៀនអំពី Functions ដែលជាប្លុក Code អាចហៅប្រើបានម្ដងហើយម្ដងទៀត។

ថ្ងៃនេះ យើងនឹងស្វែងយល់អំពី Strings និង Text ឱ្យកាន់តែស៊ីជម្រៅ។

នៅក្នុង JavaScript មានឧបករណ៍ពិសេសជាច្រើន ដែលជួយយើងគ្រប់គ្រង និងផ្លាស់ប្ដូរ Text បានយ៉ាងងាយស្រួល។

តោះ! ស្វែងយល់ជាមួយគ្នា!

---

## Scene 02 – What is a String?

**Time:** 00:25–00:55

**Visual / Motion:**

- បង្ហាញ String ក្នុងទម្រង់ Double Quotes, Single Quotes និង Backticks។
- Highlight Quote Marks។
- បង្ហាញ `${name}` នៅក្នុង Template Literal។

**Code on Screen:**

```javascript
let name = "Dara";
let city = "Phnom Penh";
let greeting = `សួស្តី ${name}!`;
```

**Voice Over:**

ជាដំបូង យើងរំលឹកបន្តិចអំពី String។

String គឺជាអក្សរ ពាក្យ ឬប្រយោគ ដែលស្ថិតនៅក្នុងសញ្ញាដកស្រង់ពីរជាន់ ឬមួយជាន់។

យើងក៏អាចប្រើ Backticks ដើម្បីបង្កើត Template Literal ដែលអនុញ្ញាតឱ្យយើងបញ្ចូល Variable ទៅក្នុង String បានផងដែរ។

ថ្ងៃនេះ យើងនឹងរៀនអំពី String Methods ដែលជា Method ពិសេសៗ JavaScript បានត្រៀមរួចជាស្រេច ដើម្បីជួយគ្រប់គ្រង String។

---

## Scene 03 – String Length

**Time:** 00:55–01:35

**Visual / Motion:**

- បង្ហាញ String "Dara"។
- រាប់ Character មួយៗដោយ Animation។
- Highlight `.length`។
- បង្ហាញលទ្ធផល 4, 10 និង 0។
- Transition ទៅ Password Validation។

**Code on Screen:**

```javascript
let name = "Dara";
console.log(name.length); // 4

let city = "Phnom Penh";
console.log(city.length); // 10

let empty = "";
console.log(empty.length); // 0
```

**Voice Over:**

Property ដំបូងដែលយើងត្រូវដឹង គឺ Length។

Length ជួយប្រាប់យើងពីចំនួន Character ដែលមាននៅក្នុង String។

ឧទាហរណ៍ ពាក្យ Dara មាន Character ចំនួនបួន។

ចំណែក Phnom Penh មានចំនួនដប់ ដោយរាប់បញ្ចូលទាំង Space ផងដែរ។

បើ String ទទេ គ្មានអក្សរអ្វីទាំងអស់ នោះ Length នឹងមានតម្លៃសូន្យ។

Length ត្រូវបានប្រើច្រើននៅក្នុង Form Validation។

ឧទាហរណ៍ យើងអាចពិនិត្យថា Password របស់អ្នកប្រើប្រាស់ មានប្រវែងយ៉ាងហោចណាស់ប្រាំមួយ Character ឬអត់។

**Code on Screen:**

```javascript
let password = "abc";

if (password.length < 6) {
  console.log("Password ត្រូវមានយ៉ាងហោចណាស់ 6 Character!");
} else {
  console.log("Password ប្រើបាន!");
}
```

**Visual Output:**

```text
❌ Password ត្រូវមានយ៉ាងហោចណាស់ 6 Character!
```

---

## Scene 04 – Changing Uppercase & Lowercase

**Time:** 01:35–02:10

**Visual / Motion:**

- បង្ហាញអក្សរ `dara chan`។
- Animate ទៅជា `DARA CHAN`។
- បន្ទាប់មកបម្លែងត្រឡប់ទៅ `dara chan`។
- Highlight Method ទាំងពីរ។

**Code on Screen:**

```javascript
let name = "dara chan";

console.log(name.toUpperCase());
console.log(name.toLowerCase());
```

**Voice Over:**

បន្ទាប់មក យើងមាន Method ពីរដែលប្រើសម្រាប់ប្ដូរ String ទៅជាអក្សរធំ ឬអក្សរតូច។

Method ទីមួយគឺ To Upper Case ដែលបម្លែងអក្សរទាំងអស់ទៅជាអក្សរធំ។

ចំណែក To Lower Case បម្លែងអក្សរទាំងអស់ទៅជាអក្សរតូច។

ឧទាហរណ៍ ពាក្យ Dara Chan អាចបម្លែងទៅជា DARA CHAN ឬ dara chan បាន។

Method ទាំងនេះក៏មានប្រយោជន៍នៅក្នុង Login System ដើម្បីប្រៀបធៀប Username ដោយមិនខ្វល់ពីអក្សរធំ និងអក្សរតូច។

**Code on Screen:**

```javascript
let inputName = "DARA";
let storedName = "dara";

if (inputName.toLowerCase() === storedName.toLowerCase()) {
  console.log("Username ត្រឹមត្រូវ!");
}
```

**Visual Output:**

```text
✅ Username ត្រឹមត្រូវ!
```

---

## Scene 05 – Finding Text Inside a String

**Time:** 02:10–03:00

**Visual / Motion:**

- បង្ហាញ Magnifying Glass កំពុងស្វែងរកពាក្យនៅក្នុងប្រយោគ។
- បង្ហាញ `.includes()` ជាមួយ True និង False។
- បន្ទាប់មកបង្ហាញ `.indexOf()` ជាមួយ Position Index។
- Highlight លេខ 6 និង -1។

**Code on Screen:**

```javascript
let sentence = "ខ្ញុំចូលចិត្ត JavaScript ណាស់!";

console.log(sentence.includes("JavaScript")); // true
console.log(sentence.includes("Python")); // false
```

**Voice Over:**

បន្ទាប់មក យើងអាចប្រើ JavaScript ដើម្បីស្វែងរក Text នៅខាងក្នុង String មួយបាន។

Method ដំបូងគឺ Includes។

Includes ប្រើសម្រាប់ពិនិត្យថា String មានពាក្យដែលយើងកំពុងស្វែងរក ឬអត់។

បើរកឃើញ វានឹងបង្ហាញ True។ បើរកមិនឃើញ វានឹងបង្ហាញ False។

**Visual / Motion:**

- បង្ហាញ `.indexOf()`។
- រាប់ទីតាំង Character នៅក្នុង Hello World។
- Highlight World ចាប់ពី Position 6។

**Code on Screen:**

```javascript
let text = "Hello World";

console.log(text.indexOf("World")); // 6
console.log(text.indexOf("xyz")); // -1
```

**Voice Over:**

Method មួយទៀតគឺ Index Of។

វាប្រើសម្រាប់ស្វែងរកទីតាំងរបស់ Text នៅក្នុង String។

ឧទាហរណ៍ ពាក្យ World ចាប់ផ្ដើមនៅទីតាំងលេខប្រាំមួយ។

ប៉ុន្តែបើយើងស្វែងរកពាក្យដែលមិនមាននៅក្នុង String វានឹងបង្ហាញលេខដកមួយ។

**Visual / Motion:**

- បង្ហាញ Email Input។
- Highlight សញ្ញា @។
- បង្ហាញ Validation Result។

**Code on Screen:**

```javascript
let email = "dara@gmail.com";

if (email.includes("@")) {
  console.log("Email format ត្រឹមត្រូវ!");
} else {
  console.log("Email format មិនត្រឹមត្រូវ!");
}
```

**Voice Over:**

ឧទាហរណ៍ យើងអាចប្រើ Includes ដើម្បីពិនិត្យថា Email មានសញ្ញា @ ឬអត់។

---

## Scene 06 – Cutting and Slicing Strings

**Time:** 03:00–03:45

**Visual / Motion:**

- បង្ហាញ String "Hello World"។
- បង្ហាញ Index Number នៅខាងលើ Character នីមួយៗ។
- បង្ហាញ Animation កាត់យកផ្នែកដំបូង និងផ្នែកខាងក្រោយ។
- Highlight `.slice()`។

**Code on Screen:**

```javascript
let text = "Hello World";
//          0123456789...

console.log(text.slice(0, 5)); // Hello
console.log(text.slice(6)); // World
console.log(text.slice(0, 3)); // Hel
```

**Voice Over:**

ពេលខ្លះ យើងមិនចង់យក String ទាំងមូលនោះទេ ប៉ុន្តែចង់យកតែផ្នែកណាមួយរបស់វា។

នៅក្នុង JavaScript យើងអាចប្រើ Method Slice។

Slice ប្រើសម្រាប់យកផ្នែកណាមួយនៃ String ដោយកំណត់ទីតាំងចាប់ផ្ដើម និងទីតាំងបញ្ចប់។

ឧទាហរណ៍ Slice ពីសូន្យ ដល់ប្រាំ នឹងទទួលបានពាក្យ Hello។

បើយើងកំណត់តែទីតាំងចាប់ផ្ដើមលេខប្រាំមួយ វានឹងយក Text ចាប់ពីទីតាំងនោះរហូតដល់ចប់។

**Visual / Motion:**

- បង្ហាញចំណងជើងវែង។
- Animate កាត់ឱ្យខ្លី។
- បង្ហាញ Ellipsis នៅចុងអក្សរ។

**Code on Screen:**

```javascript
let longTitle = "JavaScript Programming for Beginners Course";

let shortTitle = longTitle.slice(0, 20) + "...";

console.log(shortTitle);
```

**Visual Output:**

```text
JavaScript Programm...
```

**Voice Over:**

ឧទាហរណ៍ជាក់ស្ដែង យើងអាចប្រើ Slice ដើម្បីកាត់ចំណងជើងវែងឱ្យខ្លី ដោយយកតែម្ភៃ Character ដំបូង។

---

## Scene 07 – Replacing and Splitting Text

**Time:** 03:45–04:35

**Visual / Motion:**

- បង្ហាញពាក្យ World។
- Animate ប្ដូរទៅជា JavaScript។
- បង្ហាញ `.replace()`។
- បន្ទាប់មកបង្ហាញ String ដែលមានពាក្យបំបែកដោយ Comma។
- Animate បំបែកទៅជា Array Items។

**Code on Screen:**

```javascript
let message = "សួស្តី World!";

let newMessage = message.replace("World", "JavaScript");

console.log(newMessage);
```

**Visual Output:**

```text
សួស្តី JavaScript!
```

**Voice Over:**

បន្ទាប់មក យើងមាន Method Replace ដែលប្រើសម្រាប់ជំនួស Text មួយដោយ Text ផ្សេង។

ឧទាហរណ៍ យើងអាចជំនួសពាក្យ World ទៅជា JavaScript បាន។

**Visual / Motion:**

- បង្ហាញ String Apple, Banana, Mango, Orange។
- Animate បំបែកជា 4 ប្រអប់។
- បង្ហាញ Array Brackets និង Index។

**Code on Screen:**

```javascript
let fruits = "Apple,Banana,Mango,Orange";

let fruitList = fruits.split(",");

console.log(fruitList);
```

**Visual Output:**

```javascript
["Apple", "Banana", "Mango", "Orange"];
```

**Voice Over:**

ចំណែក Split ប្រើសម្រាប់បំបែក String ទៅជាផ្នែកតូចៗ ដែលរក្សាទុកនៅក្នុង Array។

ឧទាហរណ៍ យើងអាចបំបែកឈ្មោះផ្លែឈើដែលបំបែកដោយសញ្ញាក្បៀស ទៅជា Array បាន។

យើងក៏អាចប្រើ Space ដើម្បីបំបែកប្រយោគទៅជាពាក្យនីមួយៗផងដែរ។

Split មានប្រយោជន៍នៅពេលយើងដំណើរការ Text ដែលមកពីអ្នកប្រើប្រាស់ ឬ File។

---

## Scene 08 – Trimming Whitespace

**Time:** 04:35–05:15

**Visual / Motion:**

- បង្ហាញ Text ដែលមាន Space ច្រើននៅដើម និងចុង។
- Animate Space រត់ចេញពី String។
- Highlight `.trim()`។
- បង្ហាញ Length មុន និងក្រោយ Trim។

**Code on Screen:**

```javascript
let input = "   dara@gmail.com   ";

console.log(input);
console.log(input.trim());

console.log(input.length);
console.log(input.trim().length);
```

**Voice Over:**

ពេលខ្លះ អ្នកប្រើប្រាស់អាចវាយ Space លើសនៅដើម ឬចុង Text។

ដើម្បីដោះស្រាយបញ្ហានេះ យើងអាចប្រើ Method Trim។

Trim ជួយដក Space ដែលនៅដើម និងចុង String ចេញ។

ឧទាហរណ៍ Email មួយនេះមាន Space នៅខាងមុខ និងខាងក្រោយ។

នៅពេលយើងប្រើ Trim Space ទាំងនោះនឹងត្រូវបានដកចេញ។

ដូច្នេះ ចំនួន Character មុន និងក្រោយពេលប្រើ Trim ក៏ខុសគ្នាដែរ។

**Visual / Motion:**

- បង្ហាញ Username Input។
- បង្ហាញ Validation ពេលអ្នកប្រើវាយតែ Space។
- បង្ហាញ Username Dara ក្រោយសម្អាត។

**Code on Screen:**

```javascript
let username = "   Dara   ";

if (username.trim().length === 0) {
  console.log("Username មិនអាចទទេបានទេ!");
} else {
  console.log("Username: " + username.trim());
}
```

**Visual Output:**

```text
✅ Username: Dara
```

**Voice Over:**

យើងក៏អាចប្រើ Trim រួមជាមួយ Length ដើម្បីពិនិត្យថា Username មានទិន្នន័យពិតប្រាកដ ឬគ្រាន់តែជា Space បានផងដែរ។

---

## Scene 09 – Template Literals Revisited

**Time:** 05:15–05:55

**Visual / Motion:**

- បង្ហាញ Template Literal និង `${}`។
- បង្ហាញ First Name, Last Name និង Score។
- Animate ការសម្អាត Space និងប្ដូរទៅ Uppercase។
- បង្ហាញ Full Name និង Score នៅលើ Profile Card។

**Code on Screen:**

```javascript
let firstName = "  dara  ";
let lastName = "  chan  ";
let score = 95;

let cleanFirst = firstName.trim().toUpperCase();
let cleanLast = lastName.trim().toUpperCase();

console.log(`ឈ្មោះពេញ: ${cleanFirst} ${cleanLast}`);
console.log(`ពិន្ទុ: ${score}/100`);
console.log(`ថ្នាក់: ${score >= 90 ? "A" : "B"}`);
```

**Visual Output:**

```text
ឈ្មោះពេញ: DARA CHAN
ពិន្ទុ: 95/100
ថ្នាក់: A
```

**Voice Over:**

នៅក្នុងមេរៀនមុន យើងធ្លាប់បានស្គាល់ Template Literals រួចមកហើយ។

ឥឡូវនេះ យើងចេះ String Methods ច្រើនហើយ តោះប្រើវាជាមួយ Template Literals។

ឧទាហរណ៍ យើងមាន First Name និង Last Name ដែលមាន Space លើសនៅជុំវិញ។

យើងប្រើ Trim ដើម្បីដក Space ចេញ ហើយប្រើ To Upper Case ដើម្បីប្ដូរឈ្មោះទៅជាអក្សរធំ។

បន្ទាប់មក យើងអាចប្រើ Template Literals ដើម្បីបង្ហាញឈ្មោះពេញ ពិន្ទុ និងនិទ្ទេសរបស់សិស្សបានយ៉ាងងាយស្រួល។

---

## Scene 10 – Recap & Closing

**Time:** 05:55–06:40

**Visual / Motion:**

- បង្ហាញ Summary Card។
- បង្ហាញ Method នីមួយៗជាមួយ Icon និងពន្យល់ខ្លីៗ។
- បង្ហាញ Code Cheat Sheet។
- Transition ទៅ Lesson 12: Numbers & Math។

**Voice Over:**

សរុបមក ថ្ងៃនេះយើងបានរៀនអំពី String Properties និង Methods សំខាន់ៗជាច្រើន។

Length ប្រើសម្រាប់រាប់ចំនួន Character។

To Upper Case និង To Lower Case ប្រើសម្រាប់ប្ដូរអក្សរធំ និងអក្សរតូច។

Includes ប្រើសម្រាប់ពិនិត្យថា String មាន Text ដែលយើងកំពុងស្វែងរកឬអត់។

Index Of ប្រើសម្រាប់ស្វែងរកទីតាំងរបស់ Text។

Slice ប្រើសម្រាប់យកផ្នែកណាមួយនៃ String។

Replace ប្រើសម្រាប់ជំនួស Text។

Split ប្រើសម្រាប់បំបែក String ទៅជា Array។

ហើយ Trim ប្រើសម្រាប់ដក Space ដែលនៅដើម និងចុង String ចេញ។

String Methods ជួយឱ្យ Code របស់យើងគ្រប់គ្រង Text បានយ៉ាងស្ទាត់ជំនាញ!

នៅក្នុងវីដេអូបន្ទាប់ យើងនឹងរៀនអំពី Numbers និង Math ដែលជាឧបករណ៍គណនាពិសេសៗនៅក្នុង JavaScript។

ជួបគ្នាវីដេអូក្រោយ!

---

**END**
