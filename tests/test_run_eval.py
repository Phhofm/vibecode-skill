"""Tests for scripts/run_eval.py — the vibecode A/B eval runner.

Pure logic only (splits, overlay assembly, results conversion, failure-sample
extraction). Subprocess/docker/LLM boundaries are integration territory and
not covered here.
"""

import importlib.util
import json
from pathlib import Path

import pytest

spec = importlib.util.spec_from_file_location(
    "run_eval", Path(__file__).parent.parent / "scripts" / "run_eval.py"
)
assert spec is not None and spec.loader is not None
run_eval = importlib.util.module_from_spec(spec)
spec.loader.exec_module(run_eval)


# --- make_splits ----------------------------------------------------------


def test_make_split_sizes_are_2_2_6():
    ids = [f"repo__repo-{i}" for i in range(500)]
    s = run_eval.make_splits(ids)
    assert len(s["train"]) == 100
    assert len(s["val"]) == 100
    assert len(s["test"]) == 300


def test_make_splits_is_deterministic():
    ids = [f"repo__repo-{i}" for i in range(500)]
    assert run_eval.make_splits(ids) == run_eval.make_splits(ids)


def test_make_splits_are_disjoint_and_complete():
    ids = {f"repo__repo-{i}" for i in range(500)}
    s = run_eval.make_splits(sorted(ids))
    t, v, te = set(s["train"]), set(s["val"]), set(s["test"])
    assert not (t & v) and not (t & te) and not (v & te)
    assert t | v | te == ids


# --- committed split file -------------------------------------------------


def test_committed_splits_file_is_valid():
    path = Path(__file__).parent.parent / "scripts" / "splits.json"
    data = json.loads(path.read_text())
    assert set(data) == {"train", "val", "test", "seed", "source"}
    all_ids = data["train"] + data["val"] + data["test"]
    assert len(all_ids) == len(set(all_ids)) == 500
    assert len(data["train"]) == 100 and len(data["val"]) == 100


# --- build_overlay --------------------------------------------------------


BASE = "You are a helpful assistant that fixes bugs."


def test_build_overlay_appends_skill_to_system_template():
    overlay = run_eval.build_overlay(BASE, "# VibeCode\n\nBe excellent.")
    template = overlay["agent"]["system_template"]
    assert template.startswith(BASE)
    assert "# VibeCode" in template
    assert "Be excellent." in template


def test_build_overlay_returns_none_for_empty_skill():
    assert run_eval.build_overlay(BASE, "") is None
    assert run_eval.build_overlay(BASE, None) is None


# --- results_from ---------------------------------------------------------


PREDS = {
    "a__a-1": {"model_patch": "PATCH_A"},
    "b__b-2": {"model_patch": "PATCH_B"},
}
REPORT = {
    "resolved_ids": ["a__a-1"],
    "unresolved_ids": ["b__b-2"],
}
DATASET = {
    "a__a-1": {"problem_statement": "Fix the flux capacitor."},
    "b__b-2": {"problem_statement": "Stop the memory leak."},
}


def test_results_from_rows_have_contract_keys():
    rows = run_eval.results_from(PREDS, REPORT, DATASET)
    assert rows == [
        {
            "id": "a__a-1",
            "input": "Fix the flux capacitor.",
            "expected": "FAIL_TO_PASS tests pass and PASS_TO_PASS tests hold",
            "predicted": "PATCH_A",
            "success": True,
        },
        {
            "id": "b__b-2",
            "input": "Stop the memory leak.",
            "expected": "FAIL_TO_PASS tests pass and PASS_TO_PASS tests hold",
            "predicted": "PATCH_B",
            "success": False,
        },
    ]


# --- extract_failed_samples ------------------------------------------------


def test_extract_failed_samples_writes_only_failed(tmp_path: Path):
    run_dir = tmp_path / "run"
    for iid in ("a__a-1", "b__b-2"):
        d = run_dir / iid
        d.mkdir(parents=True)
        (d / f"{iid}.traj.json").write_text(
            json.dumps({"messages": [{"role": "user", "content": "hi"}, {"role": "assistant", "content": "ls"}]})
        )
    out = tmp_path / "failed"
    n = run_eval.extract_failed_samples(run_dir, ["b__b-2"], out)
    assert n == 1
    files = list(out.glob("*.md"))
    assert len(files) == 1
    assert "b__b-2" in files[0].read_text()
    assert "ls" in files[0].read_text()


def test_extract_failed_samples_handles_missing_traj(tmp_path: Path):
    run_dir = tmp_path / "run"
    run_dir.mkdir(parents=True)
    out = tmp_path / "failed"
    assert run_eval.extract_failed_samples(run_dir, ["x__x-9"], out) == 0


# --- select_skill_text ----------------------------------------------------


def test_select_skill_text_uses_candidate_file_when_given(tmp_path: Path):
    cand = tmp_path / "candidate.md"
    cand.write_text("# Candidate skill v2")
    text = run_eval.select_skill_text("skill", str(cand))
    assert text == "# Candidate skill v2"


def test_select_skill_text_falls_back_to_repo_skill():
    text = run_eval.select_skill_text("skill", None)
    assert "VibeCode" in text


def test_select_skill_text_none_arm_has_no_skill():
    assert run_eval.select_skill_text("none", None) == ""
    cand = "/nonexistent/candidate.md"
    assert run_eval.select_skill_text("none", cand) == ""


# --- resolve_ids -----------------------------------------------------------


def test_resolve_ids_split_pool_without_n_returns_full_pool():
    splits = run_eval.load_splits(None)
    ids = run_eval.resolve_ids("split:val", None)
    assert ids == splits["val"]


def test_resolve_ids_split_pool_with_n_slices_from_front():
    splits = run_eval.load_splits(None)
    ids = run_eval.resolve_ids("split:val:5", None)
    assert ids == splits["val"][:5]


def test_resolve_ids_comma_list_passes_through():
    ids = run_eval.resolve_ids("a__a-1,b__b-2", [])
    assert ids == ["a__a-1", "b__b-2"]


def test_resolve_ids_unknown_pool_raises():
    with pytest.raises(KeyError):
        run_eval.resolve_ids("split:doesnotexist", None)


# --- _grade ----------------------------------------------------------------


def test_grade_archives_report_next_to_run(tmp_path: Path, monkeypatch):
    """The grading report must end up next to the run, not dumped in the repo root."""
    run_dir = tmp_path / "run"
    (run_dir / "rollout").mkdir(parents=True)
    (run_dir / "rollout" / "preds.json").write_text("{}")
    report: dict[str, list[str]] = {"resolved_ids": [], "unresolved_ids": []}
    (tmp_path / "openai__fake-model.run.json").write_text(json.dumps(report))
    monkeypatch.setattr(run_eval, "REPO", tmp_path)
    monkeypatch.setattr(run_eval.subprocess, "run", lambda *a, **k: None)
    got = run_eval._grade(run_dir)
    assert got == report
    assert (run_dir / "openai__fake-model.run.json").exists()
    assert not (tmp_path / "openai__fake-model.run.json").exists()
