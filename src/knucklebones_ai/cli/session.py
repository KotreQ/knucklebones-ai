"""The live game plus the operations the commands perform on it."""

import random

from knucklebones_ai.ai.mcts import MctsNode
from knucklebones_ai.ai.search import run_search
from knucklebones_ai.game.board import Board
from knucklebones_ai.game.state import Action, ActionType, Player, State

from .errors import CommandError

DEFAULT_SIMULATIONS = 500


def _initial_state() -> State:
    return State(Player.PLAYER_ROLL, 0, Board(), Board())


class Session:
    """Mutable game state shared by all commands.

    The human plays `Player.PLAYER` and moves first; the AI plays
    `Player.OPPONENT`.
    """

    def __init__(self, simulations: int = DEFAULT_SIMULATIONS):
        self.simulations = simulations
        self.state = _initial_state()

    # -- game ---------------------------------------------------------

    def new(self) -> None:
        self.state = _initial_state()

    def roll(self, face: int | None = None) -> int:
        if self.state.player not in (Player.PLAYER_ROLL, Player.OPPONENT_ROLL):
            raise CommandError("no roll is due now - place the pending die first (`place <col>`)")
        if face is not None and not 1 <= face <= 6:
            raise CommandError("die face must be between 1 and 6")
        die = face if face is not None else random.randint(1, 6)
        self.state = self.state.transition(Action(ActionType.ROLL, die))
        return die

    def place(self, col: int) -> None:
        if self.state.player not in (Player.PLAYER, Player.OPPONENT):
            raise CommandError("no die to place now - roll first (`roll`)")
        if not 0 <= col < 3:
            raise CommandError("column must be 1, 2 or 3")

        board = self.state.opponent_board if self.state.player is Player.OPPONENT else self.state.player_board
        if not board.is_col_available(col):
            raise CommandError(f"column {col + 1} is full")
        self.state = self.state.transition(Action(ActionType.MOVE, col))

    # -- search -------------------------------------------------------

    def search(self, simulations: int | None = None) -> MctsNode:
        if self.state.is_finished():
            raise CommandError("the game is over - start a new one (`new`)")
        return run_search(self.state, simulations or self.simulations)

    # -- ai -----------------------------------------------------------

    def play_turn(self, simulations: int | None = None) -> list[str]:
        """Let the AI play the current turn, whichever side is due.

        If a roll is pending it samples the die (chance, not a decision), then
        it searches the placement and plays the most visited column.
        """
        if self.state.is_finished():
            raise CommandError("the game is over - start a new one (`new`)")

        mover = Player.PLAYER if self.state.player in (Player.PLAYER_ROLL, Player.PLAYER) else Player.OPPONENT
        who = "you" if mover is Player.PLAYER else "opponent"
        log: list[str] = []

        if self.state.player in (Player.PLAYER_ROLL, Player.OPPONENT_ROLL):
            die = self.roll()
            log.append(f"{who} rolled {die}")

        root = self.search(simulations)
        counts = root.get_visit_counts()
        action = max(counts, key=lambda candidate: counts[candidate])

        die = self.state.roll
        self.state = self.state.transition(action)
        log.append(f"{who} placed {die} in column {action.value + 1}")

        if self.state.is_finished():
            log.append(f"{who} filled a board - game over")

        return log
