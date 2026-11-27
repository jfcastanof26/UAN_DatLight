# Pruebas de consola

## V1.1 (firmware actual)

`test_uart_simplex_echo.py` y `Ejecutar_UART_Simplex_Echo.bat`: cuatro modalidades simplex y eco alternado. La prueba básica de consola fue satisfactoria en los cuatro modos. La interfaz gráfica utiliza el mismo módulo de comunicación.

## Echo V1.0 (histórico)

`test_uart_echo.py`, `Ejecutar_UART_Echo.bat` y `Ejecutar_UART_Echo_Extendido.bat`: prueba básica y extendida, compatibles únicamente con Echo V1.0. Se conservan los archivos originales; la espera fija de 3 s por eco hace lenta la prueba extendida.

Instalar pyserial (`python -m pip install -r requirements.txt`). Seleccionar COM reales mediante los argumentos del script. Los BAT originales usan COM4 y COM5. Véanse los [resultados](../resultados/enlace_electrico) y la [metodología](../documentacion/metodologia.md).
