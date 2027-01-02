<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/logo-dark.svg">
    <img src="assets/logo-light.svg" alt="crystaltoiyi" width="440">
  </picture>
</p>

English | [Türkçe](README.tr.md)

crystaltoiyi converts a [Crystal](https://crystal-lang.org) project, its shards and its specs to
[iyi](https://github.com/iyilang/iyi), and lists what it could not finish.

Eleven real projects are converted, tested and timed against Crystal every four hours:
**[iyi.tuntii.com](https://iyi.tuntii.com)**

## Example

[`greeter.cr`](examples/greeter/src/greeter.cr), shortened:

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

iyi has no `rescue`. `attempt` and `throw` come from a small package that `convert` puts next to your code.

## Install

You need Crystal and iyi **0.22**; later versions have no `iyi migrate`, which `convert` starts from.

```sh
curl -fsSL https://raw.githubusercontent.com/iyilang/iyi/v0.22.0/install.sh | IYI_VERSION=0.22.0 sh
export PATH="$HOME/.local/bin:$PATH"

git clone https://github.com/Tuntii/c2i && cd c2i
iyi build -o crystaltoiyi src/main.iyi
crystal build -o c2i-tree src/tree.cr
```

<details>
<summary>Windows (PowerShell)</summary>

```powershell
$env:IYI_VERSION = "0.22.0"
irm https://raw.githubusercontent.com/iyilang/iyi/v0.22.0/install.ps1 | iex
$env:PATH = "$env:LOCALAPPDATA\Programs\iyi\bin;$env:PATH"

git clone https://github.com/Tuntii/c2i; cd c2i
iyi build -o crystaltoiyi src/main.iyi
crystal build -o c2i-tree src/tree.cr
```

For `convert`, set `$env:CRYSTAL_PATH = crystal env CRYSTAL_PATH` first and run
`Remove-Item Env:CRYSTAL_PATH` after it.

</details>

## Use

```sh
# What will convert and what will not. Writes nothing.
./crystaltoiyi check examples/greeter

# Write the iyi modules.
CRYSTAL_PATH="$(crystal env CRYSTAL_PATH)" ./crystaltoiyi convert examples/greeter --out ../greeter-iyi

# Turn *_spec.cr into *_test.iyi, then run them.
./crystaltoiyi spec examples/greeter/spec --out ../greeter-iyi --in ../greeter-iyi
cd ../greeter-iyi && iyi test
```

- Set `CRYSTAL_PATH` only for `convert`; do not export it, `iyi` reads it too.
- `KALAN.md` in the output lists the work left, and `AJAN.md` guides the person or coding agent who finishes it.
- A module that compiles can still be wrong: iyi does not check a generic method nobody calls. Run the specs.
- `convert` learns types from your specs, and a big project needs memory for that: Kemal takes about 5 GB.
  `--no-annotate` skips it.

Run `./crystaltoiyi` for every option.

## Limits

Most projects still need some work by hand. Not converted:

- `backtrace`, `caller` and `$~`, which iyi does not have
- templates opened inside a macro, such as `ECR.embed` and Kemal's `render`
- methods that replace a library method through `previous_def`
- TLS, and the client side of WebSockets

The tool's messages, `KALAN.md`, `AJAN.md` and the comments in the source are in Turkish.

## Settings

Put a `c2i.toml` in your project, or pass `--rules FILE`, to override
[the default rules](src/rules/default.toml):

```toml
[shards]
"radix" = "github.com/ben/radix"   # import this instead of converting the shard

[types]
"HTTP::Handler" = "myapp/handler::Handler"

[[rule]]
id = "ensure"
kind = "off"
```

## Repository

| | |
| --- | --- |
| `src/` | The tool, one module per step, tests next to them. `main.iyi` is the command line. |
| `src/compat/` | Packages copied into the output: HTTP, WebSocket, exceptions and other parts of Crystal's library. |
| `src/rules/` | The conversion rules. |
| `examples/` | `greeter`, and `kemal-iyi`: Kemal's core, finished by hand. |
| `test/kemal/` | Runs Kemal's own specs against the converted Kemal. |
| `test/parity/` | Sends the same requests to both Kemals and compares the answers. |
| `bench/` | Speed comparisons with Crystal. |
| `site/` | Builds iyi.tuntii.com. |

`iyi test` runs the tool's tests.

## License

[Apache-2.0](LICENSE). Parts come from Crystal, Kemal and radix; [NOTICE](NOTICE) has the details. `convert` does not
copy license files, so add those of the project and the shards you convert yourself.
