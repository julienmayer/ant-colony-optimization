"""
Basic usage example of Ant Colony Optimization
"""

import sys
import os
import numpy as np

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.aco import AntColonyOptimizer
from src.visualizer import ACOVisualizer


def main():
    print("=" * 70)
    print("🐜 Ant Colony Optimization - Basic Example")
    print("=" * 70)

    # Generate random cities
    num_cities = 30
    np.random.seed(42)
    cities = np.random.rand(num_cities, 2) * 100

    print(f"\nGenerated {num_cities} random cities")

    # Create optimizer (auto-stops on convergence)
    aco = AntColonyOptimizer(
        cities_coords=cities,
        num_ants=30,
        alpha=1.0,
        beta=2.5,
        evaporation_rate=0.5,
        Q=100.0,
        seed=42,
    )

    print("\nOptimization parameters:")
    print(f"  - Ants per iteration: {aco.num_ants}")
    print(f"  - Max iterations: {aco.num_iterations} (safety limit)")
    print(f"  - Convergence threshold: {aco.convergence_threshold} iterations")
    print(f"  - Alpha (pheromone): {aco.alpha}")
    print(f"  - Beta (distance): {aco.beta}")
    print(f"  - Evaporation rate: {aco.evaporation_rate}")
    print(f"  - Q (deposit): {aco.Q}")

    # Run optimization without visualization
    print("\nRunning optimization...")
    aco.optimize(verbose=True)

    # Print statistics
    print("\nStatistics:")
    stats = aco.get_statistics()
    for key, value in stats.items():
        print(f"  - {key}: {value}")

    # Visualize final result
    visualizer = ACOVisualizer(aco)
    print("\nDisplaying final result...")
    visualizer.plot_final_result()


if __name__ == "__main__":
    main()
