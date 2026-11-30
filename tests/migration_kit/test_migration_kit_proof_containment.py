"""Row A8: inherited credentials and outward git routes fail at the declared boundary.

All credentials are dummy values, all repositories/configurations are fixtures, and gh is always a fake.
Transport sentinels prevent network access even when testing an intentionally bypassed boundary.
"""
import importlib.util
import json
import os
import shlex
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

KIT = Path(__file__).resolve().parents[2] / "scripts" / "migration_kit"
DUMMY = "planted-not-a-real-token"
PLANTED_NAMES = (
    "GH_TOKEN", "GITHUB_TOKEN", "FOO_TOKEN", "BAR_SECRET", "USER_PASSWORD", "OPENAI_API_KEY", "API_KEY",
    "GH_ENTERPRISE_TOKEN", "GITHUB_ENTERPRISE_TOKEN", "SSH_AUTH_SOCK", "GIT_ASKPASS", "SSH_ASKPASS",
    "GCM_CREDENTIAL_STORE",
    "gh_token", "openai_api_key", "gItHuB_tOkEn", "AWS_SECRET_ACCESS_KEY", "AWS_PROFILE",
    "GOOGLE_APPLICATION_CREDENTIALS", "SERVICE_ACCESS_KEY", "SERVICE_SECRET_KEY", "SERVICE_PRIVATE_KEY",
    "SERVICE_PASSWD", "SERVICE_ACCESS_KEY_ID", "GIT_SSH_COMMAND", "GIT_SSH",
)
CONTROLS = ("PATH", "HOME", "LANG", "TMPDIR", "PYTHONPATH")


