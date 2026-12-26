# 🚀 Quick Start Guide

Get started with the Ant Colony TSP project in 5 minutes!

## Installation

```bash
git clone https://github.com/julienmayer/ant-colony-optimization.git
cd ant-colony-optimization
python3 -m pip install -r requirements.txt
```

## Run Your First Example

```bash
# Interactive demo with real-time visualization
python3 examples/realtime_visualization.py
```

Just press ENTER to use default values, and watch the algorithm optimize!

## Test Everything Works

```bash
python3 tests/test_aco.py
```

The runner prints the number of passed tests and returns a non-zero exit code on failure.

## Project Structure

```
ant-colony-optimization/
├── src/               # Core algorithm code
│   ├── aco.py         # Ant Colony Optimizer class
│   └── visualizer.py  # Visualization utilities
├── examples/          # Usage examples
│   ├── basic_example.py
│   └── realtime_visualization.py
├── tests/             # Unit tests
├── docs/              # Documentation
└── assets/            # Screenshots for portfolio
```

## Usage Examples

### Example 1: Basic Usage

```python
from src.aco import AntColonyOptimizer
import numpy as np

# Generate 30 random cities
cities = np.random.rand(30, 2) * 100

# Create optimizer
aco = AntColonyOptimizer(cities, num_ants=30, num_iterations=100)

# Run optimization
best_path, best_distance = aco.optimize()
print(f"Best distance: {best_distance:.2f}")
```

### Example 2: With Visualization

```python
from src.aco import AntColonyOptimizer
from src.visualizer import ACOVisualizer
import numpy as np

cities = np.random.rand(30, 2) * 100
aco = AntColonyOptimizer(cities)

# Real-time animation
visualizer = ACOVisualizer(aco, delay=150, fullscreen=True)
visualizer.animate()
```

### Example 3: Custom Parameters

```python
aco = AntColonyOptimizer(
    cities_coords=cities,
    num_ants=50,              # More exploration
    num_iterations=200,       # Better convergence
    alpha=1.0,                # Pheromone importance
    beta=2.5,                 # Distance importance
    evaporation_rate=0.5,     # Forgetting rate
    Q=100.0,                  # Deposit amount
    seed=42                   # Reproducibility
)
```

## Common Tasks

### Run tests
```bash
python3 tests/test_aco.py
```

### Run basic example
```bash
python3 examples/basic_example.py
```

### Run interactive demo
```bash
python3 examples/realtime_visualization.py
```

## For Your Portfolio

1. **Take screenshots** while running `realtime_visualization.py`
2. **Save to** `assets/screenshots/`
3. **Update README.md** with your info (name, GitHub, LinkedIn)
4. **Push to GitHub**
5. **Add portfolio page** linking to the repo


## Next Steps

- Read `README.md` for full documentation
- Check `docs/ALGORITHM.md` for algorithm details

## Quick Reference

**Key Classes:**
- `AntColonyOptimizer` - Main algorithm
- `ACOVisualizer` - Visualization

**Key Methods:**
- `aco.optimize()` - Run optimization
- `aco.get_statistics()` - Get results
- `visualizer.animate()` - Real-time viz
- `visualizer.plot_final_result()` - Static viz

**Key Parameters:**
- `num_ants` - Ants per iteration
- `num_iterations` - Total iterations
- `alpha` - Pheromone weight
- `beta` - Distance weight
- `evaporation_rate` - Forgetting rate

Enjoy! 🐜
