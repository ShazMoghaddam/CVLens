import json
import subprocess
import sys
from pathlib import Path

import pytest

from cvlens import __version__, analyse_cv
from cvlens.cli import main


def test_analyse_cv_returns_report(good_pdf: Path) -> None:
    report = analyse_cv(good_pdf)
    assert report.file == "cv.pdf"
    assert report.word_count > 300
    assert "experience" in report.sections
    assert "Python" in report.skills["technical"]
    assert report.feedback == []


def test_text_output(good_docx: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert main([str(good_docx)]) == 0
    out = capsys.readouterr().out
    assert "CVLens report: cv.docx" in out
    assert "No issues found" in out


def test_json_output_for_one_file(good_txt: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert main([str(good_txt), "--json"]) == 0
    data = json.loads(capsys.readouterr().out)
    assert data["file"] == "cv.txt"
    assert set(data["skills"]) == {"technical", "tools", "soft"}


def test_json_output_for_several_files(good_txt: Path, good_pdf: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert main([str(good_txt), str(good_pdf), "--json"]) == 0
    assert [r["file"] for r in json.loads(capsys.readouterr().out)] == ["cv.txt", "cv.pdf"]


def test_errors_go_to_stderr_with_exit_code_1(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert main([str(tmp_path / "missing.pdf")]) == 1
    captured = capsys.readouterr()
    assert captured.out == ""
    assert "File not found" in captured.err


def test_one_bad_file_does_not_stop_the_others(
    good_txt: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert main([str(good_txt), str(tmp_path / "missing.pdf")]) == 1
    assert "CVLens report: cv.txt" in capsys.readouterr().out


def test_version_flag(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit):
        main(["--version"])
    assert __version__ in capsys.readouterr().out


def test_python_dash_m_entry_point(good_txt: Path) -> None:
    result = subprocess.run(
        [sys.executable, "-m", "cvlens", str(good_txt)], capture_output=True, text=True, check=False
    )
    assert result.returncode == 0
    assert "CVLens report" in result.stdout
