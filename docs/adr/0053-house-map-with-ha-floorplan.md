# ADR-0053: Draw the house map ourselves and show it with ha-floorplan

- **Status:** Superseded by [ADR-0054](0054-house-map-in-3d-with-our-own-renderer.md)
- **Date:** 2026-12-26
- **Origin:** Recorded at decision time

## Context

The owner wanted a map of the house in Home Assistant, like the one in the Tado app, that shows the network devices, the radiators and the lights in their place. Home Assistant has no such card of its own.

## Decision

Show the map with ha-floorplan (`ExperienceLovelace/ha-floorplan`), on a dashboard of its own called House. The drawings are our own SVG files in `www/floorplan/`, one per floor, styled by one stylesheet next to them.

## Alternatives considered

- Easy Floorplan (`irori-org/easy-floorplan`): has a drag-and-drop editor, but gives less control over the look. Full control over the look, with our own SVG and CSS, decided it.

## Consequences

- One more Marketplace download to keep up to date ([ADR-0019](0019-lean-marketplace.md)).
- The drawing is changed by editing the SVG files; there is no visual editor. The card fetches them on every load, so a change shows after a page reload.
- The dashboard's rules find a device by the `id` of its element in the SVG. Renaming an `id` breaks its rule without an error on the map.
- An entity that does not exist yet when the page loads, such as right after a restart of Home Assistant, stays without a state until the page is reloaded ([issue 686](https://github.com/ExperienceLovelace/ha-floorplan/issues/686)).
