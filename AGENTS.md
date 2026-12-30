# mlpyqtgraph

Matplotlib-like plotting with pyqtgraph, for existing Python programs. A library
on PyPI: every public name, default and dependency range affects its users.

Goals: an interface close to matplotlib (`plot`, `figure`, `gca`, `surf`), the
speed and interactivity of pyqtgraph, and no Qt knowledge needed by the user.

## Architecture

Qt demands that the GUI runs in the main thread. `@mpg.plotter` therefore moves
the decorated function, the user's program, to a worker thread.
[pqthreads](https://github.com/swvanbuuren/pqthreads) connects both sides:

| Module | Thread | Content |
|---|---|---|
| `ml_functions.py` | worker | Public functions; find the current figure and axis |
| `workers.py` | worker | `FigureWorker`, `AxisWorker`: list what the GUI classes expose |
| `windows.py` | GUI | `FigureWindow` |
| `axes.py` | GUI | `Axis2D`, `Axis3D`, created by `Axis` |
| `grid_axes.py` | GUI | Grid, ticks and labels of the 3D axis |
| `utils/GL*.py` | GUI | OpenGL items derived from pyqtgraph |
| `config.py`, `colors.py` | both | Options of the decorator, line colors |

Load the `pqthreads` skill before changing anything that crosses the threads: a
new function, property or method, `workers.py`, or pqthreads itself.

pqthreads and the 3D items of pyqtgraph are partly our own work:

- **pqthreads** is maintained by the same author, usually checked out in
  `../pqthreads`. Fix a defect there, not with a workaround here.
- **pyqtgraph:** `grid_axes.py` and `utils/GL*.py` are also contributed
  upstream, from a fork that is usually in `../pyqtgraph`. Keep their names and
  style comparable with upstream, and drop our copy once a release has the item.

## Working here

- Run everything through mise; `mise tasks` lists the tasks. `mise run check`
  must pass before a commit. Before a pull request also `mise run
  test:versions`.
- `mise run lint` (ruff and ty) does not pass yet on the existing code. Until it
  does, new and changed lines must be clean, and unrelated lines stay as they
  are. Once it passes: add it to `check` in `mise.toml`, remove
  `continue-on-error` in CI, and remove this rule.
- Fix findings; do not silence them or loosen the configuration.
- Python 3.12 is the oldest supported version. Load the `python-standards` skill
  before writing or reviewing Python, the `testing` skill before changing a
  test, and the `documentation` skill before changing `docs/` or a docstring of
  the public API.
- Implement only what was asked for, in the shortest form that is still easy to
  read. Propose extra features instead of adding them.
- `mise run example <name>` opens windows on the user's screen and waits until
  they are closed. Run it only when the user wants to look at the result.

## Git and releases

- Never commit to or push `master`. Create a branch `<type>/<topic>` from an
  up-to-date `origin/master`, such as `fix/legend-offset`. Push only that
  branch, and only when asked. The user creates and merges the pull request.
  Ignore the old branch `main`.
- Reach GitHub only through git. Never use `gh`, the GitHub API or the
  credentials themselves; `.claude/settings.json` denies them. If git finds no
  credentials, ask the user to open the KeePassXC vault.
- Commit messages follow Conventional Commits, with a capital after the colon:
  `fix: Legend offset of 2D axes`. One commit for each separate change. Hooks
  check the message; never use `--no-verify`.
- The type decides the release: `feat` minor, `fix` and `perf` patch, `!` or
  `BREAKING CHANGE:` major, the rest none. The titles become the changelog, so
  write them for users. Do not use `feat` or `fix` for tooling.
- Never change the version, `CHANGELOG.md` or a tag by hand: the release job
  does (`tools/release.sh`, rules in `cliff.toml`). `mise run release` previews.
