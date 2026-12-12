"""Shared test helpers: fixture loading and urlopen mocking."""

import json
from contextlib import contextmanager
from pathlib import Path
from unittest.mock import MagicMock, patch

FIXTURES_DIR = Path(__file__).parent / "fixtures"


def load_fixture(name: str) -> dict:
    """Load a JSON fixture file by name."""
    with open(FIXTURES_DIR / name) as f:
        return json.load(f)


def fixture_bytes(name: str) -> bytes:
    """Return a JSON fixture file's exact bytes, as urlopen would deliver them."""
    with open(FIXTURES_DIR / name, "rb") as f:
        return f.read()


@contextmanager
def patched_urlopen(body: bytes):
    """Patch mlb_score.client.urlopen so responses yield `body` bytes."""
    resp = MagicMock()
    resp.read.return_value = body
    resp.__enter__.return_value = resp
    with patch("mlb_score.client.urlopen") as mock_urlopen:
        mock_urlopen.return_value = resp
        yield mock_urlopen
