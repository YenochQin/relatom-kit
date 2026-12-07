@echo off
setlocal
set "PYTHON_CMD=%~dp0..\relatom-workflows\.venv\Scripts\python.exe"
if not exist "%PYTHON_CMD%" (
    echo Set up the shared environment from relatom-workflows with uv sync --extra cpu.
    exit /b 1
)
"%PYTHON_CMD%" "%~dp0build_package.py" %*
exit /b %ERRORLEVEL%
