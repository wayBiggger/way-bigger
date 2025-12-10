#!/bin/bash
# Docker entrypoint script for backend
# Runs migrations before starting the FastAPI app

set -e

echo "Running database migrations..."
python scripts/run_migrations.py

echo "Starting FastAPI application..."
exec "$@"
