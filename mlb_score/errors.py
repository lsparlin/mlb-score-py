"""Exception taxonomy for mlb-score.

ApiError: transport, HTTP, or response-parsing failures from the MLB Stats API.
UserError: invalid user-provided input (bad date, non-positive day count).
"""


class ApiError(Exception):
    """Raised when the MLB API request fails."""


class UserError(Exception):
    """Raised when user-provided input is invalid."""
