"""vibecode A/B eval runner: run mini-swe-agent on SWE-bench with or without
the vibecode skill injected, grade with the official harness, emit results.

Contract (SkillOpt-Lite BYO flow):
    python scripts/run_eval.py --arm skill|none --ids-from split:train[:n]
        --out runs/<name>/
Emits: results.jsonl rows {id, input, expected, predicted, success}
       samples/failed/<id>.md trajectories for loop mining
"""

import argparse
import json
import random
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).parent.parent
SKILL_PATH = REPO / "vibecode" / "SKILL.md"
SPLITS_PATH = REPO / "scripts" / "splits.json"
EXPECTED = "FAIL_TO_PASS tests pass and PASS_TO_PASS tests hold"
SEED = 42


def make_splits(ids, seed=SEED):
    """Deterministic 2:2:6 train/val/test split of sorted instance ids."""
    ordered = sorted(ids)
    rng = random.Random(seed)
    rng.shuffle(ordered)
    n = len(ordered)
    n_train, n_val = round(n * 0.2), round(n * 0.2)
    return {
        "train": ordered[:n_train],
        "val": ordered[n_train : n_train + n_val],
        "test": ordered[n_train + n_val :],
    }


def load_splits(all_ids=None):
    """Load committed splits; validate completeness when all_ids is given."""
    data = json.loads(SPLITS_PATH.read_text())
    if all_ids is not None:
        got = set(data["train"]) | set(data["val"]) | set(data["test"])
        assert got == set(all_ids), "splits.json does not cover the dataset"
    return data


def build_overlay(base_system_template, skill_text):
    """Overlay config that appends the skill to the system prompt. None if empty."""
    if not skill_text:
        return None
    return {
        "agent": {
            "system_template": (
                base_system_template.rstrip()
                + "\n\n# Engineering rules (vibecode skill)\n\n"
                + skill_text.strip()
                + "\n"
            )
        }
    }


def results_from(preds, report, dataset):
    """Merge predictions + grading report + dataset rows into contract rows."""
    resolved = set(report.get("resolved_ids", []))
    rows = []
    for iid, pred in preds.items():
        rows.append(
            {
                "id": iid,
                "input": dataset.get(iid, {}).get("problem_statement", ""),
                "expected": EXPECTED,
                "predicted": pred.get("model_patch", ""),
                "success": iid in resolved,
            }
        )
    return rows


