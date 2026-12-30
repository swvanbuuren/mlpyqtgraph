---
name: documentation
description: Write, update, fix or check the published documentation (docs/, mkdocs.yml navigation, README.md) and the docstrings of the public API. Use for any change to these, when a code change makes a page outdated, and when asked whether the documentation is correct or renders properly.
---

# Documentation

A page is finished when it agrees with the code, says what the reader needs in
as few words as possible, and the rendered page has been looked at. A successful
build alone proves none of these.

Zensical builds the site from `mkdocs.yml`. The reader is a Python user who
knows matplotlib and NumPy, but not Qt.

## Write

- Put each fact on one page and link to it. A new page needs an entry in `nav`
  in `mkdocs.yml`.
- The API reference comes from the docstrings: correct those, not the page.
  Google style, with the unit, default and allowed values of each argument.
- After a change of the API, search `docs/`, `README.md` and `examples/` for the
  old name or behavior.
- Code on a page is a snippet of a file in `examples/`, so it can be run:
  `--8<-- "examples/minimal.py:4"` starts at line 4. If you add or remove lines
  at the top of an example, correct that number.
- Sober, direct American English in the present tense: "Set `xlim` to limit the
  axis". No marketing. State known limitations.
- A list needs a blank line before it. Links to files in the repository are full
  GitHub URLs; links to pages are relative to the Markdown file.

## Check

```sh
mise exec -- uv run --no-sync python \
  .claude/skills/documentation/scripts/check_docs.py --out <scratch> docs/index.md
```

The script builds the site, reports build problems, pages missing in the
navigation and Markdown left in the rendered text, and saves a screenshot of
each named page with Firefox. Open every screenshot with the Read tool: look for
missing code, broken lists and tables, and links without text.

Then compare each name, default and command on the page with the code, and run
changed snippets. An image of a plot can only be made on the user's screen; ask
for it.

Report what you checked, and what you could not.
