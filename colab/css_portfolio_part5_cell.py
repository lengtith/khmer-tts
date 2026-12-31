#@title Part 5: record all 10 scenes
import json, os, shutil, subprocess, time
from google.colab import files

VO_TEXT = {
    "00": "សួស្តីអ្នកទាំងអស់គ្នា។ នៅក្នុងវីដេអូនេះ យើងនឹងបន្តពីមេរៀនមុន ដោយធ្វើ Responsive ឱ្យ About Section។ នៅលើ Desktop, About Section របស់យើងបង្ហាញរូបភាពនៅខាងឆ្វេង និង Content នៅខាងស្ដាំ ដោយមាន Card ចំនួនបីនៅខាងក្រោមអត្ថបទ។",
    "01": "ឥឡូវនេះ យើងមកមើលគំរូ Design ដែលយើងចង់បង្ហាញនៅលើ Tablet និង Mobile Phone។ នៅលើអេក្រង់តូច យើងចង់ឱ្យរូបភាពនៅខាងលើ និង Content នៅខាងក្រោម ដោយតម្រឹមនៅចំកណ្ដាល។ ចំណែកឯ Card ទាំងបី តម្រៀបជាជួរឈរ ដោយ Card នីមួយៗលាតពេញទទឹងអេក្រង់។",
    "02": "ប៉ុន្តែ នៅពេលយើងមើល About Section របស់យើងនៅលើ Tablet ឬ Mobile Phone ឥឡូវនេះ យើងឃើញថា រូបភាព និង Card មិនទាន់បង្ហាញបានត្រឹមត្រូវនៅឡើយទេ ដោយរូបភាពរួញតូចពេក ហើយ Card ទាំងបីចង្អៀតណែនគ្នា។ ដូច្នេះ យើងត្រូវសរសេរ CSS ដើម្បីធ្វើ Responsive ឱ្យវា។",
    "03": "អញ្ចឹង ឥឡូវនេះ យើងចូលមកកាន់ ហ្វាល់ ស្តាយ ដោត ស៊ីអេសអេស នៅខាងក្នុង អែត Media ដែលយើងបានកំណត់ ម៉ាក់ វីត មួយពាន់ម្ភៃបី ភីកសែល។ ដំបូង យើងដាក់ Comment ថា About Section ដើម្បីងាយស្រួលមើល។ បន្ទាប់មក យើងសរសេរ Class About-section ហើយកំណត់ Padding ហុកសិប ភីកសែល សម្រាប់ខាងលើ និងខាងក្រោម ហើយ ប្រាំភាគរយ សម្រាប់ខាងឆ្វេង និងខាងស្ដាំ។",
    "04": "បន្ទាប់មក យើងសរសេរ Class About-container ហើយកំណត់ Flex Direction ជា Column ដើម្បីឱ្យរូបភាព និង Content តម្រៀបពីលើចុះក្រោម។ យើងក៏កំណត់ Text Align ជា Center ដើម្បីឱ្យអក្សរនៅចំកណ្ដាល និងដាក់ Gap សែសិប ភីកសែល ដើម្បីទុកគម្លាតរវាងរូបភាព និង Content។",
    "05": "ឥឡូវនេះ យើងទៅមើលលទ្ធផលនៅលើ Browser សិន។ យើងឃើញថា រូបភាពបានឡើងទៅខាងលើ ហើយ Content About Me នៅខាងក្រោមរួចហើយ។ ប៉ុន្តែ Card ទាំងបីមិនទាន់បង្ហាញត្រឹមត្រូវទេ ព្រោះយើងចង់ឱ្យវាតម្រៀបជាជួរឈរ ហើយមានទទឹងពេញ មួយរយភាគរយ ដូចនៅក្នុងគំរូ។",
    "06": "ដូច្នេះ យើងត្រឡប់មក ហ្វាល់ ស្តាយ ដោត ស៊ីអេសអេស វិញ ហើយនៅក្នុង អែត Media យើងបន្ថែម Class Card-info។ យើងកំណត់ Flex Wrap ជា Wrap ដើម្បីឱ្យ Card អាចចុះបន្ទាត់បាននៅពេលអេក្រង់តូច។ យើងកំណត់ Justify Content ជា Center និង Gap ដប់ប្រាំ ភីកសែល។ ចុងក្រោយ នៅក្នុង Class Card យើងកំណត់ មីន វីត មួយរយភាគរយ ដើម្បីឱ្យ Card នីមួយៗលាតពេញមួយជួរ។",
    "07": "ឥឡូវនេះ យើងទៅមើលលទ្ធផលចុងក្រោយនៅលើ Browser ទាំងអស់គ្នា។ យើងឃើញថា នៅលើអេក្រង់ Tablet និង Mobile Phone, About Section របស់យើងមានរូបភាពនៅខាងលើ មានអត្ថបទ About Me តម្រឹមនៅចំកណ្ដាល ហើយ Card ទាំងបីតម្រៀបជាជួរឈរយ៉ាងស្អាត។",
    "08": "សរុបមកវិញ នៅក្នុងវីដេអូនេះ យើងបានធ្វើ Responsive ឱ្យ About Section ដោយប្រើ Flex Direction Column ដើម្បីតម្រៀបរូបភាព និង Content ពីលើចុះក្រោម។ យើងក៏បានប្រើ Flex Wrap និង មីន វីត មួយរយភាគរយ ដើម្បីឱ្យ Card ទាំងបីតម្រៀបជាជួរឈរយ៉ាងស្អាតនៅលើអេក្រង់តូច។",
    "09": "អញ្ចឹង វីដេអូនេះមានតែប៉ុណ្ណឹងទេ។ យើងនឹងជួបគ្នានៅវីដេអូបន្ទាប់ ដែលយើងនឹងបន្តបង្កើត Skills Section។ សូមអរគុណសម្រាប់ការទស្សនា។",
}
TAKES, SEED = 6, 7777

AD = "/content/khmer-tts/ad_motion"
PKG = "css/portfolio_part5"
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

# Listen here
from IPython.display import Audio, display
report = f"{AD}/{PKG}/out/vo_report.txt"
print(open(report, encoding="utf-8").read() if os.path.exists(report) else "No report: the recording did not finish.")
for i, text in VO_TEXT.items():
    print(f"\nSCENE {i}: {text}")
    wav = f"{VO}/{i}.wav"
    if os.path.exists(wav):
        display(Audio(wav))
    else:
        print("   NOT RECORDED")

if os.path.isdir(VO):
    run = "/content/part5_voice"
    shutil.rmtree(run, ignore_errors=True)
    shutil.copytree(VO, f"{run}/vo")
    shutil.copytree(f"{AD}/{PKG}/out", f"{run}/out")
    z = shutil.make_archive(run, "zip", run)
    if os.path.isdir("/content/drive/MyDrive"):
        shutil.copy(z, f"/content/drive/MyDrive/part5_voice_{time.strftime('%Y%m%d-%H%M%S')}.zip")
    files.download(z)
