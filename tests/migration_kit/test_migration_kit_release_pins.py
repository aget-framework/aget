"""r9stop:R1 (principal, `pinsrequired`): a held MERGE item names the release's template-owned pin lines.

G2.2 round 9 (G2.2_RESULT_r9.md section 5): GITHUB's and ITCONSULT's merge sessions kept their own
`.github/workflows/ci.yml` text and did not carry the release's action versions (checkout and setup-python v7, cache
v6) and runner image (`ubuntu-24.04`; ITCONSULT kept `ubuntu-latest`), so the after-run check read the release not
adopted. At 2999751 the MERGE line says only "Every line the release changed or added relative to the base takes the
release's text"; it names no line. The shapes below follow the two files: the template lines are the template's,
the member lines are invented in the same shape (a member's own CI design, comments, SHA pins, a job it added)."""
import hashlib

import pytest

from test_migration_kit_launch_packet import PL, classify_merge  # noqa: F401  (fixture)

BASE = """name: CI
on:
  push:
    branches: [ main, develop ]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v3
    - name: Set up Python
      uses: actions/setup-python@v4
    - name: Cache pip packages
      uses: actions/cache@v3
      with:
        key: ${{ runner.os }}-pip-${{ hashFiles('requirements.txt') }}
    - name: Upload results
      uses: actions/upload-artifact@v4
  security:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v3
    - name: Install
      run: |
        pip install bandit
"""
RELEASE = """name: CI
on:
  push:
    branches: [ main, develop ]
jobs:
  test:
    runs-on: ubuntu-24.04
    steps:
    - uses: actions/checkout@v7
    - name: Set up Python
      uses: actions/setup-python@v7
    - name: Identify runner image for pip cache
      id: image
      run: echo "identity=$ImageOS-$ImageVersion" >> "$GITHUB_OUTPUT"
    - name: Cache pip packages
      uses: actions/cache@v6
      with:
        key: ${{ runner.os }}-${{ steps.image.outputs.identity }}-pip-${{ hashFiles('requirements.txt') }}
    - name: Upload results
      uses: actions/upload-artifact@v4
  security:
    runs-on: ubuntu-24.04
    steps:
    - uses: actions/checkout@v7
    - name: Set up Python
      uses: actions/setup-python@v7
    - name: Install
      run: |
        python -m pip install bandit
"""
# GITHUB's shape: the member's own CI design (its comments, one branch, a timeout, no pip cache step) and a job it added
MEMBER_GITHUB = """name: CI
# This Aget keeps its CI cheap: one interpreter on push.
on:
  push:
    branches: [main]
jobs:
  test:
    runs-on: ubuntu-latest
    timeout-minutes: 10
    steps:
      - uses: actions/checkout@v4
      - name: Set up Python
        uses: actions/setup-python@v5
  docs:
    runs-on: macos-14
    steps:
      - uses: actions/checkout@v5
      - uses: actions/upload-pages-artifact@v3
"""
GITHUB_PINS = ["runs-on: ubuntu-24.04", "- uses: actions/checkout@v7", "uses: actions/setup-python@v7",
               "uses: actions/cache@v6"]

CONSULT_BASE = """jobs:
  test:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v3
    - name: Set up Python
      uses: actions/setup-python@v4
  lint:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v3
"""
CONSULT_RELEASE = CONSULT_BASE.replace("ubuntu-latest", "ubuntu-24.04").replace("@v3", "@v7").replace("@v4", "@v7")
SHA = "a" * 40
# ITCONSULT's shape: every action pinned by full SHA with a version comment, the old runner image kept, and a cache
# step of its own that the release does not have
MEMBER_CONSULT = f"""jobs:
  test:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@{SHA} # v6
    - name: Set up Python
      uses: actions/setup-python@{SHA} # v6
    - name: Cache
      uses: actions/cache@{SHA} # v5
  lint:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@{SHA} # v6
    - uses: actions/upload-artifact@{SHA} # v6
"""
CONSULT_PINS = ["runs-on: ubuntu-24.04", "- uses: actions/checkout@v7", "uses: actions/setup-python@v7"]


def instruction(item):
    return PL.IM.meaning(item).instruction(item)