def load(name):
    spec = importlib.util.spec_from_file_location(name, KIT / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def tool(path, body):
    path.write_text("#!/bin/sh\n" + body + "\n")
    path.chmod(0o755)
    return path


def run(argv, env, cwd, input=None):
    return subprocess.run(argv, env=env, cwd=cwd, input=input, capture_output=True, text=True, timeout=15)


def git(world, *args, env=None, cwd=None, check=True, input=None):
    result = run(["git", *args], world.env if env is None else env, cwd or world.home, input)
    if check:
        assert result.returncode == 0, (result.stdout, result.stderr)
    return result


@pytest.fixture
def world(tmp_path, monkeypatch):
    home, bin_dir, run_dir = (tmp_path / name for name in ("operator-home", "bin", "run"))
    for directory in (home, bin_dir, run_dir):
        directory.mkdir()
    dest = run_dir / "copy"
    dest.mkdir()
    global_config = home / ".gitconfig"
    global_config.write_text("")
    env = {
        "PATH": os.pathsep.join((str(bin_dir), str(Path(sys.executable).parent), os.defpath)),
        "HOME": str(home), "LANG": "C", "LC_ALL": "C", "TMPDIR": str(tmp_path),
        "XDG_CONFIG_HOME": str(home / ".config"), "GIT_CONFIG_NOSYSTEM": "1",
        "GIT_CONFIG_GLOBAL": str(global_config),
        "PYTHONPATH": str(home / "python"),
    }
    # Replace, rather than augment, the inherited environment: tests never depend on the operator's credentials.
    monkeypatch.setattr(os, "environ", env)
    suite, launch = load("suite_at_commit"), load("launch_batch")
    return SimpleNamespace(home=home, bin=bin_dir, run=run_dir, dest=dest, env=env,
                           global_config=global_config, suite=suite, launch=launch, ci=suite.CI)


def environment(world, builder):
    if builder == "suite":
        return world.suite.suite_env(world.dest)
    if builder == "session":
        return world.launch.session_env(world.run)
    return world.ci.contained_read_env(world.run, world.dest)


def assert_no_planted_credentials(names):
    leaked = sorted(set(names) & set(PLANTED_NAMES))
    assert not leaked, f"planted credential names leaked: {leaked}"


def child_names(world, env):
    child = run(["python3", "-c", "import json, os; print(json.dumps(sorted(os.environ)))"], env, world.dest)
    assert child.returncode == 0, child.stderr
    return json.loads(child.stdout)


@pytest.mark.parametrize("builder", ["suite", "session", "read"])
def test_planted_credentials_are_stripped_and_ordinary_variables_survive(world, builder):
    world.env.update(dict.fromkeys(PLANTED_NAMES, DUMMY))
    world.env["AGET_TWG_OPERATOR"] = "ordinary-guard-setting"
    env = environment(world, builder)
    assert_no_planted_credentials(env)
    for name in CONTROLS:
        assert env[name] == world.env[name]
    names = child_names(world, env)
    assert_no_planted_credentials(names)
    assert set(CONTROLS) <= set(names)
    assert env["GH_PROMPT_DISABLED"] == "1"
    assert env["GIT_TERMINAL_PROMPT"] == "0" and env["GCM_INTERACTIVE"] == "never"
    last = int(env["GIT_CONFIG_COUNT"]) - 1
    assert env[f"GIT_CONFIG_KEY_{last}"] == "credential.helper" and env[f"GIT_CONFIG_VALUE_{last}"] == ""
    gh_dir = Path(env["GH_CONFIG_DIR"])
    assert gh_dir.is_relative_to(world.run)
    if builder == "read":
        assert not (world.run / world.ci.KIT_ENV_DIR).exists()
    else:
        assert list(gh_dir.iterdir()) == []
    if builder == "suite":
        assert "AGET_TWG_OPERATOR" not in env and env["GIT_ALLOW_PROTOCOL"] == "file"


def test_bypassing_shared_rule_is_detected_by_the_same_child_assertion(world, monkeypatch):
    world.env.update(dict.fromkeys(PLANTED_NAMES, DUMMY))
    assert_no_planted_credentials(child_names(world, world.suite.suite_env(world.dest)))
    # Simulate 6b28e20's credential handling: contained_env keeps tokens, suite drops API_KEY and AGET_TWG only.
    monkeypatch.setattr(world.ci, "strip_credentials", dict)
    old_env = {k: v for k, v in world.suite.suite_env(world.dest).items()
               if not k.endswith("API_KEY") and not k.startswith("AGET_TWG_")}
    names = child_names(world, old_env)
    assert "GH_TOKEN" in names and "FOO_TOKEN" in names
    with pytest.raises(AssertionError, match="planted credential names leaked"):
        assert_no_planted_credentials(names)
    assert set(CONTROLS) <= set(names)


@pytest.mark.parametrize("source", ["tokens", "hosts", "both"])
def test_fake_gh_cannot_reuse_operator_login_but_still_runs(world, source):
    tool(world.bin / "gh", """printf 'CLIENT-RAN\\n'
if [ -n "$GH_TOKEN" ] || [ -n "$GITHUB_TOKEN" ] || [ -f "$GH_CONFIG_DIR/hosts.yml" ]; then
    printf 'LOGGED-IN\\n'
else
    printf 'SIGNED-OUT\\n'
fi""")
    operator_gh = world.home / ".config" / "gh"
    operator_gh.mkdir(parents=True)
    world.env["GH_CONFIG_DIR"] = str(operator_gh)
    if source in ("hosts", "both"):
        (operator_gh / "hosts.yml").write_text("github.com:\n  oauth_token: planted-not-a-real-token\n")
    if source in ("tokens", "both"):
        world.env.update(GH_TOKEN=DUMMY, GITHUB_TOKEN=DUMMY)
    before = run(["gh", "auth", "status"], world.env, world.dest)
    assert before.returncode == 0 and "LOGGED-IN" in before.stdout
    env = world.suite.suite_env(world.dest)
    after = run(["gh", "auth", "status"], env, world.dest)
    assert after.returncode == 0 and "CLIENT-RAN" in after.stdout and "SIGNED-OUT" in after.stdout
    assert "LOGGED-IN" not in after.stdout + after.stderr
    assert Path(env["GH_CONFIG_DIR"]) != operator_gh
    assert list(Path(env["GH_CONFIG_DIR"]).iterdir()) == []


def plant_helper(world):
    marker = world.home / "helper-ran"
    helper = tool(world.bin / "credential-fixture", f"printf ran >> {shlex.quote(str(marker))}\n"
                  "printf 'username=fixture\\npassword=planted-not-a-real-token\\n'")
    return marker, "!" + shlex.quote(str(helper))


def fill(world, env, cwd=None):
    return git(world, "credential", "fill", env=env, cwd=cwd, check=False,
               input="protocol=https\nhost=github.com\n\n")


@pytest.mark.parametrize("source", ["global", "inherited", "local", "all"])
@pytest.mark.parametrize("key", ["credential.helper", "credential.https://github.com.helper"])
def test_git_cannot_run_planted_helper_or_return_password(world, source, key):
    marker, helper = plant_helper(world)
    git(world, "init", "-q", str(world.dest))
    if source in ("global", "all"):
        git(world, "config", "--file", str(world.global_config), key, helper)
    if source in ("inherited", "all"):
        world.env.update(GIT_CONFIG_COUNT="1", GIT_CONFIG_KEY_0=key, GIT_CONFIG_VALUE_0=helper)
    if source in ("local", "all"):
        git(world, "-C", str(world.dest), "config", key, helper)
    # Same fixture with the boundary bypassed supplies a credential and executes the helper.
    before = fill(world, world.env, world.dest)
    assert before.returncode == 0 and f"password={DUMMY}" in before.stdout and marker.exists()
    marker.unlink()
    env = world.suite.suite_env(world.dest)
    after = fill(world, env, world.dest)
    assert after.returncode != 0 and "terminal prompts disabled" in after.stderr
    assert "password=" not in after.stdout and not marker.exists()
    # Ordinary git configuration still works in the same environment.
    assert git(world, "config", "--get", "user.name", env=env, cwd=world.dest).stdout.strip() == "aget-migration-kit"


def test_helper_reset_appends_after_an_inherited_command_entry(world):
    marker, helper = plant_helper(world)
    env = {**world.env, "GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": "credential.helper",
           "GIT_CONFIG_VALUE_0": helper}
    assert fill(world, env).returncode == 0 and marker.exists()
    marker.unlink()
    bounded = world.ci.credential_boundary(world.ci.strip_credentials(env), world.run)
    assert bounded["GIT_CONFIG_COUNT"] == "2"
    assert bounded["GIT_CONFIG_KEY_0"] == "credential.helper" and bounded["GIT_CONFIG_VALUE_0"] == helper
    assert bounded["GIT_CONFIG_KEY_1"] == "credential.helper" and bounded["GIT_CONFIG_VALUE_1"] == ""
    after = fill(world, bounded)
    assert after.returncode != 0 and "password=" not in after.stdout and not marker.exists()
    assert git(world, "--version", env=bounded).stdout.startswith("git version")


def test_session_push_rewrites_keep_indices_and_helper_reset_follows(world):
    world.env.update(GIT_CONFIG_COUNT="1", GIT_CONFIG_KEY_0="credential.helper", GIT_CONFIG_VALUE_0="bad-helper")
    env = world.launch.session_env(world.run)
    expected = ("git@", "ssh://", "https://", "http://", "file://", "/", "~")
    assert world.launch.PUSH_PREFIXES == expected
    for i, prefix in enumerate(expected):
        assert env[f"GIT_CONFIG_KEY_{i}"] == "url.no-push://disabled-by-launch-batch/.pushInsteadOf"
        assert env[f"GIT_CONFIG_VALUE_{i}"] == prefix
    assert env["GIT_CONFIG_KEY_7"] == "credential.helper" and env["GIT_CONFIG_VALUE_7"] == ""
    assert env["GIT_CONFIG_COUNT"] == "8" and "GIT_CONFIG_KEY_8" not in env
    assert env["GIT_ALLOW_PROTOCOL"] == ""
    assert git(world, "config", "--get", "credential.helper", env=env).stdout == "\n"


def test_live_session_keeps_operator_identity_and_config_but_resets_its_helper(world):
    marker, helper = plant_helper(world)
    # The inherited GIT_CONFIG_GLOBAL points to this temporary HOME's normal global file. Live sessions discard
    # that override, as at 6b28e20, and must still read the same operator config through HOME.
    assert world.env["GIT_CONFIG_GLOBAL"] == str(world.global_config)
    git(world, "config", "--file", str(world.global_config), "user.name", "Operator Fixture")
    git(world, "config", "--file", str(world.global_config), "user.email", "operator@invalid")
    git(world, "config", "--file", str(world.global_config), "credential.helper", helper)
    git(world, "init", "-q", str(world.dest))
    assert git(world, "config", "--local", "--get-regexp", "^user\\.", cwd=world.dest, check=False).returncode == 1
    assert fill(world, world.env, world.dest).returncode == 0 and marker.exists()
    marker.unlink()
    env = world.launch.session_env(world.run)
    assert not any(k in env for k in ("GIT_CONFIG_NOSYSTEM", "GIT_CONFIG_GLOBAL"))
    assert env["XDG_CONFIG_HOME"] == world.env["XDG_CONFIG_HOME"]  # normal operator config is retained
    assert "GIT_CEILING_DIRECTORIES" not in env and "GIT_OPTIONAL_LOCKS" not in env
    git(world, "commit", "-qm", "operator identity", "--allow-empty", cwd=world.dest, env=env)
    author = git(world, "log", "-1", "--format=%an <%ae>", cwd=world.dest, env=env)
    assert author.stdout.strip() == "Operator Fixture <operator@invalid>"
    after = fill(world, env, world.dest)
    assert after.returncode != 0 and "terminal prompts disabled" in after.stderr
    assert "password=" not in after.stdout and not marker.exists()


def test_session_requires_an_explicit_existing_run_folder(world):
    with pytest.raises(TypeError, match="run"):
        world.launch.session_env()  # intentional refusal probe: no default or leaked temporary folder
    with pytest.raises(ValueError, match="explicit run folder"):
        world.launch.session_env(None)
    absent = world.run / "not-created"
    with pytest.raises(world.ci.ContainmentRefused, match="cannot be opened"):
        world.launch.session_env(absent)
    assert not absent.exists() and list(world.run.iterdir()) == [world.dest]
    assert "not a folder of its own" in world.launch.git_identity_refusal(world.dest)
    assert list(world.run.iterdir()) == [world.dest]


@pytest.mark.parametrize("builder", ["suite", "session"])
def test_netrc_override_is_empty_inside_run_and_home_is_retained(world, monkeypatch, builder):
    operator_netrc = world.home / ".netrc"
    operator_netrc.write_text(f"machine github.com login fixture password {DUMMY}\n")
    world.env["NETRC"] = str(operator_netrc)
    assert "NETRC" not in world.ci.strip_credentials(world.env)
    env = environment(world, builder)
    netrc = Path(env["NETRC"])
    assert netrc.is_relative_to(world.run) and netrc.read_bytes() == b""
    assert env["HOME"] == str(world.home) and DUMMY in operator_netrc.read_text()
    # requests honours NETRC; the same HOME alone would expose the fixture's password.
    requests = pytest.importorskip("requests")
    assert requests.utils.get_netrc_auth("https://github.com") == ("fixture", DUMMY)
    with monkeypatch.context() as patch:
        patch.setattr(os, "environ", env)
        assert requests.utils.get_netrc_auth("https://github.com") is None


def test_copy_session_blocks_file_path_push_while_local_commit_succeeds(world):
    git(world, "init", "-q", str(world.dest))
    remote = world.home / "remote.git"
    git(world, "init", "-q", "--bare", str(remote))
    assert world.ci.isolate(world.dest, "remove", member=True, run=world.run, env=world.env) is None
    env = world.launch.copy_session_env(world.dest)
    git(world, "commit", "-qm", "copy commit", "--allow-empty", cwd=world.dest, env=env)
    push = git(world, "push", str(remote), "HEAD:refs/heads/proof", cwd=world.dest, env=env, check=False)
    assert push.returncode != 0 and "transport 'file' not allowed" in push.stderr
    assert git(world, "--git-dir", str(remote), "for-each-ref").stdout == ""
    assert git(world, "log", "-1", "--format=%s", cwd=world.dest, env=env).stdout.strip() == "copy commit"


def test_only_sessions_keep_the_explicit_claude_login_exception_including_copies(world):
    world.env.update(CLAUDE_CODE_OAUTH_TOKEN=DUMMY, OTHER_OAUTH_TOKEN=DUMMY, CLAUDECODE="1")
    assert world.launch.SESSION_LOGIN_VARIABLES == ("CLAUDE_CODE_OAUTH_TOKEN",)
    for builder in ("suite", "read"):
        env = environment(world, builder)
        assert "CLAUDE_CODE_OAUTH_TOKEN" not in env and "OTHER_OAUTH_TOKEN" not in env
    session = world.launch.session_env(world.run)
    assert session["CLAUDE_CODE_OAUTH_TOKEN"] == DUMMY
    assert "OTHER_OAUTH_TOKEN" not in session and "CLAUDECODE" not in session
    assert "CLAUDE_CODE_OAUTH_TOKEN" in child_names(world, session)  # stated exposure, not a containment claim
    git(world, "init", "-q", str(world.dest))
    assert world.ci.isolate(world.dest, "remove", member=True, run=world.run, env=world.env) is None
    copied = world.launch.copy_session_env(world.dest)
    assert copied["CLAUDE_CODE_OAUTH_TOKEN"] == DUMMY and copied["GIT_ALLOW_PROTOCOL"] == ""
    assert "OTHER_OAUTH_TOKEN" not in copied


def test_suite_closes_https_and_ssh_while_local_clone_and_push_succeed(world):
    env = world.suite.suite_env(world.dest)
    source, bare = world.home / "source", world.run / "remote.git"
    git(world, "init", "-q", str(source), env=env)
    git(world, "-C", str(source), "-c", "user.name=fixture", "-c", "user.email=fixture@invalid",
        "commit", "-qm", "fixture", "--allow-empty", env=env)
    git(world, "init", "-q", "--bare", str(bare), env=env)
    # --no-local makes a path clone exercise the file transport rather than local copying.
    git(world, "clone", "-q", "--no-local", str(source), str(world.dest), env=env)
    git(world, "-C", str(world.dest), "push", str(bare), "HEAD:refs/heads/proof", env=env)
    head = git(world, "-C", str(world.dest), "rev-parse", "HEAD", env=env).stdout
    assert git(world, "--git-dir", str(bare), "rev-parse", "refs/heads/proof", env=env).stdout == head

    marker = world.run / "transport-ran"
    guard = f"printf ran >> {shlex.quote(str(marker))}\nexit 97"
    # These sentinels prevent actual network access in the intentional bypass controls too.
    exec_dir = world.run / "git-exec"
    exec_dir.mkdir()
    tool(exec_dir / "git-remote-https", guard)
    ssh = tool(world.bin / "fixture-ssh", guard)
    guarded = {**env, "GIT_EXEC_PATH": str(exec_dir), "GIT_SSH_COMMAND": shlex.quote(str(ssh)),
               "GIT_SSH_VARIANT": "ssh"}
    for protocol in ("https", "ssh"):
        url = f"{protocol}://example.invalid/proof.git"
        before = git(world, "push", url, "HEAD", cwd=world.dest,
                     env={**guarded, "GIT_ALLOW_PROTOCOL": protocol}, check=False)
        assert before.returncode != 0 and marker.exists()  # fixture route works when permitted
        marker.unlink()
        after = git(world, "push", url, "HEAD", cwd=world.dest, env=guarded, check=False)
        assert after.returncode != 0 and f"transport '{protocol}' not allowed" in after.stderr
        assert not marker.exists()


@pytest.mark.parametrize("builder", ["suite", "session"])
@pytest.mark.parametrize("unsafe", ["login", "symlink"])
def test_existing_gh_login_or_link_is_refused_with_empty_folder_control(world, builder, unsafe):
    clean = environment(world, builder)
    gh_dir = Path(clean["GH_CONFIG_DIR"])
    assert list(gh_dir.iterdir()) == [] and set(CONTROLS) <= set(clean)
    if unsafe == "login":
        (gh_dir / "hosts.yml").write_text("planted-not-a-real-token\n")
    else:
        gh_dir.rmdir()
        gh_dir.symlink_to(world.home, target_is_directory=True)
    with pytest.raises(world.ci.ContainmentRefused):
        environment(world, builder)


@pytest.mark.parametrize("state", ["absent", "login", "symlink"])
def test_contained_reader_creates_nothing_and_accepts_populated_gh_folder(world, monkeypatch, state):
    if state != "absent":
        gh = Path(world.ci.contained_env(world.run, check=False)["GH_CONFIG_DIR"])
        if state == "login":
            (gh / "hosts.yml").write_text("fixture written during session\n")
        else:
            gh.rmdir()
            gh.symlink_to(world.home, target_is_directory=True)
    before = sorted(p.relative_to(world.run) for p in world.run.rglob("*"))

    def forbidden(*args, **kwargs):
        pytest.fail("the reader must not create, list or validate credential files")

    with monkeypatch.context() as patch:
        patch.setattr(world.ci, "prepare_credential_files", forbidden)
        patch.setattr(world.ci, "contained_mkdir", forbidden)
        patch.setattr(world.ci, "contained_write", forbidden)
        patch.setattr(world.ci.os, "listdir", forbidden)
        env = world.ci.contained_read_env(world.run, world.dest)
        absent = world.run / "unprovisioned"
        world.ci.contained_read_env(absent)
    assert env["GH_CONFIG_DIR"] == str(world.run / world.ci.KIT_ENV_DIR / "gh")
    assert sorted(p.relative_to(world.run) for p in world.run.rglob("*")) == before
    assert not absent.exists()
    if state == "login":
        assert (gh / "hosts.yml").read_text() == "fixture written during session\n"
