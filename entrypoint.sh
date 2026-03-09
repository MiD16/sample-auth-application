#!/bin/sh
set -e

# Check Python version
echo "Using Python: $(python --version)"

# Create database migrations
echo "Creating database migrations..."
python ./manage.py makemigrations

# Run database migrations
echo "Applying database migrations..."
python ./manage.py migrate

# Collect static files
echo "Collecting static files..."
python ./manage.py collectstatic --noinput

echo "Creating Super User..."
python ./manage.py seed_admin

# Export database pool variables with defaults if not set
export DB_POOL_MAX_SIZE=${DB_POOL_MAX_SIZE:-10}
export DB_POOL_MIN_IDLE=${DB_POOL_MIN_IDLE:-2}
export DB_POOL_CONNECT_TIMEOUT=${DB_POOL_CONNECT_TIMEOUT:-30}
export DB_POOL_IDLE_TIMEOUT=${DB_POOL_IDLE_TIMEOUT:-600}
export DB_SSL_MODE=${DB_SSL_MODE:-disable}
export DB_MAX_LIFETIME=${DB_MAX_LIFETIME:-1800}