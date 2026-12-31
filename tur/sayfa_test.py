"""python tur/sayfa_test.py: yabancı koddan gelen yazı sayfada HTML olamaz, bozuk sayı sayfayı düşürmez."""
import sayfa

bad = "<script>x</script>"
tour = {"at": "2026-12-31T20:00Z", "tool": "a" * 40, "public": True, "iyi": "0.22.0", "crystal": "1.21.0", "seconds": 90, "projects": [
    {"name": "a", "repo": "b/a", "tag": "v1", "status": "measured", "compiled": 1, "modules": 2, "tests": bad, "passed": -4, "smoke": bad, "smoke_said": bad, "errors": [["m.iyi", bad], bad]},
    {"name": "kemal", "repo": "k/k", "tag": "v1", "status": "failed", "errors": [], "bench": {"crystal /": 50, "iyi /": 60}}]}
made = sayfa.page([tour])
assert "<script" not in made and "&lt;script&gt;" in made
assert "50%" in made and "1.20×" in made and "did not convert" in made
print("geçti")
