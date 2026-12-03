"""CLI commands. Add a command by registering a handler with `@command`."""

from dataclasses import dataclass
from typing import Callable

from knucklebones_ai.game.state import Action, ActionType, Player

from .errors import CommandError, Quit
from .render import render_state
from .session import Session


@dataclass(frozen=True)
class Command:
    name: str
    usage: str
    summary: str
    handler: Callable[[Session, list[str]], str]


COMMANDS: dict[str, Command] = {}


def command(usage: str, summary: str):
    def register(handler: Callable[[Session, list[str]], str]) -> Callable[[Session, list[str]], str]:
        name = handler.__name__
        COMMANDS[name] = Command(name, usage, summary, handler)
        return handler

    return register


# -- helpers ----------------------------------------------------------


def _parse_int(raw: str, what: str, low: int, high: int) -> int:
    try:
        value = int(raw)
    except ValueError:
        raise CommandError(f"{what} must be a number, got {raw!r}") from None
    if not low <= value <= high:
        raise CommandError(f"{what} must be between {low} and {high}")
    return value


def _parse_column(raw: str) -> int:
    return _parse_int(raw, "column", 1, 3) - 1


def _parse_simulations(args: list[str], session: Session) -> int:
    if not args:
        return session.simulations
    return _parse_int(args[0], "simulations", 1, 10**7)


def _describe_action(action: Action) -> str:
    if action.action_type is ActionType.ROLL:
        return f"roll {action.value}"
    return f"column {action.value + 1}"


# -- commands ---------------------------------------------------------


@command("new", "start a new game (you move first)")
def new(session: Session, args: list[str]) -> str:
    session.new()
    return "new game\n\n" + render_state(session.state)


@command("show", "print the board")
def show(session: Session, args: list[str]) -> str:
    return render_state(session.state)


@command("roll [face]", "roll the die for whoever is due; `roll 3` forces the face")
def roll(session: Session, args: list[str]) -> str:
    face = _parse_int(args[0], "face", 1, 6) if args else None
    mover = session.state.player
    die = session.roll(face)
    who = "you" if mover is Player.PLAYER_ROLL else "opponent"
    return f"{who} rolled {die}\n\n" + render_state(session.state)


@command("place <col>", "place the rolled die in column 1-3")
def place(session: Session, args: list[str]) -> str:
    if not args:
        raise CommandError("usage: place <col>")
    col = _parse_column(args[0])
    mover = session.state.player
    die = session.state.roll
    session.place(col)
    who = "you" if mover is Player.PLAYER else "opponent"
    return f"{who} placed {die} in column {col + 1}\n\n" + render_state(session.state)


@command("ai [simulations]", "let the AI play the current turn - yours or the opponent's")
def ai(session: Session, args: list[str]) -> str:
    simulations = _parse_simulations(args, session)
    log = session.play_turn(simulations)
    return "\n".join([*log, "", render_state(session.state)])


@command("search [simulations]", "show the MCTS evaluation of the current position")
def search(session: Session, args: list[str]) -> str:
    simulations = _parse_simulations(args, session)
    root = session.search(simulations)

    counts = root.get_visit_counts()
    evals = root.get_action_evals()
    lines = [f"search: {simulations} simulations from {session.state.player.name.lower()}"]
    for action, visits in counts.items():
        mean = evals[action]
        mean_text = "n/a" if mean is None else f"{mean:+.3f}"
        lines.append(f"  {_describe_action(action):<10} mean {mean_text}  visits {visits}")

    return "\n".join(lines)


@command("help", "list commands")
def help(session: Session, args: list[str]) -> str:
    lines = ["commands:"]
    for registered in sorted(COMMANDS.values(), key=lambda item: item.name):
        lines.append(f"  {registered.usage:<22} {registered.summary}")
    return "\n".join(lines)


@command("quit", "leave the game")
def quit(session: Session, args: list[str]) -> str:
    raise Quit
