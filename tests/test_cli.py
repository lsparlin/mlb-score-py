"""Integration tests for CLI entry point."""

from contextlib import contextmanager
from datetime import date, timedelta
from unittest.mock import patch

import pytest

from mlb_score.cli import main, parse_args
from mlb_score.errors import ApiError
from mlb_score.parser import parse_games
from tests.helpers import load_fixture


def _cardinals_games():
    """Parsed games from the 2026-04-21 fixture (Cardinals play that day)."""
    return parse_games(load_fixture("schedule_2026-04-21.json"))


@contextmanager
def mocked_client(games_by_date=None, side_effect=None):
    """Patch mlb_score.cli.MlbClient; yield the mock client instance.

    games_by_date becomes fetch_date_range's return value; side_effect
    (e.g. ApiError) replaces it when given.
    """
    with patch("mlb_score.cli.MlbClient") as mock_cls:
        client = mock_cls.return_value
        if side_effect is not None:
            client.fetch_date_range.side_effect = side_effect
        else:
            client.fetch_date_range.return_value = games_by_date or {}
        yield client


# --- Argument parsing ---


def test_parse_args_defaults():
    args = parse_args(["Cardinals"])
    assert args.team == "Cardinals"
    assert args.date is None
    assert args.days == 1


def test_parse_args_with_date():
    args = parse_args(["Yankees", "-d", "2026-04-15"])
    assert args.team == "Yankees"
    assert args.date == "2026-04-15"


def test_parse_args_with_days():
    args = parse_args(["Dodgers", "-n", "5"])
    assert args.days == 5


def test_parse_args_with_today():
    args = parse_args(["Cardinals", "--today"])
    assert args.today is True
    assert args.date is None


def test_parse_args_today_and_date_are_mutually_exclusive():
    with pytest.raises(SystemExit):
        parse_args(["Cardinals", "--today", "-d", "2026-04-25"])


# --- main() happy path ---


def test_main_returns_zero_on_success(capsys):
    with mocked_client({date(2026, 4, 21): _cardinals_games()}):
        code = main(["Cardinals", "-d", "2026-04-21"])

    assert code == 0
    captured = capsys.readouterr()
    assert "Cardinals" in captured.out


def test_main_returns_zero_with_multiple_days(capsys):
    with mocked_client({date(2026, 4, 21): _cardinals_games(), date(2026, 4, 20): []}):
        code = main(["Cardinals", "-d", "2026-04-21", "-n", "2"])

    assert code == 0


# --- main() no games found ---


def test_main_returns_one_when_no_games(capsys):
    with mocked_client({}):
        code = main(["Cardinals"])

    assert code == 1
    captured = capsys.readouterr()
    assert "No games found" in captured.out


def test_main_no_games_message_reflects_range(capsys):
    with mocked_client({}):
        code = main(["Cardinals", "-n", "3"])

    assert code == 1
    captured = capsys.readouterr()
    # The message must describe the range searched, not just the end date.
    assert "No games found" in captured.out
    assert "between" in captured.out


# --- main() API error ---


def test_main_returns_one_on_api_error(capsys):
    with mocked_client(side_effect=ApiError("network failure")):
        code = main(["Cardinals"])

    assert code == 1
    captured = capsys.readouterr()
    # Error goes to stderr
    assert "network failure" in captured.err


# --- main() date resolution ---


def test_main_with_today_uses_current_date():
    with mocked_client() as client:
        main(["Cardinals", "--today"])

    target_date = client.fetch_date_range.call_args[0][0]
    assert target_date == date.today()


def test_main_defaults_to_yesterday():
    """Without -d flag, target date is yesterday."""
    with mocked_client() as client:
        main(["Cardinals"])

    target_date, days = client.fetch_date_range.call_args[0]
    assert target_date == date.today() - timedelta(days=1)
    assert days == 1


# --- main() input validation ---


def test_main_rejects_zero_days(capsys):
    """Days of 0 raises UserError with a helpful message."""
    code = main(["Cardinals", "-n", "0"])
    assert code == 1
    captured = capsys.readouterr()
    assert "positive integer" in captured.err


def test_main_rejects_negative_days(capsys):
    """Negative days raises UserError."""
    code = main(["Cardinals", "-n", "-3"])
    assert code == 1
    captured = capsys.readouterr()
    assert "positive integer" in captured.err


def test_main_handles_bad_date_format(capsys):
    """Malformed date strings produce a user-friendly error."""
    code = main(["Cardinals", "-d", "not-a-date"])
    assert code == 1
    captured = capsys.readouterr()
    assert "Invalid date format" in captured.err
