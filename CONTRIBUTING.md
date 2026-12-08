# Contributing

Thanks for taking an interest. Issues and pull requests are welcome, especially:

- skills, headings or action verbs that CVLens misses
- new quality checks with clear, useful advice
- support for more CV layouts

## Reporting a bug

Open an issue with the command you ran, what you expected and what happened. If a CV is involved, please share a **made-up** CV that shows the problem, or the relevant text with personal details removed. Never attach a real person's CV.

## Making a change

1. Fork the repo and create a branch from `main`.
2. Set up:
   ```bash
   python3 -m venv .venv && source .venv/bin/activate
   pip install -r requirements.txt -e ".[dev]"
   ```
3. Make your change:
   - **A skill:** add it to `SKILL_TAXONOMY` in `src/cvlens/skills_extractor.py`, spelt the way it should be displayed.
   - **A heading:** add it to `SECTION_HEADERS` in `src/cvlens/section_detector.py`, in lower case.
   - **A check:** add it to `analyse_quality()` in `src/cvlens/quality_checks.py` with a new `code`, add matching advice to `ADVICE` in `feedback_generator.py`, and a row to the checks table in the README.
4. Add or update tests in `tests/`, then run:
   ```bash
   pytest
   ruff check . && ruff format --check .
   ```
5. Add a line under a new `Unreleased` heading in [CHANGELOG.md](CHANGELOG.md).
6. Open a pull request that explains what changed and why.

## Style

- Keep feedback in plain English, short and actionable.
- Keep test CVs fictional: no real people, emails or employers.
- Match the existing code style, and comment anything that isn't obvious.

By contributing, you agree your work is released under the [MIT licence](LICENSE).
