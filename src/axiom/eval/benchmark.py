import json
import time
from collections.abc import Callable
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

from axiom.eval.checkpoint import digest, restore, save
from axiom.eval.domains import (
    GROWTH,
    PREDATOR_PREY,
    DomainSpec,
    LawSpec,
    Streams,
    episode_streams,
    truth_law,
)
from axiom.eval.episode import run_episode
from axiom.eval.model import LABEL, Episode, EpisodeSettings
from axiom.eval.report import (
    Outcome,
    decision_at_budget,
    identification_cost,
    summarize,
    summarize_identification,
)
from axiom.select import (
    ExpectedInformationGain,
    QueryByCommittee,
    RandomSelector,
    ResidualSelector,
    RobustSelector,
    Selector,
    SpaceFillingSelector,
)

SELECTOR_NAMES = ("random", "space_filling", "query_by_committee", "expected_information_gain")
_TIMES = (2.0, 4.0, 6.0, 8.0, 10.0)


@dataclass(frozen=True)
class BenchmarkConfig:
    name: str
    domains: tuple[DomainSpec, ...]
    seeds: tuple[int, ...]
    budgets: tuple[float, ...]
    noise_std: float
    times: tuple[float, ...]
    pool_size: int
    information_gain_samples: int
    threshold: float
    selectors: tuple[str, ...] = SELECTOR_NAMES

    @property
    def episode_budget(self) -> float:
        return max(self.budgets)


SMOKE = BenchmarkConfig("smoke", (GROWTH,), (0, 1), (3.0, 4.5), 0.3, _TIMES, 32, 64, 0.95)
FULL = BenchmarkConfig(
    "full",
    (GROWTH, PREDATOR_PREY),
    tuple(range(10)),
    (3.0, 6.0, 9.0, 15.0),
    0.3,
    _TIMES,
    32,
    64,
    0.95,
)
DEMO = BenchmarkConfig("demo", (GROWTH,), (0, 1, 2, 3), (3.0, 6.0, 9.0), 0.3, _TIMES, 32, 64, 0.95)
DEMO_PREDATOR_PREY = BenchmarkConfig(
    "demo_predator_prey", (PREDATOR_PREY,), (0,), (3.0, 6.0, 9.0), 0.3, _TIMES, 32, 64, 0.95
)
DEMO_RESIDUAL = BenchmarkConfig(
    "demo_residual",
    (GROWTH,),
    DEMO.seeds,
    DEMO.budgets,
    0.3,
    _TIMES,
    32,
    64,
    0.95,
    ("query_by_committee", "expected_information_gain", "residual"),
)
DEMO_ROBUST = BenchmarkConfig(
    "demo_robust",
    (GROWTH,),
    DEMO.seeds,
    DEMO.budgets,
    DEMO.noise_std,
    DEMO.times,
    DEMO.pool_size,
    DEMO.information_gain_samples,
    DEMO.threshold,
    (*DEMO_RESIDUAL.selectors, "robust"),
)
CONFIGS = {
    config.name: config
    for config in (SMOKE, DEMO, DEMO_PREDATOR_PREY, DEMO_RESIDUAL, DEMO_ROBUST, FULL)
}


def make_selector(name: str, config: BenchmarkConfig, seed: int) -> Selector:
    if name == "robust":
        return RobustSelector()
    if name == "random":
        return RandomSelector(seed)
    if name == "space_filling":
        return SpaceFillingSelector()
    if name == "query_by_committee":
        return QueryByCommittee()
    if name == "residual":
        return ResidualSelector()
    if name == "expected_information_gain":
        return ExpectedInformationGain(config.noise_std, config.information_gain_samples, seed)
    raise ValueError(f"unknown selector: {name}")


Case = tuple[int, DomainSpec, int, LawSpec, str, int]


def _cases(config: BenchmarkConfig) -> list[Case]:
    cases: list[Case] = []
    for domain_index, domain in enumerate(config.domains):
        laws = [(spec, "development") for spec in domain.development]
        laws += [(spec, "held_out") for spec in domain.held_out]
        for law_index, (spec, kind) in enumerate(laws):
            cases.extend((domain_index, domain, law_index, spec, kind, s) for s in config.seeds)
    return cases


