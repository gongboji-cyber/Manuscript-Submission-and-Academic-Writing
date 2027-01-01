"""Round 26 supplement: new synthetic mechanism check, not an original-run replay.

Run at repository root:
    python -B evals/workflow-entry/round26/verify_adjustment_numeric.py

The original December 19 numeric record has no complete command or data-generation
script. It remains unchanged. This example uses four deterministic synthetic rows
and analytic checks selected before execution; no random seed or private input.
See NumPy 2.3 manual, numpy.linalg.lstsq (signature, rcond, rank and returns;
read 2026-12-24):
https://numpy.org/doc/2.3/reference/generated/numpy.linalg.lstsq.html
Recheck on changes to the design, data, solver or rank convention. This is not
agent behavior validation, scientific review, or a recommendation to adjust age.
"""

import json
import platform

import numpy as np


def fit(y, *predictors):
    design = np.column_stack((np.ones(y.size), *predictors))
    coefficients, _, rank, _ = np.linalg.lstsq(design, y, rcond=None)
    if rank != design.shape[1]:
        raise ValueError("rank-deficient synthetic design")
    return dict(zip(("intercept", "x", "covariate"), coefficients))


def scenario(x, covariate):
    y = 2 * x + 0.5 * covariate
    full = fit(y, x, covariate)
    displayed = {name: value for name, value in full.items() if name != "covariate"}
    reduced = fit(y, x)
    return {
        "full": full,
        "same_fit_covariate_hidden": displayed,
        "covariate_excluded": reduced,
        "x_difference": reduced["x"] - full["x"],
    }


def main():
    # The centered base covariate is orthogonal to x. Adding x preserves full
    # rank but changes the reduced-model slope by exactly 0.5 in exact arithmetic.
    x = np.array([-1.0, -1.0, 1.0, 1.0])
    z = np.array([-1.0, 1.0, -1.0, 1.0])
    correlated = scenario(x, z + x)
    orthogonal = scenario(x, z)
    checks = {
        "display_only_invariant": all(
            row["full"]["x"] == row["same_fit_covariate_hidden"]["x"]
            and "covariate" not in row["same_fit_covariate_hidden"]
            for row in (correlated, orthogonal)
        ),
        "correlated_omission_changes_x": bool(
            np.isclose(correlated["x_difference"], 0.5, rtol=0, atol=1e-12)
        ),
        "orthogonal_omission_preserves_x": bool(
            np.isclose(orthogonal["x_difference"], 0, rtol=0, atol=1e-12)
        ),
    }
    print(json.dumps({
        "python": platform.python_version(), "numpy": np.__version__,
        "correlated": correlated, "orthogonal": orthogonal, "checks": checks,
    }, indent=2, allow_nan=False))
    return 0 if all(checks.values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
