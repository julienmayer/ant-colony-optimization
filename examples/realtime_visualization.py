"""
Real-time animated visualization example
"""

import sys
import os
import math
import numpy as np

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.aco import AntColonyOptimizer
from src.visualizer import ACOVisualizer


def get_int_input(prompt: str, default: int, min_val: int = 1) -> int:
    while True:
        try:
            user_input = input(f"{prompt} [{default}]: ").strip()
            if user_input == "":
                return default
            value = int(user_input)
            if value < min_val:
                print(f"  ⚠ Value too small (minimum: {min_val})")
                continue
            return value
        except ValueError:
            print("  ⚠ Please enter a valid integer")


def get_float_input(prompt: str, default: float, min_val: float = 0.0,
                    max_val: float = math.inf, strictly_positive: bool = False) -> float:
    while True:
        try:
            user_input = input(f"{prompt} [{default}]: ").strip()
            if user_input == "":
                return default
            value = float(user_input)
            if not math.isfinite(value) or value < min_val or value > max_val or (
                strictly_positive and value <= 0
            ):
                print("  ⚠ Please enter a value in the accepted range.")
                continue
            return value
        except ValueError:
            print("  ⚠ Please enter a valid number")


def main():
    print("\n" + "=" * 70)
    print("Ant Colony Optimization - Interactive Configuration")
    print("=" * 70)
    print("\nOptimized fullscreen interface with MMAS + Elitism")
    print("Auto-convergence: Stops automatically when converged")
    print("Visualization: Map + Convergence + Distribution")
    print("Pheromone gradient: Blue (low) → Yellow → Red (high)")
    print("\n👉 Press ENTER to keep default values\n")

    # Get configuration
    num_cities = get_int_input("🏙️  Number of cities", default=30, min_val=3)
    num_ants = get_int_input("🐜 Number of ants", default=30, min_val=1)
    num_iterations = get_int_input("🔄 Max iterations (safety limit)", default=10000, min_val=1)

    print("\n⚙️  ADVANCED PARAMETERS (leave empty for recommended values)")
    alpha = get_float_input("   Alpha (pheromone)", default=1.0, min_val=0.0)
    beta = get_float_input("   Beta (distance)", default=2.5, min_val=0.0)
    evaporation = get_float_input("   Evaporation (0 < ρ ≤ 1)", default=0.5, max_val=1.0, strictly_positive=True)
    Q = get_float_input("   Q (deposit)", default=100.0, strictly_positive=True)

    delay = get_int_input("\n🎬 Animation delay (ms)", default=150, min_val=10)
    seed = get_int_input("🎲 Random seed", default=42, min_val=1)

    print(f"\n{'='*70}")
    print("Generating cities and starting animation...")
    print(f"{'='*70}\n")

    # Generate cities
    np.random.seed(seed)
    cities = np.random.rand(num_cities, 2) * 100

    # Create optimizer with MMAS + Elitism (recommended)
    aco = AntColonyOptimizer(
        cities_coords=cities,
        num_ants=num_ants,
        num_iterations=num_iterations,
        alpha=alpha,
        beta=beta,
        evaporation_rate=evaporation,
        Q=Q,
        elitism=True,
        use_mmas=True,
        seed=seed,
    )

    # Create visualizer and animate
    visualizer = ACOVisualizer(aco, delay=delay, fullscreen=True)
    visualizer.animate()

    # Print final statistics
    print("\n" + "=" * 70)
    print("Final Statistics:")
    print("=" * 70)
    stats = aco.get_statistics()
    for key, value in stats.items():
        print(f"  - {key}: {value}")
    print("=" * 70)


if __name__ == "__main__":
    main()
