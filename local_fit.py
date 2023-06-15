"""Small weighted polynomial fits via reorthogonalized QR."""

from math import fsum, hypot, sqrt
from statistics import median


class Singular(ArithmeticError):
    """The selected timestamps cannot support this polynomial degree."""


def dot(a, b):
    return fsum(x * y for x, y in zip(a, b, strict=True))


def solve(x, y, weights, degree):
    root = [sqrt(w) for w in weights]
    n = degree + 1
    r = [[0.0] * n for _ in range(n)]
    q = []
    for j in range(n):
        column = [w * t**j for w, t in zip(root, x)]
        # A second orthogonalization pass helps when observations cluster
        # on one side of the current point.
        for _ in range(2):
            for i, basis in enumerate(q):
                component = dot(column, basis)
                r[i][j] += component
                column = [v - component * u for v, u in zip(column, basis)]
        pivot = hypot(*column)
        if pivot <= 1e-11 * hypot(*root):
            raise Singular("rank-deficient local fit")
        r[j][j] = pivot
        q.append([v / pivot for v in column])
    target = [v * w for v, w in zip(y, root)]
    coefficients = [dot(basis, target) for basis in q]
    for j in reversed(range(n)):
        rhs = dot(r[j][j + 1 :], coefficients[j + 1 :])
        coefficients[j] = (coefficients[j] - rhs) / r[j][j]
    return coefficients


def local(x, y, degree, iterations):
    # A shoulder just beyond the farthest observation keeps all points
    # available even in a minimal window.
    base = [(1 - abs(t / 1.35) ** 3) ** 3 for t in x]
    weights = base
    for step in range(iterations + 1):
        coefficients = solve(x, y, weights, degree)
        residuals = [
            v - fsum(c * t**j for j, c in enumerate(coefficients)) for t, v in zip(x, y)
        ]
        if step == iterations:
            break
        center = median(residuals)
        deviation = median(abs(e - center) for e in residuals)
        scale = max(1e-14 * max(map(abs, y)), 1.4826 * deviation)
        if scale == 0:
            break
        # Huber weights retain a small influence rather than dropping a
        # reading completely. Recompute from the original distance weights.
        limit = 1.345 * scale
        weights = [
            w if abs(e) <= limit else w * limit / abs(e)
            for w, e in zip(base, residuals)
        ]
    rms = sqrt(fsum(w * e * e for w, e in zip(weights, residuals)) / fsum(weights))
    return coefficients, rms, sum(w < 0.5 * b for w, b in zip(weights, base))
