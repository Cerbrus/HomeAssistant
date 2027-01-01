import json
import shutil
from pathlib import Path

ACTIONS = ("tap_action", "hold_action", "double_tap_action")
DEVICE_KEYS = {"openings": ("shutterEntity", *ACTIONS), "furniture": ("entity", "activeColor", *ACTIONS), "lamps": ("entity",)}
LISTS = ("walls", "openings", "areas", "furniture", "lamps")


def save(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(content, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")


def device_keys(kind, element):
    return () if kind == "furniture" and "entity" not in element else DEVICE_KEYS.get(kind, ())


def write(folder, house, floors, models, symbols):
    folder = Path(folder)
    shutil.rmtree(folder, ignore_errors=True)
    lighting = house.get("lighting", {})
    sun = {key: value for key, value in lighting.items() if key != "clouds"}
    kept = {key: sun if key == "lighting" else value for key, value in house.items() if key != "lighting" or sun}
    save(folder / "house.json", {"format": 1, **kept, "floors": [floor["id"] for floor in floors]})
    if "clouds" in lighting:
        save(folder / "devices.json", {"format": 1, "lighting": {"clouds": lighting["clouds"]}})
    for floor in floors:
        built = {key: value for key, value in floor.items() if key not in (*LISTS, "badges")}
        bound = {}
        for kind in LISTS:
            if kind not in floor:
                continue
            built[kind] = [{key: value for key, value in element.items() if key not in device_keys(kind, element)} for element in floor[kind]]
            devices = {element["id"]: {key: value for key, value in element.items() if key in device_keys(kind, element)} for element in floor[kind]}
            devices = {id: device for id, device in devices.items() if device}
            if devices:
                bound[kind] = devices
        if floor.get("badges"):
            bound["badges"] = floor["badges"]
        save(folder / "floors" / f"{floor['id']}.json", built)
        if bound:
            save(folder / "devices" / f"{floor['id']}.json", bound)
    for name, model in models.items():
        save(folder / "models" / f"{name}.json", {**model, **({"symbol": symbols[name]} if name in symbols else {})})
