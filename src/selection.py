from __future__ import annotations

import random
from collections.abc import Sequence


def tournament_select_rank(
    rng: random.Random,
    population: Sequence[Sequence[int]],
    ranks: Sequence[tuple[int, int]],
    *,
    tournament_size: int,
) -> Sequence[int]:
    """
    Seleção por torneio usando rank lexicográfico (fitness_principal, fitness_desempate).

    - sorteia tournament_size indivíduos (com reposição)
    - retorna o de maior rank
    """
    if tournament_size <= 0:
        raise ValueError("tournament_size deve ser > 0")
    pop_size = len(population)
    if pop_size == 0:
        raise ValueError("population deve não ser vazia")

    best_idx: int | None = None
    best_rank: tuple[int, int] | None = None

    for _ in range(tournament_size):
        idx = rng.randrange(0, pop_size)
        rank = ranks[idx]
        if best_idx is None or best_rank is None or rank > best_rank:  # tuple compara lexicograficamente
            best_idx = idx
            best_rank = rank

    return population[best_idx]  # type: ignore[index]
