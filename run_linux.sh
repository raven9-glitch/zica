#!/bin/sh
DIR=$(cd "$(dirname "$0")" && pwd)
if [ -x "$HOME/zica-venv/bin/python" ]; then PY="$HOME/zica-venv/bin/python"; else PY=python3; fi
cd "$DIR"
exec "$PY" app/main_node.py
