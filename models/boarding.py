"""FIFO-посадка групп при ограниченной вместимости.

boarded_i = min(size_i, max(0, free - sum_{j<i} size_j))
"""

import numpy as np


def fifo_boarding(sizes, free):
    before = np.cumsum(sizes) - sizes
    return np.minimum(sizes, np.maximum(0, free - before))
