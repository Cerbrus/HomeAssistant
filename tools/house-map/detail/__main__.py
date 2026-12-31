import json
import sys
from concurrent.futures import ThreadPoolExecutor
from importlib import import_module
from pathlib import Path
from subprocess import run

HERE = Path(__file__).parent
MODELS = HERE / "models"
SOURCES = ("helmet", "boots", "devices", "gear", "coats", "pieces", "fittings", "household", "furniture")


def bake(source):
    for kind, model in import_module(f"detail.{source}").build().items():
        (MODELS / f"{kind}.json").write_text(json.dumps(model, separators=(",", ":")) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    MODELS.mkdir(exist_ok=True)
    wanted = sys.argv[1:] or SOURCES
    if len(wanted) == 1:
        bake(wanted[0])
    else:
        with ThreadPoolExecutor(3) as pool:
            for done in [pool.submit(run, [sys.executable, "-m", "detail", source], cwd=HERE.parent, check=True) for source in wanted]:
                done.result()
