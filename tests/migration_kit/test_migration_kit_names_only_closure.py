"""A file that only names a path is not a need for it (v3.40.1).

No requirement governs the import closure; CAP-MIG-021 (the launch packet records each file and the reason for it) is
the nearest, and the tests cite it for that reason.

At v3.40.0 the import closure read three quoted paths in `scripts/sync_checker.py`, and two of them in
`tests/test_sync_checker_weak_hash_b324.py`, as dependencies, so an upgrade gave a member that lacked
`patterns/session/wake.py`, `wind_down.py` and `sign_off.py` those three, and `scripts/check_compatibility.py` through
`wind_down.py`, with the reason "a shipped test needs it". The two files only name them. These tests use real git
repositories made in a temporary folder; the last one plans an upgrade for one throwaway member repository, never a
real member.

Five of the six tests fail by assertion on the v3.40.0 kit; `test_a_path_the_release_does_not_hold_is_not_added`, the
fifth in run order, is a control that passes on both kits.

The last three tests are for v3.41. At v3.40.1 the plan recorded the three names only when the release itself delivers one
of the two names-only files; when such a file is reached through another file, the three names were lost from the plan
(nothing was installed wrongly). The first two of the three fail by assertion on the v3.40.1 kit; the third is a control
that passes on both.
"""
import importlib.util
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
KIT = ROOT / "scripts/migration_kit"


def load(name):
    spec = importlib.util.spec_from_file_location(name, KIT / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


PL = load("prepare_launch")

SESSION = ["patterns/session/wake.py", "patterns/session/wind_down.py", "patterns/session/sign_off.py"]
FOUR = SESSION + ["scripts/check_compatibility.py"]
SYNC_CHECKER = ('FUNDAMENTAL_FILES = {\n'
                '    "patterns/session/wake.py": "Core pattern - wake protocol",\n'
                '    "patterns/session/wind_down.py": "Core pattern - wind down protocol",\n'
                '    "patterns/session/sign_off.py": "Core pattern - sign off protocol",\n}\n')
SYNC_TEST = ('def test_divergence(tmp_path):\n'
             '    (tmp_path / "patterns/session/wake.py").write_bytes(b"same\\n")\n'
             '    (tmp_path / "patterns/session/wind_down.py").write_bytes(b"local\\n")\n'
             '    (tmp_path / "patterns/session/sign_off.py").write_bytes(b"x\\n")\n')
WIND_DOWN = 'compat = self.project_path / "scripts" / "check_compatibility.py"\n'
TEMPLATE_V2 = {"scripts/sync_checker.py": SYNC_CHECKER, "tests/test_sync_checker_weak_hash_b324.py": SYNC_TEST,
               "scripts/other.py": "x = 1\n"}
TEMPLATE_SHIPPED = {"patterns/session/wake.py": "# wake\n", "patterns/session/wind_down.py": WIND_DOWN,
                    "patterns/session/sign_off.py": "# sign off\n", "scripts/check_compatibility.py": "# 3.8 check\n"}


def git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@example.com", *args],
                          check=True, capture_output=True, text=True).stdout.strip()


def make_repo(root, name, v1, v2):
    repo = Path(root) / name
    repo.mkdir()
    git(repo, "init", "-q")
    for tag, files in (("v9.9.8", v1), ("v9.9.9", {**v1, **v2})):
        for rel, body in files.items():
            (repo / rel).parent.mkdir(parents=True, exist_ok=True)
            (repo / rel).write_text(body)
        git(repo, "add", "-A")
        git(repo, "commit", "-q", "--allow-empty", "-m", tag)
        git(repo, "tag", tag)
    return repo


