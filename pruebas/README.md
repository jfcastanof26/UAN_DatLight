# Pruebas de consola

## V1.1 (firmware actual)

Utilizamos `test_uart_simplex_echo.py` y `Ejecutar_UART_Simplex_Echo.bat` para las cuatro modalidades simplex y eco alternado. Obtuvimos resultados satisfactorios en los cuatro modos de la prueba básica de consola. Nuestra interfaz gráfica utiliza el mismo módulo de comunicación.

## Echo V1.0 (histórico)

Utilizamos `test_uart_echo.py`, `Ejecutar_UART_Echo.bat` y `Ejecutar_UART_Echo_Extendido.bat` en las pruebas básica y extendida, compatibles únicamente con Echo V1.0. Conservamos los archivos originales; la espera fija de 3 s por eco hace lenta la prueba extendida.

Para reproducir las pruebas, instalar pyserial (`python -m pip install -r requirements.txt`) y seleccionar COM reales mediante los argumentos del script. Nuestros BAT originales usan COM4 y COM5. Consultar nuestros [resultados](../resultados/enlace_electrico) y [metodología](../documentacion/metodologia.md).
