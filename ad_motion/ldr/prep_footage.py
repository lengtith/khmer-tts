"""Extract source 140–292 s at 30 fps, full 2560x1440, to ldr/out/cache/%06d.jpg.
Frame n (1-based) = source time 140 + (n-1)/30.   cd ad_motion && ../.venv/bin/python ldr/prep_footage.py"""
import pathlib, subprocess
D = pathlib.Path(__file__).parent
SRC = "/Users/sareuon/Documents/Videos/seksaahub/Video_Tutorials/1_LDR_Sensor_Video/lastest_LDR_Sensor.mp4"
T0, T1 = 140.0, 292.0
CACHE = D / "out" / "cache"
if __name__ == "__main__":
    CACHE.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(T0), "-i", SRC, "-t", str(T1 - T0),
                    "-vf", "fps=30", "-q:v", "2", str(CACHE / "%06d.jpg")], check=True)
    print(len(list(CACHE.glob("*.jpg"))), "frames")
