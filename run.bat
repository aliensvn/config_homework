@echo off
rem Запуск транслятора: run.bat -o result.yaml < config.conf
set PYTHONPATH=%~dp0src
python -m confconv %*
