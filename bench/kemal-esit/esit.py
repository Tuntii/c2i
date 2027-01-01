"""Kemal'in iki sürümüne aynı ham HTTP isteklerini atıp cevapları karşılaştırır.

    esit.py al PROGRAM cevaplar.json      bir programın cevaplarını yazar
    esit.py bak crystal.json iyi.json     farkları yazar; beklenmeyen fark varsa 1 döner

Programlar: `app.cr` (asıl Kemal) ve `app.iyi` (çevrilmiş Kemal). İki kayıt aynı makinede alınmalı.
"""
import base64, gzip, json, os, re, shutil, socket, subprocess, sys, tempfile, time, zlib
from concurrent.futures import ThreadPoolExecutor

FOLDER = os.path.join(tempfile.gettempdir(), "kemal-esit", "public")
STAMP = 1_700_000_000
LAST = "Tue, 14 Nov 2023 22:13:20 GMT"
FORM = {"Content-Type": "application/x-www-form-urlencoded"}
JSON = {"Content-Type": "application/json"}
PARTS = {"Content-Type": "multipart/form-data; boundary=XX"}


def files():
    shutil.rmtree(FOLDER, ignore_errors=True)
    os.makedirs(f"{FOLDER}/sub")
    os.makedirs(f"{FOLDER}/list/inner")
    for name, data in {"hello.txt": b"hello static\n", "empty.txt": b"", "big.js": b"var a = 1;\n" * 400, "page.html": b"<p>x</p>",
                       "sub/index.html": b"<h1>index</h1>", "list/a.txt": b"a", "list/<b>.txt" if os.name != "nt" else "list/b.txt": b"b",
                       "bo\u015f luk.txt": b"space", ".hidden": b"dot", "data.bin": bytes(range(256)) * 8}.items():
        with open(f"{FOLDER}/{name}", "wb") as f:
            f.write(data)
    for where, folders, names in os.walk(FOLDER, topdown=False):
        for name in [*names, "."]:
            os.utime(os.path.join(where, name), (STAMP, STAMP))


def ask(method, path, headers=None, body=b"", **more):
    """`close`siz istek bağlantıyı açık bırakır; `raw` olduğu gibi gider."""
    body = body.encode() if isinstance(body, str) else body
    rows = {"Host": "esit.test", "Connection": "close", **(headers or {})}
    if body and "Transfer-Encoding" not in rows:
        rows.setdefault("Content-Length", str(len(body)))
    head = f"{method} {path} HTTP/1.1\r\n" + "".join(f"{k}: {v}\r\n" for k, v in rows.items() if v is not None) + "\r\n"
    return head.encode() + body


def part(name, data, filename=None, kind=None):
    file = f'; filename="{filename}"' if filename is not None else ""
    return f'--XX\r\nContent-Disposition: form-data; name="{name}"{file}\r\n'.encode() + (f"Content-Type: {kind}\r\n".encode() if kind else b"") + b"\r\n" + data + b"\r\n"


def frame(code, data, fin=True):
    """İstemci çerçevesi; maske sabit."""
    mask = b"\x01\x02\x03\x04"
    size = bytes([0x80 | len(data)]) if len(data) < 126 else b"\xfe" + len(data).to_bytes(2, "big")
    return bytes([(0x80 if fin else 0) | code]) + size + mask + bytes(b ^ mask[i % 4] for i, b in enumerate(data))


def chat(*frames, **headers):
    rows = {"Upgrade": "websocket", "Connection": "Upgrade", "Sec-WebSocket-Version": "13", "Sec-WebSocket-Key": "dGhlIHNhbXBsZSBub25jZQ=="}
    return ask("GET", "/chat/oda", {**rows, **{k.replace("_", "-"): v for k, v in headers.items()}}) + b"".join(frames)


