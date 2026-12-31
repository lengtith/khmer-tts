#@title Part 7: record all 15 scenes
import glob, json, os, shutil, subprocess, time
from google.colab import files
from IPython.display import Audio, display

VO_TEXT = {
    "00": "សួស្តីអ្នកទាំងអស់គ្នា។ នៅក្នុងវីដេអូនេះ យើងនឹងបន្តពីមេរៀនមុន ដោយបង្កើត Footer Section ដែលជាផ្នែកចុងក្រោយនៃ Portfolio Website របស់យើង។ Footer នេះមានផ្ទៃខាងក្រោយពណ៌ខៀវចាស់ មានឈ្មោះ Logo មាន Icon បណ្ដាញសង្គមចំនួនបី និងមានអក្សរ Copyright នៅខាងក្រោម។",
    "01": "ឥឡូវនេះ យើងចូលមកកាន់ ហ្វាល់ Index ដោត អេច ធីអឹមអិល ហើយចុះមកខាងក្រោម Skills Section ដើម្បីបង្កើត Footer Section។ ដំបូង យើងបង្កើត Footer Tag មួយ។ នៅខាងក្នុង យើងដាក់ Heading Tag អេចពីរ សម្រាប់ឈ្មោះ Logo ដោយសរសេរថា Heng Rotha ហើយដាក់ពាក្យ Rotha នៅក្នុង Span Tag។ បន្ទាប់មក យើងបង្កើត Div មួយ សម្រាប់ដាក់ Icon ពី Font Awesome។",
    "02": "ដើម្បីប្រើ Icon របស់ Font Awesome បាន យើងត្រូវភ្ជាប់ Library របស់វាជាមុនសិន។ យើងបើក Browser ហើយស្វែងរកពាក្យ Font Awesome ស៊ីឌីអិន។ បន្ទាប់មក យើងចូលទៅគេហទំព័រ ស៊ីឌីអិន ជេអេស រួច Copy Link Tag របស់ហ្វាល់ All ដោត Min ដោត ស៊ីអេសអេស មក Paste នៅក្នុង Head Tag នៃ ហ្វាល់ Index ដោត អេច ធីអឹមអិល របស់យើង។",
    "03": "បន្ទាប់ពីភ្ជាប់ Library រួចហើយ យើងត្រឡប់មក Div នៅក្នុង Footer វិញ ហើយបង្កើត A Tag ចំនួនបី សម្រាប់ដាក់ Icon បណ្ដាញសង្គម។ យើងចូលទៅគេហទំព័រ Font Awesome ដើម្បីស្វែងរក Icon ចំនួនបី គឺ Facebook, LinkedIn និង GitHub។ បន្ទាប់មក យើង Copy Code របស់ Icon នីមួយៗ មកដាក់នៅខាងក្នុង A Tag ម្ដងមួយៗ។",
    "04": "បន្ទាប់មក នៅខាងក្រោម Div របស់ Icon យើងបន្ថែម Paragraph Tag មួយ សម្រាប់ដាក់អក្សរ Copyright។ ដើម្បីបង្ហាញនិមិត្តសញ្ញា Copyright យើងប្រើ Code ពិសេសរបស់ អេចធីអឹមអិល ដែលហៅថា Entity។ បន្ទាប់ពីនិមិត្តសញ្ញានេះ យើងសរសេរថា ពីរពាន់ម្ភៃប្រាំមួយ Heng Rotha, All Rights Reserved។",
    "05": "ឥឡូវនេះ យើងដាក់ឈ្មោះ Class ឱ្យ Element នៅក្នុង Footer ដើម្បីងាយស្រួលកំណត់ Style។ នៅលើ Footer Tag យើងដាក់ Class ឈ្មោះថា Footer។ នៅលើ អេចពីរ យើងដាក់ Class ឈ្មោះថា Footer-logo។ ចំណែកឯ Div ដែលមាន Icon ទាំងបី យើងដាក់ Class ឈ្មោះថា Social-links។",
    "06": "ឥឡូវនេះ យើងចូលទៅ ហ្វាល់ ស្តាយ ដោត ស៊ីអេសអេស ដើម្បីកំណត់ Style ឱ្យ Footer Section។ ដំបូង នៅក្នុង Class Footer យើងដាក់ Background Color សញ្ញាទ្រង់ជ្រូក សូន្យ ស៊ី មួយ ពីរ ពីរ ពីរ។ យើងកំណត់ Text Align ជា Center ដើម្បីឱ្យអក្សរនៅចំកណ្ដាល។ បន្ទាប់មក យើងដាក់ Padding ហុកសិប ភីកសែល សម្រាប់ខាងលើ និងខាងក្រោម ហើយ សូន្យ សម្រាប់ខាងឆ្វេង និងខាងស្ដាំ។",
    "07": "បន្ទាប់មក យើងកំណត់ Style ឱ្យឈ្មោះ Logo ដោយប្រើ Class Footer-logo។ យើងដាក់ Font Size មួយក្បៀសប្រាំបី អរអ៊ីអឹម, Font Weight ប្រាំមួយរយ និង Margin Bottom ម្ភៃ ភីកសែល។ ចំណែកឯពាក្យ Rotha ដែលនៅក្នុង Span Tag យើងប្ដូរពណ៌ទៅជា Deep Sky Blue។",
    "08": "បន្ទាប់មក យើងរៀបចំ Icon ទាំងបី ដោយប្រើ Class Social-links។ យើងកំណត់ Display ជា Flex និង Justify Content ជា Center ដើម្បីឱ្យ Icon តម្រៀបជាជួរដេកនៅចំកណ្ដាល។ យើងដាក់ Gap ដប់ប្រាំ ភីកសែល ដើម្បីទុកគម្លាតរវាង Icon នីមួយៗ និង Margin Bottom ម្ភៃប្រាំ ភីកសែល ដើម្បីទុកគម្លាតពីអក្សរខាងក្រោម។",
    "09": "ឥឡូវនេះ យើងតុបតែង Icon នីមួយៗឱ្យទៅជាប៊ូតុងរាងមូល ដោយប្រើ Selector Social-links A។ យើងកំណត់ វីត និង ហៃ សែសិបប្រាំ ភីកសែល។ យើងប្រើ Display Flex, Align Items Center និង Justify Content Center ដើម្បីឱ្យ Icon នៅចំកណ្ដាល ហើយដាក់ Border Radius ហាសិបភាគរយ។ បន្ទាប់មក យើងដាក់ Background និង Border ពណ៌សថ្លា, Icon ពណ៌ស, Transition សូន្យក្បៀសបី វិនាទី និង Text Decoration None។",
    "10": "បន្ទាប់មក យើងបន្ថែម Hover Effect ឱ្យ Icon ដោយប្រើ Selector Social-links A Hover។ ពេលយើងដាក់ Mouse លើ Icon យើងចង់ឱ្យ Background និង Border ប្ដូរទៅជាពណ៌ Deep Sky Blue ហើយ Icon ប្ដូរទៅជាពណ៌ខៀវចាស់ ដូចផ្ទៃខាងក្រោយរបស់ Footer។ យើងក៏បន្ថែម Box Shadow ពណ៌ខៀវស្រាល ដើម្បីឱ្យមានស្រមោលនៅខាងក្រោម។",
    "11": "បន្ទាប់មក យើងកំណត់ Style ឱ្យអក្សរ Copyright ដោយប្រើ Selector Footer P។ យើងដាក់អក្សរពណ៌ប្រផេះ សញ្ញាទ្រង់ជ្រូក ប្រាំមួយ បួន ប្រាំពីរ បួន ប្រាំបី ប៊ី និង Font Size សូន្យក្បៀសប្រាំបួន អរអ៊ីអឹម។ ឥឡូវនេះ យើងទៅមើលលទ្ធផលនៅលើ Browser សិន។",
    "12": "ចុងក្រោយ យើងចង់ឱ្យ Icon អណ្ដែតឡើងលើបន្តិច នៅពេលយើងដាក់ Mouse លើវា។ ដូច្នេះ យើងត្រឡប់មក Selector Social-links A Hover វិញ ហើយបន្ថែម Transform ជា Translate Y ដក ប្រាំ ភីកសែល។ ឥឡូវនេះ ពេលយើងដាក់ Mouse លើ Icon វាអណ្ដែតឡើងលើ ហើយមានស្រមោលពណ៌ខៀវយ៉ាងស្អាត។",
    "13": "អូខេ។ ឥឡូវនេះ យើងបានបង្កើត Portfolio Website របស់យើងរួចរាល់ហើយ។ ចាប់ពី Hero Section, About Section, Skills Section រហូតដល់ Footer Section សុទ្ធតែបង្ហាញបានស្អាតនៅលើ Desktop។ ហើយនៅលើ Tablet និង Mobile Phone, Website របស់យើងក៏ Responsive បានល្អផងដែរ។",
    "14": "អញ្ចឹង នេះជាវីដេអូចុងក្រោយ នៃការបង្កើត Portfolio Website របស់យើង។ សូមអរគុណអ្នកទាំងអស់គ្នា ដែលបានតាមដានតាំងពីដើមរហូតដល់ចប់។ សូមជូនពរឱ្យអ្នកទាំងអស់គ្នាសំណាងល្អ ហើយជួបគ្នានៅគម្រោងបន្ទាប់។",
}
TAKES, SEED = 6, 7777
REDO = []   # [] = record all scenes. To redo some: REDO = ["02", "09"] and change SEED

