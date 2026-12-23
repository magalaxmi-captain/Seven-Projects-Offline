#!/bin/bash
set -e
cd "$(dirname "$0")"
export PYTHONPATH="$PWD/runtime"
if [ -f upload/bin/avrdude ]; then chmod +x upload/bin/avrdude; fi
exec python3.12 -s "${1:-main.py}"
