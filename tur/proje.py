"""Kabın içinde tek projeyi ölçer: `proje.py AD [KURAL]`. Her adımdan sonra o ana kadarki
sonucu bir satır JSON yazar; süre dolarsa son satır geçerlidir. Ağ yoktur."""
import glob, json, os, re, shutil, statistics, subprocess, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, "/arac/bench/kemal-test")
import kos

NAME, RULES = sys.argv[1], sys.argv[2:3]
SRC, OUT, TESTS, TOOL = f"/w/{NAME}", "/w/cikti", "/w/testler", "/w/crystaltoiyi"
START = time.time()
said = {"name": NAME, "status": "failed", "errors": []}


def tell(**more):
    said.update(more, seconds=round(time.time() - START))
    print(json.dumps(said, ensure_ascii=False), flush=True)


def run(*args, cwd="/w", timeout=600, **env):
    try:
        r = subprocess.run(args, cwd=cwd, timeout=timeout, env={**os.environ, **env}, capture_output=True)
        return r.returncode, (r.stdout + r.stderr).decode("utf8", "replace")
    except subprocess.TimeoutExpired:
        return 124, f"{timeout} s timeout"


def convert():
    rules = ["--rules", f"/arac/{RULES[0]}"] if RULES else []
    std = run("crystal", "env", "CRYSTAL_PATH")[1].strip()
    for more in ([], ["--no-annotate"]):
        shutil.rmtree(OUT, ignore_errors=True)
        code, text = run(TOOL, "convert", SRC, "--out", OUT, *rules, *more, CRYSTAL_PATH=std)
        if code == 0:
            break
    else:
        return tell(errors=[["convert", text.strip()[-400:]]]) or False
    ok, modules = map(int, re.search(r"derlenen: (\d+) / (\d+)", text).groups())
    manual, blockers, files = map(int, re.search(r"elle: (\d+), engel: (\d+), iyi olmayan dosya: (\d+)", text).groups())
    left = open(f"{OUT}/KALAN.md", encoding="utf8").read()
    errors = [[m[1], m[2][:300]] for m in re.finditer(r"^### (\S+)\n\n```text\n.*?^\s*Error: (.*?)$", left, flags=re.M | re.S)]
    code, text = run(TOOL, "spec", f"{SRC}/spec", "--out", TESTS, "--in", OUT, *rules)
    if code:
        errors.append(["spec", text.strip()[-300:]])
    tell(status="converted", annotated=not more, modules=modules, compiled=ok, manual=manual, blockers=blockers, files_left=files, errors=errors)
    return True


def written():
    """Projenin ve paketlerinin modülleri. `glob` olmaz: `lib/`deki bağlar kendine döner."""
    for folder, inner, files in os.walk(OUT):
        inner[:] = [i for i in inner if i not in ("lib", "compat", ".paket", "spec", "olcum")]
        for f in files:
            if f.endswith(".iyi") and not f.endswith("_test.iyi"):
                yield os.path.relpath(f"{folder}/{f}", OUT)


def smoke():
    """Derlenen bütün modüller tek programda bağlanıp açılıyor mu."""
    bad = {e[0] for e in said["errors"]}
    names = sorted(n for n in written() if n not in bad)
    if not names:
        return tell(smoke=False, smoke_said="no module compiles")
    kos.write(OUT + "/tur_duman.iyi", "module tur_duman\n\n" + "".join(f"import {n[:-4]}\n" for n in names) + '\nputs "ayakta"\n')
    code, text = run("iyi", "build", "-o", "/w/duman", "tur_duman.iyi", cwd=OUT, timeout=120)
    if code == 0:
        code, text = run("/w/duman", timeout=10)
    os.remove(OUT + "/tur_duman.iyi")
    why = re.search(r"Error: (.*)", text)
    tell(smoke=code == 0 and "ayakta" in text, smoke_said="" if code == 0 else (why[1] if why else text.strip()[-200:])[:300])


