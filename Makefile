.PHONY: help install test clean run-basic run-demo format lint

help:
	@echo "🐜 Ant Colony TSP - Available Commands:"
	@echo ""
	@echo "  make install     Install dependencies"
	@echo "  make test        Run unit tests"
	@echo "  make run-basic   Run basic example"
	@echo "  make run-demo    Run interactive demo"
	@echo "  make format      Format code with black"
	@echo "  make lint        Check code with flake8"
	@echo "  make clean       Remove build artifacts"
	@echo ""

install:
	pip install -r requirements.txt

test:
	python tests/test_aco.py

run-basic:
	python examples/basic_example.py

run-demo:
	python examples/realtime_visualization.py

format:
	black src/ examples/ tests/

lint:
	flake8 src/ examples/ tests/ --max-line-length=100

clean:
	find . -type d -name "__pycache__" -exec rm -r {} +
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type d -name "*.egg-info" -exec rm -r {} +
	rm -rf build/ dist/
