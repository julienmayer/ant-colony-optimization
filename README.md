# 🐜 Ant Colony Optimization for TSP

[![Python](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)

An educational implementation of the **Ant Colony Optimization** (ACO) algorithm for solving the **Traveling Salesman Problem** (TSP), featuring real-time animated visualization and comprehensive documentation.

## 🎬 Demo

![Algorithm Visualization](assets/screenshots/Figure_1.png)

_Example best-known tour and convergence curve on synthetic coordinates (seed 42)._

## 🌟 Features

- ✨ **Clean, modular architecture** with separation of concerns
- 🎬 **Real-time animated visualization** with fullscreen support
- 📊 **Comprehensive statistics** and convergence analysis
- 🔧 **Highly configurable** parameters (α, β, ρ, Q)
- 📚 **Well-documented** code with docstrings and type hints
- 🧪 **Reproducible results** with random seed support

## 📋 Table of Contents

- [Installation](#installation)
- [Quick Start](#quick-start)
- [Usage Examples](#usage-examples)
- [Algorithm Overview](#algorithm-overview)
- [Parameters Guide](#parameters-guide)
- [Project Structure](#project-structure)
- [Contributing](#contributing)
- [License](#license)

## 🚀 Installation

### Requirements

- Python 3.8 or higher
- numpy >= 1.21.0
- matplotlib >= 3.4.0

### Install from source

```bash
git clone https://github.com/julienmayer/ant-colony-optimization.git
cd ant-colony-optimization
python -m pip install -r requirements.txt
```

### Install as package (optional)

```bash
python -m pip install -e .
```

## ⚡ Quick Start

```python
import numpy as np
from src.aco import AntColonyOptimizer
from src.visualizer import ACOVisualizer

# Generate random cities
cities = np.random.default_rng(42).uniform(0, 100, size=(30, 2))

# Create and run optimizer (auto-stops on convergence)
aco = AntColonyOptimizer(cities_coords=cities, num_ants=30, seed=42)

# Optimize
best_path, best_distance = aco.optimize()
print(f"Best distance: {best_distance:.2f}")

# Visualize result
visualizer = ACOVisualizer(aco)
visualizer.plot_final_result()
```

## 📖 Usage Examples

### 1. Basic Usage

```bash
python examples/basic_example.py
```

Simple optimization with final result visualization.

### 2. Interactive Real-time Visualization

```bash
python examples/realtime_visualization.py
```

Full interactive interface with:

- Configurable parameters
- Real-time animation
- Pheromone trail visualization
- Convergence plots
- Distribution histograms

### 3. Custom Configuration

```python
from src.aco import AntColonyOptimizer

# Max-Min Ant System with elitism (recommended)
aco = AntColonyOptimizer(
    cities_coords=cities,
    num_ants=50,
    num_iterations=200,
    alpha=1.0,
    beta=2.5,
    evaporation_rate=0.5,
    Q=100.0,
    elitism=True,      # Only best ant deposits
    use_mmas=True,     # Apply bounds
    seed=42
)

best_path, best_distance = aco.optimize(verbose=True)
stats = aco.get_statistics()
```

## 🧠 Algorithm Overview

This implementation uses the **Max-Min Ant System (MMAS)**, an improved variant of ACO that prevents stagnation by applying pheromone bounds.

### Key Features

**Elitism**: Only the best ant deposits pheromones, avoiding accumulation on suboptimal paths.

**Pheromone Bounds**: 
- τ_max = Q / (ρ × L_best) - prevents excessive concentration
- τ_min = τ_max / (2n) - ensures continued exploration

**Visualization**: Pheromone gradient (blue→green→yellow→red) directly shows the best path emergence.

For more details, see [Algorithm Documentation](docs/ALGORITHM.md).

## 🎛️ Parameters Guide

| Parameter                 | Symbol | Range    | Default       | Effect                                |
| ------------------------- | ------ | -------- | ------------- | ------------------------------------- |
| **alpha**                 | α      | [0, ∞)   | 1.0           | ↑ Follow pheromones more              |
| **beta**                  | β      | [0, ∞)   | 2.0           | ↑ Prefer shorter distances            |
| **evaporation_rate**      | ρ      | (0, 1] with MMAS; [0, 1] otherwise | 0.5           | ↑ Forget old trails faster            |
| **Q**                     | Q      | (0, ∞)   | 100.0         | ↑ Deposit more pheromones             |
| **num_ants**              | m      | [1, ∞)   | 20            | ↑ More exploration                    |
| **num_iterations**        | n      | [1, ∞)   | 10000         | Max iterations (safety limit only)    |
| **elitism**               | -      | bool     | True          | Only best ant deposits (recommended)  |
| **use_mmas**              | -      | bool     | True          | Apply τ_min/τ_max bounds (prevents stagnation) |
| **convergence_threshold** | -      | [0, ∞)   | auto (max(15, n×1.5)) | Auto-stop after N iter without improvement (0=disabled) |

### 💡 Tips for Better Results

**To find better solutions:**

- Increase `num_ants` (more exploration)
- Increase `beta` (prefer short paths)
- Increase `evaporation_rate` (avoid local optima)

**To converge faster:**

- Increase `alpha` (follow good trails)
- Decrease `evaporation_rate` (keep memory)
- Increase `Q` (reinforce good solutions)
- Decrease `convergence_threshold` (stop earlier)

## 📁 Project Structure

```
ant-colony-optimization/
├── src/
│   ├── __init__.py          # Package initialization
│   ├── aco.py               # Core ACO algorithm
│   └── visualizer.py        # Visualization utilities
├── examples/
│   ├── basic_example.py     # Simple usage example
│   └── realtime_visualization.py  # Interactive demo
├── docs/
│   └── ALGORITHM.md         # Detailed algorithm documentation
├── tests/
│   └── test_aco.py          # Unit tests
├── assets/
│   └── screenshots/         # Demo images
├── .gitignore
├── LICENSE                  # MIT License
├── README.md               # This file
├── requirements.txt        # Dependencies
└── setup.py               # Package setup
```

## 🔬 Reproducing results

The optimizer is a heuristic: it returns a best-known tour, not a proof of
global optimality. Use a fixed seed for reproducibility. Coordinates must be
finite and distinct; MMAS requires a positive evaporation rate.

Run the included headless benchmark and tests:

```bash
python benchmark.py --cities 30 --ants 30 --seed 42
python tests/test_aco.py
```

The benchmark prints the elapsed time, best distance, improvement and iteration
count. Runtime and solution quality depend on the machine, seed and instance;
no universal speed or optimality result is claimed.

## 🎓 Educational Value

This implementation is designed for:

- **Learning**: Clean, well-documented code with explanations
- **Research**: Reproducible results with configurable parameters
- **Teaching**: Visual demonstrations of metaheuristic optimization
- **Portfolio**: A documented algorithm, visualization and reproducible tests

## 📚 References

- Dorigo, M., & Stützle, T. (2004). _Ant Colony Optimization_. MIT Press.
- Dorigo, M., Maniezzo, V., & Colorni, A. (1996). Ant system: optimization by a colony of cooperating agents.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.


## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 👤 Author

Julien Mayer

- GitHub: [@JulienMayer](https://github.com/JulienMayer)

## ⭐ Show your support

Give a ⭐️ if this project helped you!

---

_Made with ❤️ and 🐜_