def requests():
    """(ad, ham istek)"""
    made = []

    def add(raw, name=None):
        made.append((name or raw.split(b"\r\n")[0].decode("utf8", "replace")[:90], raw))

    plain = ["/", "/nil", "/number", "/users/7", "/users/7/", "/users/", "/users", "/users/a%20b", "/users/a+b", "/users/a%2Fb", "/users/%C3%A7", "/users/%zz", "/users/%",
             "/users/7/posts/9", "/files/a/b/c.txt", "/files/", "/files", "/files/a%2Fb/c", "/q", "/q?a=1&b=2", "/q?a=1&a=2", "/q?a", "/q?a=", "/q?=b", "/q?a=b=c", "/q?a=x+y%26z&%C3%A7=%C5%9F",
             "/q?a=1;b=2", "/q?&&a=1&", "/q?a=%zz", "/q?a=%ff", "/all?a=1&a=2&b=3", "/all", "/admin", "/admin/5", "/admin/5?closed=1", "/open", "/f/one", "/f/two", "/f/", "/cookies", "/headers",
             "/redirect", "/redirect/body", "/halt", "/boom", "/teapot", "/late", "/as/json", "/as/html", "/as/text", "/as/xml", "/big", "/stream", "/length", "/path", "/path?x=1&y=%20",
             "/%C3%BCnl%C3%BC/a", "/\u00fcnl\u00fc/a", "/events", "/send", "/send/name", "/send/bytes", "/send/none", "/api/things/3", "/api/things/3/", "/api/deep/er", "/api", "/api/", "/yok", "/yok/<script>",
             "//", "//users/7", "/./users/7", "/x/../users/7", "/USERS/7", "/?a=1", "/chat/oda",
             *(f"/status/{c}" for c in (200, 201, 204, 304, 400, 403, 404, 418, 500, 503, 799)), *(f"/empty/{c}" for c in (200, 204, 400, 403, 404, 500)), "/status/abc",
             "/hello.txt", "/empty.txt", "/big.js", "/page.html", "/sub", "/sub/", "/sub/index.html", "/list", "/list/", "/list/inner/", "/bo%C5%9F%20luk.txt", "/.hidden", "/data.bin", "/hello.txt/", "/none.txt",
             "/../hello.txt", "/%2e%2e/hello.txt", "/sub/../hello.txt", "/sub/%2e%2e/hello.txt", "/hello.txt%00", "/hello%2etxt", "/sub\\index.html", "/hello.txt?x=1"]
    for path in plain:
        add(ask("GET", path))
        add(ask("HEAD", path))
    for path in ("/", "/form", "/users/7", "/hello.txt", "/yok", "/api/things", "/f/one"):
        for method in ("POST", "PUT", "PATCH", "DELETE", "OPTIONS", "QUERY", "TRACE", "CONNECT", "FOO", "get"):
            add(ask(method, path, FORM, "a=1&b=x+y"))

    for body in ("", "a=1&a=2", "a=%C3%A7&b", "a=%zz", "&=&", "a=" + "x" * 5000):
        add(ask("POST", "/form", FORM, body), f"form {body[:20]!r}")
    add(ask("POST", "/form", {"Content-Type": "application/x-www-form-urlencoded; charset=utf-8"}, "a=1"), "form charset")
    add(ask("POST", "/form", {"Content-Type": "APPLICATION/X-WWW-FORM-URLENCODED"}, "a=1"), "form upper case type")
    add(ask("POST", "/form", {}, "a=1"), "form without a type")
    add(ask("POST", "/form", {"Content-Type": "text/plain"}, "a=1"), "form as text")
    add(ask("POST", "/form?q=1", FORM, "_method=PUT&a=1"), "form _method")
    add(ask("DELETE", "/form?x=1&y=2"))
    for body in ('{"a": 1, "b": [1, 2.5, null, "\u00e7"], "c": {"d": true}}', "[1, 2]", '"x"', "1", "null", "", " ", "{", '{"a": }', '{"a": 1} x', '{"a": 1, "a": 2}', '{"b": 1e3, "c": 1.0, "d": 12345678901234567890}', '{"u": "\\u00e7\\ud83d\\ude00\\n\\/"}'):
        add(ask("POST", "/json", JSON, body), f"json {body[:60]}")
    add(ask("POST", "/json", {"Content-Type": "application/json; charset=utf-8"}, '{"a":1}'), "json charset")
    add(ask("POST", "/json", {"Content-Type": "text/plain"}, '{"a":1}'), "json as text")
    add(ask("POST", "/raw", {"Content-Type": "text/plain"}, "ra\u011f\n\"w\""), "raw")
    add(ask("POST", "/raw"), "raw empty")
    add(ask("POST", "/raw", {"Content-Type": "text/plain", "Transfer-Encoding": "chunked"}, b"5\r\nhello\r\n6;x=y\r\n world\r\n0\r\n\r\n"), "raw chunked")
    add(ask("POST", "/form", {**FORM, "Transfer-Encoding": "chunked"}, b"3\r\na=1\r\n4\r\n&b=2\r\n0\r\n\r\n"), "form chunked")
    add(ask("POST", "/raw", {"Transfer-Encoding": "chunked"}, b"zz\r\nhello\r\n0\r\n\r\n"), "raw bad chunk")
    add(ask("POST", "/form", FORM, "a=" + "x" * 100_001), "form too large")
    add(ask("POST", "/json", JSON, '{"a":"' + "x" * 100_001 + '"}'), "json too large")
    add(ask("POST", "/form", {**FORM, "Content-Length": "abc"}, "a=1"), "bad Content-Length")

    whole = part("t", "de\u011fer".encode()) + part("f", b"line1\r\nline2\x00\xff", "a.txt", "text/plain") + part("g", b"", "bo\u015f.bin") + part("files[]", b"1", "1.txt") + part("files[]", b"2", "2.txt")
    for path in ("/upload", "/uploads"):
        add(ask("POST", path, PARTS, whole + b"--XX--\r\n"), f"{path} whole")
        add(ask("POST", path, PARTS, whole), f"{path} without the end")
        add(ask("POST", path, PARTS, b"--XX--\r\n"), f"{path} empty")
        add(ask("POST", path, {"Content-Type": "multipart/form-data"}, whole), f"{path} without a boundary")
        add(ask("POST", path, PARTS, b"garbage"), f"{path} garbage")
    add(ask("POST", "/upload", PARTS, part("../../x", b"1", "../../etc/passwd") + b"--XX--\r\n"), "upload path in a name")
    add(ask("POST", "/upload", PARTS, part("f", b"x", "") + b"--XX--\r\n"), "upload empty filename")

    for value in ("bytes=0-4", "bytes=5-", "bytes=-3", "bytes=0-0", "bytes=0-999", "bytes=99-", "bytes=4-2", "bytes=a-b", "bytes=", "items=0-1", "bytes=0-1,3-4", "bytes=0-1, 99-", "BYTES=0-1", "bytes=-0", "bytes=0-0,1-1,2-2,3-3,4-4,5-5,6-6"):
        for path in ("/hello.txt", "/send"):
            add(ask("GET", path, {"Range": value}), f"{path} Range {value}")
    add(ask("HEAD", "/hello.txt", {"Range": "bytes=0-4"}), "HEAD Range")
    add(ask("GET", "/empty.txt", {"Range": "bytes=0-4"}), "empty file Range")
    add(ask("GET", "/big.js", {"Range": "bytes=0-4", "Accept-Encoding": "gzip"}), "Range with gzip")
    add(ask("GET", "/hello.txt", {"Range": "bytes=0-4", "If-Range": LAST}), "If-Range same date")
    add(ask("GET", "/hello.txt", {"Range": "bytes=0-4", "If-Range": '"x"'}), "If-Range other tag")
    for name, value in (("If-Modified-Since", LAST), ("If-Modified-Since", "Tue, 14 Nov 2000 22:13:20 GMT"), ("If-Modified-Since", "x"), ("If-None-Match", "*"), ("If-None-Match", '"x"'), ("If-None-Match", f'W/"{STAMP}"'), ("If-None-Match", f'"x", W/"{STAMP}"')):
        for path in ("/hello.txt", "/big.js"):
            add(ask("GET", path, {name: value}), f"{path} {name} {value}")
    for value in ("gzip", "deflate", "gzip, deflate", "deflate, gzip", "gzip;q=0", "gzip;q=0.5, deflate;q=0.8", "*", "*;q=0", "identity", "br", "GZIP", "gzip;q=x", ""):
        for path in ("/big.js", "/hello.txt", "/send", "/"):
            add(ask("GET", path, {"Accept-Encoding": value}), f"{path} Accept-Encoding {value}")
    add(ask("HEAD", "/big.js", {"Accept-Encoding": "gzip"}), "HEAD gzip")

    add(ask("GET", "/headers", {"X-One": "  bo\u015f luk  ", "x-two": "2"}), "headers")
    add(b"GET /headers HTTP/1.1\r\nHost: a\r\nConnection: close\r\nX-Two: 1\r\nX-Two: 2\r\n\r\n", "a header twice")
    add(ask("GET", "/cookies", {"Cookie": 'a=1; b="x y"; c=%20; d'}), "cookies")
    add(ask("POST", "/form", {**FORM, "X-HTTP-Method-Override": "PUT"}, "a=1"), "method override header")
    add(b"GET / HTTP/1.0\r\n\r\n", "HTTP/1.0")
    add(b"GET / HTTP/1.1\r\nConnection: close\r\n\r\n", "no Host")
    add(b"GET http://esit.test/users/3?a=1 HTTP/1.1\r\nHost: esit.test\r\nConnection: close\r\n\r\n", "absolute address")
    add(b"GET /\r\n\r\n", "no version")
    add(b"garbage\r\n\r\n", "garbage")
    add(b"GET / HTTP/1.1\r\nbroken header\r\nConnection: close\r\n\r\n", "broken header")
    add(b"OPTIONS * HTTP/1.1\r\nHost: a\r\nConnection: close\r\n\r\n", "OPTIONS *")
    add(ask("GET", "/" + "x" * 9000), "long path")
    add(ask("GET", "/", {"X-Long": "x" * 30_000}), "long header")
    keep = {"Connection": "keep-alive"}
    add(ask("GET", "/", keep) + ask("POST", "/form", {**FORM, **keep}, "a=1") + ask("GET", "/nil", keep) + ask("GET", "/hello.txt", keep) + ask("HEAD", "/", keep) + ask("GET", "/stream", keep) + ask("GET", "/users/2"), "seven on one connection")
    add(ask("POST", "/users/7", {**FORM, **keep}, "a=1") + ask("GET", "/users/2"), "an unread body, then another")
    add(ask("GET", "/boom", keep) + ask("GET", "/users/2"), "an error, then another")

    add(chat(frame(1, b"selam"), frame(2, b"\x00\x01"), frame(9, b"ping"), frame(1, b"x" * 300), frame(8, b"\x03\xe8")), "ws talk")
    add(chat(frame(1, b"par", False), frame(0, "\u00e7a".encode()), frame(1, b"bye")), "ws fragments, the server closes")
    add(chat(frame(1, b"\xff\xfe"), frame(8, b"\x03\xe8")), "ws bad text")
    add(chat(frame(8, b"\x03\xe8"), Origin="http://elsewhere.test"), "ws other Origin")
    add(chat(frame(8, b"\x03\xe8"), Origin="http://esit.test"), "ws own Origin")
    add(chat(frame(8, b"\x03\xe8"), Sec_WebSocket_Key=None), "ws without a key")
    add(chat(frame(8, b"\x03\xe8"), Sec_WebSocket_Version="8"), "ws old version")
    add(chat(frame(8, b"\x03\xe8")).replace(b"/chat/oda", b"/chat"), "ws unknown path")
    return made