@pytest.fixture
def world(tmp_path, monkeypatch):
    """A core and a template, each tagged v9.9.8 and v9.9.9. The template ships the four files, as five real ones do."""
    core = make_repo(tmp_path, "aget", {"README.md": "core\n"}, {})
    tpl = make_repo(tmp_path, "template-test", {"README.md": "t\n"} | TEMPLATE_SHIPPED, TEMPLATE_V2)
    monkeypatch.setattr(PL.R, "FROM_TAG", "v9.9.8")
    monkeypatch.setattr(PL.R, "TO_TAG", "v9.9.9")
    return tmp_path, tpl, core


def test_two_files_that_only_name_the_session_patterns_bring_none_of_the_four(world):
    """CAP-MIG-021: two files that only name the three session patterns bring none of the four, and the three come back as named."""
    _, tpl, core = world
    payload = {"scripts/sync_checker.py", "tests/test_sync_checker_weak_hash_b324.py"}
    assert PL.closure(payload, tpl, core) == {}
    assert sorted(PL.closure_named(payload, tpl, core)) == sorted(SESSION)   # recorded as named, never installed


def test_the_rule_is_for_the_two_named_files_only(world):
    """CAP-MIG-021: any other file that names one of the four by a quoted path still brings it in, and what it needs."""
    tmp, _, core = world
    tpl = make_repo(tmp, "template-two", {"README.md": "t\n"} | TEMPLATE_SHIPPED,
                    TEMPLATE_V2 | {"scripts/other.py": 'p = Path("patterns/session/wake.py")\n'})
    got = PL.closure({"scripts/sync_checker.py", "scripts/other.py"}, tpl, core)
    assert sorted(got) == ["patterns/session/wake.py"]                       # by scripts/other.py, not by sync_checker
    tpl3 = make_repo(tmp, "template-three", {"README.md": "t\n"} | TEMPLATE_SHIPPED,
                     TEMPLATE_V2 | {"scripts/other.py": 'p = Path("patterns/session/wind_down.py")\n'})
    got = PL.closure({"scripts/sync_checker.py", "scripts/other.py"}, tpl3, core)
    assert sorted(got) == ["patterns/session/wind_down.py", "scripts/check_compatibility.py"]   # transitive, as before
    assert "patterns/session/wind_down.py" not in PL.closure_named({"scripts/sync_checker.py", "scripts/other.py"},
                                                                    tpl3, core)


@pytest.mark.parametrize("order", [["scripts/sync_checker.py", "scripts/other.py"], ["scripts/other.py", "scripts/sync_checker.py"]])
def test_the_order_in_which_files_are_visited_does_not_change_the_result(world, order):
    """CAP-MIG-021: a path that one file names and another needs is installed, whichever file is read first."""
    tmp, _, core = world
    tpl = make_repo(tmp, "template-order", {"README.md": "t\n"} | TEMPLATE_SHIPPED,
                    TEMPLATE_V2 | {"scripts/other.py": 'p = Path("patterns/session/wake.py")\n'})
    assert sorted(PL.closure(order, tpl, core)) == ["patterns/session/wake.py"]
    assert sorted(PL.closure_named(order, tpl, core)) == ["patterns/session/sign_off.py", "patterns/session/wind_down.py"]


def test_a_path_the_release_does_not_hold_is_not_added(tmp_path, monkeypatch):
    """CAP-MIG-021 (control, passes on the v3.40.0 kit too): nothing is added that the release lacks."""
    core = make_repo(tmp_path, "aget", {"README.md": "core\n"}, {})
    tpl = make_repo(tmp_path, "template-test", {"README.md": "t\n"}, TEMPLATE_V2)
    monkeypatch.setattr(PL.R, "TO_TAG", "v9.9.9")
    assert PL.closure({"scripts/sync_checker.py"}, tpl, core) == {}


