@echo off
setlocal EnableExtensions DisableDelayedExpansion
cd /d "%~dp0" || goto :fail
title DatLight TestBench V1.1 - UAN

echo =====================================================
echo DatLight TestBench V1.1 - Universidad Antonio Narino
echo =====================================================

for %%F in (DatLight_TestBench.py test_uart_simplex_echo.py requirements_datlight.txt) do (
    if not exist "%%F" (
        echo ERROR: Falta el archivo %%F en esta carpeta.
        goto :fail
    )
)

set "VENV_PY=%~dp0.venv\Scripts\python.exe"
if exist "%VENV_PY%" (
    "%VENV_PY%" -c "import sys; assert sys.version_info >= (3, 10)" >nul 2>&1
    if not errorlevel 1 goto :dependencies
    echo ERROR: El entorno .venv existente no funciona o es incompatible.
    echo Renombre o elimine manualmente .venv y ejecute nuevamente este BAT.
    goto :fail
)

echo Buscando Python compatible...
py -3.12 -c "import sys; assert sys.version_info >= (3, 10)" >nul 2>&1
if not errorlevel 1 (
    py -3.12 -m venv ".venv"
    goto :venvcheck
)
py -3.11 -c "import sys; assert sys.version_info >= (3, 10)" >nul 2>&1
if not errorlevel 1 (
    py -3.11 -m venv ".venv"
    goto :venvcheck
)
py -3 -c "import sys; assert sys.version_info >= (3, 10)" >nul 2>&1
if not errorlevel 1 (
    py -3 -m venv ".venv"
    goto :venvcheck
)
python -c "import sys; assert sys.version_info >= (3, 10)" >nul 2>&1
if not errorlevel 1 (
    python -m venv ".venv"
    goto :venvcheck
)
echo ERROR: No se encontro Python compatible. Instale Python 3.11 o 3.12.
echo https://www.python.org/downloads/windows/
goto :fail

:venvcheck
if errorlevel 1 (
    echo ERROR: No se pudo crear el entorno virtual .venv.
    goto :fail
)
if not exist "%VENV_PY%" goto :fail

:dependencies
echo Verificando dependencias...
"%VENV_PY%" -c "import PySide6.QtWidgets, serial.tools.list_ports; from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg" >nul 2>&1
if not errorlevel 1 goto :run

echo Instalando dependencias. Se requiere Internet en esta primera instalacion.
"%VENV_PY%" -m pip --version >nul 2>&1
if errorlevel 1 (
    "%VENV_PY%" -m ensurepip --upgrade
    if errorlevel 1 goto :fail
)
"%VENV_PY%" -m pip install -r "%~dp0requirements_datlight.txt"
if errorlevel 1 (
    echo ERROR: No se pudieron instalar las dependencias. Revise Internet y Python.
    goto :fail
)
"%VENV_PY%" -c "import PySide6.QtWidgets, serial.tools.list_ports; from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg"
if errorlevel 1 goto :fail

:run
echo Iniciando DatLight TestBench...
"%VENV_PY%" "%~dp0DatLight_TestBench.py"
if errorlevel 1 (
    echo ERROR: La aplicacion finalizo con un error.
    goto :fail
)
endlocal
exit /b 0

:fail
echo.
echo No fue posible completar la ejecucion.
pause
endlocal
exit /b 1
