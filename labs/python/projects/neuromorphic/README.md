# Neuromorphic mathematics lab

Starter lab for the mathematics of spiking neurons: exponential decay,
first-order differential equations, and the leaky integrate-and-fire (LIF)
model — groundwork for later neuromorphic-computing research.

## Layout

- `starter.py` — learner-owned: decay, Euler stepping, membrane updates,
  threshold crossings, full LIF simulation.
- `hints/level-{1,2,3}.md` — graduated hints.

## Interfaces

- Membrane potential: voltages are plain floats in millivolts-by-convention
  (units are consistent but arbitrary — the mathematics is unit-agnostic).
- Threshold crossings: `threshold_crossings` returns spike times from any
  voltage series, independent of how it was produced.
- Spike visualization contract: `simulate_lif` returns
  `{"times": [...], "voltages": [...], "spike_times": [...]}` — plot-ready
  sequences shared with the Manim studio's trace importer.

## Tests

```
python -m unittest discover -s tests -v   # from labs/python/
```
