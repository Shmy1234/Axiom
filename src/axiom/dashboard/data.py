import json
from pathlib import Path
from typing import Any

import numpy as np

from axiom.envs import (
    Gompertz,
    HollingII,
    HollingIII,
    Law,
    Logistic,
    LotkaVolterra,
    Richards,
    growth_trajectory,
    predator_prey_trajectory,
)

_LAWS: dict[str, type[Law]] = {
    "logistic": Logistic,
    "gompertz": Gompertz,
    "richards": Richards,
    "lotka_volterra": LotkaVolterra,
    "holling_ii": HollingII,
    "holling_iii": HollingIII,
}
_CURVE_POINTS = 60


def truth_curve(law: Law, experiment: dict[str, Any]) -> dict[str, list[float]]:
    end = max(experiment["times"])
    times = np.linspace(end / _CURVE_POINTS, end, _CURVE_POINTS)
    if isinstance(law, Logistic | Gompertz | Richards):
        values = growth_trajectory(law, experiment["n0"], times)
        return {"times": times.tolist(), "values": values.tolist()}
    prey, predator = predator_prey_trajectory(
        law, experiment["prey0"], experiment["predator0"], tuple(times.tolist())
    )
    return {"times": times.tolist(), "prey": prey.tolist(), "predator": predator.tolist()}


def _episode(run: Path, entry: dict[str, Any]) -> dict[str, Any]:
    record = json.loads((run / "episodes" / entry["file"]).read_text(encoding="utf-8"))
    law = _LAWS[entry["truth"]](**entry["truth_parameters"])
    steps = [step | {"truth": truth_curve(law, step["experiment"])} for step in record["steps"]]
    return entry | {
        "library": record["settings"]["library"],
        "threshold": record["settings"]["threshold"],
        "decision": record["decision"],
        "steps": steps,
    }


def load_run(run: Path) -> dict[str, Any]:
    report: dict[str, Any] = json.loads((run / "report.json").read_text(encoding="utf-8"))
    episodes = [_episode(run, entry) for entry in report.pop("episodes")]
    return report | {"episodes": episodes}
