import json
import shutil
import subprocess
import sys
from pathlib import Path

from detail.pack import Packed

HERE = Path(__file__).parent
SOURCE, RESULT = HERE / "build" / "source", HERE.parents[1] / "www" / "house"
DETAIL = HERE / "detail"
STAIRS = ("winding",)
AXES = {"w": "width", "h": "depth", "height3d": "height"}

card = Path(sys.argv[1]).resolve()


def run(tool, *paths):
    subprocess.run(["node", str(card / "tools" / tool), *map(str, paths)], cwd=card, check=True)


shutil.rmtree(SOURCE, ignore_errors=True)
run("convert.ts", "--extra", HERE / "materials.json", HERE / "build" / "config.json", HERE / "build" / "models.json", SOURCE)
for name in STAIRS:
    path = SOURCE / "models" / f"{name}.json"
    path.write_text(json.dumps({**json.loads(path.read_text(encoding="utf-8")), "stairs": True}), encoding="utf-8")
sizes, packed = {}, Packed()
for detailed in sorted((DETAIL / "models").glob("*.json")):
    path = SOURCE / "models" / detailed.name
    plain, fine = (json.loads(file.read_text(encoding="utf-8")) for file in (path, detailed))
    sizes[detailed.stem] = {axis: fine["size"][name] / plain["size"][name] for axis, name in AXES.items()}
    path.write_text(json.dumps({**plain, "size": fine["size"], "parts": [packed.part(part) for part in fine["parts"]]}), encoding="utf-8")
for path in (SOURCE / "floors").glob("*.json"):
    floor = json.loads(path.read_text(encoding="utf-8"))
    for piece in floor["furniture"]:
        for axis, factor in sizes.get(piece["type"], {}).items():
            piece[axis] = round(piece[axis] * factor, 2)
    path.write_text(json.dumps(floor), encoding="utf-8")
packed.save(SOURCE)
run("build-house.ts", SOURCE, RESULT)
for path in RESULT.rglob("*.webp"):
    if not (SOURCE / path.relative_to(RESULT)).exists():
        path.unlink()
