"""Tur sonuçlarından durağan sayfa yazar: `sayfa.py SONUÇLAR SİTE`. Metinler İngilizce, sayfa herkese açık.
Sonuçtaki yazılar yabancı koddan gelir: her değer `e` ya da `n`den geçer."""
import glob, html, json, os, shutil, sys

REPO = "https://github.com/Tuntii/crystaltoiyi"


def e(value):
    return html.escape(str(value), quote=True)


def n(row, key):
    value = row.get(key)
    return value if type(value) is int and value >= 0 else 0


def share(part, whole):
    return f"{100 * part / whole:.0f}%" if whole else "–"


def totals(tour):
    return [sum(n(p, k) for p in tour["projects"]) for k in ("compiled", "modules", "passed", "tests")]


STYLE = """
:root{color-scheme:light dark;--bg:#fff;--ink:#1f2328;--soft:#59636e;--line:#d1d9e0;--mark:#c2410c;--good:#1a7f37;--bad:#b42318;--fill:#f6f8fa}
@media(prefers-color-scheme:dark){:root{--bg:#0d1117;--ink:#e6edf3;--soft:#9198a1;--line:#3d444d;--mark:#fb923c;--good:#4ac26b;--bad:#ff8f85;--fill:#151b23}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:1rem/1.55 system-ui,sans-serif}
main{max-width:62rem;margin:0 auto;padding:2.5rem 1.25rem 4rem}a{color:var(--mark)}a:focus-visible,summary:focus-visible,.wide:focus-visible{outline:2px solid var(--mark);outline-offset:2px}
h1{font-size:1.9rem;line-height:1.2;margin:1.5rem 0 .5rem;text-wrap:balance}h2{font-size:1.25rem;margin:3rem 0 .5rem}p{max-width:42rem;margin:.5rem 0}.soft{color:var(--soft)}
.big{display:flex;flex-wrap:wrap;gap:1rem 3.5rem;margin:2rem 0 0;padding:0}.big div{display:flex;flex-direction:column-reverse}.big dd{margin:0;font-size:2.6rem;line-height:1.15;font-weight:650;font-variant-numeric:tabular-nums}.big dt{color:var(--soft)}
.wide{overflow-x:auto;margin-top:1rem}table{border-collapse:collapse;width:100%;font-variant-numeric:tabular-nums}th,td{padding:.5rem .9rem .5rem 0;border-bottom:1px solid var(--line);text-align:right;white-space:nowrap}
th:first-child,td:first-child{text-align:left}thead th{color:var(--soft);font-weight:500;vertical-align:bottom}tbody th{font-weight:600}.good{color:var(--good)}.bad{color:var(--bad)}
details{border-bottom:1px solid var(--line);padding:.6rem 0}summary{cursor:pointer}pre{white-space:pre-wrap;overflow-wrap:anywhere;background:var(--fill);padding:.75rem;margin:.6rem 0;font:.85rem/1.5 ui-monospace,monospace}
"""


def table(label, heads, rows):
    head = "".join(f'<th scope="col">{h}</th>' for h in heads)
    body = "".join(f'<tr><th scope="row">{r[0]}</th>' + "".join(f"<td>{c}</td>" for c in r[1:]) + "</tr>\n" for r in rows)
    return f'<div class="wide" tabindex="0" role="region" aria-label="{label}"><table><thead><tr>{head}</tr></thead><tbody>\n{body}</tbody></table></div>'


def project(p):
    name = f'<a href="https://github.com/{e(p["repo"])}/tree/{e(p["tag"])}">{e(p["name"])}</a> <span class="soft">{e(p["tag"])}</span>'
    if p.get("status") == "failed":
        return [name, '<span class="bad">did not convert</span>', "–", "–", "–", "–"]
    smoke = '<span class="good">passes</span>' if p.get("smoke") is True else '<span class="bad">fails</span>'
    ran = p.get("status") == "measured"
    return [name, f'{n(p, "compiled")} / {n(p, "modules")}', share(n(p, "compiled"), n(p, "modules")), smoke,
            f'{n(p, "passed")} / {n(p, "tests")}' if ran else "not finished", share(n(p, "passed"), n(p, "tests")) if ran else "–"]


def trouble(p):
    rows = [x for x in p.get("errors") or [] if isinstance(x, list) and len(x) == 2]
    for key, label in (("smoke_said", "smoke test"), ("bench_said", "benchmark")):
        if p.get(key):
            rows.append([label, p[key]])
    if not rows:
        return ""
    return f'<details><summary>{e(p["name"])}: {len(rows)}</summary><pre>' + "\n".join(f"{e(a)}\n  {e(b)}" for a, b in rows[:40]) + "</pre></details>\n"


