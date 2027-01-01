# JavaScript – Numbers & Math

**Lesson 12 | Video Motion Script**

**Estimated Duration:** 8 Minutes  
**Format:** Educational Motion Graphics / Screen Recording  
**Language:** Khmer  
**Voice:** Friendly, energetic, clear and natural

---

## SCENE 1 – OPENING & REVIEW

**Timeline:** 0:00 – 0:45

**Visual & Motion:**

- បង្ហាញ Title Card ជាមួយចលនាលេខ និងសញ្ញាគណិតវិទ្យា (+, −, ×, ÷)។
- Title លេចឡើង៖ `Numbers & Math`
- Subtitle៖ `JavaScript – Lesson 12`
- បង្ហាញអក្សរ `Strings & Text` រយៈពេលខ្លី ដើម្បីរំលឹកមេរៀនមុន។
- Transition ទៅចំណងជើងមេរៀនថ្មី។

**Voice Over:**

សួស្តីម្តងទៀតអ្នកទាំងអស់គ្នា!

នៅក្នុងវីដេអូមុន យើងបានរៀនអំពី Strings & Text ដែលជាការគ្រប់គ្រងអក្សរ និងអត្ថបទនៅក្នុង JavaScript។

ថ្ងៃនេះ យើងនឹងបន្តមកសិក្សាអំពី Numbers & Math។

នៅក្នុង JavaScript យើងមានឧបករណ៍ Math ដែលអាចជួយយើងគ្រប់គ្រងលេខ និងធ្វើការគណនាបានយ៉ាងងាយស្រួល។

តោះ! ចាប់ផ្ដើមស្វែងយល់ទាំងអស់គ្នា!

---

## SCENE 2 – NUMBER RECAP & SPECIAL VALUES

**Timeline:** 0:45 – 1:45

**Visual & Motion:**

- បង្ហាញលេខ 18, 9.99 និង -5 ដោយឡែកពីគ្នា។
- ដាក់ Label៖ Integer, Decimal និង Negative Number។
- បង្ហាញ Code Editor ហើយ Highlight តម្លៃនីមួយៗ។
- ប្ដូរទៅឧទាហរណ៍ `Infinity` និង `NaN`។
- ប្រើ Animation បង្ហាញសញ្ញា Infinity (∞) និងសញ្ញាសួរ (?) នៅពេលបង្ហាញ NaN។

**Code Display:**

```javascript
let age = 18; // Integer
let price = 9.99; // Decimal
let temp = -5; // Negative Number
```

**Voice Over:**

ដំបូង យើងរំលឹកឡើងវិញបន្តិច។

Number គឺជាប្រភេទទិន្នន័យមួយនៅក្នុង JavaScript ដែលប្រើសម្រាប់តំណាងឱ្យលេខ។

លេខទាំងនោះអាចជាលេខគត់ ដូចជា 18 លេខទសភាគ ដូចជា 9.99 ឬលេខអវិជ្ជមាន ដូចជា -5។

ក្រៅពីនេះ JavaScript ក៏មានតម្លៃ Number ពិសេសពីរទៀត ដែលយើងគួរតែស្គាល់។

នោះគឺ Infinity និង NaN។

**Code Display:**

```javascript
console.log(10 / 0); // Infinity
console.log("abc" * 2); // NaN
```

**Voice Over:**

Infinity មានន័យថា អនន្ត។ ឧទាហរណ៍ នៅពេលយើងយក 10 ចែកនឹង 0 លទ្ធផលដែល JavaScript បង្ហាញគឺ Infinity។

ចំណែកឯ NaN គឺជាពាក្យកាត់ពី Not a Number។

វាត្រូវបានប្រើនៅពេលលទ្ធផលនៃការគណនាមិនមែនជាលេខត្រឹមត្រូវ ដូចជាការព្យាយាមយកអក្សរទៅគុណនឹងលេខ។

យើងអាចប្រើ `isNaN()` ដើម្បីពិនិត្យថា តម្លៃមួយជា NaN ឬអត់។

**Code Display:**

```javascript
let result = "hello" * 5;

console.log(result); // NaN
console.log(isNaN(result)); // true
```

