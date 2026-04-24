from __future__ import annotations

from dataclasses import dataclass
from typing import Tuple


@dataclass
class GridBlast:
    center_px: Tuple[int, int]
    radius_px: float
    ttl_s: float
    max_ttl_s: float
    color: Tuple[int, int, int]