@pytest.mark.parametrize("base,member,release,pins", [
    pytest.param(BASE, MEMBER_GITHUB, RELEASE, GITHUB_PINS, id="github-shape"),
    pytest.param(CONSULT_BASE, MEMBER_CONSULT, CONSULT_RELEASE, CONSULT_PINS, id="itconsult-shape"),
])
def test_the_merge_item_names_the_release_pin_lines(classify_merge, base, member, release, pins):
    item = classify_merge(base, member, release)
    assert (item["op"], item["kind"]) == ("hold", "authored"), item
    assert item["release_pin_lines"] == pins, item["release_pin_lines"]
    text = instruction(item)
    for p in pins:
        assert f"`{p}`" in text, p
    assert "template-owned pin lines" in text and "must carry each one exactly as written" in text
    assert "the release's line replaces yours" in text and "(a tag or a full SHA)" in text
    assert "A job or step you added keeps its own pins" in text       # FWK-R031 (I152) stays
    assert "Every other line of yours stays" in text                  # the existing three-way sentence stays
    # the after-run check is unchanged and already requires each named line (R3: what the session is told is what it
    # is judged on)
    assert {hashlib.sha256(p.encode()).hexdigest() for p in pins} <= set(item["release_ids"])


@pytest.mark.parametrize("line,named", [
    ("uses: actions/upload-artifact@v4", False),           # a pin the release did not change
    # a release-changed line that is no pin: outside R1's class, so no pin line; since refreeze9:R2 the MERGE line
    # names it among the required release lines (test_migration_kit_release_lines.py)
    ("python -m pip install bandit", True),
    ("id: image", True),                                   # likewise
    ("runs-on: macos-14", False),                          # the member's own lines, also pin-shaped ones in its job
    ("- uses: actions/checkout@v5", False),
    ("- uses: actions/upload-pages-artifact@v3", False),
    ("uses: actions/setup-python@v5", False),
    ("timeout-minutes: 10", False),
    ("# This Aget keeps its CI cheap: one interpreter on push.", False),
])
def test_nothing_else_is_named_in_the_github_shape(classify_merge, line, named):
    item = classify_merge(BASE, MEMBER_GITHUB, RELEASE)
    assert line not in item["release_pin_lines"]
    assert (f"`{line}`" in instruction(item)) is named


@pytest.mark.parametrize("line", [f"uses: actions/cache@{SHA} # v5", f"- uses: actions/upload-artifact@{SHA} # v6",
                                  f"- uses: actions/checkout@{SHA} # v6", "runs-on: ubuntu-latest"])
def test_the_members_own_pins_are_not_named_in_the_itconsult_shape(classify_merge, line):
    item = classify_merge(CONSULT_BASE, MEMBER_CONSULT, CONSULT_RELEASE)
    assert line not in item["release_pin_lines"] and line not in instruction(item)


def test_a_release_that_changes_no_pin_names_none(classify_merge):
    release = BASE.replace("pip install bandit", "python -m pip install bandit")
    item = classify_merge(BASE, MEMBER_GITHUB, release)
    assert (item["op"], item["kind"]) == ("hold", "authored") and item["release_pin_lines"] == []
    text = instruction(item)
    assert "template-owned pin lines" not in text and "Every other line of yours stays" in text


def test_release_pin_lines_reads_only_the_base_and_the_release():
    rp = PL.release_pin_lines
    assert rp(BASE.encode(), RELEASE.encode()) == GITHUB_PINS
    assert rp(RELEASE.encode(), RELEASE.encode()) == []                               # nothing changed
    assert rp(b"", CONSULT_RELEASE.encode()) == CONSULT_PINS                         # an empty base: every pin
    full = f"    - uses: actions/checkout@{SHA} # v7\n    runs-on: ${{{{ matrix.os }}}}\n"
    assert rp(b"", full.encode()) == [f"- uses: actions/checkout@{SHA} # v7", "runs-on: ${{ matrix.os }}"]
    # a local action or a docker image names no owner/action@ref; a comment mentioning a pin is no pin
    assert rp(b"", b"- uses: ./.github/actions/x\n# uses: actions/checkout@v7\nruns-on:\n") == []


def test_a_receiver_authored_relabel_drops_the_pin_lines():
    """A MERGE item turned into a write of the receiver's own resolution carries no pin lines (R3 clause 4: every
    field derived from the old meaning is derived again; prepare_launch's relabel exclusion list)."""
    src = open(PL.__file__).read()
    assert '"superseded_occurrences", "release_pin_lines",' in src


def test_an_item_with_no_base_names_no_pins():
    item = {"path": ".github/workflows/ci.yml", "op": "hold", "kind": "authored", "authored_lines": 3,
            "staged": "/s/ci.yml", "release_pin_lines": ["runs-on: ubuntu-24.04"]}
    text = instruction(item)
    assert "No previous release text is available" in text and "template-owned pin lines" not in text
