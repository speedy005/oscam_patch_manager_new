#!/usr/bin/env bash
cd "$(dirname "$0")" || exit 1
if [ -x .venv-wsl/bin/python ]; then
    python_cmd=.venv-wsl/bin/python
elif [ -x .venv/bin/python ]; then
    python_cmd=.venv/bin/python
else
    python_cmd=python3
fi
exec "$python_cmd" main.py
