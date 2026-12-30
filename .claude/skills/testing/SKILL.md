---
name: testing
description: How to test in this repository with pytest and Qt. Use before adding, changing, reviewing or removing any test in tests/, and when deciding whether something needs a test.
---

# Testing

As many tests as required, as few as possible. Every test costs reading and
maintenance, so it must earn its place.

## Is the test needed?

Name a realistic bug that this test would catch and no other test does. If
there is none, do not write it.

- **Test:** behavior a user relies on, limits and special values (empty data,
  NaN, one point), and each fixed bug.
- **Do not test:** the language, Qt, pyqtgraph, trivial code, private helpers
  that a public function already covers, or the exact wording of messages.
- There is no coverage target.

## What a test looks like

- **One aspect per test.** The name states the expected behavior.
- **Prepare, act, check,** in that order and short enough to read at a glance.
  No branches or loops around assertions.
- **Every parametrized case differs in kind,** not only in number.
- **Independent expectation:** never a copy of the implementation or of its
  earlier output.
- **Every tolerance has a reason.** Never widen one just to pass.
- **Deterministic and fast:** fixed inputs, no network, no `sleep`.
- **See it fail.** Before you trust a new test, break the code briefly and
  check that the test notices.

Plain functions in `tests/<subject>_test.py`; no classes, no mocks, no pytest
plugins. Prefer a plain function over a fixture.

## Tests with a figure

```python
def test_xlim_is_applied():
    @mpg.plotter
    def main():
        fig = mpg.figure()
        mpg.plot([0, 1], [0, 1])
        mpg.gca().xlim = [0, 5]
        limits = mpg.gca().xlim
        fig.close()
        return limits

    assert main() == [0, 5]
```

- **Return the result and assert outside,** as above. An assertion inside
  `main` also fails the test, but prints its traceback twice.
- **Close every figure.** The decorator returns only after the last window is
  closed; else the test hangs until `faulthandler_timeout` ends the whole run.
- Setting an attribute that the axis lacks does not fail, and reading it back
  returns the value (`pqthreads` skill). Check an effect.
- Logic that needs no window, such as tick labels or limits, is tested without
  the decorator: call the function directly.

## 3D

`mise run test` uses Qt's offscreen platform. It has no OpenGL, so a 3D axis
fails there with `No message received`; it may even crash Python. For 3D code,
test the calculations without a window. If only a rendered result can show that a
change is right, ask the user to look at it with `mise run example <name>`, and
say that it is not covered by a test.

`tests/grid_axes_test.py` is an interactive demonstration without tests.
