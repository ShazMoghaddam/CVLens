"""Shared fixtures: builds sample CVs as PDF, DOCX and TXT at test time."""

from __future__ import annotations

from pathlib import Path

import docx
import pytest
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

GOOD_CV = """Alex Taylor
alex.taylor@example.com | London

Professional Summary
Data scientist with four years of experience building machine learning models and
dashboards that help product teams make faster, better decisions. Comfortable owning work from
the first question to the final presentation, and explaining results clearly to any audience.

Skills
Python, SQL, Pandas, scikit-learn, Machine Learning, Git, Docker, AWS, Tableau
Communication, Stakeholder Management, Problem Solving

Work Experience
Data Scientist, Acme Analytics (2022 to present)
- Built a churn model in Python that cut customer churn by 12% in six months
- Led a team of three analysts delivering weekly insight reports to directors
- Designed an automated ETL pipeline that saved 10 hours of manual work a week
- Improved dashboard load times by 60% by rewriting slow SQL queries
Junior Analyst, Northwind Retail (2020 to 2022)
- Analysed sales data across 40 stores to find under-performing product lines
- Created Tableau dashboards used daily by 25 regional managers
- Automated monthly stock reports in Excel and Python, reducing errors and freeing two days a month
- Trained five new starters on SQL basics and the team's reporting tools

Education
MSc Data Science, University of London, 2020
BSc Mathematics, University of Leeds, 2019

Projects
- Developed an open-source CV analyser with spaCy and pdfplumber that parses PDF and DOCX
  files, detects sections and gives feedback, now used by over 200 job seekers
- Built a London house price forecasting app with scikit-learn and FastAPI, deployed on AWS
  with Docker and monitored through a Tableau dashboard refreshed every morning
- Designed an interactive dashboard of UK energy prices covering ten years of monthly data,
  with clear charts, written findings and a short methods note for non-technical readers
- Created a teaching notebook series on statistics for new analysts, covering sampling,
  hypothesis tests, regression and common mistakes, with worked examples and exercises

Certifications
AWS Certified Cloud Practitioner, 2023
Google Data Analytics Professional Certificate, 2021
"""


def write_pdf(path: Path, text: str, blank_first_page: bool = False) -> Path:
    pdf = canvas.Canvas(str(path), pagesize=A4)
    if blank_first_page:
        pdf.showPage()  # an empty page has no text layer, like a scanned image
    y = 800
    for line in text.splitlines():
        if y < 40:
            pdf.showPage()
            y = 800
        pdf.drawString(40, y, line)
        y -= 14
    pdf.save()
    return path


def write_docx(path: Path, text: str, table_rows: list[str] | None = None) -> Path:
    document = docx.Document()
    for line in text.splitlines():
        document.add_paragraph(line)
    if table_rows:
        table = document.add_table(rows=len(table_rows), cols=1)
        for row, value in zip(table.rows, table_rows, strict=True):
            row.cells[0].text = value
    document.save(str(path))
    return path


@pytest.fixture
def good_text() -> str:
    return GOOD_CV


@pytest.fixture
def good_pdf(tmp_path: Path) -> Path:
    return write_pdf(tmp_path / "cv.pdf", GOOD_CV)


@pytest.fixture
def good_docx(tmp_path: Path) -> Path:
    return write_docx(tmp_path / "cv.docx", GOOD_CV)


@pytest.fixture
def good_txt(tmp_path: Path) -> Path:
    path = tmp_path / "cv.txt"
    path.write_text(GOOD_CV, encoding="utf-8")
    return path