def talk(port, raw):
    with socket.create_connection(("127.0.0.1", port), timeout=5) as s:
        s.settimeout(1.5)
        seen, ended = b"", "closed"
        try:
            s.sendall(raw)
            while piece := s.recv(65536):
                seen += piece
        except TimeoutError:
            ended = "left open"
        except OSError:
            ended = "reset"
        return seen, ended


def take(program, target):
    files()
    made = {}
    for mode in ("", "custom"):
        with socket.socket() as s:
            s.bind(("127.0.0.1", 0))
            port = s.getsockname()[1]

        def start():
            p = subprocess.Popen([program], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env={**os.environ, "PORT": str(port), "PUBLIC": FOLDER, "MODE": mode})
            end = time.time() + 10
            while time.time() < end:
                try:
                    socket.create_connection(("127.0.0.1", port), timeout=1).close()
                    return p
                except OSError:
                    time.sleep(0.05)
            p.kill()
            sys.exit(f"{program} açılmadı")

        server, rows = start(), requests()
        assert len({name for name, _ in rows}) == len(rows), "iki istek aynı adda"
        try:
            for at in range(0, len(rows), 32):
                some = rows[at:at + 32]
                with ThreadPoolExecutor(16) as pool:
                    got = list(pool.map(lambda row: talk(port, row[1]), some))
                time.sleep(0.05)
                # Hangisi kapattı belli olsun: program kapandıysa o otuz ikisi tek tek yeniden sorulur.
                if server.poll() is not None:
                    server, got = start(), []
                    for _, raw in some:
                        seen, ended = talk(port, raw)
                        time.sleep(0.1)
                        if server.poll() is not None:
                            ended, server = "the server died", start()
                        got.append((seen, ended))
                for (name, raw), (seen, ended) in zip(some, got):
                    made[f"{mode or 'default'}: {name}"] = [base64.b64encode(raw).decode(), base64.b64encode(seen).decode(), ended]
        finally:
            server.kill()
            server.wait()
    with open(target, "w") as f:
        json.dump(made, f)
    print(f"{len(made)} cevap: {target}")


