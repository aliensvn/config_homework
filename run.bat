@echo off
set PYTHONPATH=%~dp0src
where py >nul 2>nul
if errorlevel 1 goto usepython
py -m confconv %*
exit /b %errorlevel%
:usepython
python -m confconv %*
exit /b %errorlevel%
