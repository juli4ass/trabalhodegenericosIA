from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path

from experiments import ExperimentResult
from individual import Individual


def _format_individual(individual: Sequence[int]) -> str:
    return "[" + ", ".join(str(value) for value in individual) + "]"


def _format_tail_lines(
    best_fitness_by_gen: Sequence[int],
    avg_fitness_by_gen: Sequence[float],
    diversity_by_gen: Sequence[int],
    best_individual_by_gen: Sequence[Individual],
    *,
    tail_size: int = 5,
) -> list[str]:
    total = len(best_fitness_by_gen)
    start = max(0, total - tail_size)
    lines: list[str] = []
    for index in range(start, total):
        lines.append(
            f"G{index + 1:03d} | best={best_fitness_by_gen[index]:>2} | avg={avg_fitness_by_gen[index]:>4.2f} | "
            f"div={diversity_by_gen[index]:>2} | {_format_individual(best_individual_by_gen[index])}"
        )
    return lines


def plot_experiment_suite(
    results: Sequence[ExperimentResult],
    *,
    output_path: str = "ga_suite.png",
    show: bool = True,
) -> Path:
    try:
        import matplotlib.pyplot as plt
    except ModuleNotFoundError as exc:
        raise RuntimeError("matplotlib is required for graph generation.") from exc

    if len(results) != 3:
        raise ValueError("This visual layout expects exactly three experiments.")

    max_diversity = max(max(result.run.history.diversity_by_gen, default=1) for result in results)

    plt.style.use("seaborn-v0_8-whitegrid")
    figure = plt.figure(figsize=(24, 13), constrained_layout=True)
    grid = figure.add_gridspec(3, 3, height_ratios=[3.2, 2.3, 2.4], wspace=0.18, hspace=0.2)

    figure.suptitle(
        "Algoritmo Genético: comparação de três experimentos com mutações diferentes",
        fontsize=18,
        fontweight="bold",
    )

    for column, experiment in enumerate(results):
        spec = experiment.spec
        run = experiment.run
        generations = list(range(1, len(run.history.best_fitness_by_gen) + 1))
        generation_limit = max(1, len(generations))

        axis_fitness = figure.add_subplot(grid[0, column])
        axis_diversity = figure.add_subplot(grid[1, column])
        axis_text = figure.add_subplot(grid[2, column])

        axis_fitness.plot(
            generations,
            run.history.best_fitness_by_gen,
            label="Melhor fitness",
            color=spec.color,
            linewidth=2.6,
            marker="o",
            markersize=3.4,
        )
        axis_fitness.plot(
            generations,
            run.history.avg_fitness_by_gen,
            label="Fitness médio",
            color="#f28e2b",
            linewidth=2.2,
            linestyle="--",
        )
        axis_fitness.set_title(f"{spec.label} | mut={spec.mutation_rate:.2f} | seed={spec.seed}", fontsize=11)
        axis_fitness.set_xlabel("Geração", fontsize=10)
        axis_fitness.set_ylabel("Fitness", fontsize=10)
        axis_fitness.set_ylim(0, 10.5)
        axis_fitness.set_xlim(1, generation_limit)
        axis_fitness.grid(True, linestyle="--", alpha=0.3)
        axis_fitness.tick_params(axis="both", labelsize=9)
        axis_fitness.legend(loc="lower right", fontsize=8, frameon=True)

        axis_diversity.plot(
            generations,
            run.history.diversity_by_gen,
            color="#2ca02c",
            linewidth=2.3,
        )
        axis_diversity.fill_between(generations, run.history.diversity_by_gen, color="#2ca02c", alpha=0.12)
        axis_diversity.set_title("Diversidade da população", fontsize=11)
        axis_diversity.set_xlabel("Geração", fontsize=10)
        axis_diversity.set_ylabel("Indivíduos distintos", fontsize=10)
        axis_diversity.set_ylim(0, max_diversity + 1)
        axis_diversity.set_xlim(1, generation_limit)
        axis_diversity.grid(True, linestyle="--", alpha=0.3)
        axis_diversity.tick_params(axis="both", labelsize=9)

        axis_text.axis("off")
        axis_text.set_title("Resumo final e últimas gerações", fontsize=11)
        tail_lines = _format_tail_lines(
            run.history.best_fitness_by_gen,
            run.history.avg_fitness_by_gen,
            run.history.diversity_by_gen,
            run.history.best_individual_by_gen,
            tail_size=5,
        )
        lines = [
            f"Tempo: {experiment.elapsed_seconds:.2f}s | Best final: {run.best_fitness}/10",
            f"Geração do 10: {run.fitness_10_generation if run.fitness_10_generation is not None else '-'} | Parada: {run.stop_reason}",
            f"Melhor ind.: {_format_individual(run.best_individual)}",
            "",
            "Últimas gerações:",
            *tail_lines,
        ]
        axis_text.text(
            0.02,
            0.98,
            "\n".join(lines),
            va="top",
            ha="left",
            family="monospace",
            fontsize=8.5,
            linespacing=1.15,
            bbox={"boxstyle": "round,pad=0.35", "facecolor": "#f7f7f7", "edgecolor": spec.color, "linewidth": 1.0},
        )

    output = Path(output_path)
    figure.savefig(output, dpi=180)

    if show:
        plt.show()
    else:
        plt.close(figure)

    return output
