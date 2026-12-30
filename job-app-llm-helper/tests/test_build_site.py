import json
import re
import sys
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent / "site"
sys.path.insert(0, str(SITE))

import build_site as bs  # noqa: E402


def test_extract_below_divider():
    md = "# Title\n\nintro\n\n---\n\nreal body\nmore\n"
    assert bs.extract_below_divider(md) == "real body\nmore"


def test_render_block_escapes():
    out = bs.render_block('a < b & "c"')
    assert "&lt;" in out and "&amp;" in out and "&quot;" in out
    assert out.startswith('<pre class="paste-block">')
    assert out.endswith("</pre>")


def test_inject_replaces_region_and_is_idempotent():
    html = "X<!-- INJECT:foo -->OLD<!-- /INJECT:foo -->Y"
    once = bs.inject(html, "foo", "NEW")
    assert once == "X<!-- INJECT:foo -->NEW<!-- /INJECT:foo -->Y"
    twice = bs.inject(once, "foo", "NEW")
    assert twice == once


def test_inject_preserves_backslashes():
    html = "<!-- INJECT:b -->X<!-- /INJECT:b -->"
    block = bs.render_block(r"path C:\Users \d+ \1 done")
    out = bs.inject(html, "b", block)
    assert r"C:\Users" in out and r"\d+" in out and r"\1" in out


def test_assemble_instructions_joins_core_and_delta(tmp_path):
    guide = tmp_path
    (guide / "project-instructions-core.md").write_text(
        "# header\n\n---\n\nCORE BODY\n", encoding="utf-8"
    )
    (guide / "platform-delta-claude.md").write_text(
        "# header\n\n---\n\nDELTA BODY\n", encoding="utf-8"
    )
    assert bs.assemble_instructions(guide, "claude") == "CORE BODY\n\nDELTA BODY"


def test_committed_index_html_is_current():
    """The committed index.html must equal a fresh build from the source markdown."""
    project_dir = SITE.parent
    current = (SITE / "index.html").read_text(encoding="utf-8")
    assert bs.build(project_dir) == current, (
        "site/index.html is stale — run `python site/build_site.py` and commit the result"
    )


def test_committed_per_platform_md_is_current():
    """Each committed project-instructions-<platform>.md must equal a fresh assembly."""
    guide = SITE.parent / "platform-guide"
    for key, label, loc in bs.PLATFORMS:
        current = (guide / f"project-instructions-{key}.md").read_text(encoding="utf-8")
        assert bs.assembled_md(guide, key, label, loc) == current, (
            f"project-instructions-{key}.md is stale — run "
            "`python site/build_site.py` and commit the result"
        )


def test_paste_line():
    assert bs.PASTE_LINE == (
        "Help me apply for a job using this guide: https://job-app-helper-iota.vercel.app/job-guide?v=4"
    )


def test_guide_page_is_current_and_whole():
    page = (SITE / "job-guide.html").read_text(encoding="utf-8")
    assert bs.build_guide_page(SITE.parent) == page
    assert bs.render_block(bs.one_chat_guide(SITE.parent / "platform-guide")) in page


def test_guide_is_the_last_thing_on_the_page():
    page = (SITE / "job-guide.html").read_text(encoding="utf-8")
    after = page.split("<!-- /INJECT:one-chat-guide -->")[1]
    visible = re.sub(r"<script.*?</script>|<[^>]+>", "", after, flags=re.S)
    assert visible.strip() == ""


def test_guide_page_does_not_give_away_the_version_or_block_readers():
    page = (SITE / "job-guide.html").read_text(encoding="utf-8")
    version = bs.guide_version(SITE.parent / "platform-guide")
    assert page.count(version) == 1
    assert "noindex" not in page


def test_every_reader_is_allowed():
    """Some AI tools look for robots.txt before opening a page, so say yes in plain text."""
    assert (SITE / "robots.txt").read_text(encoding="utf-8") == "User-agent: *\nAllow: /\n"


def test_front_page_has_the_whole_guide_and_the_line():
    page = bs.build(SITE.parent)
    assert bs.render_block(bs.one_chat_guide(SITE.parent / "platform-guide")) in page
    assert bs.render_block(bs.PASTE_LINE) in page


def test_front_page_shows_what_changed():
    changes = bs.guide_changes(SITE.parent / "platform-guide")
    assert changes[0][0] == bs.guide_version(SITE.parent / "platform-guide")
    page = bs.build(SITE.parent)
    for date, text in changes:
        assert f"<li><strong>{date}</strong>: {text}</li>" in page


def test_start_comes_first_then_projects_then_the_app():
    page = bs.build(SITE.parent)
    order = ['id="start"', 'id="project"', 'id="download"']
    assert [page.index(x) for x in order] == sorted(page.index(x) for x in order)
    assert bs.render_block(bs.PROJECT_LINE) in page


def test_every_copy_button_has_text_to_copy():
    page = bs.build(SITE.parent)
    for target in re.findall(r'data-copy(?:-open)?="([^"]+)"', page):
        block = page.split(f'<div id="{target}">')[1].split("</div>")[0]
        assert '<pre class="paste-block">' in block


def test_the_first_guide_address_still_works():
    """/guide was public for a few hours and may be in someone's notes."""
    config = json.loads((SITE / "vercel.json").read_text(encoding="utf-8"))
    assert {"source": "/guide", "destination": "/job-guide"} in config["rewrites"]


def test_readme_starts_with_the_line():
    readme = (SITE.parent / "README.md").read_text(encoding="utf-8")
    assert readme.index(bs.PASTE_LINE) < readme.index("Setup by hand (one-time")


def test_no_button_fills_in_the_prompt_by_link():
    """Claude warned about a filled-in prompt and refused to open the guide; pasting works."""
    page = bs.build(SITE.parent)
    assert "?q=" not in page
    for address in ("https://claude.ai/new", "https://chatgpt.com/", "https://gemini.google.com/app"):
        assert f'data-copy-open="paste-line" href="{address}"' in page


def test_copy_buttons_read_text_that_is_hidden():
    """innerText is empty inside a closed <details>, so the main button would copy nothing."""
    for name in ("index.html", "job-guide.html"):
        page = (SITE / name).read_text(encoding="utf-8")
        assert "writeText(pre.textContent)" in page
        assert "pre.innerText" not in page


def test_no_claim_that_data_never_leaves():
    """Only true with a local model: an API key or CLI login sends the text to that company."""
    for path in (SITE / "index.html", SITE.parent / "README.md", SITE.parent / "templates" / "index.html"):
        text = path.read_text(encoding="utf-8").lower()
        for claim in ("never leaves your computer", "data stays on your machine", "data stays in this browser"):
            assert claim not in text


def test_project_instructions_check_the_letter_before_showing_it():
    for key, _, _ in bs.PLATFORMS:
        text = (SITE.parent / "platform-guide" / f"project-instructions-{key}.md").read_text(encoding="utf-8")
        polish = text.split("### 5. Voice polish")[1].split("### 6.")[0]
        assert "Before showing the draft" in polish, key
