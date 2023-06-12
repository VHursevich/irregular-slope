# Speed from irregular timestamps

```python
from derivative import slopes
print(slopes([(0,0), (1,1), (3,9), (7,49)]))
# [0.0, 2.0, 6.0, 14.0]
```

A centered difference between the two neighboring samples estimates the slope at their midpoint. With uneven spacing, that point can be far from the timestamp you care about.

This implementation differentiates the interpolating quadratic through each three-point window. The first and last estimates reuse the nearest window. No smoothing is applied, so nearly coincident timestamps amplify noise.

Tests run with `python3 -m unittest`.
