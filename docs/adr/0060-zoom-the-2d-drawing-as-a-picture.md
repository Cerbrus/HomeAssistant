# ADR-0060: Zoom the 2D drawing of the house map as a picture

- **Status:** Superseded by [ADR-0061](0061-show-the-zoomed-2d-drawing-as-a-picture.md)
- **Date:** 2026-12-29
- **Origin:** Recorded at decision time

## Context

A click on a room in 2D zooms in with an animation of 0.4 seconds. In Firefox, in Home Assistant, it lagged. Beside the sidebar Firefox repaints the whole drawing, over 700 SVG parts, during the animation. Measured in Firefox 162 on a 120 Hz screen, the picture stood still for 0.1 to 0.2 seconds at a time. The same map over the full width of the window, or without the SVG, zoomed smoothly.

## Decision

`PlanStill` in `plan.js` keeps a picture of the drawing on a canvas, renewed 0.3 seconds after the last change. While the zoom runs the picture replaces the SVG; when it ends the SVG returns.

## Alternatives considered

- **Other CSS** (`will-change`, `contain`, `clip-path` and `overflow` on the layers around the drawing): none of it stopped the repainting. Only leaving out all clipping did, but then the map runs over the sidebar.
- **No animation**: no lag, but the map jumps.

## Consequences

- The drawing is slightly less sharp during the zoom.
- A change during the zoom shows when it ends.
- Making the picture takes about 45 ms in Firefox after each change of the drawing in 2D.
- It copies the computed styles in `LOOK`; a style that is not listed there is missing during the zoom.
