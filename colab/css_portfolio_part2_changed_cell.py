#@title Part 2: record only the changed scenes
import json, os, shutil, subprocess, time
from google.colab import files

VO_TEXT = {
    "00": "សួស្តីអ្នកទាំងអស់គ្នា។ នៅក្នុងវីដេអូមុន យើងបានរៀបចំ Project Portfolio របស់យើងរួចហើយ។ សម្រាប់វីដេអូនេះ យើងនឹងបន្តបង្កើត Hero Section ដោយប្រើ អេចធីអឹមអិល និង CSS។ Hero Section គឺជាផ្នែកដំបូងនៃ Portfolio Website របស់យើង។",
    "01": "ជាដំបូង យើងមកមើលរូបរាង Hero Section ដែលយើងនឹងបង្កើតទាំងអស់គ្នា។ Hero Section នេះ មាន Background ជារូបភាព ហើយ Content ត្រូវបានបែងចែកជាពីរផ្នែក។ ផ្នែកខាងឆ្វេង សម្រាប់បង្ហាញព័ត៌មានណែនាំខ្លួន និង ប៊ូតុង។ ចំណែកឯផ្នែកខាងស្ដាំ សម្រាប់បង្ហាញរូបភាព ប្រូហ្វាល់ របស់យើង។",
    "02": "អញ្ចឹង ឥឡូវនេះ យើងចាប់ផ្ដើមសរសេរ អេចធីអឹមអិល សម្រាប់ Hero Section។ ដំបូង យើងលុប Paragraph ដែលយើងបានសាកល្បងពីវីដេអូមុនចេញសិន។ បន្ទាប់មក យើងបង្កើត Tag Section មួយ ហើយដាក់ Class ឈ្មោះថា Hero-section ដើម្បីងាយស្រួលកំណត់ Style ឱ្យ Hero Section ទាំងមូល។",
    "03": "បន្ទាប់មក នៅខាងក្នុង Section នេះ យើងបង្កើត Div ចំនួនពីរ។ Div ទីមួយ យើងដាក់ Class ឈ្មោះថា Hero-content សម្រាប់ដាក់ Content នៅផ្នែកខាងឆ្វេង។ ចំណែកឯ Div ទីពីរ យើងដាក់ Class ឈ្មោះថា Image-profile សម្រាប់ដាក់រូបភាព ប្រូហ្វាល់ នៅផ្នែកខាងស្ដាំ។",
    "10": "បន្ថែមពីនេះ យើងចង់ឱ្យ Background ងងឹតជាងមុនបន្តិច ដើម្បីឱ្យអក្សរពណ៌សនៅខាងមុខមើលឃើញកាន់តែច្បាស់។ ដូច្នេះ យើងប្រើ លីនៀរ Gradient ដោយដាក់ពណ៌ខ្មៅជា RGBA ដែលអាចកំណត់កម្រិតថ្លាបាន។ យើងសរសេរ លីនៀរ Gradient នៅខាងមុខ URL នៃរូបភាព ដូច្នេះ ស្រទាប់ពណ៌ខ្មៅថ្លានេះ នឹងគ្របពីលើរូបភាព Background។",
    "11": "ឥឡូវនេះ យើងមកបង្កើត Content នៅផ្នែកខាងឆ្វេងវិញម្ដង។ យើងត្រឡប់ទៅ ហ្វាល់ Index ដត អេចធីអឹមអិល វិញ ហើយនៅក្នុង Div ដែលមាន Class Hero-content យើងបង្កើត Tag អេចបួន មួយ ដោយសរសេរថា Welcome to។ បន្ទាប់មក យើងដាក់ឈ្មោះ Heng Rotha នៅក្នុង Tag Span ដើម្បីឱ្យយើងអាចកំណត់ពណ៌ និង Style ឱ្យឈ្មោះនេះដោយឡែក។",
    "12": "បន្ទាប់មក យើងបង្កើត Tag P មួយ សម្រាប់ដាក់អត្ថបទណែនាំខ្លួន។ នៅខាងក្រោម Paragraph នេះ យើងបន្ថែម ប៊ូតុង មួយ ដោយសរសេរថា View My Work។ ដើម្បីងាយស្រួលកំណត់ Style យើងដាក់ Class ឈ្មោះថា ប៊ី ធី អិន ឱ្យ ប៊ូតុង នេះ។",
    "13": "ឥឡូវនេះ យើងទៅមើលលទ្ធផលនៅលើ Browser សិន។ យើងឃើញថា Heading, Paragraph និង ប៊ូតុង បានបង្ហាញនៅក្នុង Hero Section របស់យើងហើយ ប៉ុន្តែវាមិនទាន់ស្អាតនៅឡើយទេ។ ដូច្នេះ យើងនឹងចាប់ផ្ដើមកំណត់ Style ឱ្យ Element នីមួយៗ។",
    "15": "បន្ទាប់មក យើងកំណត់ Style ឱ្យ Heading អេចបួន ដោយប្រើ Selector Hero-content អេចបួន។ យើងកំណត់ Font Size បី អរអ៊ីអឹម ដើម្បីឱ្យអក្សរធំជាងមុន និង Font Weight ប្រាំមួយរយ ដើម្បីឱ្យអក្សរដិត។ បន្ទាប់មក យើងកំណត់ Margin Bottom ម្ភៃ ភីកសែល ដើម្បីទុកចន្លោះនៅខាងក្រោម។ ចុងក្រោយ យើងប្រើ Text Shadow ដើម្បីបន្ថែមស្រមោលឱ្យអក្សរ។",
    "17": "បន្តទៅទៀត យើងកំណត់ Style ឱ្យ Paragraph ដោយប្រើ Selector Hero-content P។ យើងកំណត់ Font Size មួយក្បៀសមួយ អរអ៊ីអឹម ដើម្បីឱ្យអក្សរធំជាងមុនបន្តិច។ បន្ទាប់មក យើងកំណត់ Line Height មួយក្បៀសប្រាំមួយ ដើម្បីបន្ថែមចន្លោះរវាងបន្ទាត់ ឱ្យងាយស្រួលអាន។ ចុងក្រោយ យើងកំណត់ Margin Bottom សាមសិប ភីកសែល។",
    "18": "ឥឡូវនេះ យើងមកកំណត់ Style ឱ្យ ប៊ូតុង វិញម្ដង។ នៅក្នុង Class ប៊ី ធី អិន យើងកំណត់ Background Color ជា Deep Sky Blue។ បន្ទាប់មក យើងដាក់ Padding ដប់ ភីកសែល ខាងលើ និងខាងក្រោម ហើយ ម្ភៃ ភីកសែល ខាងឆ្វេង និងខាងស្ដាំ។ យើងដាក់ Border Radius ម្ភៃ ភីកសែល ដើម្បីឱ្យជ្រុងរបស់ ប៊ូតុង មានរាងមូល។ ចុងក្រោយ យើងកំណត់ Border ជា None ដើម្បីដកស៊ុមចេញ។",
    "19": "បន្ទាប់មក យើងមកធ្វើផ្នែកខាងស្ដាំ គឺរូបភាព ប្រូហ្វាល់ វិញម្ដង។ យើងចូលទៅ ហ្វាល់ Index ដត អេចធីអឹមអិល ហើយនៅក្នុង Div ដែលមាន Class Image-profile យើងបង្កើត Tag Image មួយ។ នៅក្នុង Attribute អេស អរ ស៊ី យើងដាក់ Path ទៅកាន់រូបភាព Image-profile ដែលនៅក្នុង Folder Image។ ចំណែកឯ Attribute Alt យើងសរសេរថា ប្រូហ្វាល់ Picture ដើម្បីពណ៌នាអំពីរូបភាពនេះ។",
    "20": "ឥឡូវនេះ យើងត្រឡប់ទៅ CSS វិញ ដើម្បីកែ Class Image-profile។ ដំបូង យើងលុប Background Color ពណ៌ខៀវចេញ។ បន្ទាប់មក យើងកំណត់ Border Radius ហាសិប ភាគរយ ដើម្បីឱ្យវាមានរាងមូល។ យើងក៏ដាក់ Border ប្រាំ ភីកសែល ប្រភេទ Solid ពណ៌ខៀវស្រាល ជុំវិញរូបភាពផងដែរ។ ចុងក្រោយ យើងប្រើ Overflow Hidden ដើម្បីលាក់ផ្នែកនៃរូបភាពដែលហួសពីស៊ុមមូលនេះ។",
    "22": "ឥឡូវនេះ យើងត្រឡប់ទៅមើលលទ្ធផលចុងក្រោយនៅលើ Browser។ យើងឃើញថា Hero Section របស់យើងមាន Background ជារូបភាព មាន Content នៅខាងឆ្វេង និងមានរូបភាព ប្រូហ្វាល់ រាងមូលនៅខាងស្ដាំ។ អញ្ចឹង Hero Section របស់យើង មានរូបរាងដូច Design ដែលយើងចង់បានហើយ។",
    "23": "សរុបមកវិញ នៅក្នុងវីដេអូនេះ យើងបានបង្កើត Hero Section ដោយប្រើ អេចធីអឹមអិល និង CSS។ យើងបានប្រើ Flexbox ដើម្បីរៀបចំ Layout ប្រើ Background Image និង លីនៀរ Gradient សម្រាប់ផ្ទៃខាងក្រោយ ហើយយើងក៏បានកំណត់ Style ឱ្យ Heading, Paragraph, ប៊ូតុង និងរូបភាព ប្រូហ្វាល់ ផងដែរ។",
}
TAKES, SEED = 6, 7777

