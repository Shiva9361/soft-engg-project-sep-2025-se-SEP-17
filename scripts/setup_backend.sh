#!/bin/bash

# Exit on error
set -e

# Install PostgreSQL
sudo apt-get update
sudo apt-get install -y postgresql libpq-dev

# Create PostgreSQL user and database
# Check if user and database exist before creating
if ! sudo -u postgres psql -c '\du' | grep -q 'shiva'; then
    sudo -u postgres psql -c "CREATE USER shiva WITH PASSWORD 'password';"
fi
if ! sudo -u postgres psql -c '\l' | grep -q 'bank_db'; then
    sudo -u postgres psql -c "CREATE DATABASE bank_db OWNER shiva;"
fi


# Create virtual environment
if [ ! -d "backend/app/venv" ]; then
    python3 -m venv backend/app/venv
fi

# Activate virtual environment
source backend/app/venv/bin/activate

# Install dependencies
pip install -r backend/requirements.txt

# Run database migrations
cd backend && ../backend/app/venv/bin/alembic upgrade head