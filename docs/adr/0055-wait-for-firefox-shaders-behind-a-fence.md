# ADR-0055: Wait for the house map's shaders in Firefox behind a fence

- **Status:** Accepted
- **Date:** 2026-12-27
- **Origin:** Recorded at decision time

## Context

The house map ([ADR-0054](0054-house-map-in-3d-with-our-own-renderer.md)) opens in plain colours and compiles its three textured shaders in the background. Chromium reports when a shader is ready (`KHR_parallel_shader_compile`). Firefox does not have that extension. There `linkProgram` returns at once, and the first question about the program blocks the page until the compiler is done.

The map compiled the shaders one at a time in idle moments. Measured in Firefox on the owner's laptop, that froze the page three times after the first picture, for 2.0 to 3.0 seconds in total.

## Decision

In Firefox, start all three shaders at once, put a fence (`fenceSync`) behind them in the command queue, and ask about the shaders only when the fence is reached. The fence is checked on a timer, so the page keeps running.

## Alternatives considered

- **One at a time in idle moments** (what it was): every shader still blocks for as long as it compiles.
- **Polling with `SYNC_FLUSH_COMMANDS_BIT`**, as Firefox advises in a console warning: after about 60 flushes without an answer Firefox blocks the page itself until its queue is empty, which brought back a freeze of up to 1.3 seconds. So the queue is flushed once and polled without the flag. The warning appears after 100 polls (5 seconds) and is harmless.
- **`checkShaderErrors = false` in three.js**: no gain, the uniforms are still read on first use.
- **Simpler textures**: the texture code as a whole costs about 0.65 seconds per shader and no single texture stands out, so this would change the look for little gain.

## Consequences

- Measured with `npm run perf -- firefox`: the page is blocked for 0.1 to 0.3 seconds after the first picture, down from 2.5 to 4.5 seconds in the same runs. The textures appear as late as before, about 3 seconds after opening.
- The map itself still stands still while the shaders compile, 2 to 3 seconds in one stretch: Firefox draws the map in the same queue as the compiling. A second graphics context is blocked just as long and its result cannot be shared, so this cannot be moved out of the way. A spinner over the map shows that it is busy.
- After 20 seconds without a signal (`COMPILE_LIMIT_MS`) the shaders are asked anyway, which blocks as before.
- This leans on Firefox handling the commands in order. When Firefox gets the extension, the map takes that path by itself and this one is no longer used.
- A material that needs another shader still has to be added to `prepare()`.
