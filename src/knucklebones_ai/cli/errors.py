"""Errors shared by the CLI commands and the session."""


class CommandError(Exception):
    """Raised for bad usage or illegal moves; printed instead of a traceback."""


class Quit(Exception):
    """Raised to leave the command loop."""
