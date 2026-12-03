"""Search entry points shared by the CLI and, later, by training."""

from knucklebones_ai.game.state import State
from .mcts import MctsNode


def run_search(state: State, simulations: int) -> MctsNode:
    """Run `simulations` rollouts from `state` and return the root node."""
    if simulations < 1:
        raise ValueError("simulations must be at least 1")

    root = MctsNode(state)

    # Expand up front so action evaluations and visit counts exist even for
    # very small simulation budgets.
    if root.state.get_actions():
        root.expand()

    for _ in range(simulations):
        root.do_rollout()

    return root