@pytest.fixture
def plan_env(world, monkeypatch):
    tmp, tpl, core = world
    stage = tmp / "stage"
    stage.mkdir()
    member = tmp / "member"                  # a member made from the template at v9.9.8, without the four files
    member.mkdir()
    git(member, "init", "-q")
    (member / "README.md").write_text("t\n")
    (member / ".aget").mkdir()
    (member / ".aget/version.json").write_text('{"aget_version": "9.9.8"}\n')
    git(member, "add", "-A")
    git(member, "commit", "-qm", "member")
    monkeypatch.setattr(PL, "STAGE", stage)
    monkeypatch.setattr(PL.L, "usable_template", lambda *args: ("template-test", "fixture"))
    monkeypatch.setattr(PL.L.W.V, "framework_root", lambda: str(tmp))
    return member


def test_the_upgrade_plan_of_a_member_without_the_four_files_adds_none_of_them(plan_env):
    """CAP-MIG-021: the plan lists the release's two files, names three session patterns, and installs none of the four."""
    plan = PL.plan_receiver("member", str(plan_env))
    paths = {i["path"] for i in plan["items"]}
    assert {"scripts/sync_checker.py", "tests/test_sync_checker_weak_hash_b324.py"} <= paths
    assert not paths & set(FOUR)
    assert not any(i.get("why") == "import closure" for i in plan["items"])
    assert set(SESSION) <= set(plan["closure_named_not_installed"])
    assert "scripts/check_compatibility.py" not in plan["closure_named_not_installed"]   # never reached, so never named


def member_for(world, monkeypatch, name, delivered):
    """A template that already held the two names-only files at the previous release, unchanged at the target, so they are
    not in the payload; `delivered` is what the target release adds. Returns the plan of a member without any of them."""
    tmp, _, _ = world
    held = {k: v for k, v in TEMPLATE_V2.items() if k != "scripts/other.py"}
    make_repo(tmp, name, {"README.md": "t\n"} | TEMPLATE_SHIPPED | held, delivered)
    monkeypatch.setattr(PL.L, "usable_template", lambda *args: (name, "fixture"))


def test_names_reached_through_another_file_are_in_the_plan(plan_env, world, monkeypatch):
    """CAP-MIG-021: `scripts/sync_checker.py` is reached through a delivered file; the plan still records its three names."""
    member_for(world, monkeypatch, "template-indirect", {"scripts/other.py": 'p = Path("scripts/sync_checker.py")\n'})
    plan = PL.plan_receiver("member", str(plan_env))
    paths = {i["path"]: i for i in plan["items"]}
    assert paths["scripts/sync_checker.py"]["closure"] is True          # reached, not delivered: the case under test
    assert not paths.keys() & set(FOUR)
    assert plan["closure_named_not_installed"] == sorted(SESSION)


def test_names_in_the_test_file_reached_through_another_file_are_in_the_plan(plan_env, world, monkeypatch):
    """CAP-MIG-021: the same, with the names-only test file as the file that is reached."""
    member_for(world, monkeypatch, "template-indirect-test",
               {"scripts/other.py": 'p = Path("tests/test_sync_checker_weak_hash_b324.py")\n'})
    plan = PL.plan_receiver("member", str(plan_env))
    paths = {i["path"]: i for i in plan["items"]}
    assert paths["tests/test_sync_checker_weak_hash_b324.py"]["closure"] is True
    assert "scripts/sync_checker.py" not in paths                       # so the names can only come from the test file
    assert not paths.keys() & set(FOUR)
    assert plan["closure_named_not_installed"] == sorted(SESSION)


def test_no_names_are_recorded_when_neither_names_only_file_is_reached(plan_env, world, monkeypatch):
    """CAP-MIG-021 (control, passes on the v3.40.1 kit too): the release holds both files, but nothing leads to them."""
    member_for(world, monkeypatch, "template-unreached", {"scripts/other.py": "x = 1\n"})
    plan = PL.plan_receiver("member", str(plan_env))
    paths = {i["path"] for i in plan["items"]}
    assert "scripts/other.py" in paths and not paths & (set(PL.NAMES_ONLY) | set(FOUR))
    assert plan["closure_named_not_installed"] == []
