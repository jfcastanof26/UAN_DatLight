# Metodología de caracterización — Simplex y eco alternado

## Configuración eléctrica de referencia

Conectamos PA9 de A a PA10 de B y viceversa, con GND común. Alimentamos por USB, sin unir salidas de alimentación. Configuramos USART1 a 2 Mbit/s, formato 8N1. Desconectamos ST-Link para las pruebas. Controlamos ambas estaciones mediante USB CDC desde un mismo computador.

## Firmware V1.1

Desde [pruebas/](../pruebas) ejecutamos `Ejecutar_UART_Simplex_Echo.bat` para la prueba de consola, o utilizamos nuestra [interfaz gráfica](../software/DatLight_TestBench) con dos COM distintos. Definimos las modalidades AB, BA, ABA, BAB y un bloque de referencia de 4096 bytes. Perfil básico: una repetición por modalidad. Extendido corto: 10 por modalidad. Extendido estadístico: 1000 por modalidad (propuesto, aún pendiente). Con simplex caracterizamos directamente un sentido; con eco, ambos sentidos de forma alternada.

Como criterio de aceptación exigimos cantidades completas en ambos nodos, cero discrepancias, errores UART/DMA y fallos de firmware. Registramos cada nodo en el CSV y las condiciones experimentales en el JSON de TestBench. Para BER directa utilizamos receptores simplex y respondedores de eco. La comparación en el iniciador de eco es conjunta de ida y retorno. Para cero errores, bajo modelo independiente con probabilidad constante, calculamos el límite superior unilateral al 95 % = 1 - 0,05^(1/N), con N bits directamente comparados. No extrapolamos a patrones o condiciones no ensayados. Registramos TEST_MS con resolución de 1 ms; en el iniciador de eco incluye el intercambio y la finalización.

## Firmware Echo V1.0 (histórico)

Utilizamos `test_uart_echo.py COM4 COM5 --size 4096 --repetitions 1` y `--repetitions 1000` en las pruebas originales básica y extendida. Conservamos la evidencia de 485 ecos completados en la prueba parcial extendida. No utilizamos la espera fija de 3 s por eco como criterio de rendimiento físico del enlace.

## Integración óptica

Para esta etapa sustituiremos los cables TX/RX cruzados por LiTra y LiRe locales. Comprobaremos polaridad y compatibilidad de niveles 3,3 V, alineación y reposo UART. Registraremos modelo de receptor, distancia, iluminación y polarización. Ejecutaremos primero la prueba básica y después las extendidas. Todavía no hemos publicado resultados de eco óptico integrado.
