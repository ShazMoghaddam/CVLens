<p align="center">
  <img src="assets/banner.jpg" alt="CVLens: see your CV the way a recruiter does. A CV under a magnifying glass next to a terminal showing CVLens feedback, on a charcoal and teal background" width="100%">
</p>

<p align="center">
  <a href="https://github.com/ShazMoghaddam/cvlens/actions/workflows/check.yml"><img src="https://github.com/ShazMoghaddam/cvlens/actions/workflows/check.yml/badge.svg" alt="Check"></a>
  <img src="https://img.shields.io/badge/python-3.10%2B-1C1F1F?logo=python&logoColor=white" alt="Python 3.10 or newer">
  <img src="https://img.shields.io/badge/NLP-spaCy-0E6E66" alt="NLP with spaCy">
  <a href="LICENSE"><img src="https://img.shields.io/badge/licence-MIT-555" alt="MIT licence"></a>
</p>

**CVLens** reads a CV the way a recruiter or screening tool would. Point it at a PDF, Word or text file, and it finds the sections, picks out the skills with spaCy, runs a set of quality checks and tells you what to fix, most important first.

It runs from the command line or as a Python library, and it can return JSON, so it's ready to sit behind a web app or API.

```text
$ cvlens examples/sample_cv_weak.pdf
CVLens report: sample_cv_weak.pdf
Words: 31
Sections found: summary, experience, education

Skills
  Technical  -
  Tools      -
  Soft       -

Feedback (7)
  [HIGH] No Skills section found
         Add a Skills section so recruiters and screening tools can spot your strengths quickly.
  [HIGH] No email address found
         Add a professional email address near your name.
  [MED ] Summary section is very short
         Expand your summary to cover your focus, key strengths and the role you want.
  [MED ] Education section is very short
         Add your institution, qualification and dates to the Education section.
  [MED ] CV is short (31 words)
         Add more detail on your experience and achievements; aim for one to two pages.
  [MED ] Experience section has no bullet points
         Use bullet points in your Experience section so it is easy to scan.
  [LOW ] No technical skills recognised
         Mention the technical skills the roles you're applying for expect.
```

## Features

- **Reads PDF, DOCX and TXT.** Text in Word tables is included, and scanned (image-only) PDF pages are skipped instead of crashing.
- **Finds sections by their headings.** Summary, Skills, Experience, Education, Projects and Certifications, with common variants such as "Work History" or "Personal Statement". A sentence that merely mentions "experience" is not mistaken for a heading.
- **Extracts skills with spaCy.** A PhraseMatcher finds multi-word skills like "Machine Learning" or "Power BI" in any letter case, merges spelling variants and groups them as technical, tools or soft skills.
- **Checks quality.** Missing or thin sections, no email, overall length, bullet points, bullets that start with a strong action verb, and whether results are backed by numbers.
- **Gives clear advice.** Every issue has a severity (high, medium, low) and a plain-English suggestion.
- **Fits into other tools.** Use it from the command line, from Python, or as JSON.

## Installation

You need Python 3.10 or newer.

```bash
git clone https://github.com/ShazMoghaddam/cvlens.git
cd cvlens
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt -e .
```

`requirements.txt` also installs spaCy's small English model, `en_core_web_sm`. It's optional: without it, CVLens prints a warning and uses a basic tokenizer instead. Everything still works, but the action-verb check only recognises the verb forms listed in the code, rather than any form of them (for example "leading" as well as "led").

## Usage

### Command line

```bash
cvlens my_cv.pdf                    # readable report
cvlens my_cv.docx --json            # JSON for one file
cvlens cv_one.pdf cv_two.docx       # several files in one go
python -m cvlens my_cv.pdf          # same thing, without the script on your PATH
cvlens --help
```

