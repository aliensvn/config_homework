@echo off
set PYTHONPATH=%~dp0src
where py >nul 2>nul
if errorlevel 1 goto usepython
py -m unittest discover -s "%~dp0tests" %*
exit /b %errorlevel%
:usepython
python -m unittest discover -s "%~dp0tests" %*
exit /b %errorlevel%
