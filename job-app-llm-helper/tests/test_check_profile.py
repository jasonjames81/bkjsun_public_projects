import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent / "one_chat"))

from check_profile import missing_lines, read_docx  # noqa: E402

CHECK = Path(__file__).resolve().parent / "one_chat" / "check_profile.py"

RESUME = "Dana Example\nProgram Manager, Example Trust, 2019-2023\n• Ran a $240,000 budget"


def test_same_text_passes_despite_bullets_spacing_and_quotes():
    assert missing_lines(RESUME, RESUME.replace("• ", "-  ")) == []
    assert missing_lines("Led the \"Open Door\" team", "Led the “Open Door” team") == []


@pytest.mark.parametrize("old,new", [
    ("2023", "2024"), ("$240,000", "$250,000"),
    ("Program Manager", "Senior Program Manager"), ("Dana", "Dan")])
def test_one_changed_fact_is_reported(old, new):
    assert len(missing_lines(RESUME, RESUME.replace(old, new))) == 1


def test_resume_line_in_word_table_cell_is_found(tmp_path):
    from docx import Document

    lines = RESUME.splitlines()
    path = tmp_path / "resume_table.docx"
    doc = Document()
    table = doc.add_table(rows=len(lines), cols=1)
    for index, line in enumerate(lines):
        table.cell(index, 0).paragraphs[0].text = line
    doc.save(path)
    text = read_docx(path)
    assert "• Ran a $240,000 budget" in text
    assert missing_lines(RESUME, text) == []


def _write_docx(path, lines):
    from docx import Document

    doc = Document()
    for line in lines:
        doc.add_paragraph(line)
    doc.save(path)


def test_command_exit_codes(tmp_path):
    lines = RESUME.splitlines()
    profile_missing = tmp_path / "profile_missing.docx"
    _write_docx(profile_missing, lines[:2])
    resume = tmp_path / "resume.txt"
    resume.write_text(RESUME, encoding="utf-8")
    result = subprocess.run(
        [sys.executable, str(CHECK), str(profile_missing), str(resume)],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 1
    assert "Ran a $240,000 budget" in result.stdout

    profile_ok = tmp_path / "profile_ok.docx"
    _write_docx(profile_ok, lines)
    result = subprocess.run(
        [sys.executable, str(CHECK), str(profile_ok), str(resume)],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0
    assert "OK" in result.stdout
