import json
SIDES = {"before": "a51ea32", "after": "engine"}
rows = []
for line in open("site/projects.txt", encoding="utf8"):
    if line.strip() and not line.startswith("#"):
        name, repo, tag, sha, *rules = line.split()
        for side, tool in SIDES.items():
            rows.append({"name": name, "repo": repo, "sha": sha, "rules": " ".join(rules), "side": side, "tool": tool})
print("rows=" + json.dumps(rows))