AD = "/content/khmer-tts/ad_motion"
PKG = "css/portfolio_part7"
VO = f"{AD}/voices/maly/{PKG}/vo"
OUT = f"{AD}/{PKG}/out"
IDS = list(VO_TEXT)
assert all(i in IDS for i in REDO), f"REDO must use scene ids from {IDS}"

# Keep a copy of any earlier recording before touching it
stamp = time.strftime("%Y%m%d-%H%M%S")
for src, name in ((VO, "vo"), (OUT, "out")):
    if os.path.isdir(src):
        shutil.copytree(src, f"/content/part7_backup/{stamp}/{name}")

if REDO:   # scenes that never got a good take are added by themselves
    todo = [n for n, i in enumerate(IDS) if i in REDO or not os.path.exists(f"{OUT}/vo_chunk_{n}/full.wav")]
    for n in todo:
        for c in glob.glob(f"{OUT}/vo_chunk_{n}/cand_*.wav"):
            os.remove(c)
else:
    todo = list(range(len(IDS)))
    for d in (f"{AD}/{PKG}", VO):
        shutil.rmtree(d, ignore_errors=True)
os.makedirs(OUT, exist_ok=True)
if os.path.exists(f"{OUT}/vo_report.txt"):
    os.remove(f"{OUT}/vo_report.txt")
