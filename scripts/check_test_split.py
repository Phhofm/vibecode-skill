from datasets import load_dataset

want = {
    "sqlfluff__sqlfluff-1517",
    "sqlfluff__sqlfluff-1625",
    "sqlfluff__sqlfluff-1733",
    "sqlfluff__sqlfluff-1763",
    "sqlfluff__sqlfluff-2419",
}
d = load_dataset("princeton-nlp/SWE-bench_Lite", split="test")
ids = set(d["instance_id"])
print("test n=", len(ids))
print("our ids in test:", sorted(want & ids))
print("missing:", sorted(want - ids))
