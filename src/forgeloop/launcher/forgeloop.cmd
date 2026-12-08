@echo off
rem ForgeLoop project shim: runs .forgeloop\fl.py (the engine version this project pins).
setlocal
cd /d "%~dp0"
where python >nul 2>nul
if errorlevel 1 (
  py -3 "%~dp0.forgeloop\fl.py" %*
) else (
  python "%~dp0.forgeloop\fl.py" %*
)
exit /b %errorlevel%
