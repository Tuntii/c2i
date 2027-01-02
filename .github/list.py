import json
ONLY = []
SIDES = {"after": "33fec3f268d84a72efc6bd2b9f333da27e74ed6f"}
rows = []
for line in open("site/projects.txt", encoding="utf8"):
    if line.strip() and not line.startswith("#"):
        name, repo, tag, sha, *rules = line.split()
        if ONLY and name not in ONLY:
            continue
        for side, tool in SIDES.items():
            rows.append({"name": name, "repo": repo, "sha": sha, "rules": " ".join(rules), "side": side, "tool": tool})
print("rows=" + json.dumps(rows))
