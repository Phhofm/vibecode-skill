import os
import urllib.request

env = dict(
    l.split("=", 1)
    for l in open(os.path.expanduser("~/.config/mini-swe-agent/.env")).read().splitlines()
    if "=" in l
)
base = env["OPENAI_API_BASE"].strip()
req = urllib.request.Request(base + "/models")
req.add_header("Authorization", "Bearer " + env["OPENAI_API_KEY"].strip())
r = urllib.request.urlopen(req, timeout=10)
print("health gate: HTTP", r.status, "->", base)
