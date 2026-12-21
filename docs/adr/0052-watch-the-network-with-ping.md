# ADR-0052: Watch the network with Ping until the gateway is replaced

- **Status:** Accepted
- **Date:** 2026-12-22
- **Origin:** Recorded at decision time

## Context

The home network now runs on UniFi hardware: a gateway and two access points, next to two TP-Link switches. Home Assistant did not watch any of it. The current gateway has no controller of its own, so the UniFi Network application runs on the owner's PC, which is not always on. The owner expects to replace the gateway in the future.

## Decision

Watch the internet connection, the gateway, the access points and the switches with the built-in Ping integration. Leave the UniFi Network integration until there is a gateway that runs the controller itself.

## Alternatives considered

- UniFi Network integration now: its entities would be unavailable whenever the PC is off.
- The controller on one of the Pis: none of them is a good fit, by memory or processor.
- SNMP on the gateway: gives the WAN speed without a controller, but needs YAML and is thrown away with the gateway.
- Speedtest: loads the Pi and the connection, and at higher speeds mostly measures the Pi.

## Consequences

- Ping only tells whether a device answers and how fast, nothing about clients, ports or Wi-Fi.
- A push needs the internet, so an outage of the internet or the gateway is reported afterwards. The same goes for a failure of the switch in the meter cupboard, which the Home Assistant Pi itself is connected to.
- The attic access point is connected through the attic switch, so it goes offline along with it.
- The devices are pinged by address: a new address must be set in the entry's options. The entries are named after the role, so they survive a hardware replacement.
- When the gateway is replaced: add the UniFi Network integration and decide which Ping entries are still needed.