def answers(seen, asked):
    """Bağlantıdaki cevaplar: (durum satırı, başlıklar, gövde). Gövde çerçevesinden çıkarılır, sıkıştırması açılır."""
    made, methods = [], re.findall(rb"(?:^|\r\n\r\n|(?<=[a-z0-9]))([A-Z]+) \S* HTTP/1", asked)
    while seen:
        head, mark, rest = seen.partition(b"\r\n\r\n")
        lines = head.decode("utf8", "replace").split("\r\n")
        if not mark or not lines[0].startswith("HTTP/"):
            made.append(("no HTTP answer", [], seen))
            break
        rows = sorted((k.lower(), v.strip()) for k, _, v in (line.partition(":") for line in lines[1:]))
        get = dict(rows).get
        code = lines[0].split(" ")[1]
        bare = methods[len(made):len(made) + 1] == [b"HEAD"] or code in ("204", "304")
        body = b""
        if not bare and get("transfer-encoding") == "chunked":
            while True:
                size, _, rest = rest.partition(b"\r\n")
                size = int(size.split(b";")[0] or b"0", 16)
                body, rest = body + rest[:size], rest[size + 2:]
                if not size:
                    break
        elif not bare and get("content-length") is not None:
            size = int(get("content-length"))
            body, rest = rest[:size], rest[size:]
        elif not bare:
            body, rest = rest, b""
        coding = get("content-encoding")
        try:
            body = gzip.decompress(body) if coding == "gzip" and body else zlib.decompress(body) if coding == "deflate" and body else body
        except (OSError, zlib.error, EOFError) as e:
            body = f"{coding} does not open: {e}".encode()
        made.append((lines[0], rows, body))
        seen = rest
    return made


