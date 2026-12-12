from collections.abc import Sequence
from dataclasses import dataclass
from typing import Any

from axiom.eval.model import Episode
from axiom.eval.statistics import mean_interval, wilson_interval
from axiom.hypotheses import Belief, decide

_BUDGET_TOLERANCE = 1e-9


@dataclass(frozen=True)
class Outcome:
    domain: str
    selector: str
    truth_kind: str
    truth: str
    budget: float
    decision: str | None


def decision_at_budget(episode: Episode, budget: float, threshold: float) -> str | None:
    last = None
    for step in episode.steps:
        if step.spent <= budget + _BUDGET_TOLERANCE:
            last = step
    if last is None:
        return None
    return decide(Belief(last.posterior, {}, last.adequate), threshold)


def identification_cost(episode: Episode, truth: str, threshold: float) -> float | None:
    cost = None
    for step in reversed(episode.steps):
        if not step.adequate or step.posterior.get(truth, 0.0) < threshold:
            break
        cost = step.spent
    return cost


def _row(key: tuple[str, str, str, float], outcomes: Sequence[Outcome]) -> dict[str, Any]:
    domain, selector, truth_kind, budget = key
    abstained = sum(o.decision is None for o in outcomes)
    if truth_kind == "development":
        correct = sum(o.decision == o.truth for o in outcomes)
    else:
        correct = abstained
    episodes = len(outcomes)
    low, high = wilson_interval(correct, episodes)
    return {
        "domain": domain,
        "selector": selector,
        "truth_kind": truth_kind,
        "budget": budget,
        "episodes": episodes,
        "correct": correct,
        "abstained": abstained,
        "wrong": episodes - correct - (abstained if truth_kind == "development" else 0),
        "rate": correct / episodes,
        "ci_low": low,
        "ci_high": high,
    }


def summarize(outcomes: Sequence[Outcome]) -> list[dict[str, Any]]:
    groups: dict[tuple[str, str, str, float], list[Outcome]] = {}
    for o in outcomes:
        groups.setdefault((o.domain, o.selector, o.truth_kind, o.budget), []).append(o)
    return [_row(key, groups[key]) for key in sorted(groups)]


def summarize_identification(
    costs: dict[tuple[str, str], list[float]],
) -> list[dict[str, Any]]:
    rows = []
    for (domain, selector), values in sorted(costs.items()):
        row: dict[str, Any] = {
            "domain": domain,
            "selector": selector,
            "identified": len(values),
            "mean": None,
            "ci_low": None,
            "ci_high": None,
        }
        if len(values) >= 2:
            row["mean"], row["ci_low"], row["ci_high"] = mean_interval(values)
        rows.append(row)
    return rows
