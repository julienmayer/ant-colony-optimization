"""
Benchmark ACO sans interface graphique
"""

import sys
import os
import time
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.aco import AntColonyOptimizer


def benchmark(num_cities=30, num_ants=30, seed=42):
    print("=" * 70)
    print(f"🐜 Benchmark ACO - {num_cities} villes")
    print("=" * 70)

    # Générer villes
    cities = np.random.default_rng(seed).uniform(0, 100, size=(num_cities, 2))

    # Créer optimizer
    aco = AntColonyOptimizer(
        cities_coords=cities,
        num_ants=num_ants,
        seed=seed,
    )

    print("\nParamètres:")
    print(f"  - Villes: {num_cities}")
    print(f"  - Fourmis: {num_ants}")
    print(f"  - Seuil convergence: {aco.convergence_threshold} itérations")
    print("  - Mode: MMAS + Élitisme")

    # Benchmark
    print("\n⏱️  Optimisation en cours...\n")
    start_time = time.time()
    best_path, best_distance = aco.optimize(verbose=True)
    end_time = time.time()

    elapsed = end_time - start_time

    # Résultats
    print(f"\n✓ Terminé en {elapsed:.2f}s")
    print("\nRésultats:")
    print(f"  - Itérations: {aco.current_iteration}")
    print(f"  - Meilleure distance: {best_distance:.2f}")
    print(f"  - Distance initiale: {aco.history_best[0]:.2f}")
    print(
        f"  - Amélioration: {((aco.history_best[0] - best_distance) / aco.history_best[0] * 100):.1f}%"
    )
    print(f"  - Vitesse: {aco.current_iteration / elapsed:.1f} iter/s")

    print(f"\n📍 Meilleur chemin trouvé ({num_cities} villes):")
    if num_cities <= 30:
        print(f"  {' → '.join(map(str, best_path))}")
    else:
        print(f"  {' → '.join(map(str, best_path[:10]))} → ... → {' → '.join(map(str, best_path[-3:]))}")
        print(f"  (affichage tronqué: 10 premières + 3 dernières villes)")

    stats = aco.get_statistics()
    print(f"\n📊 Statistiques:")
    for key, value in stats.items():
        if isinstance(value, float):
            print(f"  - {key}: {value:.2f}")
        else:
            print(f"  - {key}: {value}")

    print("=" * 70)
    return elapsed, best_distance


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Benchmark ACO")
    parser.add_argument("--cities", type=int, default=30, help="Nombre de villes")
    parser.add_argument("--ants", type=int, default=30, help="Nombre de fourmis")
    parser.add_argument("--seed", type=int, default=42, help="Seed aléatoire")

    args = parser.parse_args()

    benchmark(args.cities, args.ants, args.seed)
