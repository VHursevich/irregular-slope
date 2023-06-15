"""Local smoothing, velocity and acceleration on an irregular clock."""

from dataclasses import dataclass
from math import isfinite

from local_fit import Singular, local


@dataclass(frozen=True)
class Estimate:
    time: float
    reading: float
    smooth: float | None
    slope: float | None
    acceleration: float | None
    residual_rms: float | None
    downweighted: int
    count: int
    status: str


def segment(rows, window, degree, iterations):
    # The contiguous block of k nearest timestamps moves only forward.
    start = 0
    size = min(window, len(rows))
    for t, v in rows:
        while (
            start + size < len(rows) and rows[start + size][0] - t < t - rows[start][0]
        ):
            start += 1
        block = rows[start : start + size]
        if size < degree + 1:
            yield Estimate(t, v, None, None, None, None, 0, size, "short")
            continue
        span = max(abs(block[0][0] - t), abs(block[-1][0] - t))
        if not isfinite(span):
            raise ValueError("time span overflow")
        x = [(s - t) / span for s, _ in block]
        y = [u - v for _, u in block]
        if not all(map(isfinite, y)):
            raise ValueError("reading range overflow")
        try:
            coef, rms, reduced = local(x, y, degree, iterations)
        except Singular:
            yield Estimate(t, v, None, None, None, None, 0, size, "singular")
            continue
        velocity = coef[1] / span
        acceleration = 2 * coef[2] / span / span if degree >= 2 else None
        status = "edge" if t in (block[0][0], block[-1][0]) else "ok"
        yield Estimate(
            t, v, v + coef[0], velocity, acceleration, rms, reduced, size, status
        )


def estimate(samples, *, window=9, degree=2, iterations=0, max_gap=None):
    if degree not in (1, 2, 3) or type(window) is not int or window <= degree:
        raise ValueError("degree 1..3 needs at least degree+1 samples per window")
    if type(iterations) is not int or not 0 <= iterations <= 30:
        raise ValueError("use 0..30 robustness iterations")
    if max_gap is not None and (not isfinite(max_gap) or max_gap <= 0):
        raise ValueError("max_gap must be positive")
    block = []
    for t, v in samples:
        if not (isfinite(t) and isfinite(v)):
            raise ValueError("nonfinite reading")
        if block:
            delta = t - block[-1][0]
            if delta <= 0:
                raise ValueError("timestamps must strictly increase")
            if max_gap is not None and delta > max_gap:
                yield from segment(block, window, degree, iterations)
                block = []
        block.append((t, v))
    yield from segment(block, window, degree, iterations)
