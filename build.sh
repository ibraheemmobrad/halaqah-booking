#!/bin/bash

# Build script for production deployment
# This script is used by Render, Heroku, and other platforms

echo "Building Halaqah Booking System..."

# Install dependencies
pip install -r requirements.txt

# Initialize database
python3 << 'EOF'
from app import create_app
from app.models import db

app = create_app('production')
with app.app_context():
    db.create_all()
    print("Database initialized successfully")
EOF

echo "Build completed successfully!"
