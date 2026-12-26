"""
Ant Colony Optimization for Traveling Salesman Problem
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

A Python implementation of the Ant Colony Optimization algorithm
to solve the Traveling Salesman Problem.

Basic usage:
    >>> from src.aco import AntColonyOptimizer
    >>> import numpy as np
    >>> cities = np.random.rand(20, 2) * 100
    >>> aco = AntColonyOptimizer(cities)
    >>> best_path, best_distance = aco.optimize()

:copyright: (c) 2026
:license: MIT
"""

__version__ = "1.0.0"
__author__ = "Julien Mayer"

from src.aco import AntColonyOptimizer
from src.visualizer import ACOVisualizer

__all__ = ["AntColonyOptimizer", "ACOVisualizer"]
