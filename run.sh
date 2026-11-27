#!/usr/bin/env sh
# Запуск транслятора: ./run.sh -o result.yaml < config.conf
cd "$(dirname "$0")" || exit 1
PYTHONPATH=src exec python3 -m confconv "$@"
