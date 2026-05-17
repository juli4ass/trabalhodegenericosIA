from __future__ import annotations

import random
from collections.abc import Callable, Sequence
from dataclasses import dataclass

from fitness import fitness_desempate, fitness_principal
from individual import Individual, create_random_individual, is_valid_individual
from metrics import average_fitness, population_diversity
from operators import crossover, mutate_swap_one_gene
from selection import tournament_select_rank
from target import create_target


@dataclass(frozen=True)
class GAConfig:
    gene_count: int = 10
    min_value: int = 1
    max_value: int = 20

    pop_size: int = 20
    max_generations: int = 300
    stagnation_generations: int = 40

    tournament_size: int = 2
    elite_k: int = 1

    crossover_points: int = 2
    mutation_rate: float = 0.15

    target_seed: int | None = None
    log_every: int = 10
    verbose: bool = False


@dataclass(frozen=True)
class GARunHistory:
    best_fitness_by_gen: list[int]
    avg_fitness_by_gen: list[float]
    diversity_by_gen: list[int]
    best_individual_by_gen: list[Individual]
    best_desempate_by_gen: list[int]


@dataclass(frozen=True)
class GARunResult:
    name: str
    target: Individual
    best_individual: Individual
    best_fitness: int
    best_desempate: int
    fitness_10_generation: int | None
    generations_run: int
    stop_reason: str
    history: GARunHistory


def _rank(individual: Sequence[int], target: Sequence[int]) -> tuple[int, int]:
    return fitness_principal(individual, target), fitness_desempate(individual, target)


def _log_generation(
    *,
    name: str,
    generation: int,
    best_fit: int,
    avg_fit: float,
    diversity: int,
    best_individual: Sequence[int],
    force: bool,
    log_every: int,
    verbose: bool,
) -> None:
    if not force and not verbose and generation % log_every != 0:
        return

    print(
        f"{name} | G{generation:03d} | best_fit={best_fit:2d} | avg_fit={avg_fit:4.2f} | "
        f"diversity={diversity:2d} | best_ind={list(best_individual)}"
    )


def run_ga(
    rng: random.Random,
    *,
    config: GAConfig,
    name: str,
    on_generation: Callable[[int, GARunHistory], None] | None = None,
) -> GARunResult:
    if config.pop_size < 2:
        raise ValueError("pop_size deve ser >= 2")
    if config.max_generations <= 0:
        raise ValueError("max_generations deve ser > 0")
    if config.stagnation_generations <= 0:
        raise ValueError("stagnation_generations deve ser > 0")
    if config.elite_k < 1:
        raise ValueError("elite_k deve ser >= 1 para preservar o melhor indivíduo")
    if config.elite_k > config.pop_size:
        raise ValueError("elite_k deve ser <= pop_size")
    if config.crossover_points not in (1, 2):
        raise ValueError("crossover_points deve ser 1 ou 2")
    if config.tournament_size <= 0:
        raise ValueError("tournament_size deve ser > 0")
    if not (0.0 <= config.mutation_rate <= 1.0):
        raise ValueError("mutation_rate deve estar em [0, 1]")
    if config.log_every <= 0:
        raise ValueError("log_every deve ser > 0")

    target_rng = rng if config.target_seed is None else random.Random(config.target_seed)
    target = create_target(
        target_rng,
        gene_count=config.gene_count,
        min_value=config.min_value,
        max_value=config.max_value,
    )

    population: list[Individual] = []
    while len(population) < config.pop_size:
        individual = create_random_individual(
            rng,
            gene_count=config.gene_count,
            min_value=config.min_value,
            max_value=config.max_value,
        )
        if is_valid_individual(
            individual,
            gene_count=config.gene_count,
            min_value=config.min_value,
            max_value=config.max_value,
        ):
            population.append(individual)

    history = GARunHistory(
        best_fitness_by_gen=[],
        avg_fitness_by_gen=[],
        diversity_by_gen=[],
        best_individual_by_gen=[],
        best_desempate_by_gen=[],
    )

    best_individual: Individual | None = None
    best_fitness = -1
    best_desempate = -1
    fitness_10_generation: int | None = None
    no_improvement = 0
    stop_reason = "max_generations"

    for generation in range(config.max_generations):
        ranks = [_rank(individual, target) for individual in population]
        best_index = max(range(len(population)), key=lambda index: ranks[index])
        best_generation_individual = population[best_index]
        best_generation_fitness, best_generation_desempate = ranks[best_index]

        fitness_values = [rank[0] for rank in ranks]
        avg_fit = average_fitness(fitness_values)
        diversity = population_diversity(population)

        history.best_fitness_by_gen.append(best_generation_fitness)
        history.avg_fitness_by_gen.append(avg_fit)
        history.diversity_by_gen.append(diversity)
        history.best_individual_by_gen.append(best_generation_individual)
        history.best_desempate_by_gen.append(best_generation_desempate)

        if on_generation is not None:
            on_generation(generation, history)

        _log_generation(
            name=name,
            generation=generation,
            best_fit=best_generation_fitness,
            avg_fit=avg_fit,
            diversity=diversity,
            best_individual=best_generation_individual,
            force=generation == 0 or generation == config.max_generations - 1,
            log_every=config.log_every,
            verbose=config.verbose,
        )

        if best_generation_fitness > best_fitness or (
            best_generation_fitness == best_fitness and best_generation_desempate > best_desempate
        ):
            best_individual = best_generation_individual
            best_fitness = best_generation_fitness
            best_desempate = best_generation_desempate
            no_improvement = 0
        else:
            no_improvement += 1

        if best_fitness >= config.gene_count:
            fitness_10_generation = generation + 1
            stop_reason = "fitness_10"
            break

        if no_improvement >= config.stagnation_generations:
            stop_reason = "stagnation"
            break

        ranked_indices = sorted(range(len(population)), key=lambda index: ranks[index], reverse=True)
        elites = [population[index] for index in ranked_indices[: config.elite_k]]
        next_population: list[Individual] = list(elites)

        while len(next_population) < config.pop_size:
            parent_a = tournament_select_rank(
                rng,
                population,
                ranks,
                tournament_size=config.tournament_size,
            )
            parent_b = tournament_select_rank(
                rng,
                population,
                ranks,
                tournament_size=config.tournament_size,
            )

            child = crossover(
                rng,
                parent_a,
                parent_b,
                crossover_points=config.crossover_points,
                gene_count=config.gene_count,
                min_value=config.min_value,
                max_value=config.max_value,
            )

            if rng.random() < config.mutation_rate:
                child = mutate_swap_one_gene(
                    rng,
                    child,
                    gene_count=config.gene_count,
                    min_value=config.min_value,
                    max_value=config.max_value,
                )

            if not is_valid_individual(
                child,
                gene_count=config.gene_count,
                min_value=config.min_value,
                max_value=config.max_value,
            ):
                raise RuntimeError("Reparo falhou: indivíduo inválido")

            next_population.append(child)

        population = next_population

    assert best_individual is not None
    return GARunResult(
        name=name,
        target=target,
        best_individual=best_individual,
        best_fitness=best_fitness,
        best_desempate=best_desempate,
        fitness_10_generation=fitness_10_generation,
        generations_run=len(history.best_fitness_by_gen),
        stop_reason=stop_reason,
        history=history,
    )
