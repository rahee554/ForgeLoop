@echo off
setlocal
cd /d "%~dp0"
where python >nul 2>nul
if errorlevel 1 (
  py -3 "%~dp0.forgeloop\scripts\main.py" %*
) else (
  python "%~dp0.forgeloop\scripts\main.py" %*
)
exit /b %errorlevel%
