from datasets import load_dataset

want = {
    "sqlfluff__sqlfluff-1517",
    "sqlfluff__sqlfluff-1625",
    "sqlfluff__sqlfluff-1733",
    "sqlfluff__sqlfluff-1763",
    "sqlfluff__sqlfluff-2419",
}
needed = {"image", "eval_script", "log_parser", "eval_type", "FAIL_TO_PASS", "PASS_TO_PASS"}

for split in ["dev", "test"]:
    d = load_dataset("princeton-nlp/SWE-bench", split=split)
    hits = [r for r in d if r["instance_id"] in want]
    missing_cols = needed - set(d.column_names) if hits else None
    print(f"{split}: n={len(d)}, hits={[h['instance_id'] for h in hits]}, missing_cols={missing_cols}")