---

## SCENE 3 – MATH OBJECT: ROUNDING NUMBERS

**Timeline:** 1:45 – 3:00

**Visual & Motion:**

- បង្ហាញពាក្យ `Math` នៅកណ្ដាលអេក្រង់។
- បង្ហាញ Methods ទាំងបី៖ `round()`, `floor()` និង `ceil()`។
- បង្ហាញ Number Line ពីលេខ 4 ទៅ 5។
- បង្ហាញលេខ 4.7 ហើយប្រើ Animation បង្ហាញលទ្ធផលរបស់ Method នីមួយៗ។
- ប្ដូរទៅឧទាហរណ៍គណនាពន្ធ និង Format ខ្ទង់ទសភាគ។

**Code Display:**

```javascript
let num = 4.7;

console.log(Math.round(num)); // 5
console.log(Math.floor(num)); // 4
console.log(Math.ceil(num)); // 5
```

**Voice Over:**

ឥឡូវនេះ យើងមកស្គាល់ Math Object។

Math គឺជា Object ពិសេសមួយនៅក្នុង JavaScript ដែលផ្ដល់ Methods ជាច្រើនសម្រាប់ធ្វើការជាមួយលេខ និងការគណនា។

ក្នុងចំណោម Methods ទាំងនោះ មានបីដែលយើងប្រើញឹកញាប់ សម្រាប់ការបង្គត់លេខ។

ទីមួយ គឺ `Math.round()`។ វាបង្គត់លេខទៅចំនួនគត់ដែលនៅជិតបំផុត។

ទីពីរ គឺ `Math.floor()`។ វាបង្គត់ចុះទៅចំនួនគត់ខាងក្រោម។

ហើយទីបី គឺ `Math.ceil()`។ វាបង្គត់ឡើងទៅចំនួនគត់ខាងលើ។

សូមមើលឧទាហរណ៍នេះ។ យើងមានលេខ 4.7។

នៅពេលប្រើ Math.round លទ្ធផលគឺ 5។ ប្រើ Math.floor លទ្ធផលគឺ 4។ ហើយប្រើ Math.ceil លទ្ធផលគឺ 5។

**Visual & Code Display:**

```javascript
let price = 19.3;
let tax = price * 0.1;

console.log(Math.round(tax)); // 2
console.log(Math.floor(tax)); // 1
console.log(Math.ceil(tax)); // 2

console.log(price.toFixed(2)); // "19.30"
```

**Voice Over:**

យើងអាចប្រើ Methods ទាំងនេះនៅក្នុងការគណនាតម្លៃជាក់ស្ដែងផងដែរ។

ឧទាហរណ៍ យើងមានតម្លៃទំនិញ 19.3 ហើយគណនាពន្ធ 10 ភាគរយ។

លទ្ធផលពន្ធគឺ 1.93។

យើងអាចប្រើ Math.round ដើម្បីបង្គត់ទៅជា 2 ឬ Math.floor ដើម្បីបង្គត់ចុះទៅជា 1។

ចំណែកឯ `toFixed(2)` ប្រើសម្រាប់បង្ហាញលេខដោយមានខ្ទង់ទសភាគចំនួនពីរ។ ដូច្នេះ 19.3 នឹងបង្ហាញជា 19.30។

---

## SCENE 4 – MATH.MAX, MATH.MIN & MATH.ABS

**Timeline:** 3:00 – 3:55

**Visual & Motion:**

- បង្ហាញលេខជាច្រើនកំពុងផ្លាស់ទី។
- Highlight លេខធំបំផុតនៅពេលប្រើ `Math.max()`។
- Highlight លេខតូចបំផុតនៅពេលប្រើ `Math.min()`។
- បង្ហាញលេខអវិជ្ជមាន និង Animation ប្ដូរទៅលេខវិជ្ជមានសម្រាប់ `Math.abs()`។
- បង្ហាញឧទាហរណ៍ភាពខុសគ្នានៃសីតុណ្ហភាព។

**Code Display:**

```javascript
console.log(Math.max(3, 7, 2, 9, 1)); // 9
console.log(Math.max(100, 50, 75)); // 100
```

