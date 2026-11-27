# Metodología de eco

Conectar PA9 de A a PA10 de B y viceversa, con GND común. Alimentar por USB y no unir salidas de alimentación. Instalar pyserial. Usar COM4 y COM5 o ajustar puertos. Desde pruebas/:

```bat
python -m pip install -r requirements.txt
python test_uart_echo.py COM4 COM5 --size 4096 --repetitions 1
python test_uart_echo.py COM4 COM5 --size 4096 --repetitions 1000
```

Cada repetición ejecuta ABA y BAB, con semillas 17 y 91. Se arma primero al respondedor, se inicia la prueba y se espera 3 s antes de leer resultados. Aceptación: bloque completo en ambos nodos, sin errores de bits, UART, DMA ni fallos.

Con 1000 ecos por iniciador se verifican directamente 32768000 bits por sentido en el respondedor. Si no hay errores, bajo modelo Bernoulli independiente y constante, límite unilateral BER 95 % = 1 - 0.05^(1/N), aproximadamente 9,14e-8. El iniciador mide integridad conjunta de ida y vuelta, no BER aislada del retorno. No asumir independencia real ni extrapolar a otros patrones o condiciones.

Para enlace óptico retirar TX/RX cruzados y conectar LiTra y LiRe locales. Comprobar polaridad, reposo UART y niveles 3,3 V; alinear y registrar distancia, receptor, iluminación y polarización. Ejecutar primero la básica.
