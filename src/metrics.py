from __future__ import annotations

from collections.abc import Sequence


def average_fitness(values: Sequence[int]) -> float:
    if not values:
        return 0.0
    return sum(values) / len(values)


def population_diversity(population: Sequence[Sequence[int]]) -> int:
    return len({tuple(individual) for individual in population})
