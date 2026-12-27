"""The pages at P14 (its expectation, D; decision 176): each command block of the two pages that whoever adopts the kit follows has its name and its case, which the CI runs (tools/pages.py), so that no command enters a page unproved; and each decision has an anchor above it (decision 142), which the pages' links lead to."""
import importlib
import re
from pathlib import Path

from caught import caught

ROOT = Path(__file__).resolve().parent.parent


def pages(ask):
    """What `ask` gets of tools/pages.py, reached at the call, so that a red is an assertion's (decision 86)."""
    return caught((ImportError, AttributeError), lambda: ask(importlib.import_module("tools.pages")))


def test_each_command_block_of_the_pages_has_its_case():  # the CI runs them (tools/pages.py)
    texts = [(ROOT / page).read_text(encoding="utf-8") for page in ("docs/usage.md", "docs/false-alarms.md")]
    assert pages(lambda tool: (tool.problems([block for text in texts for block in tool.blocks(text)], tool.CASES), len(tool.CASES))) == ([], sum(len(re.findall(r"^```(?:sh|yaml)$", text, re.M)) for text in texts))


def test_a_block_with_no_name_or_no_case_is_said():
    text = "<!-- run: one -->\n```sh\nls\n```\n\n```sh\necho two\n```\n\n<!-- run: one -->\n```sh\nls\n```\n<!-- run: other -->\n```yaml\na: b\n```\n```\nno command\n```\n"
    assert pages(lambda tool: tool.problems(tool.blocks(text), {"one": None, "third": None})) == ["a block with no name, its first line 'echo two'", "one: twice", "other: no case", "third: no block"]


def test_each_decision_has_its_anchor_above_it():  # decision 142: and each link to one leads somewhere
    text = importlib.import_module("tools.readme").doc(ROOT, "DECISIONS.md")
    numbers = re.findall(r"^(\d+)\. \*\*", text, re.M)
    linked = {number for page in ROOT.glob("docs/*.md") for number in re.findall(r"DECISIONS\.md#decision-(\d+)\)", page.read_text(encoding="utf-8"))}
    assert (re.findall(r'^<a id="decision-(\d+)"></a>\n\n(?=\1\. \*\*)', text, re.M), sorted(linked - set(numbers)), len(linked) > 0) == (numbers, [], True)
