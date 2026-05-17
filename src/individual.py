from __future__ import annotations

import random
from collections.abc import Iterable, Sequence


Individual = list[int]


def create_random_individual(
    rng: random.Random,
    *,
    gene_count: int,
    min_value: int,
    max_value: int,
) -> Individual:
    """
    Cria um indivíduo válido:
    - gene_count inteiros
    - sem repetição
    - dentro do intervalo [min_value..max_value]
    - sempre em ordem crescente
    """
    values = list(range(min_value, max_value + 1))
    genes = rng.sample(values, k=gene_count)
    genes.sort()
    return genes


def repair_individual(
    genes: Iterable[int],
    rng: random.Random,
    *,
    gene_count: int,
    min_value: int,
    max_value: int,
) -> Individual:
    """
    Reparo para garantir invariantes do exercício:
    - exatamente gene_count genes
    - sem repetição
    - todos dentro de [min_value..max_value]
    - ordenado crescente

    Estratégia:
    - remove duplicados e valores fora do intervalo
    - se sobrar demais: remove aleatoriamente até chegar em gene_count
    - se faltar: preenche com valores faltantes sorteados sem repetição
    """
    valid_values = set(range(min_value, max_value + 1))

    deduped = [x for x in set(genes) if x in valid_values]
    if len(deduped) > gene_count:
        deduped = rng.sample(deduped, k=gene_count)
    elif len(deduped) < gene_count:
        missing = valid_values - set(deduped)
        missing_list = list(missing)
        # missing deve conter pelo menos (gene_count - len(deduped))
        fill = rng.sample(missing_list, k=(gene_count - len(deduped)))
        deduped.extend(fill)

    deduped.sort()
    return deduped


def is_valid_individual(
    individual: Sequence[int],
    *,
    gene_count: int,
    min_value: int,
    max_value: int,
) -> bool:
    if len(individual) != gene_count:
        return False
    if individual != sorted(individual):
        return False
    if len(set(individual)) != gene_count:
        return False
    return all(min_value <= x <= max_value for x in individual)
