"""Гравитационная модель назначений.

P(j|i) = w_j * d_ij^(-beta) / sum_k(w_k * d_ik^(-beta))
"""

import numpy as np


def destination_probabilities(destinations, distances, destination_weights, beta):
    weights = np.array(
        [
            destination_weights[dest] * max(distance, 1e-9) ** (-beta)
            for dest, distance in zip(destinations, distances)
        ],
        dtype=float,
    )
    if weights.sum() == 0:
        return [], np.empty(0)
    return destinations, weights / weights.sum()
