"""Независимые подпотоки случайных чисел: спрос, задержки, классы, поиск."""

import numpy as np


class RandomStreams:

    def __init__(self, seed):
        demand, delays, classes, search = np.random.SeedSequence(seed).spawn(4)
        self.demand = np.random.default_rng(demand)
        self.delays = np.random.default_rng(delays)
        self.classes = np.random.default_rng(classes)
        self.search = np.random.default_rng(search)
