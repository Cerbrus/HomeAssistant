# ADR-0066: Name models of the house map after the product

- **Status:** Accepted
- **Date:** 2026-12-30
- **Origin:** Recorded at decision time

## Context

The furniture models had general names, such as `cube-cabinet`, and sizes that were partly calculated from photos. For IKEA furniture the maker publishes the sizes. The owner asked for the names of the products.

## Decision

A model of an IKEA product is named after it: `ikea-` plus the name and, where needed, the variant (`ikea-kallax-1x4`). It gets the published size, unless the owner measured something else. Only products the owner confirmed get such a name.

## Alternatives considered

- **General names**: do not say which product it is, so its size cannot be looked up.
- **A name guessed from a photo**: a wrong product brings a wrong size.

## Consequences

- Sizes that differ from the product are listed in [house-map.md](../house-map.md).
- Something new from IKEA starts with asking which product it is.
