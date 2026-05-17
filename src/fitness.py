from __future__ import annotations

from collections.abc import Sequence


def fitness_principal(individual: Sequence[int], target: Sequence[int]) -> int:
    """
    Fitness principal (igual à aula):
    - conta quantos números do indivíduo aparecem no target,
      independentemente da posição.
    - intervalo: 0..10
    """
    target_set = set(target)
    return sum(1 for x in individual if x in target_set)


def fitness_desempate(individual: Sequence[int], target: Sequence[int]) -> int:
    """
    Fitness secundária (desempate), conforme refinamento:
    - soma dos números que acertaram (ou seja, presentes no target)

    Observação: o critério principal continua sendo fitness_principal.
    """
    target_set = set(target)
    return sum(x for x in individual if x in target_set)
