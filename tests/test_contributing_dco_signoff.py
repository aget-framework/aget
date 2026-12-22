"""The contributing guide asks for a Developer Certificate of Origin sign-off and shows how to give one."""
import hashlib
import re
from pathlib import Path

GUIDE = Path(__file__).resolve().parents[1] / "CONTRIBUTING.md"
# sha256 of the certificate text, DCO version 1.1, from "Developer Certificate of Origin" to the end of clause (d),
# whitespace collapsed. The license of that text allows verbatim copies only.
DCO_1_1 = "bd21114d8f3086d79bfd3929fc2043b4acf7575d74d92ee2f486032da1463e77"


def certificate(text):
    """The certificate block of a guide, whitespace collapsed, or an empty string when there is none."""
    found = re.search(r"```text\n(Developer Certificate of Origin\n.*?)\n```", text, re.S)
    return " ".join(found.group(1).split()) if found else ""


def commit_commands(text):
    """Every `git commit` command line shown in the guide."""
    return re.findall(r"(?m)^git commit .*$", text)


def test_guide_holds_the_unchanged_certificate():
    """CAP-LIC-004-02 (V340-22): the DCO 1.1 text is included word for word."""
    block = certificate(GUIDE.read_text(encoding="utf-8"))
    assert hashlib.sha256(block.encode()).hexdigest() == DCO_1_1
    assert "I have the right to submit it" in block and "(d) I understand and agree" in block


def test_one_changed_word_or_a_missing_block_is_noticed():
    """CAP-LIC-004-02 (V340-22): the check rejects an edited certificate and a guide without one."""
    text = GUIDE.read_text(encoding="utf-8")
    changed = certificate(text.replace("created in whole or in part by me", "created by me", 1))
    assert changed.startswith("Developer Certificate of Origin") and hashlib.sha256(changed.encode()).hexdigest() != DCO_1_1
    assert certificate("# Contributing\n") == ""


def test_every_commit_command_signs_off():
    """CAP-LIC-004-02 (V340-22): a contributor who copies a shown command produces a signed-off commit."""
    commands = commit_commands(GUIDE.read_text(encoding="utf-8"))
    assert commands and all(re.search(r" (?:-s|--signoff)(?: |$)", c) for c in commands), commands


def test_pull_request_requirements_name_the_sign_off():
    """CAP-LIC-004-02 (V340-22): the requirement stands in the checklist and links to the section that explains it."""
    text = GUIDE.read_text(encoding="utf-8")
    checklist = text[text.index("## Pull request requirements"):]
    assert "Every commit is signed off" in checklist and "(#sign-your-work)" in checklist
    assert re.search(r"(?m)^## Sign your work$", text)
