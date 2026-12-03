"""The policy/value network for the Knucklebones agent.

The module maps a placement-phase position to a distribution over the three
columns and to a single mover-relative value; the search supplies the priors
and consumes both heads.

Both heads:

- ``policy`` is a log-vector of length 3, one logit per column. Softmax it
  before use; the search needs logits, the self-play target needs
  ``softmax(policy)``.
- ``value`` is a scalar in ``[-1, 1]`` from the perspective of the player to
  move (``+1`` wins, ``-1`` loses, ``0`` draws).

Position encoding (``OBSERVATION_SIZE = 48`` numbers per state):

- 21 numbers for the mover's board, 21 for the opponent's, 6 for the die.
- A board is a ``3x7`` float block: ``(col, 0)`` is the number of free slots in
  that column, ``(col, v)`` the count of face ``v``, flattened in
  column-major order.
- The die is a one-hot over faces 1-6, so only placement-phase states with a
  pending roll are valid inputs.
"""

from pathlib import Path
from typing import Self

import numpy as np
import torch

from knucklebones_ai.game.state import State

COLUMNS = 3
FACES = 6
BOARD_BLOCK = COLUMNS * (FACES + 1)  # 3 columns x (1 free-slot counter + 6 faces)
POLICY_SIZE = COLUMNS
OBSERVATION_SIZE = 2 * BOARD_BLOCK + FACES  # 48


class KnucklebonesNet:
    """Policy/value network: a shared trunk with one policy head and one value head."""

    def __init__(
        self,
        hidden_size: int = 64,
        num_blocks: int = 2,
        observation_size: int = OBSERVATION_SIZE,
        policy_size: int = POLICY_SIZE,
    ) -> None:
        """Build the trunk from ``num_blocks`` residual blocks of ``hidden_size`` units."""
        raise NotImplementedError

    def encode(self, state: State) -> np.ndarray:
        """Turn a placement-phase ``State`` into a float32 vector of length 48.

        The mover's board always comes first, so the network never has to learn
        "which side am I" from the board contents. Roll-phase states and states
        without a pending die are rejected.
        """
        raise NotImplementedError

    def encode_batch(self, states: list[State]) -> np.ndarray:
        """Stack ``encode`` over a list of states into a ``(batch, 48)`` array."""
        raise NotImplementedError

    def forward(self, observations: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor]:
        """Map a ``(batch, 48)`` float tensor to ``(policy_logits, values)``.

        Returns ``(policy_logits, values)`` shaped ``(batch, 3)`` and
        ``(batch,)``; ``values`` stays inside ``[-1, 1]``, e.g. through ``tanh``.
        """
        raise NotImplementedError

    def predict(self, state: State) -> tuple[np.ndarray, float]:
        """Single-position inference without gradients: ``(softmax(policy), value)``."""
        raise NotImplementedError

    def save(self, path: Path) -> None:
        """Persist the weights together with the constructor arguments."""
        raise NotImplementedError

    @classmethod
    def load(cls, path: Path) -> Self:
        """Rebuild the network from a ``save`` checkpoint."""
        raise NotImplementedError
