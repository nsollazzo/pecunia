# Contributing to pecunia

Thanks for your interest! This project is built on the modern Astral
toolchain — `uv`, `ruff`, `ty` — with strict type checking and Hypothesis
property tests on every formula.

## Local setup

```bash
git clone https://github.com/nsollazzo/pecunia.git
cd pecunia
uv sync                # creates .venv and installs runtime + dev deps
uv run pre-commit install
uv run pre-commit install --hook-type commit-msg   # enables commit-message linting
```

## Run the full check suite

```bash
uv run pre-commit run --all-files     # everything we run in CI
uv run pytest --cov=pecunia           # tests + coverage
```

CI enforces:
- `ruff check`, `ruff format --check`
- `ty check`, `pyright --strict`
- pytest with **95% overall coverage** and **100% on `src/pecunia/formulas/`**
- `pre-commit` (detect-secrets, large-file guard, commitizen, etc.)
- CodeQL static analysis

## Adding a new formula

1. **Pure function** in `src/pecunia/formulas/<category>.py`. Take and
   return `decimal.Decimal`. No IO, no global state, no `Any`. Export via
   `__all__`.
2. **Cyclopts command** in `src/pecunia/cli.py`. Thin wrapper that calls
   the formula and forwards to `render_result(...)` with the full input
   dict for round-tripping.
3. **Tests** in `tests/formulas/test_<category>.py`:
   - At least one textbook example (CFA-style worked problem).
   - At least one Hypothesis property test that captures a real invariant.
4. Update `AGENTS.md` if you add a new sub-app or change the output schema.

## Commit messages

We use [Conventional Commits](https://www.conventionalcommits.org/). The
`commitizen` pre-commit hook validates each message:

```
feat(valuation): add EV/EBITDA
fix(cli): clamp negative discount rate
docs: clarify exit codes in AGENTS.md
test(formulas): tighten DCF property test
chore(deps): bump ruff
```

## Pull requests

- Branch off `main`.
- Keep changes focused. One feature or fix per PR.
- Make sure `uv run pre-commit run --all-files` passes locally.
- CI must be green before review.