**Voice Over:**

បន្ទាប់មក Math Object មាន Methods បីទៀត ដែលយើងអាចប្រើសម្រាប់ការគណនាផ្សេងៗ។

ទីមួយ គឺ `Math.max()`។ វាប្រើសម្រាប់រកលេខដែលធំបំផុតក្នុងចំណោមលេខជាច្រើន។

ឧទាហរណ៍ ក្នុងចំណោមលេខ 3, 7, 2, 9 និង 1 លេខដែលធំបំផុតគឺ 9។

**Code Display:**

```javascript
console.log(Math.min(3, 7, 2, 9, 1)); // 1
console.log(Math.min(100, 50, 75)); // 50
```

**Voice Over:**

ទីពីរ គឺ `Math.min()`។ វាមានមុខងារផ្ទុយពី Math.max ព្រោះវាជួយរកលេខដែលតូចបំផុត។

ចំណែកឯទីបី គឺ `Math.abs()`។ វាប្រើសម្រាប់រកតម្លៃដាច់ខាតរបស់លេខ។

មានន័យថា លេខអវិជ្ជមាននឹងត្រូវប្ដូរទៅជាលេខវិជ្ជមាន។

**Code Display:**

```javascript
console.log(Math.abs(-5)); // 5
console.log(Math.abs(-100)); // 100
console.log(Math.abs(7)); // 7
```

**Voice Over:**

ឧទាហរណ៍ បើយើងចង់គណនាភាពខុសគ្នារវាងសីតុណ្ហភាព 30 អង្សាសេ និង 18 អង្សាសេ យើងអាចប្រើ Math.abs ដើម្បីទទួលបានភាពខុសគ្នា 12 អង្សាសេ។

**Code Display:**

```javascript
let temp1 = 30;
let temp2 = 18;

let difference = Math.abs(temp1 - temp2);

console.log("ភាពខុសគ្នា: " + difference + "°C");
```

---

## SCENE 5 – MATH.RANDOM: GENERATE RANDOM NUMBERS

**Timeline:** 3:55 – 5:10

**Visual & Motion:**

- បង្ហាញគ្រាប់ឡុកឡាក់កំពុងវិល។
- បង្ហាញលេខចៃដន្យលេចឡើងលើអេក្រង់។
- បង្ហាញ Number Range ពី 0 ទៅ 1។
- បង្ហាញ Formula មួយជំហានម្ដងៗ។
- បង្ហាញ Dice លទ្ធផល 1 ដល់ 6។
- បញ្ចប់ដោយបង្ហាញ Function `randomBetween()`។

**Code Display:**

```javascript
console.log(Math.random());
console.log(Math.random());
console.log(Math.random());
```

**Voice Over:**

ឥឡូវនេះ យើងមកស្គាល់ Method មួយដែលគួរឱ្យចាប់អារម្មណ៍ គឺ `Math.random()`។

វាជា Method ដែលប្រើសម្រាប់បង្កើតលេខចៃដន្យ។

តម្លៃដែលវាបង្កើតបាន គឺចាប់ពី 0 រហូតដល់តិចជាង 1។

រាល់ពេលដែលយើងហៅ Math.random លទ្ធផលអាចខុសគ្នា។

ប៉ុន្តែជាញឹកញាប់ យើងមិនចង់បានតែលេខចន្លោះពី 0 ដល់ 1 ទេ។ យើងចង់បានលេខចៃដន្យក្នុងជួរជាក់លាក់មួយ។

ឧទាហរណ៍ យើងចង់បង្កើតលេខចៃដន្យពី 1 ដល់ 6 ដូចជាការបោះគ្រាប់ឡុកឡាក់។

**Code Display:**

```javascript
let dice = Math.floor(Math.random() * 6) + 1;

console.log("Dice: " + dice);
```

**Visual & Motion:**

- បង្ហាញ Formula៖ `Math.floor(Math.random() * 6) + 1`
- Highlight លំដាប់ការគណនា។
- Dice វិល ហើយបង្ហាញលេខណាមួយពី 1 ដល់ 6។

