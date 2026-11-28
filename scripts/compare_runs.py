"""Compare two eval run dirs: per-instance outcome diff, McNemar exact p,
and gross behavior counts from rollout trajectories.

Usage: python scripts/compare_runs.py --a runs/val20/none --b runs/val20/skill
"""

import argparse
import glob
import json
import math
from pathlib import Path


RESULTS_FILE = "results.jsonl"


def load_results(run_dir):
    rows = [
        json.loads(line)
        for line in (Path(run_dir) / RESULTS_FILE).read_text().splitlines()
        if line.strip()
    ]
    return {r["id"]: r["success"] for r in rows}


def mcnemar_exact(b, c):
    n = b + c
    if n == 0:
        return 1.0
    tail = sum(math.comb(n, k) for k in range(min(b, c) + 1))
    return min(1.0, 2 * tail / 2**n)


def _discordants(a, b, common):
    only_b = sorted(i for i in common if not a[i] and b[i])
    only_a = sorted(i for i in common if a[i] and not b[i])
    return only_b, only_a


def compare(a, b):
    common = [i for i in a if i in b]
    if not common:
        raise ValueError("no shared instances between runs")
    only_b, only_a = _discordants(a, b, common)
    return {
        "n": len(common),
        "excluded_a": sorted(set(a) - set(b)),
        "excluded_b": sorted(set(b) - set(a)),
        "a_total": sum(a[i] for i in common),
        "b_total": sum(b[i] for i in common),
        "same": sum(1 for i in common if a[i] == b[i]),
        "only_b": only_b,
        "only_a": only_a,
        "p": mcnemar_exact(len(only_b), len(only_a)),
    }


def adherence(run_dir):
    tests = diffs = messages = 0
    for f in glob.glob(str(Path(run_dir) / "rollout" / "*" / "*.traj.json")):
        msgs = json.loads(Path(f).read_text()).get("messages", [])
        body = " ".join(str(m.get("content", "")) for m in msgs)
        tests += (
            body.count("pytest")
            + body.count("python -m")
            + body.count("tox ")
            + body.count("nosetests")
        )
        diffs += body.count("git diff")
        messages += len(msgs)
    return {
        "test_runner_calls": tests,
        "git_diff_inspections": diffs,
        "messages": messages,
    }


METRIC_KEYS = ("verbosity", "erosion", "cog_erosion")


def polycheck_metrics(run_dir):
    report = Path(run_dir) / "polycheck-reports" / "polycheck-report.json"
    if not report.exists():
        return None
    data = json.loads(report.read_text())
    return data.get("metrics", {}).get("scb-check")


def _fmt_metrics(m):
    return " ".join(f"{k}={m.get(k, '?')}" for k in METRIC_KEYS)


def _has_results(a: str, b: str) -> bool:
    return (Path(a) / RESULTS_FILE).exists() and (Path(b) / RESULTS_FILE).exists()


def _print_comparison(a: str, b: str) -> None:
    ra, rb = load_results(a), load_results(b)
    c = compare(ra, rb)
    print(f"a: {c['a_total']}/{c['n']}   b: {c['b_total']}/{c['n']}   mcnemar p≈{c['p']:.3f}")
    aa, ab = adherence(a), adherence(b)
    print(f"behavior a: tests={aa['test_runner_calls']} diffs={aa['git_diff_inspections']} msgs={aa['messages']}")
    print(f"behavior b: tests={ab['test_runner_calls']} diffs={ab['git_diff_inspections']} msgs={ab['messages']}")
    if c["excluded_a"]:
        print(f"excluded (only in a): {', '.join(c['excluded_a'])}")
    if c["excluded_b"]:
        print(f"excluded (only in b): {', '.join(c['excluded_b'])}")
    for i in c["only_b"]:
        print(f"only b solves: {i}")
    for i in c["only_a"]:
        print(f"only a solves: {i}")


def _print_metric_deltas(ma, mb) -> None:
    if ma is not None or mb is not None:
        print(f"metrics a: {_fmt_metrics(ma or {})}")
        print(f"metrics b: {_fmt_metrics(mb or {})}")
        for k in METRIC_KEYS:
            if ma is not None and mb is not None and k in ma and k in mb:
                print(f"delta {k}: {ma[k]} -> {mb[k]} ({mb[k] - ma[k]:+.2f})")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--a", required=True, help="first run dir (baseline)")
    ap.add_argument("--b", required=True, help="second run dir (candidate)")
    args = ap.parse_args(argv)

    has_results = _has_results(args.a, args.b)
    if has_results:
        _print_comparison(args.a, args.b)
    else:
        print("metrics-only comparison (no results.jsonl):")

    ma, mb = polycheck_metrics(args.a), polycheck_metrics(args.b)
    _print_metric_deltas(ma, mb)
    if not has_results and ma is None and mb is None:
        raise SystemExit("no results.jsonl and no polycheck metrics in the given dirs")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
