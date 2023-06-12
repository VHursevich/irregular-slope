from math import isfinite


def slopes(samples):
    data = list(samples)
    if len(data) < 3:
        raise ValueError("at least three samples required")
    if not all(isfinite(x) and isfinite(y) for x, y in data):
        raise ValueError("nonfinite reading")
    if any(b[0] <= a[0] for a, b in zip(data, data[1:])):
        raise ValueError("timestamps must increase")
    result = []
    for i, (t, _) in enumerate(data):
        start = min(max(i - 1, 0), len(data) - 3)
        (a, u), (b, v), (c, w) = data[start : start + 3]
        left = (v - u) / (b - a)
        curvature = ((w - v) / (c - b) - left) / (c - a)
        result.append(left + curvature * ((t - a) + (t - b)))
    return result