AD = "/content/khmer-tts/ad_motion"
PKG = "css/portfolio_part2_fix"
VO = f"{AD}/voices/maly/{PKG}/vo"
lines = [{"id": i, "scene": f"line-{i}", "chunk": n, "vo": vo} for n, (i, vo) in enumerate(VO_TEXT.items())]
for d in (f"{AD}/{PKG}", VO):
    shutil.rmtree(d, ignore_errors=True)
os.makedirs(f"{AD}/{PKG}/out")
json.dump(lines, open(f"{AD}/{PKG}/script.json", "w", encoding="utf-8"), ensure_ascii=False)

p = subprocess.Popen(["/content/khmer-tts/.venv/bin/python", "-u", "-m", "vo_style.record", PKG, PKG, "tutorial", str(SEED)],
                     cwd=AD, env={**os.environ, "VOICE": "maly", "CANDS": str(TAKES), "ONLY": "", "PYTHONUTF8": "1"},
                     stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
for row in p.stdout:
    print(row, end="", flush=True)
print("RECORDING FAILED, see above" if p.wait() else "DONE")

if os.path.isdir(VO):
    run = "/content/part2_changed"
    shutil.rmtree(run, ignore_errors=True)
    shutil.copytree(VO, f"{run}/vo")
    shutil.copytree(f"{AD}/{PKG}/out", f"{run}/out")
    z = shutil.make_archive(run, "zip", run)
    if os.path.isdir("/content/drive/MyDrive"):
        shutil.copy(z, f"/content/drive/MyDrive/part2_changed_{time.strftime('%Y%m%d-%H%M%S')}.zip")
    files.download(z)
