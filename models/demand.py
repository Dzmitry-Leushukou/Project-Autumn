"""Входящий поток пассажиров за шаг симуляции.

N = sum(entries * step_s / (len_min * 60)), с шумом N ~ Poisson(N).
"""


def expected_entries(rows, time, step):
    return sum(
        row.entries * step / (row.len_min * 60)
        for row in rows
        if row.start_min * 60 <= time < (row.start_min + row.len_min) * 60
    )


def sample_entries(rng, mean, noise):
    return float(rng.poisson(mean)) if noise else mean
