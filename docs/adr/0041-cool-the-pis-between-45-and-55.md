# ADR-0041: Cool the Pis between 45 and 55 °C, with the kernel's fan overlay on the other Pis

- **Status:** Accepted
- **Date:** 2026-12-01
- **Origin:** Recorded at decision time

## Context

The Home Assistant Pi and the server Pi each have a fan board on header pins 2, 4 and 6 (5 V, ground, GPIO 14). The Home Assistant Pi switched its fan with a generic thermostat with a target of 30 °C ([ADR-0009](0009-pi-fan-generic-thermostat.md)); that is about its temperature at rest, so the fan ran 98 % of the time. The server Pi ran a shell loop as a systemd service that switched on at 45 °C and off at 30 °C; it idles around 37 °C, so once on, its fan never stopped. Home Assistant could not see the server Pi's fan. GPIO 14 is also the serial port's transmit pin, and the server Pi still had a serial console on it.

## Decision

- Every fan switches on at 55 °C and off at 45 °C.
- The Home Assistant Pi keeps its generic thermostat, now with a target of 50 °C and five degrees tolerance on each side.
- The other Pis use the `gpio-fan` device tree overlay, which `pi/setup.sh` puts in `config.txt` ([ADR-0040](0040-set-up-the-pis-with-one-script.md)): the kernel switches the fan from the moment the Pi boots. The serial console comes off GPIO 14.
- The state agent reports the fan, so Home Assistant shows every fan.

## Alternatives considered

- A fan daemon with a systemd unit, like the server Pi's loop: takes effect without a reboot and leaves room for own logic, but a process sits in the cooling path; a crash or a stop leaves the fan in whatever state it was in, and it starts late in the boot.
- Switch the other Pis' fans from Home Assistant: the fan would depend on the network and on Home Assistant being up.

## Consequences

- The Pis run without a fan at rest, below the 60 °C where a Pi 3B+ starts to throttle and well below the 80 °C of a Pi 4.
- A new fan or a change to the thresholds on the other Pis takes a reboot.
- The overlay only switches on and off. GPIO 14 has no hardware PWM, so speed control is not possible on these boards anyway.
- The serial console on pins 8 and 10 is gone on the Pis with a fan.