**Voice Over:**

យើងប្រើ Math.random គុណនឹង 6 បន្ទាប់មកប្រើ Math.floor ដើម្បីបង្គត់ចុះ ហើយបូក 1 ដើម្បីទទួលបានលេខចាប់ពី 1 ដល់ 6។

យើងក៏អាចប្រើវិធីដូចគ្នានេះ ដើម្បីបង្កើតលេខចៃដន្យពី 1 ដល់ 100 ផងដែរ។

**Code Display:**

```javascript
let score = Math.floor(Math.random() * 100) + 1;

console.log("Score: " + score);
```

**Voice Over:**

ដើម្បីងាយស្រួលប្រើឡើងវិញ យើងអាចបង្កើត Function មួយឈ្មោះ `randomBetween()` ដែលទទួលយកតម្លៃ min និង max។

**Code Display:**

```javascript
function randomBetween(min, max) {
  return Math.floor(Math.random() * (max - min + 1)) + min;
}

console.log(randomBetween(1, 10));
console.log(randomBetween(50, 100));
```

**Voice Over:**

បន្ទាប់មក យើងអាចហៅ Function នេះ ដើម្បីទទួលបានលេខចៃដន្យក្នុងជួរដែលយើងចង់បាន។

Math.random ត្រូវបានប្រើប្រាស់ច្រើននៅក្នុង Game ដូចជា ការបោះគ្រាប់ឡុកឡាក់ ការបង្កើតសត្រូវចៃដន្យ ឬការចាប់រង្វាន់។

---

## SCENE 6 – MATH.POW & MATH.SQRT

**Timeline:** 5:10 – 5:55

**Visual & Motion:**

- បង្ហាញរូបភាព Square និងលេខ 2², 3³។
- បង្ហាញ Animation គុណលេខជាបន្តបន្ទាប់។
- ប្ដូរទៅរូបភាព Square Root។
- បង្ហាញឧទាហរណ៍ √25 = 5 និង √144 = 12។

**Code Display:**

```javascript
console.log(Math.pow(2, 10)); // 1024
console.log(Math.pow(3, 3)); // 27

console.log(2 ** 10); // 1024
```

**Voice Over:**

បន្តមកទៀត Math Object ក៏មាន Methods សម្រាប់គណនាស្វ័យគុណ និងឫសការ៉េផងដែរ។

ទីមួយ គឺ `Math.pow()`។

វាទទួលយកតម្លៃពីរ គឺ base និង exponent ដើម្បីគណនាស្វ័យគុណ។

ឧទាហរណ៍ Math.pow(2, 10) មានន័យថា 2 លើកជាស្វ័យគុណ 10 ហើយលទ្ធផលគឺ 1024។

យើងក៏អាចប្រើសញ្ញា `**` ជំនួស Math.pow បានដែរ។

**Code Display:**

```javascript
console.log(Math.sqrt(25)); // 5
console.log(Math.sqrt(144)); // 12
console.log(Math.sqrt(2)); // 1.4142...
```

**Voice Over:**

ទីពីរ គឺ `Math.sqrt()` ដែលប្រើសម្រាប់គណនាឫសការ៉េ។

ឧទាហរណ៍ ឫសការ៉េនៃ 25 គឺ 5 ហើយឫសការ៉េនៃ 144 គឺ 12។

---

## SCENE 7 – NUMBER METHODS

**Timeline:** 5:55 – 6:40

**Visual & Motion:**

- បង្ហាញ Variable ដែលមានតម្លៃ Number។
- Highlight `toFixed()` និងលទ្ធផលទសភាគ។
- បង្ហាញ String `"42"` ប្ដូរទៅ Number `42`។
- បង្ហាញ `parseInt()` និង `parseFloat()` ដោយ Highlight លេខដែលត្រូវបានយកចេញពី String។

**Code Display:**

```javascript
let pi = 3.14159265;

console.log(pi.toFixed(2)); // "3.14"
console.log(pi.toFixed(4)); // "3.1416"
console.log(pi.toFixed(0)); // "3"
```

**Voice Over:**

