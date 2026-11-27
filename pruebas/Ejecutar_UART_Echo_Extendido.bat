@echo off
cd /d "%~dp0"
python test_uart_echo.py COM4 COM5 --size 4096 --repetitions 1000
pause