lines = [{"id": i, "scene": f"line-{i}", "chunk": n, "vo": vo} for n, (i, vo) in enumerate(VO_TEXT.items())]
with open(f"{AD}/{PKG}/script.json", "w", encoding="utf-8") as f:
    json.dump(lines, f, ensure_ascii=False)

# Record
start = time.time()
print("Recording scenes:", ", ".join(IDS[n] for n in todo))
p = subprocess.Popen(["/content/khmer-tts/.venv/bin/python", "-u", "-m", "vo_style.record", PKG, PKG, "tutorial", str(SEED)],
                     cwd=AD, env={**os.environ, "VOICE": "maly", "CANDS": str(TAKES),
                                  "ONLY": ",".join(map(str, todo)), "PYTHONUTF8": "1"},
                     stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8")
for row in p.stdout:
    print(row, end="", flush=True)
print("RECORDING FAILED, see above" if p.wait() else "RECORDING FINISHED")

# Report
report = f"{OUT}/vo_report.txt"
print("\n===== REPORT =====")
print(open(report, encoding="utf-8").read() if os.path.exists(report) else "No report: the recording did not finish.")

# Listen: the final voice; if a scene has none, its test takes
missing = []
for n, (i, text) in enumerate(VO_TEXT.items()):
    wav = f"{VO}/{i}.wav"
    print(f"\n===== SCENE {i} =====\n{text}")
    if os.path.exists(wav):
        old = n in todo and os.path.getmtime(wav) < start
        print("OLD VOICE KEPT: the new takes were rejected" if old else "FINAL VOICE")
        display(Audio(wav))
    else:
        missing.append(i)
        print("NO FINAL VOICE. Test takes, only for listening:")
        for c in sorted(glob.glob(f"{OUT}/vo_chunk_{n}/cand_*.wav")):
            print(os.path.basename(c))
            display(Audio(c))
print("\nSCENES WITH NO VOICE:", missing or "none")

# Download the final voices and the report
run = "/content/part7_voice"
shutil.rmtree(run, ignore_errors=True)
shutil.copytree(OUT, f"{run}/out", ignore=shutil.ignore_patterns("cand_*"))
if os.path.isdir(VO):
    shutil.copytree(VO, f"{run}/vo")
z = shutil.make_archive(run, "zip", run)
if os.path.isdir("/content/drive/MyDrive"):
    shutil.copy(z, f"/content/drive/MyDrive/part7_voice_{stamp}.zip")
files.download(z)
