# ADR-0064: Make the house map the first tab of Home

- **Status:** Accepted
- **Date:** 2026-12-30
- **Origin:** Recorded at decision time

## Context

The map of the house had its own dashboard, House, with its own entry in the sidebar ([ADR-0063](0063-show-the-house-with-house-card.md)). The owner wants it as the first tab of the Home dashboard, which is the one that opens by default.

## Decision

The map is the first view of the Home dashboard, called House, at `/cerbrus-home/house`. The separate House dashboard (`house-map`) is deleted.

## Alternatives considered

- **Keep both**: every change to the house needs its new `version` set in two places.
- **Keep the House dashboard, hidden from the sidebar**: the same double work, for an address nothing links to.

## Consequences

- Home Assistant opens with the map; the Home view with the tiles is the second tab.
- `/house-map` no longer exists. The notifications link to views by name, so the new first tab does not change them.
- This changes one part of ADR-0063: the map no longer has its own address. The rest of that decision stands.
