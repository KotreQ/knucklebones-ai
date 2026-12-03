"""Interactive command loop for playing Knucklebones against the AI.

Commands live in `commands.py`; each one is registered with `@command` and
returns the text to print. Adding a command (a trainer, an evaluator, a
checkpoint loader) means writing a decorated handler and importing its module
here - the loop and the dispatch do not change.
"""

from . import commands  # noqa: F401  (registers the commands)
from .commands import COMMANDS
from .errors import CommandError, Quit
from .render import render_state
from .session import DEFAULT_SIMULATIONS, Session

__all__ = ["main"]


def dispatch(session: Session, name: str, args: list[str]) -> str:
    if name in {"quit", "exit", "q"}:
        raise Quit

    registered = COMMANDS.get(name)
    if registered is None:
        raise CommandError(f"unknown command {name!r} - type `help`")
    return registered.handler(session, args)


def main(simulations: int = DEFAULT_SIMULATIONS) -> None:
    session = Session(simulations)
    print("Knucklebones - type `help` for commands.\n")
    print(render_state(session.state))

    while True:
        try:
            line = input("\n> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return

        if not line:
            continue

        name, *args = line.split()
        try:
            print(dispatch(session, name.lower(), args))
        except CommandError as error:
            print(f"error: {error}")
        except Quit:
            return
