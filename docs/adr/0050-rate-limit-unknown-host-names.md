# ADR-0050: Rate limit unknown host names and leave blocked addresses out of the volume notification

- **Status:** Accepted
- **Date:** 2026-12-14
- **Origin:** Recorded at decision time

## Context

On 2026-12-13 one address sent about 28,500 requests in 90 seconds, some 300 a second, to more than a hundred made-up subdomains. `scripts/proxy_block.py` runs once a minute and blocked it 42 seconds in ([ADR-0039](0039-block-probing-volume-at-the-proxy.md)). From then on it got 444 and its requests counted apart ([ADR-0049](0049-refuse-blocked-addresses-on-unknown-subdomains.md)), but the 16,400 requests before the block counted as probes. "Security - Unusual probing volume" fired three minutes after the block, about an address that was already handled. A notification about something that needs no action is noise.

## Decision

Two changes, made together:

- The volume notification counts only the requests of the last hour from addresses that are not blocked at the moment of counting (`unblocked_hour`), and fires only when that number stays above 5000 for six minutes.
- The two catch-alls for unknown host names, the wildcard proxy host and the server block in `http.conf`, limit each outside address to a first 50 requests and then 5 a second, shared between the two. The rest gets the connection closed without an answer (444) and is still logged.

## Alternatives considered

- Only the rate limit: requests before the block still count, so the notification would keep firing on bursts.
- Only the notification change: the scanner keeps getting answers at full speed until the block, a minute at most.
- A higher notification limit: one burst passes any limit that still catches something.
- A rate limit on the public proxy hosts as well: their apps load many files per page, so a limit low enough to matter would hit own use. A sweep there is mostly answered 403 or blocked within a minute.

## Consequences

- A burst on unknown host names gets a redirect for a few seconds and 444 after that, before the block lands. Its requests still reach the probe log, so the volume block still follows.
- The notification now waits six minutes, so the next count, after the block, can take the burst out. It still fires for volume spread over many addresses that each stay under the block limit.
- `last_hour` keeps counting the requests from addresses that were not blocked when they came in; only the notification uses `unblocked_hour`.
- A LAN address is never limited. An own device outside the home that mistypes a subdomain gets nowhere near 50 requests.
- `limit_req` runs after the rewrite phase, so a `return` in a location answers before the limit applies. The redirect of the `http.conf` catch-all therefore sits in a named location behind `try_files`.
