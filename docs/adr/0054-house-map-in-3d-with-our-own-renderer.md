# ADR-0054: Show the house map in 3D with Easy Floorplan and our own renderer

- **Status:** Superseded by [ADR-0063](0063-show-the-house-with-house-card.md)
- **Date:** 2026-12-26
- **Origin:** Recorded at decision time

## Context

The flat map from [ADR-0053](0053-house-map-with-ha-floorplan.md) worked, but ha-floorplan only shows flat drawings. The owner tried a 3D version next to it and chose that one, because it looks better.

## Decision

Replace the flat map with a 3D one of all floors, the outside and the roof. Easy Floorplan (`irori-org/easy-floorplan`) is the card and keeps the plan, the markers and their actions; a renderer of our own on three.js, `www/house-map.js`, draws the 3D view. ha-floorplan and the flat drawings are removed.

## Alternatives considered

- Keep the flat map with ha-floorplan: full control over the look, but no 3D.
- Easy Floorplan's own 3D view: turns in quarter steps only and has simple block furniture.

## Consequences

- The renderer hooks into internals of Easy Floorplan, so an update of that card can break it. The check in `tools/house-map` has to run against the new version ([house-map.md](../house-map.md#after-an-update-of-easy-floorplan)).
- The map is generated from Python and JSON instead of drawn. What is changed in the card's visual editor is overwritten by the next publication.
- The renderer and its models are one file of about 650 kB, loaded by the dashboards as a resource.
- three.js and esbuild are build dependencies; Home Assistant only gets the built file.
