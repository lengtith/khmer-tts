#@title Part 4: record only scenes 06, 07, 15, 17
import json, os, shutil, subprocess, time
from google.colab import files

VO_TEXT = {
    "06": "បន្ទាប់មក យើងចង់ឱ្យ Layout មានពីរផ្នែក គឺខាងឆ្វេង និងខាងស្ដាំ។ ដូច្នេះ យើងសាកល្បងដាក់ពណ៌សិន។ នៅក្នុង Class About-image យើងដាក់ Background Color ពណ៌ក្រហម ហើយកំណត់ វីត និង ហៃ បួនរយហាសិប ភីកសែល។ ចំណែកឯ Class About-content យើងដាក់ Background Color ពណ៌បៃតង និងកំណត់ទំហំដូចគ្នា។ បន្ទាប់មក យើងទៅមើលលទ្ធផលនៅលើ Browser សិន។",
    "07": "យើងឃើញថា ប្រអប់ទាំងពីរនៅពីលើ និងពីក្រោមគ្នា។ ដើម្បីឱ្យវាបង្ហាញនៅខាងឆ្វេង និងខាងស្ដាំ យើងត្រូវកំណត់ Style នៅក្នុង Class About-container។ យើងកំណត់ Display ជា Flex និង Align Items ជា Center។ បន្ទាប់មក យើងដាក់ Gap។ ប៉ែតសិប ភីកសែល ដើម្បីទុកចន្លោះរវាងប្រអប់ទាំងពីរ និងកំណត់ Margin សូន្យ Auto។",
    "15": "បន្ទាប់មក យើងកំណត់ Style ឱ្យ Paragraph ដោយប្រើ Selector About-content P។ យើងកំណត់ Font Size មួយក្បៀសសូន្យប្រាំ អរអ៊ីអឹម និង Line ហៃ មួយក្បៀសប្រាំបី ដើម្បីឱ្យចន្លោះបន្ទាត់ងាយស្រួលអាន។ បន្ទាប់មក យើងដាក់អក្សរពណ៌ស និង Margin Bottom សែសិប ភីកសែល ដើម្បីទុកគម្លាតពី Card ខាងក្រោម។",
    "17": "យើងចូលមក ហ្វាល់ ស្តាយ ដោត ស៊ីអេសអេស ដើម្បីតុបតែង Card ដែលមើលទៅដូចកញ្ចក់ថ្លា។ ដំបូង យើងលុប Style សាកល្បងចេញ ហើយដាក់ Background ពណ៌សថ្លា ដោយប្រើ RGBA។ យើងបន្ថែម Backdrop Filter Blur ដប់ ភីកសែល និង Border មួយ ភីកសែល។ យើងកំណត់ Padding ម្ភៃប្រាំ ភីកសែល និង Border Radius ដប់ប្រាំ ភីកសែល។ យើងដាក់ Text Align Center និង Flex មួយ។ ចុងក្រោយ យើងបន្ថែម Transition សូន្យក្បៀសបី វិនាទី។",
}
TAKES, SEED = 6, 7777

AD = "/content/khmer-tts/ad_motion"
PKG = "css/portfolio_part4_fix"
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
    run = "/content/part4_changed"
    shutil.rmtree(run, ignore_errors=True)
    shutil.copytree(VO, f"{run}/vo")
    shutil.copytree(f"{AD}/{PKG}/out", f"{run}/out")
    z = shutil.make_archive(run, "zip", run)
    if os.path.isdir("/content/drive/MyDrive"):
        shutil.copy(z, f"/content/drive/MyDrive/part4_changed_{time.strftime('%Y%m%d-%H%M%S')}.zip")
    files.download(z)
