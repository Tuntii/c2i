<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/logo-dark.svg">
    <img src="assets/logo-light.svg" alt="crystaltoiyi" width="440">
  </picture>
</p>

English | [Türkçe](README.tr.md)

crystaltoiyi rewrites a Crystal project, its shards and its specs as
[iyi](https://github.com/iyilang/iyi) modules, and lists what it could not finish.

[`ornek/greeter/src/greeter.cr`](ornek/greeter/src/greeter.cr):

```crystal
module Greeter
  class NoName < Exception
  end

  def self.greet(names : Array(String)) : String
    raise NoName.new("nobody to greet") if names.empty?
    names.sort!
    "Hello, #{names.join(" and ")}"
  end

  def self.polite(names : Array(String)) : String
    greet(names)
  rescue ex : NoName
    "Hello, stranger"
  end
end
```

What `convert` writes, unedited:

```crystal
module greeter

import compat/crystal

import compat/exceptions::{Exception, attempt, throw}

pub class NoName < Exception
end

pub def greet(names : Array(String)) : String
  throw NoName.new("nobody to greet") if names.empty?
  names.sort_in_place
  "Hello, #{names.join(" and ")}"
end

pub def polite(names : Array(String)) : String
  rescued1 = attempt do
    greet(names)
  end
  case rescued1
  when NoName
    ex = rescued1
    "Hello, stranger"
  when Exception
    throw rescued1
  else
    rescued1
  end
end
```

iyi has no `rescue`, so `attempt` and `throw` come from a small package that `convert`
puts next to your code. `sort!` became `sort_in_place`.

## Install

You need iyi 0.22 and [Crystal](https://crystal-lang.org/install/), whose standard library `convert`
reads. On Linux and macOS:

```sh
curl -fsSL https://raw.githubusercontent.com/iyilang/iyi/v0.22.0/install.sh | IYI_VERSION=0.22.0 sh
export PATH="$HOME/.local/bin:$PATH"
git clone https://github.com/Tuntii/c2i
cd c2i
iyi build -o crystaltoiyi main.iyi
crystal build -o c2i-tree tree/tree.cr
```

On Windows, in PowerShell:

```powershell
$env:IYI_VERSION = "0.22.0"
irm https://raw.githubusercontent.com/iyilang/iyi/v0.22.0/install.ps1 | iex
$env:PATH = "$env:LOCALAPPDATA\Programs\iyi\bin;$env:PATH"
git clone https://github.com/Tuntii/c2i
cd c2i
iyi build -o crystaltoiyi main.iyi
crystal build -o c2i-tree tree/tree.cr
```

## Three commands

```sh
# what will pass and what will not; writes nothing
./crystaltoiyi check ornek/greeter
# writes the modules and the list of remaining work
CRYSTAL_PATH="$(crystal env CRYSTAL_PATH)" ./crystaltoiyi convert ornek/greeter --out ../greeter-iyi
# *_spec.cr -> *_test.iyi
./crystaltoiyi spec ornek/greeter/spec --out ../greeter-iyi --in ../greeter-iyi

cd ../greeter-iyi && iyi test
```

Only `convert` wants `CRYSTAL_PATH`. Do not export it: `iyi` reads it too, and would look for its own
library in Crystal's. In PowerShell, set it with `$env:CRYSTAL_PATH = crystal env CRYSTAL_PATH` and take it
away afterwards with `Remove-Item Env:CRYSTAL_PATH`.

`check` sorts what it finds into three groups: places the tool will rewrite, places to look at by
hand, and blockers that need a design decision first. `--json` prints the same list for scripts.

`convert` works in two steps:

1. `iyi migrate` from iyi 0.22 writes namespaces, imports, import cycles and missing types. iyi 0.23
   removes that command, so keep a 0.22 around and point to it with `--iyi22 PATH`. The types are read
   from your specs, which takes memory: Kemal just fitted in 5 GB with nothing else running.
   `--no-annotate` skips that part. When a project has both `close` and `close!`, `./c2i-tree` (or
   `--tree PATH`), which is Crystal's own parser, finds every `close!` and it becomes `close_bang`.
2. crystaltoiyi translates calls to Crystal's library into iyi's, then asks the compiler (`--iyi PATH`)
   about the rest and adds the imports and return types it names.

Shards in `lib/` are converted too. The output folder has `KALAN.md` and `kalan.json`, the remaining
work, and `AJAN.md`, a guide for the person or the coding agent who finishes it. `convert` refuses to
write into a folder that is not empty.

`spec` turns `it` into `test` and `should` into `assert_eq` and its relatives. An expectation it cannot
translate stays as it was, and the line is reported.

## Results on Kemal

[Kemal](https://github.com/kemalcr/kemal/tree/v1.15.0) 1.15.0 and its three shards, straight from `convert`:

- All 19 modules compile. 18 places are left for a person.
- The converted Kemal answers real requests with its default settings. It serves static files, streams
  SSE and talks over WebSockets ([duman.iyi](bench/kemal-test/duman.iyi),
  [canli.iyi](bench/kemal-test/canli.iyi)).
- Of Kemal's own 600 tests, 534 pass, 10 fail and 56 do not compile. That is one run on a Windows
  machine on 2 January 2027; the count that keeps moving is on [iyi.tuntii.com](https://iyi.tuntii.com).
  [kos.py](bench/kemal-test/kos.py) does the counting, with a spec helper written by hand.
- Kemal's tests are converted by the same tool, so a mistake could hide in both. To catch those,
  [esit.py](bench/kemal-esit/esit.py) sends the same 479 raw requests to the original and the converted Kemal,
  under two configurations, and compares status, headers, body and how the connection ends. The first run
  found that static files were never compressed. Now every difference left has a known reason, listed in the
  script; most come from the two standard HTTP libraries.

| Shard | Modules | Compile | Its own tests |
| --- | --- | --- | --- |
| radix | 5 | 5 | 61 of 61, untouched |
| backtracer | 4 | 4 | 20 of 28, after the `$~` lines were written by hand; the other 8 need `caller` |
| exception_page | 2 | 2 | not run, they need a browser; the page was rendered and its escaping checked |

[ornek/kemal-iyi](ornek/kemal-iyi) is a different thing: Kemal's core, finished by hand from `convert`'s
output. It passes 343 of Kemal's own tests, and its README (in Turkish) lists what differs.

CPU time per request for the same app, in µs, median of 6 rounds on a quiet server [min-max]:

| | `/` | `/users/7` | `/json` |
| --- | --- | --- | --- |
| Kemal, Crystal 1.21 | 55.7 [51-62] | 54.6 [52-59] | 58.0 [54-60] |
| kemal-iyi, iyi 0.22 | 55.8 [52-59] | 60.5 [58-63] | 62.0 [59-64] |

No difference on `/`; `/users/7` is 11% slower and `/json` 7%. The rest of the gap is allocation: iyi's
own HTTP server allocates 74-101 times per request, Kemal 23-31 times. This measures the hand-finished
kemal-iyi, in the version just before SSE and WebSocket support went into its HTTP package.

Ten more projects are converted and tested every four hours: [iyi.tuntii.com](https://iyi.tuntii.com).

## Limits

- It has been tried on eleven real projects, and most of them still need work by hand. Expect gaps in the rules on yours.
- The tool's messages, `KALAN.md`, `AJAN.md` and the comments in the source are in Turkish.
- "It compiles" is not enough. The compiler does not check a generic method nobody calls, so convert the
  specs and run them.
- No TLS: the `without_openssl` branch is chosen.
- Templates opened inside a macro (`ECR.embed`, Kemal's `render`) are not converted.
- iyi has no exception backtrace (`backtrace`, `caller`) and no last match (`$~`).
- A method that replaces a library method through `previous_def` is not converted; `KALAN.md` names it.
- Static files are read whole before they are sent, and a request for several ranges gets the whole file.
- WebSockets have no `stream`, no `receive` and no client side (`HTTP::WebSocket.new(uri)`). After a response
  streamed with `flush` the connection closes; without `flush` the response is sent in one piece.
- The count of lines `check` found nothing in is an upper bound: it only knows the differences it has rules
  for. The number that matters is how many modules compile after `convert`.

## Settings

The rules are in [rules/default.toml](rules/default.toml). A `c2i.toml` in your project, or
`--rules FILE`, overrides them:

```toml
[shards]
"radix" = "github.com/ben/radix"

[types]
"HTTP::Handler" = "myapp/handler::Handler"

[[rule]]
id = "ensure"
kind = "off"
```

A shard listed in `[shards]` is imported from there and not converted. To turn errors into return
values instead of `attempt` and `throw`, set the `rescue` rule to `manual`.

## Tests

`iyi test` runs the tool's own tests. `bench/kos.sh` runs the speed comparison.

## License

[Apache-2.0](LICENSE). `ornek/kemal-iyi` and `bench/kemal-test` derive from Kemal and radix, both MIT, and
parts of `compat/` follow Crystal's standard library, which is Apache-2.0. [NOTICE](NOTICE) has the
details; the original notices of Kemal, radix, backtracer and exception_page are in [licenses/](licenses).

`convert` does not copy LICENSE files. Put the notices of the project and the shards you convert into the
output yourself.
