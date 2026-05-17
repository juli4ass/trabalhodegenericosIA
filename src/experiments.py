from __future__ import annotations

import random
from dataclasses import dataclass, replace
from collections.abc import Sequence
from time import perf_counter

from ga_core import GAConfig, GARunResult, run_ga


@dataclass(frozen=True)
class ExperimentSpec:
    label: str
    mutation_rate: float
    seed: int
    color: str


@dataclass(frozen=True)
class ExperimentResult:
    spec: ExperimentSpec
    run: GARunResult
    elapsed_seconds: float


def build_default_experiments(
    *,
    base_seed: int | None,
    target_seed: int | None,
) -> tuple[list[ExperimentSpec], int]:
    master_rng = random.Random(base_seed)
    shared_target_seed = target_seed if target_seed is not None else master_rng.randrange(1_000_000_000)

    labels = ["Experimento A", "Experimento B", "Experimento C"]
    mutation_rates = [0.05, 0.15, 0.30]
    colors = ["#2457ff", "#17a668", "#b055ff"]

    specs: list[ExperimentSpec] = []
    for label, mutation_rate, color in zip(labels, mutation_rates, colors, strict=True):
        specs.append(
            ExperimentSpec(
                label=label,
                mutation_rate=mutation_rate,
                seed=master_rng.randrange(1_000_000_000),
                color=color,
            )
        )

    return specs, shared_target_seed


def run_experiment_suite(
    *,
    base_config: GAConfig,
    specs: Sequence[ExperimentSpec],
    target_seed: int,
) -> list[ExperimentResult]:
    results: list[ExperimentResult] = []

    for spec in specs:
        experiment_config = replace(
            base_config,
            mutation_rate=spec.mutation_rate,
            target_seed=target_seed,
        )

        print(
            f"\n=== {spec.label} | mutation_rate={spec.mutation_rate:.2f} | seed={spec.seed} | "
            f"target_seed={target_seed} ==="
        )

        started = perf_counter()
        run = run_ga(random.Random(spec.seed), config=experiment_config, name=spec.label)
        elapsed = perf_counter() - started

        results.append(ExperimentResult(spec=spec, run=run, elapsed_seconds=elapsed))

        success_text = str(run.fitness_10_generation) if run.fitness_10_generation is not None else "-"
        print(
            f"Resumo {spec.label} | best_final={run.best_fitness}/10 | avg_final={run.history.avg_fitness_by_gen[-1]:.2f} | "
            f"fitness10_gen={success_text} | tempo={elapsed:.2f}s | stop={run.stop_reason}"
        )

    return results
