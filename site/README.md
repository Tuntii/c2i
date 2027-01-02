# iyi.tuntii.com

Every four hours a server converts the projects in `projects.txt`, tests and times them, and writes the site.

| File | |
| --- | --- |
| `projects.txt` | One line per project, pinned to a commit. Add a line to add a project. |
| `run.py` | Runs on the server: updates the tool to `main`, measures each project in its own container with no network. |
| `project.py` | Runs in the container: `convert`, `spec`, the tests, and the timing of Kemal and `bench/programs`. |
| `page.py` | Turns the results into static HTML. `python site/page_test.py` tests it. |

## Setup

Everything lives in `/opt/iyi-tur`: `arac/` is a clone of this repository, `assets` links to `arac/assets`,
and `kaynak/` (owned by 1500), `sonuc/` and `site/` start empty.

```sh
docker build -t iyi-tur:0.22.0 - < site/Dockerfile
cp site/run.py site/page.py /opt/iyi-tur/bin/
cp site/iyi-tur.service site/iyi-tur.timer /etc/systemd/system/
```

`bin/` runs as root, so it is never updated on its own: copy the two scripts again when they change.

`systemctl start iyi-tur` runs everything. `python3 bin/run.py radix` measures one project and leaves the site alone.
