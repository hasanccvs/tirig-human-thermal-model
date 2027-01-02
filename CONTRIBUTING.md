# Contributing to TIRIG

Questions, corrections and measurements are welcome as
[issues](https://github.com/hasanccvs/tirig-human-thermal-model/issues). Code and documents come in
through pull requests. Code, comments and commit messages are in English.

## Set up

You need Python 3.11 or newer.

```
git clone https://github.com/hasanccvs/tirig-human-thermal-model.git
cd tirig-human-thermal-model
python -m venv .venv
.venv\Scripts\python -m pip install -e ".[ui,test]"
```

On Linux and macOS the interpreter is `.venv/bin/python`. The interface is drawn with Segoe UI or
Inter; install Inter (`fonts-inter` on Ubuntu) where Segoe UI is missing, or long texts may be cut.

## Test

```
.venv\Scripts\python -m pytest
.venv\Scripts\python -m pytest --cov
```

The second command also measures how much of `src/tirig/core` the tests cover; below 90% it fails.
In Git Bash on Windows, `sh run_tests.sh` runs the test files at the same time and is much faster.
On a machine without a display, set `QT_QPA_PLATFORM=offscreen`.

GitHub runs all tests on Ubuntu and Windows with Python 3.11 and 3.13. A change is ready when they pass.

- Every change in behaviour needs a test.
- Do not loosen a tolerance or change a coefficient to make a test pass. Report the deviation instead.

## Branches

- Do not commit to `main`. Start a branch from it and give it a short name that says what it does.
- Keep one subject per commit and say why in the message.
- Open a pull request into `main`.

## Rules for the model

These keep the results trustworthy, so they apply to every change.

1. **Every coefficient names its source.** Add it in `src/tirig/core/parameters.py` with unit, source
   and confidence, and to both [`docs/MODEL.md`](docs/MODEL.md) and [`docs/MODEL.en.md`](docs/MODEL.en.md). A value
   without a source is marked as an assumption (`Confidence.ASSUMED`). Do not invent numbers.
2. **Tuning data and validation data are separate.** An experiment that was used to choose or adjust
   something cannot be called validation of it. Say which of the two it is.
3. **Report poor results too**, in the same place as the good ones.
4. **A comparison with another model is not validation.**
5. **No copied code.** TIRIG does not contain code from other thermal models.
6. **No copyrighted papers.** Only cited numbers belong in the repository, never the PDF.

## Structure

- `src/tirig/core` must not import anything from the interface and must run on its own.
- Text shown to the user belongs in `src/tirig/i18n/en.json` and `tr.json`, never in the code.
- Ask in an issue before adding a dependency.

By contributing you agree that your work is published under the [MIT licence](LICENSE).
