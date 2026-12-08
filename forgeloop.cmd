@echo off
rem ForgeLoop dev shim: runs the engine from src/ (python -m forgeloop). Usage: forgeloop.cmd setup ^| install DIR --apply ^| ...
setlocal
set "PYTHONPATH=%~dp0src;%PYTHONPATH%"
where python >nul 2>nul
if errorlevel 1 (
  py -3 -m forgeloop %*
) else (
  python -m forgeloop %*
)
exit /b %errorlevel%
