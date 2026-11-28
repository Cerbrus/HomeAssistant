# ADR-0038: Install security updates on the Pis by themselves and notify only when that falls behind

- **Status:** Accepted
- **Date:** 2026-11-28
- **Origin:** Recorded at decision time

## Context

The Pis view showed how many OS updates wait on the server Pi, the Pi-hole Pi and the test Pi ([ADR-0037](0037-read-pi-state-over-ssh.md)), without telling a security fix from any other update. The owner wanted to hear about critical updates. A plain count made that impossible: on one day the server Pi had 168 updates waiting, most of them a point release. The Pi-hole Pi already installed its updates daily with `unattended-upgrades`; the other two installed nothing by themselves.

What tells a security update apart differs per Pi. The server Pi and the test Pi run 64-bit Raspberry Pi OS on Debian, which publishes security fixes in a separate suite (`trixie-security`). The Pi-hole Pi runs 32-bit Raspbian, which has no such suite: fixes arrive mixed in with the other updates. The Raspberry Pi, Docker and NodeSource repositories carry no severity at all.

## Decision

- The server Pi and the test Pi install updates from the Debian security suite with `unattended-upgrades`, every morning, without an automatic reboot. The Pi-hole Pi keeps its existing setup.
- The state script reports per Pi how many pending updates are security updates: those from a `-security` suite, and on a Pi with a `debsecan` list those that the list names. The Pi-hole Pi gets that list from `debsecan` once a night.
- Home Assistant notifies the phone, time-sensitive, only when a Pi needs a hand: security updates have been waiting more than 36 hours, or a reboot has been waiting an hour. The weekly notification of pending updates stays for everything else.

The reason: notifications stay rare and each one asks for an action. A notification for every pending security update would mostly report updates that install themselves the next morning.

## Alternatives considered

- Notify on every pending security update, install nothing by itself: a notification nearly every week for work that a machine can do.
- `debsecan` on every Pi, with the urgency of each CVE: real severity levels, but a download and about 180 MB of memory every night on Pis that are short of memory, while the Debian suite already marks the fixes on two of them.
- Install all updates by themselves, also the Raspberry Pi kernel and firmware: those need a reboot, and the barcode scanner relies on a PWM overlay that a kernel or firmware change could break, so they stay a manual step with a check afterwards.

## Consequences

- A security update that `unattended-upgrades` holds back (one that needs a package removed, a changed configuration file) or that it fails to install is reported after 36 hours. The margin covers one daily run: the package lists refresh at random times and the install runs around 06:00.
- On the server Pi, the daily install takes the same lock as the container update timers (`/run/lock/docker-update.lock`), so a security update and a container pull never run at the same time. Those timers wait ten minutes for the lock and try again the next minute.
- On the Pi-hole Pi, `debsecan` names packages whose fix is in Debian. Raspbian can lag behind, so only packages that also have an update waiting count. An update that does not contain the fix yet still counts; that errs on the side of a notification.
- `debsecan` peaks at about 180 MB on the Pi Zero, about as much as is free there. It runs at 02:30 at the lowest priority and leans on swap. When DNS ever stutters at night, this is a suspect.
- The first time a security update is seen is kept on the Pi, so the 36 hours survive Home Assistant restarts. A Pi that was switched off starts counting when its package lists show the update.
- Kernel and firmware updates still wait for a manual upgrade and reboot.
