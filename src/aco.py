"""
Ant Colony Optimization Algorithm Implementation
"""

from numbers import Integral, Real
from typing import List, Tuple, Optional
import numpy as np


class AntColonyOptimizer:
    """
    Ant Colony Optimization algorithm for solving the Traveling Salesman Problem.

    This implementation uses Max-Min Ant System (MMAS) with optional elitism
    to find near-optimal solutions while preventing stagnation.

    Parameters
    ----------
    cities_coords : np.ndarray
        Array of shape (n_cities, 2) containing city coordinates
    num_ants : int, default=20
        Number of ants per iteration
    num_iterations : int, default=10000
        Maximum iterations (safety limit). Algorithm stops early on convergence.
    alpha : float, default=1.0
        Pheromone importance factor (α)
    beta : float, default=2.0
        Distance importance factor (β)
    evaporation_rate : float, default=0.5
        Pheromone evaporation rate (ρ), must be in (0, 1] for MMAS, or [0, 1] otherwise
    Q : float, default=100.0
        Pheromone deposit constant
    elitism : bool, default=True
        If True, only the best ant deposits pheromones (recommended)
        If False, all ants deposit pheromones (classic Ant System)
    use_mmas : bool, default=True
        If True, apply Max-Min bounds to pheromones to prevent stagnation
        τ_min and τ_max are dynamically calculated based on best solution
    convergence_threshold : Optional[int], default=None
        Number of iterations without improvement before stopping
        If None, automatically calculated as max(15, num_cities * 1.5)
        Set to 0 to disable auto-convergence
    seed : Optional[int], default=None
        Random seed for reproducibility

    Attributes
    ----------
    best_path : List[int]
        Best tour found
    best_distance : float
        Distance of the best tour
    history_best : List[float]
        History of best distances per iteration
    history_avg : List[float]
        History of average distances per iteration
    history_worst : List[float]
        History of worst distances per iteration

    Examples
    --------
    >>> import numpy as np
    >>> cities = np.random.rand(20, 2) * 100
    >>> aco = AntColonyOptimizer(cities, num_ants=25)
    >>> best_path, best_distance = aco.optimize()
    >>> print(f"Best distance: {best_distance:.2f}")

    >>> # Use classic Ant System without MMAS
    >>> aco_classic = AntColonyOptimizer(cities, elitism=False, use_mmas=False)
    >>> best_path, best_distance = aco_classic.optimize()
    """

    def __init__(
        self,
        cities_coords: np.ndarray,
        num_ants: int = 20,
        num_iterations: int = 10000,
        alpha: float = 1.0,
        beta: float = 2.0,
        evaporation_rate: float = 0.5,
        Q: float = 100.0,
        elitism: bool = True,
        use_mmas: bool = True,
        convergence_threshold: Optional[int] = None,
        seed: Optional[int] = None,
    ):
        coords = np.array(cities_coords, dtype=float, copy=True)
        if coords.ndim != 2 or coords.shape[1] != 2 or len(coords) < 2:
            raise ValueError("cities_coords must contain at least two 2D coordinates")
        if not np.all(np.isfinite(coords)):
            raise ValueError("City coordinates must be finite")
        if len(np.unique(coords, axis=0)) != len(coords):
            raise ValueError("City coordinates must be distinct")

        for name, value in (("num_ants", num_ants), ("num_iterations", num_iterations)):
            if isinstance(value, bool) or not isinstance(value, Integral) or value < 1:
                raise ValueError(f"{name} must be a positive integer")
        if convergence_threshold is not None and (
            isinstance(convergence_threshold, bool)
            or not isinstance(convergence_threshold, Integral)
            or convergence_threshold < 0
        ):
            raise ValueError("convergence_threshold must be a non-negative integer")

        for name, value in (("alpha", alpha), ("beta", beta), ("Q", Q),
                            ("evaporation_rate", evaporation_rate)):
            if not isinstance(value, Real) or not np.isfinite(value) or value < 0:
                raise ValueError(f"{name} must be finite and non-negative")
        if Q == 0:
            raise ValueError("Q must be positive")
        if evaporation_rate > 1 or (use_mmas and evaporation_rate == 0):
            raise ValueError("Evaporation rate must be in (0, 1] with MMAS or [0, 1] otherwise")

        self.rng = np.random.default_rng(seed)
        self.cities_coords = coords
        self.num_cities = len(coords)

        # Convergence adaptative : plus de villes = plus d'itérations nécessaires
        if convergence_threshold is None:
            convergence_threshold = max(15, int(self.num_cities * 1.5))
        self.num_ants = num_ants
        self.num_iterations = num_iterations
        self.alpha = alpha
        self.beta = beta
        self.evaporation_rate = evaporation_rate
        self.Q = Q
        self.elitism = elitism
        self.use_mmas = use_mmas
        self.convergence_threshold = convergence_threshold

        self.distances = self._calculate_distance_matrix()
        off_diagonal = self.distances[~np.eye(self.num_cities, dtype=bool)]
        if not np.all(np.isfinite(off_diagonal)) or np.any(off_diagonal <= 0):
            raise ValueError("Distances must be finite and positive between distinct cities")

        # Initialisation des phéromones à une petite valeur pour meilleure visualisation
        self.pheromones = np.ones((self.num_cities, self.num_cities)) * 0.1

        self.best_path: Optional[List[int]] = None
        self.best_distance = float("inf")
        self.history_best: List[float] = []
        self.history_avg: List[float] = []
        self.history_worst: List[float] = []

        self._current_iteration = 0
        self._current_paths: List[Tuple[List[int], float]] = []
        self.iterations_without_improvement = 0

    @property
    def current_iteration(self) -> int:
        """Get the current iteration number."""
        return self._current_iteration

    @current_iteration.setter
    def current_iteration(self, value: int):
        """Set the current iteration number."""
        self._current_iteration = value

    @property
    def current_paths(self) -> List[Tuple[List[int], float]]:
        """Get the current paths from all ants."""
        return self._current_paths

    @current_paths.setter
    def current_paths(self, value: List[Tuple[List[int], float]]):
        """Set the current paths."""
        self._current_paths = value

    def construct_solution(self) -> Tuple[List[int], float]:
        """
        Construct a solution (tour) using one ant.

        Returns
        -------
        path : List[int]
            The tour path
        distance : float
            The total distance of the tour
        """
        return self._construct_solution()

    def update_pheromones(self, all_paths: List[Tuple[List[int], float]]):
        """
        Update pheromone levels using evaporation and deposition.

        Parameters
        ----------
        all_paths : List[Tuple[List[int], float]]
            List of (path, distance) tuples from all ants
        """
        self._update_pheromones(all_paths)

    def _calculate_distance_matrix(self) -> np.ndarray:
        """Calculate Euclidean distance matrix between all cities."""
        distances = np.zeros((self.num_cities, self.num_cities))
        for i in range(self.num_cities):
            for j in range(self.num_cities):
                if i != j:
                    distances[i][j] = np.linalg.norm(
                        self.cities_coords[i] - self.cities_coords[j]
                    )
        return distances

    def _calculate_probabilities(
        self, current_city: int, unvisited: List[int]
    ) -> np.ndarray:
        """
        Calculate transition probabilities for unvisited cities.

        Uses the formula:
        P(i→j) = [τ(i,j)^α × η(i,j)^β] / Σ[τ(i,k)^α × η(i,k)^β]

        where τ is pheromone level and η is visibility (1/distance).
        """
        pheromone = self.pheromones[current_city, unvisited]
        distances = self.distances[current_city, unvisited]
        # Log-space weights keep high exponents from overflowing or underflowing.
        # An evaporated edge may have zero pheromone, giving it zero weight.
        with np.errstate(divide="ignore", over="ignore", invalid="ignore"):
            log_weights = -self.beta * np.log(distances)
            if self.alpha:
                log_weights += self.alpha * np.log(pheromone)
            maximum = np.max(log_weights)
            if not np.isfinite(maximum):
                return np.full(len(unvisited), 1.0 / len(unvisited))
            weights = np.exp(log_weights - maximum)
        return weights / np.sum(weights)

    def _construct_solution(self) -> Tuple[List[int], float]:
        """Construct a solution (tour) using one ant."""
        start_city = int(self.rng.integers(self.num_cities))
        path = [start_city]
        unvisited = list(range(self.num_cities))
        unvisited.remove(start_city)

        current_city = start_city
        total_distance = 0.0

        while unvisited:
            probabilities = self._calculate_probabilities(current_city, unvisited)
            next_city_idx = int(self.rng.choice(len(unvisited), p=probabilities))
            next_city = unvisited[next_city_idx]

            path.append(next_city)
            total_distance += self.distances[current_city][next_city]

            unvisited.remove(next_city)
            current_city = next_city

        # Return to start
        total_distance += self.distances[current_city][start_city]
        path.append(start_city)

        return path, total_distance

    def _update_pheromones(self, all_paths: List[Tuple[List[int], float]]):
        """
        Update pheromone levels using evaporation and deposition.

        Implements Max-Min Ant System (MMAS) with optional elitism:
        - Evaporation: τ(i,j) = (1 - ρ) × τ(i,j)
        - Deposition: Only best ant deposits if elitism=True, all ants otherwise
        - Bounds: τ_min ≤ τ(i,j) ≤ τ_max to prevent stagnation
        """
        # Evaporation
        self.pheromones *= 1 - self.evaporation_rate

        # Deposition
        if self.elitism:
            best_path_iteration = min(all_paths, key=lambda x: x[1])
            path, distance = best_path_iteration
            pheromone_deposit = self.Q / distance

            for i in range(len(path) - 1):
                self.pheromones[path[i]][path[i + 1]] += pheromone_deposit
                self.pheromones[path[i + 1]][path[i]] += pheromone_deposit
        else:
            for path, distance in all_paths:
                pheromone_deposit = self.Q / distance
                for i in range(len(path) - 1):
                    self.pheromones[path[i]][path[i + 1]] += pheromone_deposit
                    self.pheromones[path[i + 1]][path[i]] += pheromone_deposit

        # Max-Min Ant System bounds
        if self.use_mmas and self.best_distance < float("inf"):
            tau_max = self.Q / (self.evaporation_rate * self.best_distance)
            tau_min = tau_max / (2 * self.num_cities)
            self.pheromones = np.clip(self.pheromones, tau_min, tau_max)

    def step(self) -> bool:
        """Run one iteration, returning False when a stopping condition is met."""
        if self._current_iteration >= self.num_iterations or (
            self.convergence_threshold > 0
            and self.iterations_without_improvement >= self.convergence_threshold
        ):
            return False

        self._current_iteration += 1
        all_paths = []
        iteration_improved = False
        for _ in range(self.num_ants):
            path, distance = self._construct_solution()
            all_paths.append((path, distance))
            if distance < self.best_distance:
                self.best_path = path
                self.best_distance = distance
                iteration_improved = True

        if iteration_improved:
            self.iterations_without_improvement = 0
        else:
            self.iterations_without_improvement += 1

        self._current_paths = all_paths
        distances = [distance for _, distance in all_paths]
        self._update_pheromones(all_paths)
        self.history_best.append(self.best_distance)
        self.history_avg.append(float(np.mean(distances)))
        self.history_worst.append(float(np.max(distances)))
        return True

    def optimize(self, verbose: bool = True) -> Tuple[List[int], float]:
        """
        Run the optimization algorithm.

        Parameters
        ----------
        verbose : bool, default=True
            If True, print progress information

        Returns
        -------
        best_path : List[int]
            Best tour found
        best_distance : float
            Distance of the best tour
        """
        while self.step():
            iteration = self._current_iteration - 1
            if verbose and iteration % 10 == 0:
                print(
                    f"Iter {self._current_iteration:4d} | "
                    f"Best: {self.best_distance:7.2f} | "
                    f"Avg: {self.history_avg[-1]:7.2f} | "
                    f"Plateau: {self.iterations_without_improvement}/{self.convergence_threshold}"
                )

        if verbose:
            if (self.convergence_threshold > 0
                    and self.iterations_without_improvement >= self.convergence_threshold):
                print(f"\n✓ Convergence atteinte après {self._current_iteration} itérations")
            print("\nOptimization complete!")
            print(f"Best distance: {self.best_distance:.2f}")
            if self.history_best:
                improvement = (
                    (self.history_best[0] - self.best_distance)
                    / self.history_best[0]
                    * 100
                )
                print(f"Improvement: {improvement:.1f}%")

        if self.best_path is None:
            raise RuntimeError("No solution found during optimization")

        return self.best_path, self.best_distance

    def get_statistics(self) -> dict:
        """
        Get optimization statistics.

        Returns
        -------
        dict
            Dictionary containing optimization statistics
        """
        if not self.history_best:
            return {}

        return {
            "best_distance": self.best_distance,
            "initial_distance": self.history_best[0],
            "improvement_percent": (
                (self.history_best[0] - self.best_distance) / self.history_best[0] * 100
            ),
            "iterations_run": len(self.history_best),
            "final_avg_distance": self.history_avg[-1] if self.history_avg else None,
            "convergence_iteration": self.history_best.index(self.best_distance) + 1,
        }
