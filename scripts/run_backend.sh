#!/bin/bash

# Exit on error
set -e

# Create virtual environment
python3 -m venv backend/app/venv

# Activate virtual environment
source backend/app/venv/bin/activate

# Install dependencies
pip install -r backend/requirements.txt

# Run the backend server
cd backend && uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