def bench(tour):
    took = next((p["bench"] for p in tour["projects"] if p["name"] == "kemal" and isinstance(p.get("bench"), dict)), None)
    if not took:
        return '<p class="soft">No benchmark in this run.</p>'
    rows = []
    for route in ("/", "/users/7", "/json"):
        a, b = float(took.get(f"crystal {route}") or 0), float(took.get(f"iyi {route}") or 0)
        rows.append([f"<code>{route}</code>", f"{a:.1f}", f"{b:.1f}", f"{b / a:.2f}×" if a else "–"])
    return table("Benchmark", ["Route", "Kemal on Crystal, µs", "converted Kemal on iyi, µs", "iyi / Crystal"], rows)


def page(tours):
    last = tours[-1]
    compiled, modules, passed, tests = totals(last)
    tool = f'<a href="{REPO}/commit/{e(last["tool"])}">{e(last["tool"][:7])}</a>' if last.get("public") else f'{e(last["tool"][:7])} (not yet merged)'
    past = []
    for t in reversed(tours[-42:]):
        c, m, p, a = totals(t)
        past.append([e(t["at"].replace("T", " ").replace("Z", " UTC")), e(t["tool"][:7]), f"{c} / {m}", f"{p} / {a}", f'{n(t, "seconds") // 60} min'])
    errors = "".join(trouble(p) for p in last["projects"])
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>crystaltoiyi: how much Crystal converts to iyi</title>
<meta name="description" content="Crystal projects converted to iyi every four hours: what compiles, which of their own tests pass, and how fast the result is.">
<link rel="icon" href="data:,"><style>{STYLE}</style></head><body><main>
<header><picture><source srcset="logo-dark.svg" media="(prefers-color-scheme: dark)"><img src="logo-light.svg" width="245" height="48" alt="crystaltoiyi"></picture></header>
<h1>How much Crystal converts to iyi</h1>
<p><a href="{REPO}">crystaltoiyi</a> converts Crystal projects to <a href="https://github.com/iyilang/iyi">iyi</a>. Every four hours this server converts the projects below from scratch, with no fixes by hand, and runs their own tests on the result.</p>
<p class="soft">Last run <time datetime="{e(last["at"])}">{e(last["at"].replace("T", " ").replace("Z", " UTC"))}</time>, tool {tool}, iyi {e(last["iyi"])}, Crystal {e(last["crystal"])}.</p>
<dl class="big"><div><dt>modules compile ({compiled} of {modules})</dt><dd>{share(compiled, modules)}</dd></div>
<div><dt>original tests pass ({passed} of {tests})</dt><dd>{share(passed, tests)}</dd></div></dl>
<h2>Projects</h2>
{table("Projects", ["Project", "Modules that compile", "", "Smoke test", "Original tests that pass", ""], [project(p) for p in last["projects"]])}
<p class="soft">The smoke test links every module that compiles into one program and starts it. For Kemal it also sends real requests: routes, static files, server-sent events and WebSocket. Tests that do not compile count as not passing. Project versions are pinned, so a number changes only when the tool does.</p>
<h2>Speed</h2>
{bench(last)}
<p class="soft">Processor time the server spends on one request, median of 5 rounds, 64 connections, both built with <code>--release</code>. Lower is better. The machine does other work too, so differences of a few percent mean nothing.</p>
<h2>What stops the rest</h2>
{errors or '<p class="soft">Nothing.</p>'}
<h2>Earlier runs</h2>
{table("Earlier runs", ["Started", "Tool", "Modules", "Tests", "Took"], past)}
<p><a href="latest.json">Last run as JSON</a></p>
</main></body></html>
"""


def publish(results, site):
    tours = [json.load(open(p, encoding="utf8")) for p in sorted(glob.glob(results + "/*.json"))[-42:]]
    assets = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/assets"
    for name in ("logo-light.svg", "logo-dark.svg"):
        shutil.copy(f"{assets}/{name}", site)
    for name, text in (("latest.json", json.dumps(tours[-1], ensure_ascii=False, indent=1)), ("index.html", page(tours))):
        with open(f"{site}/{name}.yeni", "w", encoding="utf8", newline="\n") as f:
            f.write(text)
        os.replace(f"{site}/{name}.yeni", f"{site}/{name}")


if __name__ == "__main__":
    publish(*sys.argv[1:3])
