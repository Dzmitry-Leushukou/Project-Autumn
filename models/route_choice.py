"""Логит-выбор маршрута.

wait = 0.5 / sum_l(1 / h_l)
T_rk = ride + walk + sum(wait) + transfers * gamma_k
P(r|k) = exp(-theta_k * T_rk) / sum_m exp(-theta_k * T_mk)
"""

import numpy as np


def route_probabilities(routes, headways, period, thetas, gammas):
    if not routes:
        return np.empty(0)
    times = []
    for route in routes:
        waiting = sum(
            0.5 / sum(1 / headways[line][period] for line in leg.lines)
            for leg in route.legs
            if leg.kind == "ride"
        )
        times.append(
            route.ride_s + route.walk_s + waiting + route.transfers * gammas
        )
    costs = np.array(times).T
    logits = -costs * thetas[:, None]
    logits -= logits.max(axis=1, keepdims=True)
    exp = np.exp(logits)
    return (exp / exp.sum(axis=1, keepdims=True)).mean(axis=0)
