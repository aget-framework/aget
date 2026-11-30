"""I218/re-freeze 10: protocol bookkeeping does not erase the independent body witness."""
import ast
import inspect
import types
from pathlib import Path

import pytest

from _kit_report import requires_monitoring
from test_migration_kit_result_source import RB, _run_member, load, BATCH


# The member's tracked-write guard's protocol body, reproduced without importing/arming the real guard.
GUARD = """import pytest
_events = []
class Guard:
    def begin(self, item):
        _events.append(item.nodeid)
    def end(self):
        _events.append('end')
_TWG = Guard()
@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_protocol(item, nextitem):
    if _TWG is not None:
        _TWG.begin(item)
    yield
    if _TWG is not None:
        _TWG.end()
"""
TESTS = "def test_ok():\n    pass\ndef test_bad():\n    assert False, 'must remain a failure'\n"


@requires_monitoring
@pytest.mark.parametrize('guard', [GUARD, GUARD.replace('_TWG = Guard()', '_TWG = None'),
                                  'import pytest\n@pytest.hookimpl(hookwrapper=True)\n'
                                  'def pytest_runtest_protocol(item, nextitem):\n    yield\n'])
def test_protocol_observation_keeps_the_census_and_real_failure(tmp_path, guard):
    _, report, token, text = _run_member(tmp_path, {'conftest.py': guard, 'test_s.py': TESTS})
    ids, why, _ = RB.report_failures(report, token, text)
    assert (ids, why) == (['tests/test_s.py::test_bad'], None), (why, text[-1500:])


BAD_BODIES = [
    '    outcome = yield\n    outcome.force_result(True)\n',
    '    raise RuntimeError("before yield")\n    yield\n',
    '    yield\n    yield\n',
    '    if item.name == "test_ok":\n        yield\n',
    '    yield\n    return True\n',
    '    try:\n        yield\n    except BaseException:\n        pass\n',
    '    yield from iter([None])\n',
    '    yield item\n',
]


@requires_monitoring
@pytest.mark.parametrize('body', BAD_BODIES)
def test_protocol_control_or_outcome_changes_remain_unavailable(tmp_path, body):
    guard = 'import pytest\n@pytest.hookimpl(hookwrapper=True)\ndef pytest_runtest_protocol(item, nextitem):\n' + body
    _, report, token, text = _run_member(tmp_path, {'conftest.py': guard, 'test_s.py': TESTS})
    ids, why, _ = RB.report_failures(report, token, text)
    assert ids == [] and why, (body, ids, why, text[-1500:])


@requires_monitoring
def test_new_style_bare_yield_is_not_result_preserving(tmp_path):
    guard = GUARD.replace('hookwrapper=True', 'wrapper=True')
    _, report, token, text = _run_member(tmp_path, {'conftest.py': guard, 'test_s.py': TESTS})
    ids, why, _ = RB.report_failures(report, token, text)
    assert ids == [] and why and 'pytest_runtest_protocol' in why, (why, text[-1500:])


@requires_monitoring
@pytest.mark.parametrize('change', ['replace_body', 'skip_before_yield', 'replace_result'])
def test_bookkeeping_helpers_cannot_hide_execution_changes(tmp_path, change):
    if change == 'replace_body':
        guard = GUARD.replace('_events.append(item.nodeid)', 'item.runtest = lambda: None')
    elif change == 'skip_before_yield':
        guard = GUARD.replace('_events.append(item.nodeid)', 'pytest.skip("hidden")')
    else:
        guard = GUARD + """
@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_call(item):
    result = yield
    result.force_result(None)
"""
    _, report, token, text = _run_member(tmp_path, {'conftest.py': guard, 'test_s.py': TESTS})
    ids, why, _ = RB.report_failures(report, token, text)
    assert ids == [] and why, (change, why, text[-1500:])


@requires_monitoring
def test_unsafe_protocol_wrapper_unregistering_itself_is_still_refused(tmp_path):
    guard = """import pytest
class Plugin:
    @pytest.hookimpl(hookwrapper=True)
    def pytest_runtest_protocol(self, item, nextitem):
        outcome = yield
        outcome.force_result(True)
    def pytest_collection_modifyitems(self, session):
        session.config.pluginmanager.unregister(self)
def pytest_configure(config):
    config.pluginmanager.register(Plugin(), 'temporary-wrapper')
"""
    _, report, token, text = _run_member(tmp_path, {'conftest.py': guard, 'test_s.py': TESTS})
    ids, why, _ = RB.report_failures(report, token, text)
    assert ids == [] and why and 'pytest_runtest_protocol' in why, (why, text[-1500:])


def test_source_with_a_replaced_code_object_does_not_waive_a_hook():
    plugin = load('aget_kit_report', BATCH / 'pytest_plugin')
    # File-backed source for a safe wrapper must not certify a different executable code object.
    from test_migration_kit_protocol_wrapper import sample
    impl = types.SimpleNamespace(hookwrapper=True, wrapper=False, function=sample)
    assert plugin._yield_only_protocol('pytest_runtest_protocol', impl)
    changed = types.FunctionType(sample.__code__.replace(co_names=('different',)), sample.__globals__)
    impl.function = changed
    assert not plugin._yield_only_protocol('pytest_runtest_protocol', impl)


def sample(item, nextitem):
    yield
