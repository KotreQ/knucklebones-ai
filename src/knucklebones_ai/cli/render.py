"""Rendering of the game state for the terminal."""

from knucklebones_ai.game.board import Board
from knucklebones_ai.game.state import Player, State

COLUMNS = 3
SLOTS = 3
CELL = 3

_TURN_LABELS = {
    Player.PLAYER_ROLL: "your turn - roll the die (`roll`)",
    Player.PLAYER: "your turn - place the die (`place <1-3>`)",
    Player.OPPONENT_ROLL: "opponent's turn - rolling",
    Player.OPPONENT: "opponent's turn - placing",
}


def _grid(board: Board) -> list[list[str]]:
    grid = [["." for _ in range(COLUMNS)] for _ in range(SLOTS)]
    for col in range(COLUMNS):
        for row, face in enumerate(sorted(board.column_faces(col))):
            grid[row][col] = str(face)
    return grid


def _board_lines(grid: list[list[str]]) -> list[str]:
    lines = [" ".join(f"{col + 1:^{CELL}}" for col in range(COLUMNS))]
    lines.append(" ".join("-" * CELL for _ in range(COLUMNS)))
    lines.extend(" ".join(f"{cell:^{CELL}}" for cell in row) for row in grid)
    return lines


def render_state(state: State) -> str:
    left = _board_lines(_grid(state.player_board))
    right = _board_lines(_grid(state.opponent_board))
    width = max(len(line) for line in left)

    lines = [f"{'YOU':^{width}}    {'OPPONENT':^{width}}"]
    lines.extend(f"{left_line:<{width}}    {right_line}" for left_line, right_line in zip(left, right))
    lines.append("")
    lines.append(f"score: you {state.player_board.get_points()} | opponent {state.opponent_board.get_points()}")

    if state.is_finished():
        diff = state.get_points()
        outcome = "you win" if diff > 0 else "opponent wins" if diff < 0 else "draw"
        lines.append(f"game over: {outcome} (new game with `new`)")
    else:
        if state.roll:
            lines.append(f"rolled die: {state.roll}")
        lines.append(_TURN_LABELS[state.player])

    return "\n".join(lines)
