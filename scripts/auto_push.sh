#!/bin/bash

# Navigate to the project directory
cd "$(dirname "$0")/.."

# Add all changes
git add .

# Commit with a timestamp
timestamp=$(date "+%Y-%m-%d %H:%M:%S")
git commit -m "Auto-update: $timestamp"

# Push to origin main
git push origin main
