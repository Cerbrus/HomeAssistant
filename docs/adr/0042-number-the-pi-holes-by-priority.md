# ADR-0042: Number the Pi-holes by priority

- **Status:** Accepted
- **Date:** 2026-12-01
- **Origin:** Recorded at decision time

## Context

The network had one Pi-hole, a Pi Zero W, known in Home Assistant as the Pi-hole Pi (`pi_hole_pi_*`). A second Pi-hole, a Raspberry Pi 3B+, is being built. It becomes the primary DNS server, and the Zero becomes the backup that syncs its settings from it. With two Pi-holes, each one needs a name that sets it apart from the other, in Home Assistant, in host names and in the proxy hosts.

## Decision

The Pi-holes are numbered by priority: Pi-hole 1 is the primary DNS server (the 3B+), Pi-hole 2 is the backup (the Zero). The number shows up everywhere: host names `pihole1` and `pihole2`, the Home Assistant entities `pi_hole_1_*` and `pi_hole_2_*` with names "Pi-hole 1 …" and "Pi-hole 2 …", the SSH host alias `pi-hole-2`, and the proxy hosts `pihole1.cerbrus.nl` and `pihole2.cerbrus.nl`.

## Alternatives considered

- Number them by age: the Zero would be Pi-hole 1 while it serves only as the backup, so the number would contradict its role.
- Name them after the board (Zero, 3B+): says nothing about which one answers DNS first, and a board swap would mean another rename.

## Consequences

- The name says which Pi-hole matters most: Pi-hole 1 answers first, Pi-hole 2 takes over when it is down.
- If the roles ever swap, the numbers no longer match the roles until both Pi-holes are renamed across Home Assistant, the host names and the proxy.
- The Zero's entities were renamed from `pi_hole_pi_*` to `pi_hole_2_*` with their history kept: first an entity id rename in the registry, then new unique ids in YAML, with the old registry entries removed so the new ones took the same entity ids.
