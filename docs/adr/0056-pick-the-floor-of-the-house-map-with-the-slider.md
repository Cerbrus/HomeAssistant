# ADR-0056: Pick the floor of the house map with the slider

- **Status:** Accepted
- **Date:** 2026-12-27
- **Origin:** Recorded at decision time

## Context

The house map ([ADR-0054](0054-house-map-in-3d-with-our-own-renderer.md)) had two controls that did almost the same: buttons that showed one floor, and a slider in the whole house that cut off its top. The only thing the floor views had on their own was that they lowered the outer walls between the viewer and the rooms.

## Decision

The slider picks the floor. The floor buttons become its labels, a toggle lowers the walls, and the whole house is one 3D scene that is always loaded.

## Alternatives considered

- **Keep the buttons next to the slider**: two controls for one thing, and the slider only worked in the whole house.
- **A slider that snaps to the floors**: takes away the free cut that the slider had.
- **One scene per floor, swapped while dragging**: building a scene took 35 to 60 ms in Chromium and up to 123 ms in Firefox, too slow while dragging. Drawing the whole house took about as long as drawing one floor.

## Consequences

- Each floor has a fixed place on the slider, and the 3D view has no separate floor buttons.
- The first picture is made of the floors up to the one the map opens with, and the rest follows. Building the whole house first made Chromium show its first picture about a second later.
- 2D keeps the names of the floors, without the roof, which has no 2D drawing.
- A piece of furniture or a marker on any floor is part of every view, so a slow model slows all of them down.
