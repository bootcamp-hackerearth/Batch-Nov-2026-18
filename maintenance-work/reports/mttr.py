from __future__ import annotations

from typing import List, Tuple, Union


def calculate_mttr(downtimes: List[Union[int, float]]) -> Tuple[float, int]:
  count = len(downtimes)
  if count == 0:
    return 0.0, 0
  return sum(downtimes) / count, count