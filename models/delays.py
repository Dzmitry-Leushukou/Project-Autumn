"""Случайная добавка к стоянке.

p = min(1, p0 * (off + on) / capacity), delay = Bernoulli(p) * LogNormal(mu, sigma)
sigma^2 = ln(1 + (std/mean)^2), mu = ln(mean) - sigma^2 / 2
"""

import math


def delay_duration(rng, mean, std, size=None):
    variance = math.log1p((std / mean) ** 2)
    return rng.lognormal(math.log(mean) - variance / 2, math.sqrt(variance), size)


def stop_delay(rng, settings, off, on, capacity):
    probability = min(1, settings.p0 * (off + on) / capacity)
    return (
        float(delay_duration(rng, settings.mean_s, settings.std_s))
        if probability > 0 and rng.random() < probability
        else 0.0
    )
