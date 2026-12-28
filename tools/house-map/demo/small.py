import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

QUALITY = {1080: 23, 720: 24}
folder = Path(sys.argv[1])
source = folder / "demo-2160p.mp4"
colours = ["-color_range", "tv", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709"]


def shrink(size):
    height, quality = size
    video = folder / f"demo-{height}p.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", source, "-vf", f"scale=-2:{height}:flags=lanczos", "-r", "30", "-c:v", "libx264", "-preset", "slow", "-crf", str(quality), "-threads", "6", *colours, "-c:a", "copy", "-movflags", "+faststart", video], check=True)
    return f"{video}: {video.stat().st_size / 1e6:.0f} MB"


with ThreadPoolExecutor() as pool:
    for line in pool.map(shrink, QUALITY.items()):
        print(line)
