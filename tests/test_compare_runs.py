"""Tests for scripts/compare_runs.py — eval comparison logic (pure, no network)."""

import importlib.util
import json
from pathlib import Path

import pytest

spec = importlib.util.spec_from_file_location(
    "compare_runs", Path(__file__).parent.parent / "scripts" / "compare_runs.py"
)
assert spec is not None and spec.loader is not None
compare_runs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(compare_runs)


def test_mcnemar_exact_zero_discordant_is_one():
    assert compare_runs.mcnemar_exact(0, 0) == pytest.approx(1.0)


def test_mcnemar_exact_one_one_clips_to_one():
    assert compare_runs.mcnemar_exact(1, 1) == pytest.approx(1.0)


def test_mcnemar_exact_four_zero_is_eighth():
    assert abs(compare_runs.mcnemar_exact(4, 0) - 0.125) < 1e-9


def test_compare_counts_totals_and_discordants():
    a = {"x": True, "y": False, "z": True}
    b = {"x": True, "y": True, "z": False}
    c = compare_runs.compare(a, b)
    assert c["a_total"] == 2 and c["b_total"] == 2 and c["same"] == 1
    assert c["only_b"] == ["y"] and c["only_a"] == ["z"]
    assert c["p"] == compare_runs.mcnemar_exact(1, 1)


def test_compare_rejects_disjoint_instance_sets():
    with pytest.raises(ValueError):
        compare_runs.compare({"x": True}, {"y": True})


def test_compare_intersects_partial_overlap_and_reports_exclusions():
    a = {"x": True, "y": False, "z": True}
    b = {"y": True, "z": False}
    c = compare_runs.compare(a, b)
    assert c["n"] == 2 and c["same"] == 0
    assert c["excluded_a"] == ["x"] and c["excluded_b"] == []
    assert c["a_total"] == 1 and c["b_total"] == 1
    assert c["only_b"] == ["y"] and c["only_a"] == ["z"]


def test_adherence_counts_from_traj_tree(tmp_path):
    d = tmp_path / "rollout" / "a__a-1"
    d.mkdir(parents=True)
    msgs = [
        {"role": "user", "content": "fix it"},
        {"role": "assistant", "content": "run pytest and git diff"},
        {"role": "assistant", "content": "pytest again, python -m test"},
    ]
    (d / "a__a-1.traj.json").write_text(json.dumps({"messages": msgs}))
    got = compare_runs.adherence(tmp_path)
    assert got["test_runner_calls"] == 3
    assert got["git_diff_inspections"] == 1
    assert got["messages"] == 3


def test_adherence_handles_empty_run_dir(tmp_path):
    assert compare_runs.adherence(tmp_path) == {
        "test_runner_calls": 0,
        "git_diff_inspections": 0,
        "messages": 0,
    }
