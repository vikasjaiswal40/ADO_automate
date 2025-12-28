# Makefile for PBI Creation Tool

.PHONY: help install run backend frontend test clean lint format

# Default target
help:
	@echo "PBI Creation Tool - Available commands:"
	@echo ""
	@echo "  make install     Install dependencies"
	@echo "  make run         Start both backend and frontend"
	@echo "  make backend     Start only the FastAPI backend"
	@echo "  make frontend    Start only the Streamlit frontend"
	@echo "  make test        Run tests"
	@echo "  make lint        Run linting"
	@echo "  make format      Format code"
	@echo "  make clean       Clean up cache files"
	@echo ""

# Install dependencies
install:
	@echo "📦 Installing dependencies..."
	pip install -r requirements.txt

# Start both services
run:
	@echo "🚀 Starting PBI Creation Tool..."
	python start_app.py

# Start backend only
backend:
	@echo "🚀 Starting FastAPI backend..."
	cd backend && python main.py

# Start frontend only
frontend:
	@echo "🎨 Starting Streamlit frontend..."
	cd frontend && streamlit run streamlit_app.py

# Run tests
test:
	@echo "🧪 Running tests..."
	pytest

# Run linting
lint:
	@echo "🔍 Running linters..."
	flake8 .
	@echo "✅ Linting complete"

# Format code
format:
	@echo "🎨 Formatting code..."
	black .
	isort .
	@echo "✅ Formatting complete"

# Clean up
clean:
	@echo "🧹 Cleaning up..."
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	find . -type d -name ".pytest_cache" -exec rm -rf {} +
	@echo "✅ Cleanup complete"

# Development setup
dev-install:
	@echo "🔧 Installing development dependencies..."
	pip install -r requirements.txt
	pip install pre-commit
	pre-commit install