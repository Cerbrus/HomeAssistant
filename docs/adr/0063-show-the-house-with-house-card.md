# ADR-0063: Show the house with our own House Card

- **Status:** Accepted
- **Date:** 2026-12-30
- **Origin:** Recorded at decision time

## Context

[House Card](https://github.com/Cerbrus/house-card) ran on its own dashboard next to the map of Easy Floorplan and our renderer ([ADR-0062](0062-try-our-own-house-card-next-to-the-map.md)). Both were compared with the same states and camera:

- 3D: 40 of 44 views equal in every pixel, the other 4 differ in one or two pixels.
- The same markers, actions, walls, openings and furniture. The 2D view is a new drawing.
- About the same speed, with about 40 MB less memory in Chromium. Zooming in 2D no longer lags in Firefox.

## Decision

The House dashboard shows the house with House Card. The card is replaced inside the existing dashboard, so its address, title, icon and access stay the same. The House (trial) dashboard is removed.

Easy Floorplan and `www/house-map.js` stay installed for a week as a way back, and are removed after that.

## Alternatives considered

- **Keep the current map**: it depends on the inside of Easy Floorplan, so an update of that card can break it.
- **Make the trial dashboard the new House dashboard**: changes the address and needs the access set again.
- **Remove the old map at once**: going back would mean installing Easy Floorplan again and restoring files.
- **Keep the trial dashboard for new versions of the card**: both dashboards use the one installed card, so it cannot show another version than the House dashboard does.

## Consequences

- The house is no longer in the dashboard but in `www/house`. A change to the map does not touch the dashboard, except for its `version`.
- The card refuses files with keys it does not know, so the card is updated before the files.
- A new release of the card is tested on the PC before it is installed, because it goes to the House dashboard directly.
- What the browser remembers of the map (style, switches, view of each floor) starts fresh once.
- This replaces the decisions about the card and its 2D drawing: [ADR-0054](0054-house-map-in-3d-with-our-own-renderer.md), [ADR-0059](0059-correct-the-2d-drawing-of-the-card.md), [ADR-0061](0061-show-the-zoomed-2d-drawing-as-a-picture.md) and ADR-0062. Those about the slider, the lighting and the shaders still hold: House Card works the same way.
