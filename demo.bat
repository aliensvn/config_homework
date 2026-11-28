@echo off
chcp 65001 >nul
cd /d "%~dp0"
set PYTHONPATH=%~dp0src
set PY=py
where py >nul 2>nul || set PY=python

echo ===== TESTS =====
%PY% -m unittest discover -s tests

echo.
echo ===== EXAMPLE 1: game.conf =====
type examples\game.conf
%PY% -m confconv -o result.yaml < examples\game.conf
echo --- result.yaml ---
type result.yaml

echo.
echo ===== EXAMPLE 2: server.conf =====
type examples\server.conf
%PY% -m confconv -o result.yaml < examples\server.conf
echo --- result.yaml ---
type result.yaml

echo.
echo ===== ERRORS =====
echo 1.0 -^^^> A| %PY% -m confconv -o out.yaml
echo ?{X} -^^^> A;| %PY% -m confconv -o out.yaml
echo ?{1.0 2.0 - sqrt} -^^^> A;| %PY% -m confconv -o out.yaml

del result.yaml out.yaml 2>nul
