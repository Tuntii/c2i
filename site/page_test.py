"""python site/page_test.py: yabancı koddan gelen yazı sayfada HTML olamaz, bozuk değer sayfayı düşürmez."""
import xml.etree.ElementTree as ET

import page

bad = "<script>x</script>"
ran = {"median": 2.0, "min": 1.0, "max": 3, "all": [1.0, bad, 3]}
tour = {"at": "2026-12-31T20:00Z", "file": "a.json", "tool": "a" * 40, "public": True, "iyi": "0.22.0", "crystal": "1.21.0", "seconds": 90, "machine": bad,
        "speed": {"programs": [{"name": bad, "said": bad, "crystal_source": bad}, bad,
                               {"name": "calls", "output": bad, "iyi_source": bad, "crystal": {"cpu_s": ran, "peak_kb": 2048, "bytes": 5}, "iyi": {"cpu_s": {**ran, "min": 1.5}, "peak_kb": bad}}]},
        "projects": [
    {"name": "a", "repo": "b/a", "tag": "v1", "sha": "c" * 40, "status": "measured", "compiled": 1, "modules": 2, "tests": bad, "passed": -4, "smoke": bad, "smoke_said": bad,
     "errors": [["m.iyi", bad], bad], "listed": [{"name": bad, "error": bad}, bad], "files": [{"name": bad, "tests": 3, "passed": 1, "failed": 1, "dropped": [[bad, bad], bad], "said": bad}, 5],
     "by_hand": [[bad] * 5, [bad]], "steps": {bad: bad}},
    {"name": "kemal", "repo": "k/k", "tag": "v1", "sha": "c" * 40, "status": "failed", "errors": [["x", bad]], "bench_said": bad,
     "bench": {"apps": {"crystal": bad}, "routes": [{"route": bad, "crystal": {"us": {**ran, "median": 50}}, "iyi": {"us": {**ran, "median": 60}}}]}}]}
old = {**tour, "speed": bad, "projects": [{**tour["projects"][0], "listed": bad, "files": None, "steps": 3}]}
made = [page.index([old, tour]), page.speed([old, tour]), page.speed([old]), *(page.detail(p, [old, tour]) for p in old["projects"] + tour["projects"])]
assert all("<script" not in m for m in made) and all("&lt;script&gt;" in m for m in made[1:2] + made[3:])
assert "50%" in made[0] and "1.20×" in made[0] and "1.50×" in made[0] and "did not convert" in made[0]
assert all(m.count('rel="canonical"') == 1 for m in made) and f'href="{page.SITE}kemal/"' in made[-1]
urls = ET.fromstring(page.sitemap(tour).encode())
assert [u[0].text for u in urls] == [page.SITE + x for x in ("", "speed/", "a/", "kemal/")] and urls[0][1].text == tour["at"]
assert "1 of 2 modules compile" in page.llms(tour) and "does not convert to iyi yet" in page.llms(tour)
print("geçti")
