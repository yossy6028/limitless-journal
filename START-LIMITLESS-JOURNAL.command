#!/bin/bash
# Limitless Journal 起動スクリプト

cd "$(dirname "$0")"
source venv/bin/activate
PYTHONPATH=. python src/main.py
