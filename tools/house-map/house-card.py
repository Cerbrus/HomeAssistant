import json
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).parent
SOURCE, RESULT = HERE / "build" / "source", HERE.parents[1] / "www" / "house"
STAIRS = ("winding",)

card = Path(sys.argv[1]).resolve()


def run(tool, *paths):
    subprocess.run(["node", str(card / "tools" / tool), *map(str, paths)], cwd=card, check=True)


shutil.rmtree(SOURCE, ignore_errors=True)
run("convert.ts", "--extra", HERE / "materials.json", HERE / "build" / "config.json", HERE / "build" / "models.json", SOURCE)
for name in STAIRS:
    path = SOURCE / "models" / f"{name}.json"
    path.write_text(json.dumps({**json.loads(path.read_text(encoding="utf-8")), "stairs": True}), encoding="utf-8")
run("build-house.ts", SOURCE, RESULT)
