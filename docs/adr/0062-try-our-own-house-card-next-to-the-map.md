# ADR-0062: Try our own House Card next to the current map

- **Status:** Superseded by [ADR-0063](0063-show-the-house-with-house-card.md)
- **Date:** 2026-12-30
- **Origin:** Recorded at decision time

## Context

The House dashboard is Easy Floorplan with our own renderer hooked into it. Its 2D view is an SVG of about 750 elements, which made zooming slow in Firefox; [ADR-0060](0060-zoom-the-2d-drawing-as-a-picture.md) and [ADR-0061](0061-show-the-zoomed-2d-drawing-as-a-picture.md) work around that. The 3D view depends on the inside of the card, so an update of the card can break it. The editor of the card is not used: the map is made from source files.

## Decision

A card of our own, [House Card](https://github.com/Cerbrus/house-card), draws both the 3D and the 2D view and reads the house from JSON files. It has its own public repository and comes through the Marketplace. It first runs on a second dashboard, House (trial), while the House dashboard stays as it is.

## Alternatives considered

- **Keep correcting Easy Floorplan from outside**: every correction leans on its internals.
- **Fork Easy Floorplan**: brings the 3D work and the card together, but also its editor and everything else that is not used, and its frequent updates would have to be merged.
- **Replace the House dashboard at once**: no comparison side by side, and no map when something is missing.

## Consequences

- Until the trial ends there are two maps to publish. Both come from `tools/house-map`; `house-card.py` converts the build for the new card.
- The files in `www/house` can be opened without logging in, as `www/house-map.js` already can.
- Whether the new card replaces the current map is decided after the trial, in a new ADR.
