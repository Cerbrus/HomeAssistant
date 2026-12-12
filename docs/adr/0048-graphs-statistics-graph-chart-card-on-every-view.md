# ADR-0048: Draw the graphs on every view with Statistics Graph Chart Card

- **Status:** Accepted
- **Date:** 2026-12-12
- **Origin:** Recorded at decision time

## Context

[ADR-0045](0045-heating-graphs-statistics-graph-chart-card.md) moved the Heating view's graphs to Statistics Graph Chart Card. The Energy, Media, System and Pis views still drew their history with built-in history graphs and the trend lines on tiles, each with a fixed period. The owner asked to bring the Heating view's graphs to the other views and to combine graphs where they show related values.

## Decision

The graphs on the Energy, Media, System and Pis views are Statistics Graph Chart Cards, set up like the Heating view's: wrapped in Config Template Card, with a period helper per view picked from pills in the view's header. Related values share one graph: grid usage, grid return, solar output and the solar forecast; the two energy prices; the three phases; Transmission's download and upload; the network throughput; and per Pi its CPU use and memory. The owner wants the same look on every view, and more detail than the built-in graphs give.

## Alternatives considered

- A fixed period per graph, without Config Template Card: less configuration, but the owner wanted the period pills on each view.
- One period helper shared by every view: changing the period on one view would change it on all of them.
- On the Pis view, one comparison graph per value across all Pis, or a graph for every tile: the owner chose one graph per Pi with CPU and memory, full width in the Pi's section.

## Consequences

- Each view has its own period helper: `input_select.energy_graph_period`, `input_select.media_graph_period`, `input_select.system_graph_period` and `input_select.pis_graph_period`, next to `input_select.heating_graph_period`.
- The trend lines on tiles that a graph replaced are gone. The Grid usage, Grid return and Solar output tiles are removed, since the power flow card and the power graph show those values. The Pis keep a tile with a six hour trend for the CPU temperature.
- The Security view keeps its built-in statistics graph: it draws hourly counts from a growing total, stacked, which needs no change.
- Every graph repeats the same card options, since a storage-mode dashboard cannot share configuration between cards.
- Transmission's speed sensors have no state class, so their graph reads raw history (`data_source: history`).