def tests():
    if NAME == "kemal":
        text = run(sys.executable, "/arac/bench/kemal-test/kos.py", SRC, OUT, TESTS, "duman", "canli", timeout=200)[1]
        own = re.findall(r"^\w+: (\d+) test, (\d+) geçti", text, flags=re.M)
        live = len(own) == 2 and all(a == b for a, b in own)
        tell(smoke=said["smoke"] and live, smoke_said=said["smoke_said"] or ("" if live else text.strip()[-300:]))
        text = run(sys.executable, "/arac/bench/kemal-test/kos.py", SRC, OUT, TESTS, timeout=900)[1]
        found = re.search(r"TOPLAM (\d+) test: (\d+) geçti, (\d+) kaldı", text)
        if found:
            tell(status="measured", tests=int(found[1]), passed=int(found[2]), failed=int(found[3]))
        return
    os.makedirs(OUT + "/olcum", exist_ok=True)
    names = []
    for path in sorted(glob.glob(TESTS + "/*_test.iyi")):
        shutil.copy(path, OUT)
        names.append(os.path.basename(path)[:-9])
    # Testlerin okuduğu dosyalar.
    shutil.copytree(f"{SRC}/spec", f"{OUT}/spec", dirs_exist_ok=True)
    real, sys.stdout = sys.stdout, sys.stderr
    try:
        with ThreadPoolExecutor(4) as pool:
            rows = list(pool.map(lambda n: kos.measure(OUT, n), names))
    finally:
        sys.stdout = real
    total, passed, failed = (sum(c) for c in zip(*rows)) if rows else (0, 0, 0)
    tell(status="measured", tests=total, passed=passed, failed=failed)


def cpu(pid):
    return sum(map(int, open(f"/proc/{pid}/stat").read().rsplit(")", 1)[1].split()[11:13]))


def bench(seconds=2, rounds=5):
    """Kemal ve çevrilmişi dönüşümlü: sunucunun istek başına harcadığı işlemci süresi, µs.
    İstek/sn dolu makinede yanıltır, bu yanıltmaz."""
    shutil.copy("/arac/bench/kemal-cr/app.cr", SRC + "/tur_app.cr")
    kos.write(SRC + "/tur_app.cr", open(SRC + "/tur_app.cr").read().replace('require "kemal"', 'require "./src/kemal"'))
    shutil.copy("/arac/tur/kemal-app.iyi", OUT + "/tur_app.iyi")
    builds = [("crystal", "build", "--release", "-o", "/w/app-crystal", "tur_app.cr"), ("iyi", "build", "--release", "-o", "/w/app-iyi", "tur_app.iyi")]
    for args, where in zip(builds, (SRC, OUT)):
        code, text = run(*args, cwd=where, timeout=400)
        if code:
            return tell(bench_said=f"{args[0]}: {text.strip()[-400:]}")
    took = {}
    for _ in range(rounds):
        for app, port in (("crystal", 4001), ("iyi", 4002)):
            server = subprocess.Popen([f"/w/app-{app}"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            try:
                time.sleep(0.7)
                for route, want in (("/", "Merhaba"), ("/users/7", "user 7"), ("/json", '{"name":"iyi","ok":true,"sayi":42}')):
                    url = f"http://127.0.0.1:{port}{route}"
                    got = urllib.request.urlopen(url, timeout=3).read().decode()
                    if got != want:
                        return tell(bench_said=f"{app} {route}: {got[:100]!r}")
                    before = cpu(server.pid)
                    text = run("wrk", "-t2", "-c64", f"-d{seconds}s", url)[1]
                    spent = cpu(server.pid) - before
                    if "Non-2xx" in text:
                        return tell(bench_said=f"{app} {route}: Non-2xx")
                    took.setdefault(f"{app} {route}", []).append(spent * 10000 / int(re.search(r"(\d+) requests in", text)[1]))
            except (OSError, TypeError) as e:
                return tell(bench_said=f"{app}: {e}")
            finally:
                server.kill()
                server.wait()
    tell(bench={k: round(statistics.median(v), 1) for k, v in took.items()})


def main():
    shutil.copytree(f"/src/{NAME}", SRC, symlinks=True)
    shutil.copytree("/arac", "/w/arac", ignore=shutil.ignore_patterns(".git", "bench", "ornek"))
    code, text = run("iyi", "build", "-o", TOOL, "main.iyi", cwd="/w/arac")
    if code:
        return tell(errors=[["tool", text.strip()[-400:]]])
    if convert():
        smoke()
        tests()
        if NAME == "kemal":
            bench()


main()
