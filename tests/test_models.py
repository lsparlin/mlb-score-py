"""Tests for data model properties."""

from mlb_score.models import Game, GameState, TeamInfo, TeamScore


def _team(name: str) -> TeamInfo:
    return TeamInfo(name=name)


# --- Game: winner ---


def test_game_winner_away():
    game = Game(
        away_team=TeamScore(team=_team("Cardinals"), score=5, is_winner=True),
        home_team=TeamScore(team=_team("Dodgers"), score=3, is_winner=False),
        state=GameState.FINAL,
    )
    assert game.winner == _team("Cardinals")


def test_game_winner_home():
    game = Game(
        away_team=TeamScore(team=_team("Cardinals"), score=2, is_winner=False),
        home_team=TeamScore(team=_team("Dodgers"), score=4, is_winner=True),
        state=GameState.FINAL,
    )
    assert game.winner == _team("Dodgers")


def test_game_winner_none_when_no_winner_declared():
    """When no winner is declared, winner returns None even for FINAL games."""
    game = Game(
        away_team=TeamScore(team=_team("Cardinals"), score=1, is_winner=None),
        home_team=TeamScore(team=_team("Dodgers"), score=1, is_winner=None),
        state=GameState.FINAL,
    )
    assert game.winner is None


# --- GameState ---


def test_game_state_scheduled():
    game = Game(
        away_team=TeamScore(team=_team("Cardinals"), score=0, is_winner=None),
        home_team=TeamScore(team=_team("Dodgers"), score=0, is_winner=None),
        state=GameState.SCHEDULED,
    )
    assert game.state == GameState.SCHEDULED
    assert game.winner is None


def test_game_state_live():
    game = Game(
        away_team=TeamScore(team=_team("Cardinals"), score=3, is_winner=None),
        home_team=TeamScore(team=_team("Dodgers"), score=2, is_winner=None),
        state=GameState.LIVE,
    )
    assert game.state == GameState.LIVE
    assert game.winner is None


def test_game_state_final():
    game = Game(
        away_team=TeamScore(team=_team("Cardinals"), score=5, is_winner=True),
        home_team=TeamScore(team=_team("Dodgers"), score=3, is_winner=False),
        state=GameState.FINAL,
    )
    assert game.state == GameState.FINAL
    assert game.winner == _team("Cardinals")


# --- Game: searched_side ---


def test_searched_side_away():
    game = Game(
        away_team=TeamScore(team=_team("St. Louis Cardinals"), score=5),
        home_team=TeamScore(team=_team("Miami Marlins"), score=3),
        state=GameState.FINAL,
    )
    assert game.searched_side("cardinals") == "away"
    assert game.searched_side("Cardinals") == "away"


def test_searched_side_home():
    game = Game(
        away_team=TeamScore(team=_team("Houston Astros"), score=5),
        home_team=TeamScore(team=_team("St. Louis Cardinals"), score=3),
        state=GameState.FINAL,
    )
    assert game.searched_side("cardinals") == "home"


def test_searched_side_no_match_returns_none():
    game = Game(
        away_team=TeamScore(team=_team("Astros"), score=5),
        home_team=TeamScore(team=_team("Guardians"), score=3),
        state=GameState.FINAL,
    )
    assert game.searched_side("yankees") is None


def test_searched_side_away_takes_precedence():
    """When the query matches both names, the away side wins."""
    game = Game(
        away_team=TeamScore(team=_team("Cardinals"), score=5),
        home_team=TeamScore(team=_team("Cardinals Affiliate"), score=3),
        state=GameState.FINAL,
    )
    assert game.searched_side("cardinals") == "away"