ក្រៅពី Math Object តម្លៃ Number ក៏មាន Methods និង Functions ដែលជួយយើងគ្រប់គ្រងលេខផងដែរ។

ដំបូង គឺ `toFixed()`។

វាប្រើសម្រាប់កំណត់ចំនួនខ្ទង់ទសភាគដែលយើងចង់បង្ហាញ។

ឧទាហរណ៍ បើយើងប្រើ toFixed(2) នោះលេខនឹងបង្ហាញពីរខ្ទង់ទសភាគ។

**Code Display:**

```javascript
let strNum = "42";
let num = Number(strNum);

console.log(num + 8); // 50
console.log(typeof num); // "number"
```

**Voice Over:**

បន្ទាប់មក យើងមាន `Number()` ដែលប្រើសម្រាប់បម្លែង String ទៅជា Number។

ឧទាហរណ៍ តម្លៃ "42" ដើមឡើយជាអក្សរ។ បន្ទាប់ពីប្រើ Number() វានឹងក្លាយជាលេខ 42 ហើយយើងអាចយកវាទៅគណនាបាន។

**Code Display:**

```javascript
console.log(parseInt("42px")); // 42
console.log(parseFloat("3.14em")); // 3.14
console.log(parseInt("abc")); // NaN
```

**Voice Over:**

យើងក៏មាន `parseInt()` និង `parseFloat()` ផងដែរ។

parseInt ប្រើសម្រាប់យកលេខគត់ចេញពី String ចំណែក parseFloat ប្រើសម្រាប់យកលេខដែលមានខ្ទង់ទសភាគ។

ឧទាហរណ៍ parseInt("42px") នឹងទទួលបាន 42 ហើយ parseFloat("3.14em") នឹងទទួលបាន 3.14។

ប៉ុន្តែប្រសិនបើ String មិនចាប់ផ្ដើមដោយទម្រង់លេខដែលអាចបម្លែងបាន ដូចជា "abc" នោះលទ្ធផលនឹងជា NaN។

---

## SCENE 8 – REAL-LIFE EXAMPLE: SIMPLE CALCULATOR

**Timeline:** 6:40 – 7:20

**Visual & Motion:**

- បង្ហាញ Calculator UI។
- បង្ហាញ Function `calculate()` នៅក្នុង Code Editor។
- Highlight Switch Case តាម Operator នីមួយៗ។
- បង្ហាញលទ្ធផល +, −, × និង ÷។
- នៅពេលចែកនឹងសូន្យ បង្ហាញសារ Error ជំនួសលទ្ធផល។

**Code Display:**

```javascript
function calculate(a, b, operator) {
  switch (operator) {
    case "+":
      return a + b;

    case "-":
      return a - b;

    case "*":
      return a * b;

    case "/":
      if (b === 0) {
        return "❌ មិនអាចចែកដោយ 0!";
      }
      return (a / b).toFixed(2);

    default:
      return "❌ Operator មិនស្គាល់!";
  }
}
```

**Voice Over:**

ដើម្បីយល់កាន់តែច្បាស់ តោះមកមើលឧទាហរណ៍ជាក់ស្ដែងមួយ។

យើងនឹងបង្កើត Function ឈ្មោះ calculate សម្រាប់គណនាលេខពីរ។

Function នេះទទួលយកតម្លៃបី គឺលេខទីមួយ លេខទីពីរ និង Operator ដែលយើងចង់ប្រើ។

បន្ទាប់មក Switch នឹងពិនិត្យ Operator ថាតើវាជាបូក ដក គុណ ឬចែក។

ក្នុងករណីចែក យើងត្រូវពិនិត្យបន្ថែមថា លេខទីពីរមិនស្មើនឹងសូន្យ ដើម្បីជៀសវាងការចែកនឹងសូន្យ។

**Code Display:**

```javascript
console.log(calculate(10, 3, "+")); // 13
console.log(calculate(10, 3, "-")); // 7
console.log(calculate(10, 3, "*")); // 30
console.log(calculate(10, 3, "/")); // "3.33"
console.log(calculate(10, 0, "/")); // Error
```

**Visual & Motion:**

