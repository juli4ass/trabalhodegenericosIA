from __future__ import annotations

import argparse

from experiments import build_default_experiments, run_experiment_suite
from ga_core import GAConfig
from visual import plot_experiment_suite


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Simulação visual e analítica de um Algoritmo Genético com três experimentos comparativos."
    )
    parser.add_argument("--seed", type=int, default=None, help="Semente-base para reproduzir os três experimentos.")
    parser.add_argument("--target-seed", type=int, default=None, help="Semente específica da sequência-alvo secreta.")
    parser.add_argument("--population", type=int, default=20, help="Tamanho da população inicial.")
    parser.add_argument("--generations", type=int, default=300, help="Número máximo de gerações por experimento.")
    parser.add_argument("--stagnation", type=int, default=40, help="Limite de gerações sem melhora antes da parada.")
    parser.add_argument("--crossover-points", type=int, choices=(1, 2), default=2, help="Quantidade de pontos de crossover.")
    parser.add_argument("--elite-k", type=int, default=1, help="Quantidade de elites preservadas por geração.")
    parser.add_argument("--log-every", type=int, default=10, help="Frequência de impressão do progresso em gerações.")
    parser.add_argument("--output", default="ga_suite.png", help="Arquivo da figura final.")
    parser.add_argument("--show", dest="show", action="store_true", default=True, help="Mostra a janela do matplotlib ao final.")
    parser.add_argument("--no-show", dest="show", action="store_false", help="Não abre a janela do matplotlib.")
    parser.add_argument("--debug-target", action="store_true", help="Exibe a sequência-alvo secreta ao final.")
    parser.add_argument("--verbose", action="store_true", help="Mostra o estado resumido de cada geração em todos os experimentos.")
    return parser


def main() -> None:
    args = build_parser().parse_args()

    base_config = GAConfig(
        pop_size=args.population,
        max_generations=args.generations,
        stagnation_generations=args.stagnation,
        crossover_points=args.crossover_points,
        elite_k=args.elite_k,
        log_every=args.log_every,
        verbose=args.verbose,
    )

    specs, shared_target_seed = build_default_experiments(
        base_seed=args.seed,
        target_seed=args.target_seed,
    )

    results = run_experiment_suite(
        base_config=base_config,
        specs=specs,
        target_seed=shared_target_seed,
    )

    print("\nResumo comparativo")
    print("Experimento | Mutação | Seed      | Best final | Gen 10 | Tempo(s) | Parada")
    print("------------+---------+-----------+------------+--------+----------+------------")
    for result in results:
        success_generation = result.run.fitness_10_generation if result.run.fitness_10_generation is not None else "-"
        print(
            f"{result.spec.label:<11} | {result.spec.mutation_rate:>7.2f} | {result.spec.seed:>9} | "
            f"{result.run.best_fitness:>10} | {success_generation:>6} | {result.elapsed_seconds:>8.2f} | {result.run.stop_reason}"
        )

    if args.debug_target:
        print(f"\nSequência-alvo secreta (única para os três experimentos): {results[0].run.target}")

    output_path = plot_experiment_suite(
        results,
        output_path=args.output,
        show=args.show,
    )
    print(f"\nFigura salva em: {output_path}")


if __name__ == "__main__":
    main()
