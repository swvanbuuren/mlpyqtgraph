---
name: pqthreads
description: How mlpyqtgraph crosses the GUI and worker threads with pqthreads. Use before adding or changing a public function, or a property or method of a figure or axis; before editing workers.py; when debugging "No message received", timeouts, hangs or reference errors; and when a change is needed in pqthreads itself.
---

# Crossing the threads with pqthreads

The user's function runs in a worker thread, all Qt objects live in the GUI
(main) thread. A `WorkerItem` in `workers.py` is a remote control for the GUI
object with the same index: each access sends a Qt signal and waits for the
answer.

## Add a property or method

1. **GUI side:** implement it on `Axis2D` and/or `Axis3D` (`axes.py`) or on
   `FigureWindow` (`windows.py`).
2. **Worker side:** list it under exactly the same name in `AxisWorker` or
   `FigureWorker` (`workers.py`): `factory.attribute()` for a property,
   `factory.method()` for a method.
3. **Public function**, only if matplotlib has one like it: add it to
   `ml_functions.py`. It reaches the axis through `gca()`, never directly.
4. Test it from inside a decorated function (`testing` skill), so the test
   crosses the threads.

`AxisWorker` serves both axis types. A name that only one of them implements is
visible on both.

## Rules

- Never touch a Qt or pyqtgraph object in worker code, and never use
  `refs.worker` in GUI code or `refs.gui` in worker code.
- **Setting a missing attribute does not fail.** The GUI side uses `setattr`, so
  a name that is misspelled, or that this axis type lacks, is stored and has no
  effect. Reading it back even returns the value. A test must therefore check
  the effect, not only the value.
- Each access is a blocking round trip. Send arrays in one call; no loop over
  points.
- Values are passed as Python objects, without a deep copy: do not change an
  array on one side after passing it. Return plain data, never a Qt object.
- Properties of the 3D axis do not redraw. The user calls `axis.update()` once,
  after setting all of them.
- An access that takes longer than `signal_slot_timeout`, 10 s as set in
  `__init__.py`, fails with `WorkerAgentException: No message received`.
- References end with the decorated function. Do not store them elsewhere.

## Debugging

| Symptom | Look at |
|---|---|
| `No message received` | An earlier traceback, from the GUI thread: that is the cause. Without one: the timeout |
| `AttributeError` on a worker | The name is missing in `workers.py` |
| `No weak reference found` | A plot function was called outside a decorated function |
| The program does not end | A figure is still open. That is normal for a user, an error in a test |

## Change pqthreads itself

If the cause is in pqthreads, change it in `../pqthreads`, not here. That is a
separate repository with its own releases, so ask the user first.

1. Compare the checkout with the locked version (`uv.lock`): it may be behind.
   `git -C ../pqthreads fetch --tags && git -C ../pqthreads status`.
2. Try the change against mlpyqtgraph, without changing `pyproject.toml`:

   ```sh
   QT_QPA_PLATFORM=offscreen mise exec -- \
     uv run --isolated --with-editable ../pqthreads pytest
   ```

3. After its release on PyPI, raise the lower bound here if we need the change,
   then `mise exec -- uv lock --upgrade-package pqthreads`. Never commit a path
   or git source: users install from PyPI.
