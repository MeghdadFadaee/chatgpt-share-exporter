# Contributing

Use a virtual environment and follow the [development setup](README.md#development).
The two console scripts are declared in `pyproject.toml`. Keep `python main.py` usable
for Markdown exports without PDF dependencies.

## Testing changes

- Run `ruff format .` before submitting formatting changes.
- Add a regression test that fails before the fix. Keep tests offline.
- For parser changes, reduce the page to a synthetic example with the same structure.
  Include the expected message order, text and visibility.
- For PDF changes, check a generated document as well as running the tests.
  Include both Persian and English when changing text layout.

CI installs the project on Python 3.9 through 3.14 and runs tests from outside the
checkout. This catches missing modules and broken console scripts. The quality job
checks formatting and builds the wheel from the source distribution.

## Reporting problems

Include the Python version, operating system, command with a placeholder URL, and
the error with personal data removed. For PDF issues include the font name and
a short synthetic Markdown example.

Keep real conversation links, saved HTML, account details, cookies, and exports out
of issues, pull requests, fixtures, and CI logs. A public share URL can grant access
to the conversation.
