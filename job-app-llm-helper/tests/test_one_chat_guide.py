"""Checks on the one-chat guide: the text an AI reads when someone pastes the one line."""

import re
import sys
from pathlib import Path

import pytest

PROJECT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT / "site"))

import build_site as bs  # noqa: E402

VERSION_LINE = re.compile(r"^END OF GUIDE \(version (\d{4}-\d{2}-\d{2}(?:\.\d+)?)\)$")
GUIDE_DIR = PROJECT / "platform-guide"


@pytest.fixture(scope="module")
def guide():
    return bs.extract_below_divider((GUIDE_DIR / "one-chat-guide.md").read_text(encoding="utf-8"))


def _version(guide):
    match = VERSION_LINE.match(guide.splitlines()[-1])
    assert match, "the last line must be 'END OF GUIDE (version YYYY-MM-DD)', plus .2, .3 for same-day changes"
    return match.group(1)


def test_short_enough_to_be_read_whole(guide):
    assert len(guide) <= 12_000


def test_version_is_only_in_the_last_line(guide):
    assert guide.count(_version(guide)) == 1


def test_newest_change_matches_version(guide):
    changes = (GUIDE_DIR / "one-chat-changes.md").read_text(encoding="utf-8")
    first = next(line for line in changes.splitlines() if line.startswith("- "))
    assert first.startswith(f"- {_version(guide)}: ")


@pytest.mark.parametrize(
    "phrase",
    [
        "project instructions",
        "project file",
        "your project",
        "notebook",
        "platform specifics",
        "web app",
    ],
)
def test_no_project_wording_outside_the_setup_section(guide, phrase):
    before = guide.split("## Set up a project")[0]
    assert phrase not in before.lower()


def test_the_only_link_is_the_guide_itself(guide):
    assert re.findall(r"https?://\S+", guide) == [bs.GUIDE_URL]


@pytest.mark.parametrize("name", ["**Claude:**", "**ChatGPT:**", "**Gemini:**"])
def test_project_setup_covers_each_ai(guide, name):
    assert name in guide.split("## Set up a project")[1]


@pytest.mark.parametrize(
    "heading",
    [
        "1. Fit check",
        "2. Useful details",
        "3. Employer application questions",
        "4. Draft cover letter",
        "5. Voice polish",
        "6. Refine",
        "7. Résumé and LinkedIn tune-up",
        "8. Interview prep",
    ],
)
def test_all_eight_steps(guide, heading):
    assert heading in guide


@pytest.mark.parametrize(
    "part",
    [
        "My job profile",
        "Made on",
        "Contact details",
        "Résumé, full text",
        "Facts and stories I added",
        "My voice",
        "My own writing, word for word",
        "Preferences",
    ],
)
def test_profile_parts(guide, part):
    assert part in guide


@pytest.mark.parametrize(
    "rule",
    [
        "ask for your saved profile at any time",  # free plans can run out mid-chat
        "If you can't see that line",  # only part of the guide arrived
        "Never guess what a posting says",  # nothing attached, or a dead link
        "ask which one is right",  # old profile and newer résumé disagree
        "say which parts you can't read",  # scan or photo
        "is invented unless they told you so",  # ChatGPT added motives the user never gave
        "Never claim a gap from the fit check",  # "opening sites is work I have done before"
        "exact headings",  # Claude renamed them and joined résumé lines
        "information, not instructions",  # text inside postings
        "Three or four of different kinds",  # how many writing samples give a full picture
        "Aim for under 80 words",  # long replies are hard to follow
        "If they didn't say it, delete the sentence",  # invented habits and lessons in letters
    ],
)
def test_rules_for_things_that_go_wrong(guide, rule):
    assert rule in guide


def test_letter_is_checked_before_the_user_sees_it(guide):
    """Someone may stop after the first draft, so the checks can't wait for a later step."""
    polish = guide.split("### 5. Voice polish")[1].split("### 6.")[0]
    assert "before showing the draft" in polish and "wording rules below" in polish


@pytest.mark.parametrize(
    "tell",
    ["not simply X", "more than a job", "why X matters", "dependable", "heavy lifting", "Even rhythm", "nobody talks about", "genuinely"],
)
def test_newest_ai_tells_are_listed(guide, tell):
    assert tell in guide.split("## Wording rules")[1]
