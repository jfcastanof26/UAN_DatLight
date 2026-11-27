# Resultados originales — enlace eléctrico a 2 Mbit/s

Conservamos aquí los datos originales de nuestras pruebas eléctricas de referencia.

| Archivo | Firmware | Pruebas satisfactorias | Bits comparados | Errores de bit |
|---|---|---:|---:|---:|
| [Eco básico](uart_echo_20261127_164956_828712.csv) | Echo V1.0 | 2/2 | 131072 | 0 |
| [Eco extendido parcial](uart_echo_20261127_165155_839876.csv) | Echo V1.0 | 485/485 | 31784960 | 0 |
| [GUI básica](uart_simplex_echo_20261127_173940_059430.csv) | V1.1 | 4/4 | 196608 | 0 |
| [GUI extendida corta](uart_simplex_echo_20261127_174318_122940.csv) | V1.1 | 40/40 | 1966080 | 0 |

Completamos 485 de los 2000 intercambios previstos en el eco extendido V1.0. En la prueba extendida corta V1.1 realizamos 10 repeticiones por modalidad, con 655360 bits de comparación directa por enlace y cero errores observados (límite unilateral 95 % ≈ 4,57e-6 si los errores son independientes y de probabilidad constante). Distinguimos las comparaciones en el iniciador de eco, que corresponden a ida y retorno, de la BER independiente de cada sentido. No inferimos BER verdadera nula ni validación óptica o full-duplex. Incluimos el JSON original de la GUI básica. No tenemos disponible el CSV de la prueba de consola V1.1 ni el JSON de la extendida corta.
