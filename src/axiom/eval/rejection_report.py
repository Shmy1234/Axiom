import sys
from pathlib import Path
from statistics import mean

import numpy as np
from scipy.stats import binomtest

from axiom.eval.rejection import FAMILIES, SD, Evidence, Trial, manifest, read

POLICIES = ("raw", "current", "means")
BINS = (0.5, 0.6, 0.7, 0.8, 0.9, 0.95, 1.0)
METRICS = ("identified", "wrong", "coverage", "false abstention", "correct rejection")


def outcomes(family: str, choice: str | None, valid: bool) -> tuple[int, ...]:
    if not valid:
        return (0,) * 5
    control = family in FAMILIES[:2]
    return tuple(
        map(
            int,
            (
                choice == family,
                choice is not None and choice != family,
                choice is not None,
                control and choice is None,
                not control and choice is None,
            ),
        )
    )


def scores(family: str, e: Evidence) -> tuple[float, float | None]:
    weights = e.posterior()
    top = max(weights, key=weights.__getitem__)
    brier = (weights[top] - int(top == family)) ** 2
    odds = (e.gompertz - e.logistic) / (2 * SD**2)
    if family not in weights:
        return brier, None
    return brier, float(np.logaddexp(0, -odds if family == "logistic" else odds))


def interval(delta: list[int]) -> tuple[float, float, float]:
    gain, loss = (binomtest(delta.count(sign), len(delta)).proportion_ci(0.975) for sign in (1, -1))
    return mean(delta), gain.low - loss.high, gain.high - loss.low


def contrast(left: list[int], right: list[int]) -> str:
    change, low, high = interval([x - y for x, y in zip(left, right, strict=True)])
    return f"{change:.2f} [{low:.3f}, {high:.3f}]"


def rates(rows: list[Trial]) -> None:
    print("|Metric|Raw|Current|Means|Current - raw|Means - raw|Means - current|")
    print("|---|---|---|---|---|---|---|")
    for i, name in enumerate(METRICS):
        values = [
            [outcomes(r.family, r.choices[j], r.evidence is not None)[i] for r in rows]
            for j in range(3)
        ]
        a, b, c = values
        print(
            f"|{name}|{sum(a)}|{sum(b)}|{sum(c)}|"
            f"{contrast(b, a)}|{contrast(c, a)}|{contrast(c, b)}|"
        )


def cell(points: list[tuple[float, int]]) -> str:
    if not points:
        return "0 / - / -"
    x, y = zip(*points, strict=True)
    return f"{len(x)} / {mean(x):.5f} / {mean(y):.3f}"


def curves(rows: list[Trial]) -> None:
    print("\n|Confidence|All|Raw|Current|Means|")
    print("|---|---|---|---|---|")
    for lo, hi in zip(BINS[:-1], BINS[1:], strict=True):
        cells = []
        for j in (-1, 0, 1, 2):
            points = []
            for r in rows:
                if r.evidence is None or (j >= 0 and r.choices[j] is None):
                    continue
                weights = r.evidence.posterior()
                top = max(weights, key=weights.__getitem__)
                p = weights[top]
                if lo <= p < hi or p == hi == 1:
                    points.append((p, int(top == r.family)))
            cells.append(cell(points))
        print(f"|{lo}-{hi}|" + "|".join(cells) + "|")


def report(path: Path) -> None:
    keys = manifest()
    rows = read(path, keys)
    if len(rows) != len(keys):
        raise ValueError("incomplete study")
    print("# Simulated rejection results\n")
    print("Counts per 100 planned trials. Paired differences in proportions with 95% intervals.")
    print("Curves give support / mean confidence / accuracy. Log loss in nats.")
    for family in FAMILIES:
        group = [r for r in rows if r.family == family]
        pairs = [scores(family, r.evidence) for r in group if r.evidence]
        losses = [loss for _, loss in pairs if loss is not None]
        print(f"\n## {family}\n")
        print(f"CPU {sum(r.cpu for r in group):.3f} s. Invalid {100 - len(pairs)}.")
        if pairs:
            print(
                f"Top-label Brier {mean(b for b, _ in pairs):.6g}.",
                f"Log loss {mean(losses):.6g}." if losses else "Log loss undefined.",
            )
        print()
        rates(group)
        curves(group)


if __name__ == "__main__":
    report(Path(sys.argv[1]))
