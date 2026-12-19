"""Check that no résumé line changed or was lost."""

import re
import sys
import unicodedata
from pathlib import Path

from docx import Document

_BULLET_RE = re.compile(r"^[•·▪◦*\-–—]\s")


def _strip_bullet_marks(line: str) -> str:
    stripped = line.strip()
    while True:
        match = _BULLET_RE.match(stripped)
        if match is None:
            break
        stripped = stripped[match.end():].lstrip()
    return stripped


def _normalize_line(line: str) -> str:
    line = _strip_bullet_marks(line)
    line = " ".join(line.split())
    line = line.replace("“", '"').replace("”", '"')
    line = line.replace("‘", "'").replace("’", "'")
    line = line.replace("–", "-").replace("—", "-")
    return unicodedata.normalize("NFC", line)


def missing_lines(resume_text: str, profile_text: str) -> list[str]:
    profile = set()
    for line in profile_text.splitlines():
        norm = _normalize_line(line)
        if norm:
            profile.add(norm)
    missing = []
    for line in resume_text.splitlines():
        norm = _normalize_line(line)
        if not norm:
            continue
        if norm not in profile:
            missing.append(line)
    return missing


def _table_lines(table, lines: list[str]) -> None:
    for row in table.rows:
        for cell in row.cells:
            for paragraph in cell.paragraphs:
                for part in paragraph.text.split("\n"):
                    lines.append(part)
            for nested in cell.tables:
                _table_lines(nested, lines)


def read_docx(path: str | Path) -> str:
    document = Document(path)
    lines: list[str] = []
    for paragraph in document.paragraphs:
        for part in paragraph.text.split("\n"):
            lines.append(part)
    for table in document.tables:
        _table_lines(table, lines)
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else list(argv)
    if len(args) < 2:
        print("usage: check_profile.py PROFILE.docx RESUME.txt", file=sys.stderr)
        return 2
    profile_text = read_docx(args[0])
    resume_text = Path(args[1]).read_text(encoding="utf-8")
    missing = missing_lines(resume_text, profile_text)
    if missing:
        for line in missing:
            print(line)
        return 1
    print("OK: no missing resume lines")
    return 0


if __name__ == "__main__":
    sys.exit(main())
