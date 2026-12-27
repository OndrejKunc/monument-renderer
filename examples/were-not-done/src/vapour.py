"""Shared volume synthesis with the current film cache."""

from space import CACHE
from monument.vapour import thermal as _thermal


def thermal(n=128):
    return _thermal(CACHE, n)
