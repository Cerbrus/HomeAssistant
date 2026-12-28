import subprocess
import sys
from pathlib import Path

FADE = 0.5
SONG = [(0.48, 96.7), (114.68, 121.5)]
SPLICE = 0.02
folder = Path(sys.argv[1])
music = folder.parent / "music.mp3"
scenes = sorted(folder.glob("[0-9][0-9]-*.mp4"))


def length_of(file):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", file]))


lengths = [length_of(scene) for scene in scenes]
filters, last, start = [], "0:v", 0
for i, length in enumerate(lengths[:-1], 1):
    start += length - FADE
    filters.append(f"[{last}][{i}:v]xfade=transition=fade:duration={FADE}:offset={start:.3f}[v{i}]")
    last = f"v{i}"
total = start + lengths[-1]
filters.append(f"[{last}]fade=in:0:30,fade=out:st={total - 0.7:.3f}:d=0.7,format=yuv420p[out]")

inputs = [part for scene in scenes for part in ("-i", scene)]
sound = []
if music.exists():
    inputs += ["-i", music]
    filters += [f"[{len(scenes)}:a]atrim={start}:{end},asetpts=PTS-STARTPTS[a{i}]" for i, (start, end) in enumerate(SONG)]
    filters.append(f"[a0][a1]acrossfade=d={SPLICE}:c1=tri:c2=tri,apad,atrim=0:{total:.3f},afade=out:st={total - 0.7:.3f}:d=0.7[sound]")
    sound = ["-map", "[sound]", "-c:a", "aac", "-b:a", "256k"]
colours = ["-color_range", "tv", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709"]
video = folder / "demo-2160p.mp4"
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", ";".join(filters), "-map", "[out]", *sound, "-r", "60", "-c:v", "libx264", "-preset", "fast", "-crf", "20", *colours, "-movflags", "+faststart", video], check=True)
print(f"{video}: {total:.1f} s, {video.stat().st_size / 1e6:.0f} MB")
