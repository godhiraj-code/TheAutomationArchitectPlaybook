"""Chapter 18: the flaky test policy, tested with pytest's own pytester."""

from datetime import date, timedelta

# The inner runs do not read pytest.ini, so they repeat its one asyncio setting
# (pytest-asyncio comes with pytest-mockllm and warns when it is unset).
PLUGIN = ("-p", "labkit.infrastructure.quarantine", "-o", "asyncio_default_fixture_loop_scope=function")


def test_quarantined_test_is_skipped_with_owner_and_deadline(pytester):
    until = (date.today() + timedelta(days=14)).isoformat()
    pytester.makepyfile(
        f"""
        import pytest

        @pytest.mark.quarantine(owner="dhiraj", until="{until}", reason="search race")
        def test_known_flaky():
            assert False
        """
    )
    result = pytester.runpytest(*PLUGIN, "-rs")
    result.assert_outcomes(skipped=1)
    result.stdout.fnmatch_lines([f"*quarantined until {until}, owner dhiraj: search race*"])


def test_run_quarantined_runs_them(pytester):
    until = (date.today() + timedelta(days=14)).isoformat()
    pytester.makepyfile(
        f"""
        import pytest

        @pytest.mark.quarantine(owner="dhiraj", until="{until}", reason="search race")
        def test_known_flaky():
            assert True
        """
    )
    pytester.runpytest(*PLUGIN, "--run-quarantined").assert_outcomes(passed=1)


def test_expired_quarantine_fails(pytester):
    pytester.makepyfile(
        """
        import pytest

        @pytest.mark.quarantine(owner="dhiraj", until="2020-01-01", reason="old")
        def test_forgotten():
            assert True
        """
    )
    result = pytester.runpytest(*PLUGIN)
    result.assert_outcomes(errors=1)
    result.stdout.fnmatch_lines(["*quarantine expired on 2020-01-01 (owner dhiraj)*"])


def test_marker_without_owner_fails(pytester):
    pytester.makepyfile(
        """
        import pytest

        @pytest.mark.quarantine(until="2099-01-01", reason="no owner")
        def test_orphan():
            assert True
        """
    )
    result = pytester.runpytest(*PLUGIN)
    result.assert_outcomes(errors=1)
    result.stdout.fnmatch_lines(["*quarantine marker is missing: owner*"])
