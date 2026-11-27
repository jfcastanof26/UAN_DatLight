# Metodología de caracterización — Simplex y eco alternado

## Configuración eléctrica de referencia

Conectar PA9 de A a PA10 de B y viceversa, con GND común. Alimentar por USB, sin unir salidas de alimentación. USART1 opera a 2 Mbit/s, formato 8N1. Desconectar ST-Link para las pruebas. Un mismo computador controla ambas estaciones mediante USB CDC.

## Firmware V1.1

Desde [pruebas/](../pruebas), ejecutar `Ejecutar_UART_Simplex_Echo.bat` para la prueba de consola, o utilizar la [interfaz gráfica](../software/DatLight_TestBench) con dos COM distintos. Modalidades: AB, BA, ABA, BAB. Bloque de referencia: 4096 bytes. Perfil básico: una repetición por modalidad. Extendido corto: 10 por modalidad. Extendido estadístico: 1000 por modalidad (propuesto, aún pendiente). Simplex caracteriza directamente un sentido; el eco caracteriza ambos sentidos de forma alternada.

El criterio de aceptación exige cantidades completas en ambos nodos y ausencia de discrepancias, errores UART/DMA y fallos de firmware. El CSV registra cada nodo; el JSON de TestBench conserva las condiciones experimentales. Para BER directa se utilizan receptores simplex y respondedores de eco. La comparación en el iniciador de eco es conjunta de ida y retorno. Para cero errores, bajo un modelo independiente de probabilidad constante, el límite superior unilateral al 95 % es 1 - 0,05^(1/N), con N bits directamente comparados. No se extrapolan resultados a patrones o condiciones no ensayados. TEST_MS tiene resolución de 1 ms; en el iniciador de eco incluye el intercambio y la finalización.

## Firmware Echo V1.0 (histórico)

`test_uart_echo.py COM4 COM5 --size 4096 --repetitions 1` y `--repetitions 1000` corresponden a las pruebas originales básica y extendida. Se conserva la evidencia de 485 ecos completados en la prueba parcial extendida. La espera fija de 3 s por eco no constituye un criterio de rendimiento físico del enlace.

## Integración óptica

Sustituir los cables TX/RX cruzados por LiTra y LiRe locales. Comprobar polaridad, compatibilidad de niveles 3,3 V, alineación y reposo UART. Registrar modelo de receptor, distancia, iluminación y polarización. Ejecutar primero la prueba básica y después las extendidas. La publicación de resultados de eco óptico integrado está pendiente.