# Bilinen farklar: (türü, isteği, nedeni). Çeviri hatası değiller; buraya ancak nedeni bulununca satır eklenir.
KNOWN = [(re.compile(kind), re.compile(name), why) for kind, name, why in (
    ("header connection", "", "iyi kapatacağı bağlantıda `Connection: close` yazar, Crystal yazmaz"),
    ("reason phrase", "", "adı olmayan kodda ve 413'te iki kütüphanenin metni ayrı"),
    ("header set-cookie", "", "iyi `Path`, `Max-Age` yazar, Crystal `path`, `max-age`"),
    ("header (content-length|transfer-encoding)", "GET /big ", "iyi bütün gövdeyi boyuyla, Crystal parçalı gönderir"),
    ("header content-length", "big.js Accept-Encoding|HEAD gzip$", "iyi'nin sıkıştırdığı 6 bayt uzun (gövde açılınca aynı, o ayrıca karşılaştırılır)"),
    ("body|header content-length", "custom: ((GET|HEAD) /(send/none|status/abc) |raw bad chunk$)", "hatanın cümlesini iki standart kütüphane ayrı yazar"),
    ("number of answers", "GET /(status/(204|304)|hello.txt%00)|HEAD /hello.txt%00", "Crystal gövdesi olmaması gereken cevaba gövde yazar"),
    ("", ": (no Host|broken header|no version|garbage|bad Content-Length)$", "iyi'nin sunucusu bozuk isteği kendisi 400 ile geri çevirir"),
    ("", r': json \{"a": 1, "a": 2\}', "iyi'nin JSON'u yinelenen anahtarı kabul etmez"),
    ("", ": json .*12345678901234567890", "iyi'nin JSON'u Int64'e sığmayan sayıyı ondalık okur"),
    ("body|header content-length", ": headers$", "iyi başlığın sonundaki boşluğu da atar"),
    ("body|header content-length", ": a header twice$", "iyi yinelenen başlığı `, ` ile birleştirir"),
    ("", ": absolute address$", "iyi tam adresli istekte yalnız yolu verir, Crystal adresin tamamını yol sayar"),
    ("status", ": HTTP/1.0$", "iyi 1.0 isteğine de 1.1 der"),
    ("", ": long path$", "iyi'de istek satırının ayrı sınırı yok, Crystal 8 KB'ta 414 der"),
    ("body|header content-(type|length)", ": long header$", "431'in metni ayrı"),
    ("connection", ": (form|json) too large$", "iyi kalan gövdeyi okuyup kapatır, Crystal okumadan keser"),
    ("body", ": ws own Origin$", "iyi kapanışta kodu geri söyler, Crystal boş çerçeve yollar"),
    ("connection", ": ws unknown path$", "iyi, istekten sonra gelen çerçevenin istek olmasını bekler"),
    ("number of answers", ": an unread body, then another$", "Crystal okunmamış gövdeden sonra keser, iyi atlayıp sürdürür"),
    ("number of answers", ": seven on one connection$", "`flush`lı cevaptan sonra iyi bağlantıyı kapatır (`compat/http.iyi`, `ship`)"),
)]
CUT = re.compile(rb"kemal-[0-9a-f]{32}")