| Option | What it does |
| --- | --- |
| `FILE ...` | One or more CVs. Supported: `.pdf`, `.docx`, `.txt` (case doesn't matter). |
| `--json` | Print JSON. One file gives one object; several files give a list. |
| `--version` | Print the version and exit. |

**Exit codes:** `0` when every file was analysed, `1` if any file couldn't be read. Errors go to stderr, so `--json` output on stdout stays valid. One bad file doesn't stop the others.

Two sample CVs are in [`examples/`](examples) to try it on.

### Python

```python
from cvlens import analyse_cv, analyse_text

report = analyse_cv("my_cv.pdf")
print(report.skills["technical"])
for item in report.feedback:
    print(item["severity"], item["message"], "->", item["advice"])

report.to_dict()  # plain dict, ready for json.dumps
analyse_text("Skills\nPython, SQL")  # text you've already extracted
```

Errors you may want to catch: `FileNotFoundError`, and `cvlens.CVLensError` with its subclasses `UnsupportedFormatError`, `FileTooLargeError` and `ExtractionError` (corrupt or unreadable file).

### JSON output

```json
{
  "file": "sample_cv_strong.pdf",
  "word_count": 319,
  "sections": ["summary", "skills", "experience", "education", "projects", "certifications"],
  "skills": {
    "technical": ["ETL", "FastAPI", "Machine Learning", "Pandas", "Python", "..."],
    "tools": ["AWS", "Docker", "Excel", "Git", "Tableau"],
    "soft": ["Communication", "Presentation", "Problem Solving", "Stakeholder Management"]
  },
  "feedback": []
}
```

Each `feedback` item has `code`, `severity`, `message` and `advice`. The `code` values are stable, so build on those rather than on the wording.

## How the checks work

| Code | Severity | Flagged when |
| --- | --- | --- |
| `missing_<section>` | high | No Summary, Skills, Experience or Education heading is found |
| `weak_<section>` | medium | One of those sections has fewer than 8 words |
| `no_email` | high | No email address anywhere in the CV |
| `too_short` / `too_long` | medium | Under 300 or over 1,100 words (roughly one to two pages) |
| `no_bullets` | medium | The Experience section has no bullet points (`-`, `•`, `*`, `▪`, numbered and others) |
| `few_action_verbs` | medium | Fewer than 3 experience bullets start with a strong action verb such as built, led or improved |
| `no_metrics` | low | No experience bullet contains a number |
| `no_technical_skills` | low | No technical skill from the built-in list is found |

The thresholds, headings, action verbs and skill lists are constants at the top of each module in [`src/cvlens`](src/cvlens), so they're easy to read and adjust.

**Limits worth knowing:**
- Section detection relies on headings. A CV with no headings, or a two-column PDF whose columns come out interleaved, will report sections as missing.
- Scanned CVs with no text layer can't be read; CVLens doesn't do OCR.
- Skills are matched against a fixed list aimed at data and software roles. Anything not on the list isn't reported.
- Files over 10 MB are refused, to guard against oversized or malicious files.

CVLens is a helper for improving a CV, not a hiring tool. Please don't use it as the sole basis for decisions about candidates.

## Project structure

```text
cvlens/
├── src/cvlens/
│   ├── cli.py                 # command-line interface
│   ├── analyser.py            # runs the pipeline, builds the report
│   ├── parser.py              # PDF, DOCX and TXT text extraction
│   ├── section_detector.py    # splits text into sections by heading
│   ├── skills_extractor.py    # spaCy PhraseMatcher skill extraction
│   ├── quality_checks.py      # rule-based checks
│   ├── feedback_generator.py  # turns issues into advice
│   └── nlp.py                 # loads the spaCy pipeline once
├── tests/                     # pytest suite (builds its own sample CVs)
├── examples/                  # sample CVs to try
└── assets/                    # banner and social preview
```

## Development

```bash
pip install -r requirements.txt -e ".[dev]"
pytest                      # tests
ruff check . && ruff format --check .
```

CI runs lint, the tests on Python 3.10 to 3.13 and a `pip-audit` dependency scan on every push and pull request. Dependabot keeps dependencies and Actions up to date.

## Roadmap

- Web frontend on top of the JSON output
- An overall score
- Role-specific skill lists (data, software, marketing and so on)
- Export reports as PDF or Markdown

## Licence

[MIT](LICENSE).

## Contributing and security

Issues and pull requests are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md) and [SECURITY.md](SECURITY.md), and the [CHANGELOG](CHANGELOG.md) for what's changed.

---

Created by **Shaz Moghaddam** · London
<br>
[Website](https://shazmoghaddam.github.io/) · [LinkedIn](https://www.linkedin.com/in/shazmoghaddam/)