def _episode(
    config: BenchmarkConfig, domain: DomainSpec, spec: LawSpec, streams: Streams, selector: str
) -> Episode:
    environment = domain.environment(
        truth_law(spec, streams.truth), config.noise_std, config.episode_budget, streams.noise
    )
    settings = EpisodeSettings(
        domain.library(), config.noise_std, config.times, config.pool_size, config.threshold
    )
    return run_episode(
        environment, make_selector(selector, config, streams.selector), settings, streams.pool
    )


def _episode_name(domain: str, selector: str, spec: LawSpec, seed: int) -> str:
    return f"{domain}-{selector}-{spec.name}-{seed}"


def _index_entry(
    domain: str, selector: str, spec: LawSpec, kind: str, seed: int, streams: Streams
) -> dict[str, Any]:
    return {
        "file": f"{_episode_name(domain, selector, spec, seed)}.json",
        "domain": domain,
        "selector": selector,
        "truth": spec.name,
        "truth_kind": kind,
        "seed": seed,
        "truth_parameters": asdict(truth_law(spec, streams.truth)),
    }


def _settings(config: BenchmarkConfig) -> dict[str, Any]:
    return {
        "noise_std": config.noise_std,
        "times": list(config.times),
        "pool_size": config.pool_size,
        "information_gain_samples": config.information_gain_samples,
        "threshold": config.threshold,
        "seeds": list(config.seeds),
        "episode_budget": config.episode_budget,
        "selectors": list(config.selectors),
    }


def _report(
    config: BenchmarkConfig,
    outcomes: list[Outcome],
    costs: dict[tuple[str, str], list[float]],
    elapsed: float,
) -> dict[str, Any]:
    return {
        "label": LABEL,
        "config": config.name,
        "settings": _settings(config),
        "rows": summarize(outcomes),
        "identification_cost": summarize_identification(costs),
        "runtime_seconds": {"value": elapsed, "label": "measured"},
    }


def checkpoint_identity(config: BenchmarkConfig, entry: dict[str, Any], streams: Streams) -> str:
    settings = _settings(config)
    return json.dumps(
        [1, config.name, settings, config.budgets, entry, asdict(streams)], sort_keys=True
    )


def run_benchmark(
    config: BenchmarkConfig,
    out: Path,
    clock: Callable[[], float] = time.perf_counter,
    *,
    resume: bool = False,
) -> None:
    if resume and not set(config.selectors).issubset(SELECTOR_NAMES):
        raise ValueError("resume requires fixed-cost baseline selectors")
    started = clock()
    reused = 0
    (out / "episodes").mkdir(parents=True, exist_ok=True)
    outcomes: list[Outcome] = []
    costs: dict[tuple[str, str], list[float]] = {}
    index: list[dict[str, Any]] = []
    for domain_index, domain, law_index, spec, kind, seed in _cases(config):
        streams = episode_streams(domain_index, law_index, seed)
        for selector in config.selectors:
            entry = _index_entry(domain.name, selector, spec, kind, seed, streams)
            path = out / "episodes" / entry["file"]
            episode = None
            if resume:
                identity = checkpoint_identity(config, entry, streams)
                environment = domain.environment(
                    truth_law(spec, streams.truth),
                    config.noise_std,
                    config.episode_budget,
                    streams.noise,
                )
                settings = EpisodeSettings(
                    domain.library(),
                    config.noise_std,
                    config.times,
                    config.pool_size,
                    config.threshold,
                )
                episode = restore(path, identity, environment, settings, streams.pool)
            if episode is None:
                episode = _episode(config, domain, spec, streams, selector)
                data = episode.to_json()
                save(path, data)
                if resume:
                    save(path.with_suffix(".sha256"), digest(identity, data))
            else:
                reused += 1
            index.append(entry)
            outcomes.extend(
                Outcome(
                    domain.name,
                    selector,
                    kind,
                    spec.name,
                    budget,
                    decision_at_budget(episode, budget, config.threshold),
                )
                for budget in config.budgets
            )
            cost = identification_cost(episode, spec.name, config.threshold)
            if kind == "development" and cost is not None:
                costs.setdefault((domain.name, selector), []).append(cost)
    report = _report(config, outcomes, costs, clock() - started) | {"episodes": index}
    if resume:
        report["reused_episodes"] = reused
        report["runtime_seconds"]["label"] = "measured this invocation"
    save(out / "report.json", json.dumps(report, indent=2))
