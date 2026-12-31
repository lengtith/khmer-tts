#@title Part 3: record only the changed scenes
import json, os, shutil, subprocess, time
from google.colab import files

VO_TEXT = {
    "00": "សួស្តីអ្នកទាំងអស់គ្នា។ នៅក្នុងវីដេអូនេះ យើងនឹងបន្តពីវីដេអូមុន ដែលយើងបានសរសេរ Hero Section រួចមកហើយ ដោយបង្ហាញ Content នៅផ្នែកខាងឆ្វេង និងរូបភាព Profile នៅផ្នែកខាងស្ដាំ។ សម្រាប់មេរៀននេះ យើងនឹងធ្វើ Responsive Design ដើម្បីឱ្យ Hero Section របស់យើងបង្ហាញបានស្អាតនៅលើ Tablet និង Mobile Phone។",
    "01": "ជាដំបូង យើងមកមើលគំរូ Design សម្រាប់ទម្រង់ Tablet និង Mobile Phone ជាមុនសិន។ នៅលើអេក្រង់ទំហំតូច យើងចង់ឱ្យរូបភាព Profile បង្ហាញនៅផ្នែកខាងលើ ហើយ Content និង ប៊ូតុង បង្ហាញនៅផ្នែកខាងក្រោមវិញ ដោយតម្រឹមនៅចំកណ្ដាល។",
    "03": "ដើម្បីធ្វើ Responsive ឱ្យបានត្រឹមត្រូវ យើងត្រូវគោរពតាមស្តង់ដារទំហំអេក្រង់ ដែលរួមមាន Desktop, Tablet និង Smartphone។ នៅក្នុងវីដេអូនេះ យើងនឹងកំណត់ Style សម្រាប់ទម្រង់ Tablet និង Smartphone រួមគ្នា ដោយប្រើ ម៉ាក់ វីត ត្រឹម មួយពាន់ ម្ភៃ បី ភីកសែល។",
    "04": "អញ្ចឹង ឥឡូវនេះ យើងចូលមកកាន់ ហ្វាល់ ស្តាយ ដោត ស៊ីអេសអេស ហើយចុះមកផ្នែកខាងក្រោមគេ។ ដើម្បីធ្វើ Responsive យើងត្រូវប្រើ Media Query ដោយសរសេរ អែត Media ហើយកំណត់លក្ខខណ្ឌ ម៉ាក់ វីត ស្មើនឹង មួយពាន់ ម្ភៃ បី ភីកសែល។ នេះមានន័យថា រាល់អេក្រង់ណាដែលមានទទឹងតូចជាង ឬស្មើ មួយពាន់ ម្ភៃ បី ភីកសែល នឹងប្រើប្រាស់ Style ដែលស្ថិតនៅខាងក្នុង Block នេះ។",
    "06": "បន្ទាប់មកទៀត យើងបន្ថែម Padding ហាសិប ភីកសែល សម្រាប់លើ និងក្រោម ហើយ ប្រាំភាគរយ សម្រាប់ឆ្វេង និងស្ដាំ ដើម្បីកុំឱ្យ Content ជាប់គែមអេក្រង់ពេក។ ចុងក្រោយ យើងកំណត់ ហៃ ឱ្យជា Auto និង មីន ហៃ ឱ្យស្មើនឹង មួយរយ វី អេច ដើម្បីឱ្យផ្ទៃខាងក្រោយរីកតាមទំហំ Content បានល្អ។",
    "09": "បន្ទាប់មក យើងកំណត់ទំហំអក្សរសម្រាប់ Heading អេចបួន។ យើងប្រើ Selector Hero-content អេចបួន ហើយកំណត់ Font Size ឱ្យមកនៅត្រឹម ពីរក្បៀសពីរ អរអ៊ីអឹម ដើម្បីឱ្យចំណងជើងមានទំហំសមល្មមសម្រាប់អេក្រង់ទូរស័ព្ទ និង Tablet។",
    "11": "ចុងក្រោយ យើងមកបង្រួមទំហំរូបភាព Profile វិញម្ដង។ យើងប្រើ Selector Image-profile ហើយកំណត់ វីត និង ហៃ ឱ្យស្មើនឹង ពីររយហុកសិប ភីកសែល ដូចគ្នា ដើម្បីឱ្យរូបភាពរាងមូលរបស់យើងមិនធំពេកនៅលើអេក្រង់ Mobile។",
}
TAKES, SEED = 6, 7777

AD = "/content/khmer-tts/ad_motion"
PKG = "css/portfolio_part3_fix"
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
    run = "/content/part3_changed"
    shutil.rmtree(run, ignore_errors=True)
    shutil.copytree(VO, f"{run}/vo")
    shutil.copytree(f"{AD}/{PKG}/out", f"{run}/out")
    z = shutil.make_archive(run, "zip", run)
    if os.path.isdir("/content/drive/MyDrive"):
        shutil.copy(z, f"/content/drive/MyDrive/part3_changed_{time.strftime('%Y%m%d-%H%M%S')}.zip")
    files.download(z)
