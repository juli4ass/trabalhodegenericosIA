from __future__ import annotations

import random
from collections.abc import Iterable, Sequence

from individual import repair_individual


def crossover_one_point(
    rng: random.Random,
    parent_a: Sequence[int],
    parent_b: Sequence[int],
    *,
    gene_count: int,
    min_value: int,
    max_value: int,
) -> list[int]:
    """
    Crossover de 1 ponto sobre as listas (após o crossover chamamos repair).
    """
    if gene_count != len(parent_a) or gene_count != len(parent_b):
        raise ValueError("Parents must match gene_count")

    cut = rng.randrange(1, gene_count)  # [1..gene_count-1]
    child_genes = list(parent_a[:cut]) + list(parent_b[cut:])

    return repair_individual(
        child_genes,
        rng,
        gene_count=gene_count,
        min_value=min_value,
        max_value=max_value,
    )


def crossover_two_points(
    rng: random.Random,
    parent_a: Sequence[int],
    parent_b: Sequence[int],
    *,
    gene_count: int,
    min_value: int,
    max_value: int,
) -> list[int]:
    """
    Crossover de 2 pontos: pega o trecho do meio de parent_b e os lados de parent_a (após repair).
    """
    if gene_count != len(parent_a) or gene_count != len(parent_b):
        raise ValueError("Parents must match gene_count")

    p1 = rng.randrange(1, gene_count - 1)
    p2 = rng.randrange(p1 + 1, gene_count)

    child_genes = list(parent_a[:p1]) + list(parent_b[p1:p2]) + list(parent_a[p2:])

    return repair_individual(
        child_genes,
        rng,
        gene_count=gene_count,
        min_value=min_value,
        max_value=max_value,
    )


def crossover(
    rng: random.Random,
    parent_a: Sequence[int],
    parent_b: Sequence[int],
    *,
    crossover_points: int,
    gene_count: int,
    min_value: int,
    max_value: int,
) -> list[int]:
    if crossover_points == 1:
        return crossover_one_point(
            rng,
            parent_a,
            parent_b,
            gene_count=gene_count,
            min_value=min_value,
            max_value=max_value,
        )
    if crossover_points == 2:
        return crossover_two_points(
            rng,
            parent_a,
            parent_b,
            gene_count=gene_count,
            min_value=min_value,
            max_value=max_value,
        )
    raise ValueError("crossover_points must be 1 or 2")


def mutate_swap_one_gene(
    rng: random.Random,
    individual: Sequence[int],
    *,
    gene_count: int,
    min_value: int,
    max_value: int,
) -> list[int]:
    """
    Mutação conforme pedido:
    trocar 1 gene por um número válido que NÃO esteja no indivíduo.
    """
    if len(individual) != gene_count:
        raise ValueError("individual must have gene_count genes")

    if gene_count >= (max_value - min_value + 1):
        # não haveria número fora para trocar
        return list(individual)

    genes = list(individual)
    idx = rng.randrange(0, gene_count)

    present = set(genes)
    valid_values = [x for x in range(min_value, max_value + 1) if x not in present]
    replacement = rng.choice(valid_values)

    genes[idx] = replacement

    # repair garante invariantes (ordenado e sem repetição)
    return repair_individual(
        genes,
        rng,
        gene_count=gene_count,
        min_value=min_value,
        max_value=max_value,
    )
