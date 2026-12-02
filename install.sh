#!/usr/bin/env bash
set -e
echo "=== Vision Pilot installer ==="
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
echo "Done! Run: source .venv/bin/activate && python main.py"
