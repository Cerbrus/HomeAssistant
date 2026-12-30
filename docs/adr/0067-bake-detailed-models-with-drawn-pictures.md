# ADR-0067: Bake detailed models as meshes with drawn pictures

- **Status:** Accepted
- **Date:** 2026-12-30
- **Origin:** Recorded at decision time

## Context

Models made of boxes and cylinders cannot show clothing, a helmet, boots or a melted candle in a way the owner recognises. House Card 0.2.0 can draw free shapes (meshes) with pictures on them. This repository is public.

## Decision

Things that need it get a detailed model: Python in `tools/house-map/detail` builds the mesh and draws its pictures, and the result is kept in the repository. The simple model of the same name stays for its size and its 2D symbol. All pictures are drawn by our own code; photos are only used to look at. The owner compares old and new side by side before a detailed model goes in.

## Alternatives considered

- **Pictures cut from photos**: photos of the house do not belong in a public repository.
- **Only simple shapes**: tried first, not recognisable enough for these things.
- **Baking in every build**: takes most of a minute and needs numpy and Pillow, while the models rarely change.

## Consequences

- The models file grows from 45 to 458 kB compressed, with 0.8 MB of pictures next to it. In a headless browser at phone size the map is ready about a second later.
- A house file has at most 16 pictures of 1024 pixels, so small things share one.
- The house needs House Card 0.2.0 or newer.
- After a change in `detail/`, bake first and then build the house.
