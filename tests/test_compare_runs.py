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


# --- polycheck metrics -----------------------------------------------------


def test_polycheck_metrics_reads_scb_block(tmp_path: Path):
    reports = tmp_path / "polycheck-reports"
    reports.mkdir()
    (reports / "polycheck-report.json").write_text(json.dumps(
        {"metrics": {"scb-check": {"verbosity": 1.0, "erosion": 0.0, "cog_erosion": 1.0}}}
    ))
    m = compare_runs.polycheck_metrics(tmp_path)
    assert m == {"verbosity": 1.0, "erosion": 0.0, "cog_erosion": 1.0}


def test_polycheck_metrics_missing_report_returns_none(tmp_path: Path):
    assert compare_runs.polycheck_metrics(tmp_path) is None


def test_main_outcome_mode_prints_behavior_lines(tmp_path: Path, capsys):
    a, b = tmp_path / "a", tmp_path / "b"
    for d in (a, b):
        d.mkdir()
        (d / "results.jsonl").write_text('{"id": "x", "success": true}\n')
    rc = compare_runs.main(["--a", str(a), "--b", str(b)])
    assert rc == 0
    out = capsys.readouterr().out
    assert "mcnemar" in out
    assert "behavior a:" in out and "behavior b:" in out


def test_main_metrics_only_comparison(tmp_path: Path, capsys):
    for name, verb in (("a", 0.0), ("b", 1.0)):
        d = tmp_path / name
        reports = d / "polycheck-reports"
        reports.mkdir(parents=True)
        (reports / "polycheck-report.json").write_text(json.dumps(
            {"metrics": {"scb-check": {"verbosity": verb, "erosion": 0.0, "cog_erosion": verb}}}
        ))
    rc = compare_runs.main(["--a", str(tmp_path / "a"), "--b", str(tmp_path / "b")])
    assert rc == 0
    out = capsys.readouterr().out
    assert "verbosity=0.0" in out and "verbosity=1.0" in out
    assert "delta verbosity" in out
