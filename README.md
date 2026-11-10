# custom_debugger

A drop-in Python debugger/tracer built on `logging`. One call sets the root logger to `DEBUG`, and every log line then shows the time, level, logger, `file:lineno` and function name, in colour.

It was originally written as `openood/utils/debugger.py` in the elogitnorm project. It now lives in this repository as a small pip-installable package, so it can be used in any project, any conda env, and on any machine.

**What it does:** it sets the root logger to `DEBUG` and installs `coloredlogs` on stdout. Every record then shows *when*, *which logger*, *which file:line* and *which function*:

```
10:38:37 | INFO     | custom_debugger.demo | __main__.py:16 | traced_function() | Inside traced_function with x=3
10:38:37 | WARNING  | custom_debugger.demo | __main__.py:19 | traced_function() | negative x=-1
```

Called with no arguments, `setup_debugger()` behaves **exactly** like the elogitnorm original: same level, format, date format and stream, and it returns early if the root logger already has handlers. The extras listed below are all off by default.

| | |
|---|---|
| GitHub | https://github.com/alpha023/custom-debugger |
| Local copy (pheonix) | `/data/amit/tools/custom_debugger/` |
| Python | ≥ 3.8 |
| Import name | `custom_debugger` |
| Dependency | `coloredlogs` (installed automatically; without it the debugger falls back to the same format without colours) |
| Original | `/data/amit/elogitnorm/elogitnorm/openood/utils/debugger.py` (left untouched) |

```
/data/amit/tools/custom_debugger/
├── README.md                  <- this file
├── pyproject.toml             <- makes it pip-installable
└── custom_debugger/
    ├── __init__.py            <- setup_debugger(), get_debugger()
    └── __main__.py            <- self-test: python -m custom_debugger
```

---

## 1. Setup (one time per env)

### 1a. On any machine: install from GitHub

```bash
conda activate <your-env>            # or any venv
pip install "git+https://github.com/alpha023/custom-debugger.git"
python -m custom_debugger            # self-test: prints coloured INFO/DEBUG/WARNING/ERROR lines
```

Upgrade to the latest version: `pip install --upgrade --force-reinstall "git+https://github.com/alpha023/custom-debugger.git"`

Pin a version: `pip install "git+https://github.com/alpha023/custom-debugger.git@v1.0.0"`

In a `requirements.txt`:
```
custom-debugger @ git+https://github.com/alpha023/custom-debugger.git
```

