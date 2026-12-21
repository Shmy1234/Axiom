import math
from pathlib import Path

import pytest
from hypothesis import given
from hypothesis import strategies as st

from axiom.eval.rejection import Evidence, decisions, manifest, measure, resume
from axiom.eval.rejection_report import interval, outcomes, scores


def test_gate_uses_only_shared_fit_statistics() -> None:
    evidence = Evidence(10, 14, 6)
    assert decisions(evidence) == ("logistic", "logistic", None)
    assert decisions(Evidence(10, 14, 9)) == ("logistic",) * 3
    assert decisions(Evidence(10, 10, 9)) == (None,) * 3


@pytest.mark.parametrize("rss", [math.nan, math.inf, -1, 0.5])
def test_failed_fit_invalidates_all(rss: float) -> None:
    with pytest.raises(ValueError, match="invalid fit"):
        decisions(Evidence(2, rss, 1))


def test_missing_pair_is_neither_success_nor_rejection() -> None:
    assert outcomes("richards", None, False) == (0, 0, 0, 0, 0)
    assert outcomes("richards", None, True) == (0, 0, 0, 0, 1)
    assert outcomes("logistic", None, True) == (0, 0, 0, 1, 0)
    assert outcomes("logistic", "gompertz", True) == (0, 1, 1, 0, 0)
    assert interval([1, 0, 0, 0])[0] == 0.25


def test_closed_set_scores_exclude_unknowns_and_preserve_extreme_losses() -> None:
    assert scores("richards", Evidence(1, 1, 0)) == (0.25, None)
    assert scores("logistic", Evidence(1, 1, 0)) == (0.25, math.log(2))
    assert scores("gompertz", Evidence(1, 181, 0)) == (1, 1000)


@given(st.floats(0, 100))
def test_equal_rss_is_ambiguous(rss: float) -> None:
    assert decisions(Evidence(rss, rss, 0)) == (None,) * 3


def test_manifest_and_resume(tmp_path: Path) -> None:
    assert len({seed for _, seed in manifest()}) == 400
    assert min(seed for _, seed in manifest()) == 40000000000
    key = ("logistic", 123)
    assert measure(*key) == measure(*key)
    path = tmp_path / "run.jsonl"
    first = resume(path, [key])
    assert first[0].evidence is not None
    assert resume(path, [key]) == first
    with pytest.raises(ValueError, match="manifest"):
        resume(path, [("richards", 123)])


def test_audit_rejects_changed_fit() -> None:
    from axiom.eval.rejection import Trial
    from axiom.eval.rejection_audit import audit_trial

    with pytest.raises(ValueError, match="fit"):
        audit_trial(Trial("logistic", 123, Evidence(0, 0, 0), (None,) * 3, 0))


def test_relabeling_identical_data_cannot_change_decisions(monkeypatch: pytest.MonkeyPatch) -> None:
    from axiom.eval import rejection

    data = rejection.observations("gompertz", 321)
    assert sum(o.cost for _, o in data) == 15
    monkeypatch.setattr(rejection, "observations", lambda family, seed: data)
    left = rejection.run(("gompertz", 321))
    right = rejection.run(("richards", 987))
    assert left.evidence is not None
    assert left.evidence == right.evidence
    assert left.choices == right.choices


@pytest.mark.parametrize("failure", [RuntimeError, KeyError])
def test_fit_failure_is_recorded(monkeypatch: pytest.MonkeyPatch, failure: type[Exception]) -> None:
    from axiom.eval import rejection

    def fail(*args: object) -> None:
        raise failure

    monkeypatch.setattr(rejection, "fit_candidate", fail)
    trial = rejection.run(("logistic", 123))
    assert trial.evidence is None
    assert trial.error == failure.__name__
    assert trial.choices == (None,) * 3
