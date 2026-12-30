# ADR-0065: Remove the old house map and check the house with House Card

- **Status:** Accepted
- **Date:** 2026-12-30
- **Origin:** Recorded at decision time

## Context

[ADR-0063](0063-show-the-house-with-house-card.md) kept Easy Floorplan and `www/house-map.js` installed for a week as a way back. No dashboard used them any more, while every page of Home Assistant still loaded both. The owner chose to remove them on the first day.

The automatic check of the house ran in the old map, so it had to be replaced.

## Decision

Easy Floorplan, its dashboard resource, the resource of `www/house-map.js`, that file and its source in `tools/house-map/src` are removed. This replaces the week in ADR-0063; the rest of that decision stands.

`npm run check` and `npm run render` now open the house in House Card, from a clone of its repository. The generator keeps writing the format of Easy Floorplan, which `house-card.py` converts.

## Alternatives considered

- **Keep the old map for the full week**: the way back in ADR-0063.
- **Write the format of House Card directly**: a rewrite of the generator without a visible difference.

## Consequences

- Going back means installing Easy Floorplan again and restoring the files from commit `429fcd6`.
- The speed of the map is no longer measured here; House Card has its own measurement.
- The check needs a clone of House Card in the version that is installed.