def extract_failed_samples(run_dir, failed_ids, out_dir):
    """Write one markdown render per failed trajectory into out_dir."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    written = 0
    for iid in failed_ids:
        traj = Path(run_dir) / iid / f"{iid}.traj.json"
        if not traj.exists():
            continue
        messages = json.loads(traj.read_text()).get("messages", [])
        body = "\n\n".join(f"## {m.get('role', '?')}\n\n{m.get('content', '')}" for m in messages)
        (out_dir / f"{iid}.md").write_text(f"# {iid}\n\n{body}\n")
        written += 1
    return written


def select_skill_text(arm, skill_file):
    """Candidate skill file wins; else the repo skill for --arm skill; else none."""
    if arm != "skill":
        return ""
    if skill_file:
        return Path(skill_file).read_text()
    return SKILL_PATH.read_text()


def resolve_ids(ids_from, all_ids=None):
    """--ids-from grammar: "split:TRAIN|VAL|TEST[:n]" or comma-separated ids."""
    if ids_from.startswith("split:"):
        parts = ids_from.split(":")
        pool, n = parts[1], int(parts[2]) if len(parts) > 2 else None
        ids = load_splits(all_ids)[pool]
        return ids[:n] if n else ids
    return ids_from.split(",")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--arm", choices=["skill", "none"], required=True)
    ap.add_argument("--skill-file", default=None,
                    help="candidate skill markdown; overrides the repo skill for --arm skill")
    ap.add_argument("--ids-from", default="split:train:20",
                    help="split:TRAIN|VAL|TEST[:n] or comma-separated ids")
    ap.add_argument("--out", required=True)
    ap.add_argument("--model", default="openai/vllm/GLM-5.3-Flash")
    ap.add_argument("--workers", "-w", type=int, default=1)
    ap.add_argument("--skip-rollout", action="store_true",
                    help="grade existing preds.json only")
    args = ap.parse_args(argv)

    from datasets import load_dataset

    ds = load_dataset("SWE-bench/SWE-bench_Verified", split="test")
    all_ids = list(ds["instance_id"])
    dataset = {r["instance_id"]: r for r in ds}

    ids = resolve_ids(args.ids_from, all_ids)

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "arm.txt").write_text(args.arm)
    (out / "ids.json").write_text(json.dumps(ids, indent=2))

    if not args.skip_rollout:
        cmd = [
            ".venv/bin/mini-extra", "swebench",
            "--subset", "verified", "--split", "test",
            "--filter", "|".join(ids),
            "--model", args.model,
            "-o", str(out / "rollout"),
            "-w", str(args.workers),
        ]
        if args.arm == "skill":
            base_template = _base_system_template()
            overlay = build_overlay(base_template, select_skill_text(args.arm, args.skill_file))
            overlay_path = out / "skill_overlay.yaml"
            overlay_path.write_text(_to_yaml(overlay))
            cmd += ["-c", "swebench.yaml", "-c", str(overlay_path)]
        print("rollout:", " ".join(cmd), flush=True)
        subprocess.run(cmd, check=True, cwd=REPO)
    else:
        # rollout dir may come from a previous run
        pass

    preds = json.loads((out / "rollout" / "preds.json").read_text())
    report = _grade(out)
    rows = results_from(preds, report, dataset)
    (out / "results.jsonl").write_text(
        "".join(json.dumps(r) + "\n" for r in rows)
    )
    failed = [r["id"] for r in rows if not r["success"]]
    extract_failed_samples(out / "rollout", failed, out / "samples" / "failed")
    n_ok = sum(r["success"] for r in rows)
    print(f"resolved {n_ok}/{len(rows)}; report: {out / 'results.jsonl'}", flush=True)
    return 0


def _base_system_template():
    import minisweagent.config  # noqa: F401  (package must be importable)
    # nosemgrep: python37-compatibility-importlib2 — this repo targets Python 3.12+
    from importlib.resources import files

    text = files("minisweagent.config.benchmarks").joinpath("swebench.yaml").read_text()
    # extract agent.system_template block (first yaml value after the key)
    lines = text.splitlines()
    start = next(i for i, line in enumerate(lines) if line.strip() == "system_template: |")
    indent = len(lines[start]) - len(lines[start].lstrip()) + 2
    out = []
    for line in lines[start + 1 :]:
        if line.strip() and (len(line) - len(line.lstrip())) < indent and not line.startswith(" " * indent):
            break
        out.append(line[indent:] if len(line) >= indent else "")
    return "\n".join(out).rstrip() + "\n"


def _to_yaml(obj):
    try:
        import yaml
        return yaml.safe_dump(obj, sort_keys=False)
    except ImportError:
        raise SystemExit("pyyaml missing: .venv/bin/pip install pyyaml")


def _grade(out):
    preds_path = out / "rollout" / "preds.json"
    subprocess.run(
        [
            ".venv/bin/python", "-m", "swebench.harness.run_evaluation",
            "--predictions_path", str(preds_path),
            "--dataset_name", "SWE-bench/SWE-bench_Verified",
            "--split", "test",
            "--run_id", out.name,
            "--max_workers", "2",
        ],
        check=True,
        cwd=REPO,
    )
    report_path = REPO / f"openai__GLM-5.3-Flash.{out.name}.json"
    if not report_path.exists():
        # model name in the report filename varies (e.g. vllm prefix); match by run_id
        candidates = sorted(REPO.glob(f"*.{out.name}.json"), key=lambda p: p.stat().st_mtime)
        if not candidates:
            raise SystemExit(f"no grading report found for run_id {out.name!r}")
        report_path = candidates[-1]
    report = json.loads(report_path.read_text())
    # keep the grading report next to its run, not dumped in the repo root
    report_path.rename(out / report_path.name)
    return report


if __name__ == "__main__":
    sys.exit(main())
