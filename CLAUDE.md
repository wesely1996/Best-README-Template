# Project notes for Claude

Replace the first line and this paragraph with a one-line description of the project once it exists.
The README layout to fill in is `BLANK_README.md`; `README.md` is the filled-in example.

## Git workflow (always follow)

- `main` is the default branch. Never commit, push or force-push to `main` directly.
- **All changes go on a feature branch and are merged into `main` through a pull request.**
  Branch names: `feat/*`, `fix/*`, `chore/*`, `docs/*`.
- PRs are **squash-merged** and their branch is **deleted** after merging. Claude may merge its own PRs
  this way once CI is green.
- Start every follow-up from the latest `main`; a reused branch name is recreated from `main`, never
  stacked on the squashed history.
- Commit messages follow Conventional Commits: `feat(scope): …`, `fix(scope): …`, `docs: …`, `chore: …`.
- `.githooks/pre-push` blocks pushes to `main`; enable it once per clone with
  `git config core.hooksPath .githooks`. Don't bypass it.
- Fill in `.github/pull_request_template.md` when opening a PR.

## Docs

- **Keep the docs in step with the code in the same PR**: a new or changed feature, command or setting
  updates the README (and any page under `docs/`) that describes it.
- Each docs page stays under 400 lines; links between pages use `[text](page.md#heading)` and must point
  at an existing file and heading. `python3 tools/check_docs.py` checks both and runs in CI.

## Before pushing

- `python3 tools/check_docs.py`
- Add the project's own lint, typecheck and test commands here once they exist, and to `.github/workflows/ci.yml`.
