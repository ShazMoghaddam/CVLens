# Changelog

All notable changes to CVLens are listed here.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses [Semantic Versioning](https://semver.org/).

## [1.0.0] - 2026-12-08

First tagged release. CVLens is now an installable package with a command-line tool, tests and CI.

### Added
- `cvlens` command: analyse one or more CVs, with `--json` output, `--version`, clear errors on stderr and exit code `1` if any file fails. Also runs as `python -m cvlens`.
- Python API: `analyse_cv()`, `analyse_text()` and a `CVReport` with `to_dict()`.
- Plain-text (`.txt`) CVs, and text inside Word tables.
- New checks: missing email, numbers in experience bullets, and action verbs counted per bullet.
- Severity (high, medium, low) and a stable `code` on every feedback item, sorted most severe first.
- Projects and Certifications sections, and many more heading variants.
- Larger skill list, spelling variants merged (for example "Data Visualization" and "Data Visualisation").
- Works without the spaCy model, falling back to a basic tokenizer with a warning.
- 10 MB file size limit and friendly errors for unsupported, corrupt or missing files.
- pytest suite (33 tests) that builds its own sample PDFs and DOCX files, and two sample CVs in `examples/`.
- GitHub Actions `Check` workflow: ruff, tests on Python 3.10 to 3.13, and a `pip-audit` scan.
- Dependabot for pip and GitHub Actions.
- README banner, social preview, CHANGELOG, SECURITY and CONTRIBUTING.

### Fixed
- **DOCX files always crashed.** `Document` was imported from `xml.dom.minidom` instead of `python-docx`.
- **Scanned PDF pages crashed the parser.** Pages with no text layer returned `None`.
- **Multi-word skills were never found.** Matching compared single words, so "machine learning" and "problem solving" were missed. Skills are also no longer listed more than once.
- **Body text was mistaken for headings.** Any line containing "experience" or "skills" started a new section. A repeated heading also wiped out the first section's text.
- **Action verbs matched inside other words**, so "called" counted as "led". Verbs are now checked as the first word of each bullet, using spaCy lemmas.
- **Only `-` counted as a bullet.** `•`, `*`, `▪`, numbered lists and others are now recognised.
- **Length was measured in characters**, not words.
- **The app couldn't be run as documented.** It needed to be started from inside `src/` and read a hardcoded sample file that wasn't in the repo.

### Changed
- Code moved into an installable package under `src/cvlens/`, with `pyproject.toml`.
- spaCy loads once, on first use, with only the parts CVLens needs.
- `requirements.txt` lists only direct dependencies with safe minimum versions, instead of 44 pinned packages, several of them old versions with known security advisories.
- README rewritten: install, CLI options, Python API, JSON format, how each check works and known limits.
- Licence line in standard form.

### Security
- Removed pins on `pillow`, `urllib3`, `requests`, `setuptools`, `cryptography`, `lxml`, `idna` and `certifi` versions with published advisories. These are now resolved by pip to current releases and checked by `pip-audit` in CI.

## [0.1.0] - 2026-01-19

### Added
- First version (not tagged): PDF and DOCX parsing, section detection, keyword skill extraction, quality checks and console feedback.

[1.0.0]: https://github.com/ShazMoghaddam/cvlens/releases/tag/v1.0.0
