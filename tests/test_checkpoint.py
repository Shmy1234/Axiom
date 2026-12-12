import json
from dataclasses import replace
from pathlib import Path
from unittest.mock import Mock

import pytest

from axiom.eval import benchmark
from axiom.eval.domains import episode_streams, truth_law


def test_resume(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    config = replace(benchmark.SMOKE, seeds=(0,), selectors=("random",))
    benchmark.run_benchmark(config, tmp_path, resume=True)
    report = tmp_path / "report.json"
    expected = json.loads(report.read_text())
    paths = sorted((tmp_path / "episodes").glob("*.json"))
    record = Mock(wraps=benchmark._episode)
    monkeypatch.setattr(benchmark, "_episode", record)
    paths[0].write_text("{")
    paths[1].write_bytes(paths[2].read_bytes())
    benchmark.run_benchmark(config, tmp_path, resume=True)
    assert record.call_count == 2
    actual = json.loads(report.read_text())
    for key in ("rows", "identification_cost", "episodes"):
        assert actual[key] == expected[key]
    benchmark.run_benchmark(replace(config, information_gain_samples=8), tmp_path, resume=True)
    assert record.call_count == 5


def test_incomplete_checkpoint() -> None:
    from axiom.eval.checkpoint import replay

    config = benchmark.SMOKE
    domain = config.domains[0]
    spec = domain.development[0]
    streams = episode_streams(0, 0, 0)
    episode = benchmark._episode(config, domain, spec, streams, "random")
    environment = domain.environment(
        truth_law(spec, streams.truth), config.noise_std, config.episode_budget, streams.noise
    )
    partial = replace(episode, steps=episode.steps[:-1])
    with pytest.raises(ValueError, match="inconsistent"):
        replay(partial.to_json(), environment, episode.settings, episode.seed)
