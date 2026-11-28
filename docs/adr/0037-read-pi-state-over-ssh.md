# ADR-0037: Read the state of the other Pis over SSH with a restricted key

- **Status:** Accepted
- **Date:** 2026-11-28
- **Origin:** Recorded at decision time

## Context

Home Assistant showed the state of its own Pi (System Monitor) and nothing of the other Pis on the network: the server Pi, the Pi-hole Pi and the test Pi. Wanted per Pi: whether it is online, CPU use and temperature, memory, disk, load and uptime, plus undervoltage and throttling, pending OS updates, failed services and, on the server Pi, the containers. The Pi-hole Pi is a Pi Zero W and the server Pi has little memory to spare.

## Decision

Home Assistant fetches the state itself: a `command_line` sensor per Pi runs `scripts/pi_state.py`, which opens an SSH connection every five minutes. The key it uses is bound on each Pi to one command, `scripts/pi_state_agent.py` installed as `/usr/local/bin/pi-state`, which prints the state as JSON. Template sensors split that answer into entities.

## Alternatives considered

- Glances on each Pi with the built-in Glances integration: native entities, but a daemon of tens of megabytes on machines that are short of memory, a new open port per Pi, and no pending updates, failed services or throttling, so a second mechanism would still be needed.
- A timer on each Pi that posts the state to a Home Assistant webhook: no key on the Home Assistant Pi, but a timer to maintain per Pi, and "offline" has to be derived from data that stopped arriving.

## Consequences

- Nothing new listens on the Pis and no daemon runs on them. A Pi that does not answer is offline, without extra logic.
- The Home Assistant Pi holds a private key for the other Pis, and it is the machine that is reachable from outside. The key is therefore restricted in `authorized_keys` (`restrict,command=...`): whatever the client asks for, the Pi runs the state script and nothing else. Never add this key without that restriction.
- The key, the SSH configuration with the addresses and the known host keys live in `/ssl/pi-state/` on the Home Assistant Pi: outside this repository, inside the backups.
- The script on the Pis is a copy. After a change to `scripts/pi_state_agent.py` it has to be installed again on every Pi; how is in [architecture.md](../architecture.md#state-of-the-other-pis).
- Counting the pending updates takes the Pi Zero most of a minute, so the script only counts again when the package lists or the installed packages changed. The count is as fresh as the Pi's own daily refresh of its package lists.
- CPU use is the average since the previous reading, so the reading itself does not show up as a peak.
- A Pi that is added needs the four steps in [architecture.md](../architecture.md#state-of-the-other-pis).