def compare(first, second):
    with open(first) as f, open(second) as g:
        one, two = json.load(f), json.load(g)
    assert one.keys() == two.keys(), "iki kayıt aynı isteklerden değil"
    same, known, kinds = 0, {}, {}
    for key in one:
        assert one[key][0] == two[key][0], key
        raw = base64.b64decode(one[key][0])
        a, b = ([(s, [(k, CUT.sub(b"CUT", v.encode()).decode()) for k, v in h if k != "date"], CUT.sub(b"CUT", y)) for s, h, y in answers(base64.b64decode(x[key][1]), raw)] for x in (one, two))
        found = []
        if one[key][2] != two[key][2]:
            found.append(("connection", one[key][2], two[key][2]))
        if len(a) != len(b):
            found.append(("number of answers", len(a), len(b)))
        for (s, h, y), (t, i, z) in zip(a, b):
            if s != t:
                found.append(("reason phrase" if s.split(" ")[:2] == t.split(" ")[:2] else "status", s, t))
            for name in sorted({k for k, _ in h + i}):
                left, right = [v for k, v in h if k == name], [v for k, v in i if k == name]
                if left != right:
                    found.append((f"header {name}", ", ".join(left) or None, ", ".join(right) or None))
            if y != z:
                at = next((n for n, (p, q) in enumerate(zip(y, z)) if p != q), min(len(y), len(z)))
                found.append(("body", f"{len(y)} B, @{at} {y[max(0, at - 20):at + 60]!r}", f"{len(z)} B, @{at} {z[max(0, at - 20):at + 60]!r}"))
        fresh = []
        for kind, left, right in found:
            why = next((w for k, n, w in KNOWN if k.match(kind) and n.search(key)), None)
            if why:
                known[why] = known.get(why, 0) + 1
            else:
                fresh.append(kind)
                kinds.setdefault(kind, []).append((key, left, right))
        same += not fresh
    for kind, rows in sorted(kinds.items(), key=lambda k: -len(k[1])):
        print(f"\n## {kind}: {len(rows)}")
        for key, left, right in rows[:int(os.environ.get("SATIR", 12))]:
            print(f"- {key}\n    Crystal: {left}\n    iyi:     {right}")
    print("\n## Bilinen farklar")
    for why, count in known.items():
        print(f"- {count}: {why}")
    print(f"\nTOPLAM {len(one)} istek: {same} aynı (bilinen farklar dışında), {len(one) - same} beklenmedik")
    return same < len(one)


if __name__ == "__main__":
    sys.exit(take(*sys.argv[2:]) if sys.argv[1] == "al" else compare(*sys.argv[2:]))
