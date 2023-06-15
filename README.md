# Speed from irregular timestamps

[encoder.csv](encoder.csv) is a synthetic position trace. The underlying speed is 2 units/s. A bad reading at 8.1 seconds adds 35 units, then the clock keeps running through a long gap.

```sh
python3 differentiate.py --window 13 --max-gap 2 < encoder.csv
python3 differentiate.py --window 13 --max-gap 2 --robust 10 < encoder.csv
```

Look at the row for **6 seconds**. The first run estimates speed as 2.82077. Reweighting the large residual ten times brings it to 2.00000. Both runs leave the final two slope fields blank. The gap splits off a short interval with too few observations for a quadratic.

## Which estimator?

For exact readings, the original three-point routine differentiates an interpolating quadratic. Uneven time spacing shifts the midpoint of a naive centered difference, so the routine evaluates the derivative at the actual timestamp.

```python
from derivative import slopes
print(slopes([(0,0), (1,1), (3,9), (7,49)]))
# [0.0, 2.0, 6.0, 14.0]
```

For noisy samples, use `series.estimate` or the CSV command. It fits a polynomial to the nearest timestamps within the current interval. The local clock is centered and scaled to roughly [−1, 1]. Tri-cube distance weights give closer readings more influence. The solver uses reorthogonalized QR. Optional Huber iterations lower the influence of large residuals.

* Choose `--degree 1` for velocity alone. Degrees 2 and 3 also return acceleration. Set `--window` to at least one more than the degree. Increasing it smooths noise but can hide fast changes.
* `--max-gap` splits intervals when adjacent times differ by more than the supplied value. The estimator buffers one interval and looks ahead within it. Without a gap threshold, it buffers the input.
* Rename the source columns with `--time seconds --value position`. Input times must increase strictly. Times and readings must be finite.

The output preserves each reading alongside its fitted value. Status `edge` marks a one-sided fit, `short` an undersized interval and `singular` a numerically unstable window. `residual_rms` uses the final weights. `downweighted` counts observations below half their original weight. Neither is a confidence interval. Abrupt real changes can look like outliers.

Python 3.10+ and the standard library are enough. Run `python3 -m unittest -v` for exact cubics, large timestamps, robustness, gaps and malformed CSV.
