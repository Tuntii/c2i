import json
ONLY = ["crystal-db"]
SIDES = {"after": "91cc1814fdfe34c591a7e800f3f5dabf62170f7f"}
rows = []
for line in open("site/projects.txt", encoding="utf8"):
    if line.strip() and not line.startswith("#"):
        name, repo, tag, sha, *rules = line.split()
        if ONLY and name not in ONLY:
            continue
        for side, tool in SIDES.items():
            rows.append({"name": name, "repo": repo, "sha": sha, "rules": " ".join(rules), "side": side, "tool": tool})
print("rows=" + json.dumps(rows))
