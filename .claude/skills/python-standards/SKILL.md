---
name: python-standards
description: Python standards for this repository. Use before writing, changing or reviewing any Python file (mlpyqtgraph/, tests/, examples/, tools/), when designing a public function, and when adding or changing a dependency.
---

# Python standards

Python 3.12 to 3.15 are supported, so use nothing newer than 3.12. Write code
that a reader who knows modern Python finds obvious: small functions, precise
types and errors that say what went wrong.

## What the tools already check

`mise run lint` runs ruff (the rule families in `pyproject.toml`) and ty. Do not
repeat those rules by hand; follow the error.

- The existing code does not pass yet (`AGENTS.md`). To see only the files you
  changed: `mise exec -- uv run --no-sync ruff check <files>`. Do not reformat a
  whole file as part of another change: it hides the change in the diff.
- Fix the cause. A suppression must name the rule and say why:
  `# noqa: rule-name (reason)`, `# ty: ignore[rule]  # reason`.
- If a rule is wrong for the whole project, propose the change to the user.

The rest of this file is what a linter cannot judge.

## Scope and length

- Implement only what was asked for. No speculative options, hooks, fallbacks or
  compatibility code.
- Write the shortest code that a reader still understands at first sight. If
  the two conflict, readability wins.
- No helper, class or module with a single use, unless it makes the caller
  clearer. Three similar lines are better than an early abstraction.
- Remove code that a change makes unused, in the same change.
- Before you finish, read the diff once with only one question: what can go?

## Public API

- The API is what `import mlpyqtgraph as mpg` offers, and the attributes and
  methods in `workers.py`. Renaming or removing any of it, or changing a
  default, is a breaking change: ask first.
- Follow matplotlib's name and argument order where it has the same function;
  otherwise follow pyqtgraph.
- New options are keyword-only, with explicit names instead of `**kwargs`,
  unless they are passed on to pyqtgraph unchanged. Never a positional boolean.
- Names are `snake_case`. Only methods that override Qt or pyqtgraph, or that
  mirror an item of pyqtgraph, are `camelCase` (`setData`).
- Every public function and property has a Google-style docstring; the API
  reference is generated from it (`documentation` skill).

## Modern Python

- `X | None`, built-in generics, `type` aliases, `def first[T](...)`,
  `typing.Self`, `Literal`. No `typing.List`, `Optional` or `Union`.
- Accept `Sequence`, `Mapping`, `Iterable` from `collections.abc`; return
  concrete types.
- Not available in 3.12: lazy annotations (quote a forward reference),
  `lazy import`, `frozendict`, template strings, `warnings.deprecated`.
- Records: `@dataclass(frozen=True, slots=True, kw_only=True)`; add `eq=False`
  if it holds arrays. A closed set of names: `enum.StrEnum` or `Literal`.
- Constants are tuples or frozensets, not lists. No new module-level mutable
  state; global options belong in `config.py`.
- `pathlib.Path`, f-strings, `encoding='utf-8'`.

## Errors

- Raise the most specific built-in exception, or the exception of the module.
  The message gives the wrong value and what is allowed.
- Validate what the user passes, in the function that receives it. Trust values
  inside.
- `raise ... from error` when translating; never swallow an exception.

## NumPy, Qt and OpenGL

- Vectorize: no Python loop over data points. Accept any array-like with
  `np.asarray`, and never change the caller's array.
- Import Qt from `pyqtgraph.Qt`, not from PySide6.
- Restore every OpenGL state that `paint` changes.
- Private attributes of pyqtgraph (`_meshdata`) can change in each version. Look
  for a public way first; if there is none, name it in a comment.

## Dependencies

Each one is installed by all users. Standard library and NumPy first; ask before
adding a package. Runtime dependencies get a range, never `==`. Development
tools: `mise exec -- uv add --group dev <package>`. Commit `uv.lock`.
