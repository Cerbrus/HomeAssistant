# ADR-0040: Set up the other Pis with one script from this repository

- **Status:** Accepted
- **Date:** 2026-12-01
- **Origin:** Recorded at decision time

## Context

What Home Assistant expects on the server Pi, the Pi-hole Pi and the test Pi had been put there by hand: the state agent and its restricted key ([ADR-0037](0037-read-pi-state-over-ssh.md)), the security update settings ([ADR-0038](0038-install-security-updates-on-the-pis.md)) and, on the server Pi, a fan loop written for that one machine. Each new Pi meant repeating those steps from the docs, and each Pi had drifted a little from the others. The owner wanted a new Pi to need no more than an install script.

## Decision

Everything that runs on the other Pis lives in `pi/`: the state agent, the public half of Home Assistant's key and `pi/setup.sh`. `setup.sh install` puts the agent, the key, the security update settings and the fan on a Pi, and running it again brings a Pi up to date. `setup.sh uninstall` takes them off again. The script downloads its files from this repository on GitHub, so the Pi needs no clone.

## Alternatives considered

- A separate repository for the Pi tooling: the state agent belongs with the Home Assistant sensors that read it, and both change together.
- Keep the manual steps in the docs: they were the cause of the drift.

## Consequences

- A changed agent reaches a Pi by running `setup.sh install` again, after the change is pushed.
- The files the script writes carry a `Managed by pi/setup.sh` marker. Uninstall removes only files with that marker, so settings that were on a Pi before are left alone.
- The script never reboots. A change that needs one raises `/run/reboot-required`, which the Pis view and the "Pi needs attention" notification already show.
- The Home Assistant side of a new Pi (host alias, known host key, sensors, dashboard tiles) stays a manual step, done on the Home Assistant Pi and in this repository.