- បង្ហាញលទ្ធផលមួយៗនៅលើ Calculator។
- ចុងក្រោយ Highlight សារ `មិនអាចចែកដោយ 0!`។

**Voice Over:**

ដូចដែលយើងឃើញ យើងអាចប្រើ Function តែមួយ ដើម្បីគណនាបានច្រើនប្រភេទ។

នេះជាឧទាហរណ៍មួយនៃការប្រើប្រាស់ JavaScript សម្រាប់បង្កើតកម្មវិធីគណនាលេខសាមញ្ញ។

---

## SCENE 9 – RECAP & CLOSING

**Timeline:** 7:20 – 8:00

**Visual & Motion:**

- បង្ហាញ Summary Card ដោយបង្ហាញ Methods ជាក្រុមៗ។
- Highlight Method មួយៗតាមសំឡេងនិយាយ។
- បង្ហាញ Code Cheat Sheet រយៈពេលខ្លី។
- បង្ហាញ Title `Next Lesson: Arrays`។
- បញ្ចប់ដោយ Outro Animation។

**Voice Over:**

សរុបមក នៅក្នុងមេរៀនថ្ងៃនេះ យើងបានសិក្សាអំពី Numbers & Math នៅក្នុង JavaScript។

យើងបានស្គាល់ NaN និងការប្រើ isNaN សម្រាប់ពិនិត្យតម្លៃ NaN។

យើងបានរៀន Math.round, Math.floor និង Math.ceil សម្រាប់បង្គត់លេខ។

Math.max និង Math.min សម្រាប់រកលេខធំបំផុត និងតូចបំផុត។

Math.abs សម្រាប់រកតម្លៃដាច់ខាត។

Math.random សម្រាប់បង្កើតលេខចៃដន្យ។

Math.pow និង Math.sqrt សម្រាប់គណនាស្វ័យគុណ និងឫសការ៉េ។

ហើយចុងក្រោយ យើងបានរៀន toFixed, Number, parseInt និង parseFloat សម្រាប់គ្រប់គ្រង និងបម្លែងលេខ។

**Code Display – Quick Cheat Sheet:**

```javascript
console.log(Math.round(4.6)); // 5
console.log(Math.floor(4.9)); // 4
console.log(Math.max(1, 5, 3)); // 5
console.log(Math.abs(-10)); // 10
console.log(Math.random()); // 0.xxxx
console.log((3.14159).toFixed(2)); // "3.14"
console.log(Number("42")); // 42
```

**Voice Over:**

JavaScript Math Object ជួយឱ្យយើងគ្រប់គ្រងលេខ និងធ្វើការគណនាបានកាន់តែងាយស្រួល។

ត្រៀមខ្លួនរួចហើយឬនៅ?

នៅក្នុងវីដេអូបន្ទាប់ យើងនឹងបន្តរៀនអំពី Arrays ដែលជាវិធីសាស្ត្រសម្រាប់រក្សាទុកទិន្នន័យច្រើនក្នុង Variable តែមួយ។

ជួបគ្នានៅវីដេអូក្រោយ!

---

## PRODUCTION NOTES

- **Code Animation:** ប្រើ Typewriter ឬ Reveal-by-line សម្រាប់ Code ហើយ Highlight Method ដែលកំពុងពន្យល់។
- **Number Animation:** ប្រើ Motion Graphics សម្រាប់លេខ និងលទ្ធផលគណនា ដើម្បីឱ្យសិស្សងាយយល់។
- **Transitions:** ប្រើ Smooth Slide ឬ Fade រវាង Methods នីមួយៗ។
- **Voice Over:** អានក្នុងល្បឿនមធ្យម ដោយផ្អាកបន្តិចនៅពេលបង្ហាញ Code និងលទ្ធផល។
- **Sound Effects:** ប្រើសំឡេងស្រាលៗសម្រាប់ Number Pop-up, Dice Roll និង Calculator Result។
- **Code Readability:** កុំបង្ហាញ Code ច្រើនពេកក្នុងពេលតែមួយ។ បែងចែកជា Block តូចៗតាមការពន្យល់។
