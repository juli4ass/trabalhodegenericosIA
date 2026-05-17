from __future__ import annotations

import random

from individual import Individual


def create_target(
    rng: random.Random,
    *,
    gene_count: int,
    min_value: int,
    max_value: int,
) -> Individual:
    """
    Gera a sequência-alvo (o "segredo") como um indivíduo válido:
    - gene_count números únicos
    - dentro de [min_value..max_value]
    - ordenados
    """
    if gene_count <= 0:
        raise ValueError("gene_count must be > 0")

    values = list(range(min_value, max_value + 1))
    if gene_count > len(values):
        raise ValueError("gene_count is larger than the available value range")

    genes = rng.sample(values, k=gene_count)
    genes.sort()
    return genes
