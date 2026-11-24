import os
import urllib.parse
import urllib.request

with open(os.path.expanduser("~/.config/mini-swe-agent/.env")) as fh:
    lines = fh.read().splitlines()

env = {}
for line in lines:
    if "=" in line:
        key, _, value = line.partition("=")
        env[key] = value

base = env["OPENAI_API_BASE"].strip()
if urllib.parse.urlparse(base).scheme not in ("http", "https"):
    raise SystemExit(f"health gate: refusing non-http(s) endpoint: {base!r}")
req = urllib.request.Request(base + "/models")  # nosemgrep: dynamic-urllib-use-detected — scheme allowlisted above
req.add_header("Authorization", "Bearer " + env["OPENAI_API_KEY"].strip())
r = urllib.request.urlopen(req, timeout=10)
print("health gate: HTTP", r.status, "->", base)
