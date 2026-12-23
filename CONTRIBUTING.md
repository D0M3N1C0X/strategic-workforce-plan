# Contributing

Corrections are welcome, above all from people who do this work: a wrong figure, a rule read wrongly, a step that
would not survive a real HR team. One person maintains this repository, so expect an answer within a week.

## The quickest ways to help

- **Something looks wrong:** [open an issue](https://github.com/D0M3N1C0X/strategic-workforce-plan/issues/new/choose) with the
  page or file, what you expected and where that comes from.
- **You would do it differently:** open an issue too. A disagreement about method is worth more than a typo.
- **A security problem:** report it privately, as [SECURITY.md](SECURITY.md) explains.

## Set up

You need Python 3.12 or later and Node 20 or later.

```bash
git clone https://github.com/D0M3N1C0X/strategic-workforce-plan.git
cd strategic-workforce-plan
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements-dev.txt
python src/run_all.py           # rebuild every output from the source files
python src/deterministic.py --check deliverables/strategic_workforce_plan.xlsx
pytest -q                       # the test suite
node tests/js/check_engine.mjs  # the report's scenarios
node tests/js/check_plan.mjs    # the workforce plan tool
npm ci && npx playwright install chromium && npm run test:e2e
ruff check .                    # style
```

These are the commands CI runs. If they pass and `git status` shows only the files you meant to change, CI will
pass too.

## What a change has to respect

- **Forecasts are scored on months they did not see.** A new rule joins the backtest before it joins the plan.
- **An assumption is called an assumption**, never credited to the source it was scaled from.
- **Outputs are generated.** Change the code or the data, rebuild, and commit the result in the same pull request.
- **A figure quoted in prose must be the one the code gives.** When a published number moves, say so in
  [CHANGELOG.md](CHANGELOG.md).
- **No real personal data**, in files, issues or screenshots.

## Pull requests

Keep each one to a single change and say what you checked. For anything larger than a fix, open an issue first, so
you do not spend an evening on something that will not be merged.

By contributing you agree that your work is published under this repository's [licence](LICENSE).
