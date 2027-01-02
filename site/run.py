#!/usr/bin/env python3
"""Tur: aracın son halini alır, listedeki her projeyi ağa kapalı ayrı bir kapta çevirip ölçer,
sayfayı yazar. Sunucuda zamanlayıcı koşar. Elle: `run.py [AD ...]`; ad verilirse sayfa değişmez.

Kapta koşan kod başkasınındır: çıktısı güvenilmez sayılır, sınırlanır ve sayfada kaçışlanır."""
import datetime, fcntl, json, os, re, subprocess, sys, threading

import page

HOME = os.environ.get("TUR_HOME", "/opt/iyi-tur")
IMAGE = "iyi-tur:0.22.0"
LIMITS = ["--rm", "--init", "--cap-drop", "ALL", "--security-opt", "no-new-privileges", "--pids-limit", "512",
          "--memory", "5g", "--memory-swap", "5g", "--cpus", "4", "--cpu-shares", "256", "--log-driver", "none"]
CAP = 20_000_000


def git(*args):
    return subprocess.run(["git", "-C", HOME + "/arac", *args], capture_output=True, text=True, timeout=120)


def fresh_tool():
    """main'de tur varsa ona geçer; ağ yoksa eldekiyle ölçer."""
    if git("fetch", "-q", "origin", "main").returncode == 0 and git("cat-file", "-e", "origin/main:site/project.py").returncode == 0:
        git("checkout", "-q", "--detach", "origin/main")
    public = git("merge-base", "--is-ancestor", "HEAD", "origin/main").returncode == 0
    return git("rev-parse", "HEAD").stdout.strip(), public


def projects():
    for line in open(HOME + "/arac/site/projects.txt", encoding="utf8"):
        if line.strip() and not line.startswith("#"):
            name, repo, tag, sha, *rules = line.split()
            if not (re.fullmatch(r"[a-z][a-z0-9_-]*", name) and re.fullmatch(r"[\w.-]+/[\w.-]+", repo) and re.fullmatch(r"[0-9a-f]{40}", sha)):
                raise SystemExit(f"projects.txt: {line}")
            yield name, repo, tag, sha, rules


FETCH = """set -e; d=/src/$1; [ "$(cat $d/.alindi 2>/dev/null)" = $3 ] && exit 0
rm -rf $d; git init -q $d; cd $d; git fetch -q --depth 1 https://github.com/$2 $3; git checkout -q FETCH_HEAD; rm -rf .git
shards install --skip-postinstall --skip-executables --without-development >/dev/null; echo $3 > .alindi"""


def machine():
    return next((line.partition(":")[2].strip() for line in open("/proc/cpuinfo") if line.startswith("model name")), "")


def measure(name, repo, tag, sha, rules):
    row = {"name": name, "repo": repo, "tag": tag, "sha": sha}
    got = subprocess.run(["docker", "run", *LIMITS, "-v", f"{HOME}/kaynak:/src", IMAGE, "bash", "-c", FETCH, "al", name, repo, sha],
                         capture_output=True, text=True, timeout=300)
    if got.returncode:
        return {**row, "status": "failed", "errors": [["fetch", (got.stdout + got.stderr).strip()[-300:]]]}
    return {**boxed(name, rules, 3600 if name == "kemal" else 1800), **row}


def boxed(name, rules, seconds):
    box = f"iyi-tur-{name}"
    # Yarıda kesilen turdan kalan kap adı tutar; kilit bizde, başkasının olamaz.
    subprocess.run(["docker", "rm", "-f", box], capture_output=True)
    p = subprocess.Popen(["docker", "run", *LIMITS, "--name", box, "--network", "none", "-v", f"{HOME}/kaynak:/src:ro", "-v", f"{HOME}/arac:/arac:ro",
                          IMAGE, "python3", "/arac/site/project.py", name, *rules], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    timer = threading.Timer(seconds, lambda: subprocess.run(["docker", "kill", box], capture_output=True))
    timer.start()
    text = p.stdout.read(CAP).decode("utf8", "replace")
    subprocess.run(["docker", "kill", box], capture_output=True)
    p.wait()
    timer.cancel()
    for line in reversed(text.splitlines()):
        try:
            said = json.loads(line)
        except ValueError:
            continue
        if isinstance(said, dict):
            return said
    return {"status": "failed", "errors": [["run", "no result"]]}


def main():
    lock = open(HOME + "/kilit", "w")
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        raise SystemExit("önceki tur sürüyor")
    only, started = sys.argv[1:], datetime.datetime.now(datetime.timezone.utc)
    tool, public = fresh_tool()
    path = f"{HOME}/sonuc/{started:%Y%m%d-%H%M}.json"
    first = not os.listdir(HOME + "/sonuc")
    rows, speed = [], {}

    def save():
        took = round((datetime.datetime.now(datetime.timezone.utc) - started).total_seconds())
        made = {"at": started.strftime("%Y-%m-%dT%H:%MZ"), "tool": tool, "public": public, "iyi": "0.22.0", "crystal": "1.21.0", "seconds": took, "machine": machine(), "speed": speed, "projects": rows}
        with open(path, "w", encoding="utf8") as f:
            json.dump(made, f, ensure_ascii=False, indent=1)
        page.publish(HOME + "/sonuc", HOME + "/site")

    if not only or "programs" in only:
        speed = boxed("programs", [], 900)
        print([(r["name"], r["said"], *(r[k].get("cpu_s", {}).get("median") for k in ("crystal", "iyi") if r.get(k))) for r in speed.get("programs", [])], speed["errors"], flush=True)
    for project in projects():
        if only and project[0] not in only:
            continue
        try:
            rows.append(measure(*project))
        except (OSError, subprocess.SubprocessError) as e:
            rows.append({**dict(zip(("name", "repo", "tag", "sha"), project)), "status": "failed", "errors": [["run", type(e).__name__]]})
        print({k: v for k, v in rows[-1].items() if k in ("name", "status", "compiled", "modules", "passed", "tests", "smoke", "seconds", "bench_said")}, flush=True)
        if first and not only:
            save()
    if only:
        return
    save()


main()