If the repository is **private**, pip needs GitHub credentials. Either be logged in through `gh auth login` (which sets up git's credential helper), or use `git+ssh://git@github.com/alpha023/custom-debugger.git` with an SSH key added to GitHub.

### 1b. Editable install from a clone (to develop the debugger)

```bash
git clone https://github.com/alpha023/custom-debugger.git
pip install -e ./custom-debugger
```

`-e` (editable) means the env points at the clone. If you edit `custom_debugger/__init__.py`, every env and project using it picks up the change immediately, with no reinstall. Commit and push to share the change with other machines.

On pheonix the clone is `/data/amit/tools/custom_debugger`:

```bash
pip install -e /data/amit/tools/custom_debugger
```

**Already installed in:** `icarl`.

To install it in all of my envs at once:

```bash
for e in elogitnorm gan priyesh-experiment prakash-experiment; do
  /data/amit/miniconda3/envs/$e/bin/pip install -e /data/amit/tools/custom_debugger
done
```

**Without installing** (e.g. a one-off script), put the folder on the path:

```bash
export PYTHONPATH=/data/amit/tools/custom_debugger:$PYTHONPATH
```

**Remove from an env:** `pip uninstall custom-debugger`

**Check which copy an env is using:**
`python -c "import custom_debugger, inspect; print(custom_debugger.__version__, inspect.getfile(custom_debugger))"`

---

## 2. Use it in a project

### 2a. In every file you want to trace

```python
import logging
debugger = logging.getLogger(__name__)

def apply_overrides(postprocessor, args):
    debugger.info("Inside apply_overrides with postprocessor=%s, args=%s", postprocessor, args)
    for key, value in overrides.items():
        debugger.debug("Checking override for key=%s, value=%s", key, value)
```

* Use `%s` placeholders with arguments, **not** f-strings. The message is then only built when the record is actually shown, so traces cost almost nothing when the debugger is off.
* The number of `%s` must match the number of arguments. A mismatch raises a logging error at runtime: `debugger.info('%s', a, b)` breaks.
* `debugger("...")` is wrong, because a Logger is not callable. Always use `debugger.info(...)`, `.debug(...)`, `.warning(...)`, `.error(...)`, or `.exception(...)` (inside `except`, which adds the traceback).

### 2b. Once, in the entry point

```python
from custom_debugger import setup_debugger
setup_debugger()
```

### 2c. Recommended: behind a CLI flag, called after argparse

```python
import argparse, logging
from custom_debugger import setup_debugger, COMMON_NOISY

p = argparse.ArgumentParser()
p.add_argument("--debugger", choices=["off", "on"], default="off")
args = p.parse_args()

if args.debugger == "on":
    setup_debugger(log_file="logs/debug.log", force=True, mute=COMMON_NOISY)
else:
    logging.basicConfig(level=logging.INFO)
```

---

## 3. API

```python
setup_debugger(level=logging.DEBUG, log_file=None, force=False, mute=(), stream=sys.stdout)
```

| Argument | Default | Effect |
|---|---|---|
| `level` | `DEBUG` | root logger level |
| `log_file` | `None` | also write every record (plain text, full date `%Y-%m-%d %H:%M:%S`) to this file; parent folders are created |
| `force` | `False` | if the root already has handlers: `False` returns without doing anything (the original behaviour), `True` removes them and installs the debugger |
| `mute` | `()` | logger names to pin at `WARNING`. `COMMON_NOISY` = `PIL, matplotlib, urllib3, h5py, numba, fsspec, asyncio, filelock` |
| `stream` | `sys.stdout` | console stream |

The function returns the root logger. Other exports:
- `get_debugger(name)`: the same as `logging.getLogger(name)`.
- Constants: `FMT`, `DATEFMT`, `FILE_FMT`, `DEFAULT_LEVEL`, `COMMON_NOISY`.

---

## 4. Rules / traps (learned in elogitnorm, §7c of its CLAUDE.md)

1. **Do not call `setup_debugger()` at import time in a runner** (top level of a module that other scripts import). It grabs the root logger before argparse can read a `--debugger` flag. Call it in `main()` / after `parse_args()`.
2. **The first setup wins.** If anything has already configured the root logger (`logging.basicConfig`, another library, an earlier setup), `setup_debugger()` silently does nothing. Use `force=True` when you want the debugger to take over.
3. **Logger levels are process-global.** If an earlier setup muted a logger (set it to WARNING), it stays muted. To see it again, reset it: `logging.getLogger(name).setLevel(logging.NOTSET)`.
4. **Root at DEBUG wakes up third-party libraries.** PIL prints chunk info for every image, and matplotlib prints font scans. Use `mute=COMMON_NOISY` unless you are debugging those libraries themselves.
5. **tqdm and log files don't mix.** Carriage returns wreck a log file, so turn tqdm off when you log to a file or run under `nohup` or tmux.
6. **DataLoader workers** (fork) inherit the logging config, so traces inside `Dataset.__getitem__` are printed by every worker. Use `num_workers=0` while tracing a dataset.
7. **Do not leave `exit()` or `breakpoint()` calls behind** after a debugging session. In elogitnorm, an `exit()` after `parse_args()` once made a script silently do nothing and exit with code 0.

---

## 5. Where it is integrated

| Project | How to switch it on | Output |
|---|---|---|
| iCaRL (`/data/amit/IncrementalLearning/iCaRL`) | `python icarl_pytorch/main.py ... --debugger on`, or `EXTRA_ARGS="--debugger on" bash scripts/run_cifar100.sh smoke` | console (coloured) + `logs/<exp>/debug.log`; `train.log` stays at INFO |
| elogitnorm | original copy `openood.utils.debugger.setup_debugger()`; `--debugger openood/both` in `scripts/eval/*.py` | unchanged |

To make elogitnorm use this shared copy too (optional), replace the body of `openood/utils/debugger.py` with:

```python
from custom_debugger import setup_debugger  # noqa: F401
```

---

## 6. Quick check that it works

```bash
python -m custom_debugger --log-file /tmp/dbg_test.log && cat /tmp/dbg_test.log
python -c "import custom_debugger, inspect; print(inspect.getfile(custom_debugger))"   # which copy is used
```

---

## 7. Releasing a new version

1. Edit `custom_debugger/__init__.py`.
2. Bump `__version__` there and `version` in `pyproject.toml`.
3. Commit, tag and push:

```bash
git commit -am "..." && git tag v1.0.1 && git push && git push --tags
```

Other machines then update with the upgrade command in §1a.
