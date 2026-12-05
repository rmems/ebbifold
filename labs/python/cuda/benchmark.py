"""Reusable measurement scaffolding for CUDA learning experiments.

The runner measures exactly the callable it is given. If host/device copies are
inside that callable, the result is transfer-inclusive; if copies happen outside
it, the result is kernel-only or compute-only. The runner never infers speedup
or success from unavailable hardware.
"""

from __future__ import annotations

import statistics
import time
from collections.abc import Callable
from dataclasses import dataclass


@dataclass(frozen=True)
class BenchmarkResult:
    label: str
    times_seconds: tuple[float, ...]
    warmup: int
    repetitions: int
    transfer_inclusive: bool
    synchronized: bool

    @property
    def mean_seconds(self) -> float:
        return statistics.fmean(self.times_seconds)

    @property
    def median_seconds(self) -> float:
        return statistics.median(self.times_seconds)

    @property
    def min_seconds(self) -> float:
        return min(self.times_seconds)

    @property
    def max_seconds(self) -> float:
        return max(self.times_seconds)

    @property
    def stdev_seconds(self) -> float:
        if len(self.times_seconds) < 2:
            return 0.0
        return statistics.stdev(self.times_seconds)

    def to_dict(self) -> dict[str, object]:
        return {
            "label": self.label,
            "times_seconds": list(self.times_seconds),
            "warmup": self.warmup,
            "repetitions": self.repetitions,
            "transfer_inclusive": self.transfer_inclusive,
            "synchronized": self.synchronized,
            "mean_seconds": self.mean_seconds,
            "median_seconds": self.median_seconds,
            "min_seconds": self.min_seconds,
            "max_seconds": self.max_seconds,
            "stdev_seconds": self.stdev_seconds,
        }


def cuda_synchronize() -> None:
    """Synchronize the current CUDA device when Numba-CUDA is available."""
    from numba import cuda

    cuda.synchronize()


def benchmark_operation(
    operation: Callable[[], None],
    *,
    label: str,
    warmup: int = 3,
    repetitions: int = 10,
    synchronize: Callable[[], None] | None = None,
    transfer_inclusive: bool = False,
) -> BenchmarkResult:
    """Benchmark an operation with warmup and repeated synchronized timing.

    Args:
        operation: Callable measured once per repetition. It must include all
            work intended to be measured.
        label: Human-readable measurement label.
        warmup: Unrecorded executions before measurement.
        repetitions: Recorded executions.
        synchronize: Optional synchronization callable invoked before stopping
            each timer; pass `cuda_synchronize` for GPU work.
        transfer_inclusive: Whether `operation` includes host/device transfers.
    """
    if warmup < 0:
        raise ValueError("warmup must be non-negative")
    if repetitions < 1:
        raise ValueError("repetitions must be at least one")

    for _ in range(warmup):
        operation()
        if synchronize is not None:
            synchronize()

    times = []
    for _ in range(repetitions):
        started = time.perf_counter()
        operation()
        if synchronize is not None:
            synchronize()
        times.append(time.perf_counter() - started)

    return BenchmarkResult(
        label=label,
        times_seconds=tuple(times),
        warmup=warmup,
        repetitions=repetitions,
        transfer_inclusive=transfer_inclusive,
        synchronized=synchronize is not None,
    )
