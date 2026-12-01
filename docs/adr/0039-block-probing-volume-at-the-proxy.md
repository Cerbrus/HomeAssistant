# ADR-0039: Block probing volume at the proxy

- **Status:** Accepted
- **Date:** 2026-12-01
- **Origin:** Recorded at decision time

## Context

The proxy only blocked an address after refused logins ([ADR-0034](0034-block-password-guessing-at-the-proxy.md)). Scanners that sweep every host name with hundreds of requests never log in, so they stayed free to reach the public apps. Their volume did set off the "Security - Unusual probing volume" notification, but that only informed: every notification was a loose end without action. Since redirected requests are logged too ([ADR-0036](0036-log-requests-before-the-redirect.md)), a normal day has 7000 to 15000 refused requests, and the busiest addresses reach 500 to 2900 in 24 hours. An own device outside the home shows up a handful of times at most.

## Decision

`scripts/proxy_block.py` also blocks an outside address with 500 or more refused requests within 24 hours, on any host name, for seven days, in the same access list "Blocked". Such a block is not notified; the Security view lists it with its reason. The volume notification keeps only a total of more than 5000 refused requests within an hour.

## Alternatives considered

- Notifying only, at higher limits: a notification still asks for a block by hand that never comes.
- A limit of 1000 requests: blocks about one address a day and lets most sweeps through.
- A limit of 300: blocks about ten a day, each a reload of the proxy, without catching anything worse.
- A time-sensitive notification per volume block, as for login blocks: about six a day would bury the login blocks that matter.

## Consequences

- Most of a sweep lands on admin hosts that already answer 403 to outside addresses ([ADR-0028](0028-media-admin-apps-lan-only.md)); the block keeps the scanner off the public apps from then on.
- About six addresses a day are blocked, each one a reload of the proxy's configuration.
- `last_blocked` in `sensor.proxy_blocked_addresses` only follows login blocks, so the block notification stays about password guessing.
- An own device outside the home that collects 500 refused requests in a day blocks its address. `shell_command.proxy_unblock` lifts it, as for a login block.
