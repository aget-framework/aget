"""A header that holds more than the known fields is left alone."""
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]

import pytest

SCRIPT = ROOT / "scripts" / "migrate_spec_headers.py"
PLAIN = "# T Spec\n\n**Version**: 1.2.0\n**Status**: Draft\n**Implements**: X-1\n\n---\n\nBody\n"


def _run(path):
    return subprocess.run([sys.executable, "-B", str(SCRIPT), str(path), "--execute"], capture_output=True, text=True)


@pytest.mark.parametrize("extra", ["We decided to keep the old name.\n", "**Owner**: Ann\n", "# A second title\n",
                                   "**Status**: a second status\n"])
def test_text_in_the_header_is_kept(tmp_path, extra):
    """requirement-pending: a maintenance script never loses a person's own text"""
    f = tmp_path / "README.md"
    text = PLAIN.replace("\n---\n", "\n" + extra + "\n---\n")
    f.write_text(text)
    r = _run(tmp_path)
    assert f.read_text() == text
    assert "Left unchanged" in r.stdout


def test_a_plain_header_is_still_migrated(tmp_path):
    """requirement-pending: a maintenance script never loses a person's own text"""
    f = tmp_path / "T_SPEC.md"
    f.write_text(PLAIN)
    _run(tmp_path)
    out = f.read_text()
    assert "**Category**: Unspecified" in out
    assert "**Version**: 1.2.0" in out and "**Implements**: X-1" in out and out.endswith("Body\n")
