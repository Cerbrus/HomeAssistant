# ADR-0043: Show the load of the Pis per core, as a percentage

- **Status:** Accepted
- **Date:** 2026-12-02
- **Origin:** Recorded at decision time

## Context

The Pis view showed the five-minute load average as a bare number. What that number means depends on the number of cores: Pi-hole 2, a Pi Zero W, has one core, the other Pis have four. A load of 0.8 is light on a Pi 4 and close to full on the Zero, and the view did not say which Pi had how many cores.

## Decision

Show the load as the five-minute load average divided by the number of cores, in percent. 100% means every core is busy; above it, work is waiting. The agent on the other Pis computes it with `os.cpu_count()`; for the Home Assistant Pi a template sensor divides System Monitor's load by four.

## Alternatives considered

- The raw load with the core count in the name (`Load (4 cores)`): the reader still has to do the sum, and the glance cells get crowded.
- No load on the view: CPU use covers most of it, but load also counts processes waiting on the SD card or the USB drive, which CPU use does not show.

## Consequences

- One scale for every Pi, and the value keeps its history and trend as a number.
- The three existing load sensors went from no unit to %. Home Assistant converts between the two by a factor of 100, so their long-term statistics from before 2026-12-02 show the raw load times 100: right for Pi-hole 2 with its one core, four times too high for the server Pi and Pi-hole 1.
- System Monitor does not report the core count, so the four of the Home Assistant Pi is written in `_yaml/templates.yaml`. A board with another core count needs that number changed.
