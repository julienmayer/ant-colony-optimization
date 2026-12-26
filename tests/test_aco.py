"""
Unit tests for Ant Colony Optimization
"""

import numpy as np
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.aco import AntColonyOptimizer


class TestAntColonyOptimizer:
    """Test suite for AntColonyOptimizer class"""
    
    def setup_method(self):
        """Setup test fixtures"""
        self.cities = np.array([[0, 0], [1, 0], [1, 1], [0, 1]])
        self.aco = AntColonyOptimizer(
            cities_coords=self.cities,
            num_ants=5,
            num_iterations=10,
            seed=42
        )
    
    def test_initialization(self):
        """Test proper initialization of ACO"""
        assert self.aco.num_cities == 4
        assert self.aco.num_ants == 5
        assert self.aco.num_iterations == 10
        assert self.aco.best_distance == float('inf')
        assert self.aco.pheromones.shape == (4, 4)
        assert np.allclose(self.aco.pheromones, 0.1)
    
    def test_distance_matrix(self):
        """Test distance matrix calculation"""
        distances = self.aco.distances
        
        # Check symmetry
        assert np.allclose(distances, distances.T)
        
        # Check diagonal is zero
        assert np.all(np.diag(distances) == 0)
        
        # Check specific distances
        assert distances[0][1] == 1.0  # (0,0) to (1,0)
        assert np.isclose(distances[0][2], np.sqrt(2))  # (0,0) to (1,1)
    
    def test_construct_solution(self):
        """Test solution construction"""
        path, distance = self.aco._construct_solution()
        
        # Check path properties
        assert len(path) == self.aco.num_cities + 1  # Including return
        assert path[0] == path[-1]  # Starts and ends at same city
        assert len(set(path[:-1])) == self.aco.num_cities  # Visits all cities once
        assert distance > 0  # Distance is positive
    
    def test_evaporation_rate_validation(self):
        """Test evaporation rate validation"""
        try:
            AntColonyOptimizer(
                cities_coords=self.cities,
                evaporation_rate=1.5  # Invalid
            )
            assert False, "Should raise ValueError"
        except ValueError:
            pass
    
    def test_optimization(self):
        """Test full optimization process"""
        best_path, best_distance = self.aco.optimize(verbose=False)
        
        # Check results
        assert best_path is not None
        assert best_distance > 0
        assert len(self.aco.history_best) == 10
        
        # Check convergence (best distance should improve or stay same)
        assert self.aco.history_best[-1] <= self.aco.history_best[0]
    
    def test_statistics(self):
        """Test statistics generation"""
        self.aco.optimize(verbose=False)
        stats = self.aco.get_statistics()
        
        assert 'best_distance' in stats
        assert 'improvement_percent' in stats
        assert 'iterations_run' in stats
        assert stats['iterations_run'] == 10
    
    def test_reproducibility(self):
        """Independent instances must be reproducible on a nontrivial instance."""
        cities = np.random.default_rng(7).uniform(0, 100, size=(12, 2))
        aco1 = AntColonyOptimizer(cities, num_ants=3, num_iterations=12, seed=42)
        aco2 = AntColonyOptimizer(cities, num_ants=3, num_iterations=12, seed=42)

        # Interleaved execution must not consume another optimizer's RNG.
        for _ in range(12):
            assert aco1.step()
            assert aco2.step()
        assert aco1.best_path == aco2.best_path
        assert np.allclose(aco1.history_best, aco2.history_best)
        assert np.allclose(aco1.history_avg, aco2.history_avg)

    def test_rng_isolation(self):
        """The optimizer must not reset or consume NumPy's global RNG."""
        expected_rng = np.random.RandomState(23)
        np.random.seed(23)
        aco = AntColonyOptimizer(self.cities, num_ants=3, num_iterations=3, seed=42)
        aco.optimize(verbose=False)
        assert np.allclose(np.random.rand(5), expected_rng.rand(5))

    def test_invalid_inputs(self):
        for cities in ([], [[0, 0]], [[0, 0], [0, 0]],
                       [[0, 0], [float("nan"), 1]], [[0], [1]]):
            with np.testing.assert_raises(ValueError):
                AntColonyOptimizer(cities)
        for kwargs in (
            {"num_ants": 0}, {"num_iterations": 0}, {"num_ants": 1.5},
            {"alpha": -1}, {"beta": float("inf")}, {"Q": 0},
            {"evaporation_rate": 0}, {"evaporation_rate": float("nan")},
            {"convergence_threshold": -1},
        ):
            with np.testing.assert_raises(ValueError):
                AntColonyOptimizer(self.cities, **kwargs)

    def test_zero_evaporation_classic(self):
        """Zero evaporation is allowed without division by MMAS evaporation rate."""
        aco = AntColonyOptimizer(self.cities, evaporation_rate=0, use_mmas=False,
                                  num_iterations=4, seed=42)
        _, distance = aco.optimize(verbose=False)
        assert np.isfinite(distance)

    def test_high_exponent_probabilities(self):
        cities = [[0, 0], [0.01, 0], [2, 0], [0, 3]]
        aco = AntColonyOptimizer(cities, beta=1000, seed=7)
        probs = aco._calculate_probabilities(0, [1, 2, 3])
        assert np.all(np.isfinite(probs))
        assert np.isclose(probs.sum(), 1)
        assert np.argmax(probs) == 0

    def test_step_matches_batch(self):
        """The visual animation and batch optimization share one iteration engine."""
        cities = np.random.default_rng(3).uniform(0, 100, size=(9, 2))
        config = dict(num_ants=5, num_iterations=20, convergence_threshold=4, seed=42)
        batch = AntColonyOptimizer(cities, **config)
        stepped = AntColonyOptimizer(cities, **config)
        batch.optimize(verbose=False)
        while stepped.step():
            pass
        assert batch.best_path == stepped.best_path
        assert batch.current_iteration == stepped.current_iteration
        assert np.allclose(batch.history_best, stepped.history_best)
        assert np.allclose(batch.pheromones, stepped.pheromones)
        assert not stepped.step()


def run_tests():
    """Run all tests"""
    test_suite = TestAntColonyOptimizer()
    
    tests = [
        ('Initialization', test_suite.test_initialization),
        ('Distance Matrix', test_suite.test_distance_matrix),
        ('Solution Construction', test_suite.test_construct_solution),
        ('Evaporation Validation', test_suite.test_evaporation_rate_validation),
        ('Optimization', test_suite.test_optimization),
        ('Statistics', test_suite.test_statistics),
        ('Reproducibility', test_suite.test_reproducibility),
        ('RNG isolation', test_suite.test_rng_isolation),
        ('Invalid inputs', test_suite.test_invalid_inputs),
        ('Classic zero evaporation', test_suite.test_zero_evaporation_classic),
        ('High exponent probabilities', test_suite.test_high_exponent_probabilities),
        ('Step vs batch', test_suite.test_step_matches_batch),
    ]
    
    print("\n🧪 Running Tests...\n")
    passed = 0
    failed = 0
    
    for name, test in tests:
        try:
            test_suite.setup_method()
            test()
            print(f"✅ {name}")
            passed += 1
        except Exception as e:
            print(f"❌ {name}: {str(e)}")
            failed += 1
    
    print(f"\n{'='*50}")
    print(f"Results: {passed} passed, {failed} failed")
    print(f"{'='*50}\n")
    
    return failed == 0


if __name__ == "__main__":
    success = run_tests()
    exit(0 if success else 1)
