# Metodología de caracterización — Simplex y eco alternado

## Configuración eléctrica de referencia

Conectar PA9 de A a PA10 de B y viceversa, con GND común. Alimentar por USB; no unir salidas de alimentación. USART1 a 2 Mbit/s, formato 8N1. Desconectar ST-Link para las pruebas. El mismo computador controla ambas estaciones por USB CDC.

## Firmware V1.1

Desde [pruebas/](../pruebas) ejecutar `Ejecutar_UART_Simplex_Echo.bat` para la prueba de consola, o utilizar la [interfaz gráfica](../software/DatLight_TestBench) con dos COM distintos. Modalidades: AB, BA, ABA, BAB. Bloque 4096 bytes de referencia. Perfil básico: una repetición por modalidad. Extendido corto: 10 por modalidad. Extendido estadístico: 1000 por modalidad (propuesto, aún pendiente). La prueba simplex caracteriza directamente un sentido; el eco caracteriza ambos sentidos de forma alternada.

La aceptación requiere cantidades completas en ambos nodos, cero discrepancias, errores UART/DMA y fallos de firmware. El CSV registra cada nodo; el JSON de TestBench conserva condiciones experimentales. Para BER directa se utilizan receptores simplex y respondedores de eco. La comparación en iniciador de eco es conjunta de ida y retorno. Para cero errores, bajo modelo independiente con probabilidad constante, límite superior unilateral 95 % = 1 - 0,05^(1/N) con N bits directamente comparados. No extrapolar a patrones o condiciones no ensayados. Los tiempos TEST_MS se registran con resolución de 1 ms; en iniciador de eco incluyen el intercambio y la finalización.

## Firmware Echo V1.0 (histórico)

`test_uart_echo.py COM4 COM5 --size 4096 --repetitions 1` y `--repetitions 1000` son las pruebas original básica y extendida. Se conserva la evidencia de 485 ecos completados en la prueba parcial extendida. La espera fija de 3 s por eco no se utiliza como criterio de rendimiento físico del enlace.

## Integración óptica

Retirar los cables TX/RX cruzados y conectar LiTra y LiRe locales. Comprobar polaridad y compatibilidad de niveles 3,3 V, alineación y reposo UART. Registrar modelo de receptor, distancia, iluminación y polarización. Ejecutar primero la prueba básica y después las extendidas. No se han publicado resultados de eco óptico integrado.
