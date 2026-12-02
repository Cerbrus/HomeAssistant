#!/usr/bin/env python3
import glob
import json
import os
import re
import shutil
import subprocess
import time
from datetime import datetime, timezone

UPDATES_CACHE = os.path.expanduser("~/.cache/pi-state-updates.json")
CPU_CACHE = "/dev/shm/pi-state-cpu.json"
UPDATE_SOURCES = ("/var/lib/apt/lists", "/var/lib/dpkg/status")
SECURITY_LIST = "/var/lib/pi-state/debsecan"
REBOOT_FLAG = "/run/reboot-required"
MODULES = "/lib/modules"
THERMAL = "/sys/class/thermal"
SAMPLE_SECONDS = 1
POWER_FLAGS = {
    0: "undervoltage now",
    1: "frequency capped now",
    2: "throttled now",
    3: "temperature limit now",
    16: "undervoltage since boot",
    17: "frequency capped since boot",
    18: "throttled since boot",
    19: "temperature limit since boot",
}


def run(*command, timeout=20):
    try:
        done = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=timeout,
            env={**os.environ, "LC_ALL": "C"},
        )
    except (OSError, subprocess.TimeoutExpired):
        return None
    return done.stdout if done.returncode == 0 else None


def read(path):
    try:
        with open(path, encoding="utf-8", errors="replace") as file:
            return file.read()
    except OSError:
        return ""


def write(path, content):
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as file:
            json.dump(content, file)
    except OSError:
        pass


def cpu_times():
    fields = [int(field) for field in read("/proc/stat").splitlines()[0].split()[1:9]]
    return fields[3] + fields[4], sum(fields)


def cpu():
    try:
        idle, total = json.loads(read(CPU_CACHE))
    except ValueError:
        idle, total = cpu_times()
        time.sleep(SAMPLE_SECONDS)
    idle_now, total_now = cpu_times()
    write(CPU_CACHE, [idle_now, total_now])
    elapsed = total_now - total
    if elapsed <= 0:
        return None
    return round(100 * (1 - (idle_now - idle) / elapsed), 1)


def temperature():
    raw = read("/sys/class/thermal/thermal_zone0/temp").strip()
    return round(int(raw) / 1000, 1) if raw else None


def millidegrees(path):
    raw = read(path).strip()
    return int(raw) / 1000 if raw.lstrip("-").isdigit() else None


def fan():
    device = next(
        (path for path in sorted(glob.glob(f"{THERMAL}/cooling_device*")) if read(f"{path}/type").strip() == "gpio-fan"),
        None,
    )
    if not device:
        return None
    trip = next(
        (path[:-len("_type")] for path in sorted(glob.glob(f"{THERMAL}/thermal_zone0/trip_point_*_type")) if read(path).strip() == "active"),
        None,
    )
    on_at = millidegrees(f"{trip}_temp") if trip else None
    hysteresis = millidegrees(f"{trip}_hyst") if trip else None
    return {
        "on": read(f"{device}/cur_state").strip() not in ("", "0"),
        "on_at": on_at,
        "off_at": round(on_at - (hysteresis or 0), 1) if on_at is not None else None,
    }


def memory():
    values = {}
    for line in read("/proc/meminfo").splitlines():
        key, _, rest = line.partition(":")
        values[key] = int(rest.split()[0])
    return round(100 * (1 - values["MemAvailable"] / values["MemTotal"]), 1)


def boot():
    for line in read("/proc/stat").splitlines():
        if line.startswith("btime "):
            return datetime.fromtimestamp(int(line.split()[1]), timezone.utc).isoformat()
    return None


def power():
    answer = run("vcgencmd", "get_throttled")
    if not answer or "=" not in answer:
        return None
    flags = int(answer.strip().split("=")[1], 16)
    return [text for bit, text in POWER_FLAGS.items() if flags & (1 << bit)]


def modified(path):
    try:
        return os.stat(path).st_mtime
    except OSError:
        return None


def updates():
    stamp = [modified(path) for path in (*UPDATE_SOURCES, SECURITY_LIST)]
    if None in stamp[:len(UPDATE_SOURCES)]:
        return None
    try:
        cached = json.loads(read(UPDATES_CACHE))
    except ValueError:
        cached = {}
    if cached.get("stamp") == stamp and "security" in cached:
        return cached
    listing = run("apt", "list", "--upgradable", timeout=180)
    if listing is None:
        return None
    flagged = set(read(SECURITY_LIST).split())
    seen = cached.get("security", {})
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    count = 0
    security = {}
    for line in listing.splitlines():
        if "[upgradable" not in line:
            continue
        count += 1
        name, _, rest = line.partition("/")
        archives, version = rest.split()[:2]
        name = name.split(":")[0]
        if "-security" in archives or name in flagged:
            key = f"{name} {version}"
            security[key] = seen.get(key, now)
    result = {"stamp": stamp, "count": count, "security": security}
    write(UPDATES_CACHE, result)
    return result


def version(name):
    return [int(part) for part in re.findall(r"\d+", name)]


def reboot():
    if os.path.exists(REBOOT_FLAG):
        return True
    running = os.uname().release
    flavour = running.rsplit("-", 1)[-1]
    try:
        installed = os.listdir(MODULES)
    except OSError:
        return False
    return any(
        name.rsplit("-", 1)[-1] == flavour and version(name) > version(running)
        for name in installed
    )


def failed():
    listing = run("systemctl", "list-units", "--failed", "--no-legend", "--plain")
    if listing is None:
        return None
    return [line.split()[0] for line in listing.splitlines() if line.strip()]


def containers():
    if not shutil.which("docker"):
        return None
    listing = run("sudo", "-n", "docker", "ps", "--all", "--format", "{{.Names}}\t{{.State}}\t{{.Status}}")
    if listing is None:
        return None
    rows = [line.split("\t") for line in listing.splitlines() if line.strip()]
    return sorted(
        ({"name": row[0], "state": row[1], "status": row[2]} for row in rows if len(row) == 3),
        key=lambda row: row["name"],
    )


def system():
    for line in read("/etc/os-release").splitlines():
        if line.startswith("PRETTY_NAME="):
            return line.partition("=")[2].strip('"')
    return ""


def main():
    disk = shutil.disk_usage("/")
    pending = updates() or {}
    security = pending.get("security", {})
    print(json.dumps({
        "cpu": cpu(),
        "temperature": temperature(),
        "fan": fan(),
        "memory": memory(),
        "disk": round(100 * (1 - disk.free / disk.total), 1),
        "disk_free": round(disk.free / 1024 ** 3, 1),
        "load": round(100 * os.getloadavg()[1] / os.cpu_count()),
        "boot": boot(),
        "power": power(),
        "updates": pending.get("count"),
        "security": len(security) if pending else None,
        "security_packages": sorted({key.split()[0] for key in security}),
        "security_since": min(security.values(), default=None),
        "reboot": reboot(),
        "failed": failed(),
        "containers": containers(),
        "model": read("/proc/device-tree/model").strip("\0\n"),
        "system": system(),
        "kernel": os.uname().release,
    }))


if __name__ == "__main__":
    main()
