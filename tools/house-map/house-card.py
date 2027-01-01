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
sizes = {}
details = {path.stem: json.loads(path.read_text(encoding="utf-8")) for path in sorted((DETAIL / "models").glob("*.json"))}
packed = Packed(details)
for name, fine in details.items():
    path = SOURCE / "models" / f"{name}.json"
    plain = json.loads(path.read_text(encoding="utf-8"))
    sizes[name] = {axis: fine["size"][side] / plain["size"][side] for axis, side in AXES.items()}
    path.write_text(json.dumps({**plain, "size": fine["size"], "parts": [packed.part(part) for part in fine["parts"]]}), encoding="utf-8")
for path in (SOURCE / "floors").glob("*.json"):
    floor = json.loads(path.read_text(encoding="utf-8"))
    for piece in floor["furniture"]:
        for axis, factor in sizes.get(piece["type"], {}).items():
            piece[axis] = round(piece[axis] * factor, 2)
    path.write_text(json.dumps(floor), encoding="utf-8")
packed.save(SOURCE)
run("build-house.ts", SOURCE, RESULT)
models = json.loads((RESULT / "models.json").read_text(encoding="utf-8"))
lines = ",\n".join(f"{json.dumps(name)}:{json.dumps(model, ensure_ascii=False, separators=(',', ':'))}" for name, model in models.pop("models").items())
(RESULT / "models.json").write_text(f'{json.dumps(models)[:-1]}, "models": {{\n{lines}\n}}}}\n', encoding="utf-8", newline="\n")
shutil.copyfile(HERE / "showcase.json", RESULT / "showcase.json")
for path in RESULT.rglob("*.webp"):
    if not (SOURCE / path.relative_to(RESULT)).exists():
        path.unlink()
