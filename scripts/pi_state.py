#!/usr/bin/env python3
import json
import subprocess
import sys
from datetime import datetime

SSH_CONFIG = "/ssl/pi-state/config"
TIMEOUT = 200
PROBLEM_LENGTH = 120


def read(host):
    try:
        done = subprocess.run(
            ["ssh", "-T", "-F", SSH_CONFIG, host],
            capture_output=True,
            text=True,
            timeout=TIMEOUT,
        )
    except (OSError, subprocess.TimeoutExpired) as error:
        return {"online": False, "problem": str(error)[:PROBLEM_LENGTH]}
    if done.returncode:
        return {"online": False, "problem": done.stderr.strip()[-PROBLEM_LENGTH:]}
    try:
        return {**json.loads(done.stdout), "online": True, "problem": ""}
    except ValueError:
        return {"online": False, "problem": "the answer is not JSON"}


def main():
    if len(sys.argv) != 2:
        sys.exit("usage: pi_state.py <host alias from the SSH config>")
    state = read(sys.argv[1])
    state["updated"] = datetime.now().astimezone().isoformat(timespec="seconds")
    print(json.dumps(state))


if __name__ == "__main__":
    main()
