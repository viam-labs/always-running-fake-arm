#!/bin/sh
set -e
cd "$(dirname "$0")"

./setup.sh
venv/bin/python -m PyInstaller --onefile --name main --paths src src/main.py
tar -czf dist/archive.tar.gz meta.json dist/main
