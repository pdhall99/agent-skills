from __future__ import annotations

from typing import TYPE_CHECKING, Any, TypeAlias

if TYPE_CHECKING:
    import numpy as np

    IntLike: TypeAlias = int | np.integer[Any]
    FloatLike: TypeAlias = float | np.floating[Any] | np.integer[Any]
