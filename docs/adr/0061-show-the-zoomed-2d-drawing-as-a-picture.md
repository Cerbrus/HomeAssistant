# ADR-0061: Show the zoomed 2D drawing of the house map as a picture and move it ourselves

- **Status:** Superseded by [ADR-0063](0063-show-the-house-with-house-card.md)
- **Date:** 2026-12-29
- **Origin:** Recorded at decision time

## Context

With the picture of [ADR-0060](0060-zoom-the-2d-drawing-as-a-picture.md) zooming in was smooth in Firefox, zooming out was not. Measured in Firefox 162 at 2880 x 1800, beside a sidebar: zooming out stood still for about 0.3 seconds and then showed the last 5 to 10 of 25 frames. That happened as soon as the SVG had been on screen zoomed in, even with everything hidden during the move. The animation of the card itself also made Firefox prepare more than the visible part.

## Decision

`PlanStill` in `plan.js` moves the drawing and the markers itself, frame by frame, in place of the CSS animation of the card. While a room is zoomed in the SVG stays invisible (it still takes the clicks) and a picture shows instead: the whole plan, with the visible part drawn over it at full sharpness once the map stands still. At normal size the SVG shows.

## Alternatives considered

- **Swapping the picture in before the first frame**: shortened the stop from 0.6 to 0.3 seconds, no further.
- **Leaving out the markers during the zoom**: did not remove the stop.
- **No animation**: no lag, but the map jumps.

## Consequences

- In the same test both directions show 23 to 27 frames, with at most 67 ms between two of them.
- After zooming in the drawing is slightly soft for about 0.1 seconds.
- While zoomed in, a change in the drawing, such as a shutter, shows after about 0.3 seconds and without its own animation. The markers are not part of the picture and change at once.
- It depends on `_onZoomSettled` of the card and on its inline `transform` and `--fp-inv-zoom`, so an update of Easy Floorplan can break it.
- It copies the computed styles in `LOOK`; a style that is not listed there is missing in the picture.
