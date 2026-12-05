# ADR-0046: Let apps reach each other on the Pi's LAN address

- **Status:** Accepted
- **Date:** 2026-12-05
- **Origin:** Recorded at decision time

## Context

Home Assistant apps run on an internal Docker network, and the Supervisor hands out their addresses again whenever an app starts. Sonarr, Radarr, Seerr and the Plex integration in Home Assistant reached Plex on its internal address. After a restart Plex got another address and the old one went to pgAdmin4. From then on Seerr's Plex scans failed every five minutes (its oldest log, from 2026-11-29, already shows this), so requests stayed on "processing"; Sonarr and Radarr could not ask Plex to refresh after an import; and the Plex integration stayed in setup retry. Nothing reported it.

## Decision

Apps and integrations that connect to another app on this Pi use the Pi's LAN address, which has a DHCP reservation, never an app's internal Docker address. Where a client checks Plex's certificate, it uses the `plex.direct` name built from that LAN address.

## Alternatives considered

- The app's hostname on the internal network (for example `a0d7b954-plex`): it survives a restart and resolves from the other apps, but the owner chose the LAN address because it has a DHCP reservation, and the other connections (Prowlarr, Seerr to Sonarr and Radarr, SuggestArr) already use it.
- Keep the internal addresses and fix them after each restart: the failure is silent, so it went unnoticed for at least a week.

## Consequences

- An app restart no longer breaks the connections between apps.
- The connections depend on the DHCP reservation; a change of the Pi's address means updating them all.
- When setting up a new connection between apps, check that no internal Docker address (`172.30.x.x` or a `172-30-…plex.direct` name) is typed in.
