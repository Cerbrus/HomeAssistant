# ADR-0049: Refuse blocked addresses on unknown subdomains and count them apart

- **Status:** Accepted
- **Date:** 2026-12-12
- **Origin:** Recorded at decision time

## Context

On 2026-12-11 two addresses each sent about 30,000 requests within ten minutes, to made-up subdomains such as `imap`, `login` and `webdisk`. Both had already been blocked days earlier for request volume ([ADR-0039](0039-block-probing-volume-at-the-proxy.md)). The access list "Blocked" sits on the proxy hosts only. Unknown subdomains were answered by a redirection host, which cannot carry an access list, so a blocked address still got its redirect there and every request still counted as a new probe on the Security view.

The proxy writes the deny entries of an access list into the configuration of each host that uses it, not into a file that a snippet could include. Home Assistant and the proxy share no folder, so a second copy of the list cannot be kept next to the snippets.

## Decision

Unknown subdomains are answered by a wildcard proxy host instead of the redirection host. It carries "Blocked" and forwards to a server block on the proxy's loopback address that gives the same 307 to the 404 page. A blocked address, and a request that Block Common Exploits refuses, gets the connection closed without an answer (444).

`scripts/probe_stats.py` counts the requests that addresses sent while they were blocked apart from the other probes. The Security view, the hourly statistics and the volume notification use the rest.

## Alternatives considered

- A deny list of its own for the snippets: a second copy of the list, which Home Assistant cannot write.
- Dropping the packets in a firewall: the proxy app on Home Assistant OS has none that can be managed; a block at the proxy can only change the answer.
- A 403 for a blocked address: the proxy fetches its error page from the server Pi for every 403, so a burst would reach that Pi too.
- Leaving blocked requests out of the probe log: the volume block renews a block from that log at its end, and the record of what came in would be lost.

## Consequences

- Requests from a blocked address still arrive and are still logged, with status 444. A scanner that keeps going after its block ends is blocked again within a minute.
- When a block ends and is renewed in the same run, its record keeps the start of the first block (`first`), so the requests in between still count as blocked.
- Requests by address or with a foreign host name, caught by the server block in `http.conf`, are not refused for a blocked address: that block cannot carry an access list. The bursts of 2026-12-11 were all on subdomains.
- A new address is still blocked only once it reaches 500 refused requests.
- From this day on `sensor.proxy_probes_today` leaves blocked addresses out, so the daily and hourly figures are lower than before for the same traffic.
