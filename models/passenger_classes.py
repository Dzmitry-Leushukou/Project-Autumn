"""Классы пассажиров с разной чувствительностью ко времени и пересадкам.

sigma^2 = ln(1 + diversity^2), theta_k = theta * exp(sigma*z_k - sigma^2/2)
"""

import math
import numpy as np


def passenger_classes(settings, rng):
    sigma2 = math.log1p(settings.diversity**2)
    z = rng.standard_normal((2, settings.classes))
    thetas = settings.theta * np.exp(math.sqrt(sigma2) * z[0] - sigma2 / 2)
    gammas = settings.transfer_penalty_s * np.exp(math.sqrt(sigma2) * z[1] - sigma2 / 2)
    return thetas, gammas
