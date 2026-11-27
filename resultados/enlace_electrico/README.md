# Resultados originales — enlace eléctrico a 2 Mbit/s

| Archivo | Firmware | Pruebas satisfactorias | Bits comparados | Errores de bit |
|---|---|---:|---:|---:|
| [Eco básico](uart_echo_20261127_164956_828712.csv) | Echo V1.0 | 2/2 | 131072 | 0 |
| [Eco extendido parcial](uart_echo_20261127_165155_839876.csv) | Echo V1.0 | 485/485 | 31784960 | 0 |
| [GUI básica](uart_simplex_echo_20261127_173940_059430.csv) | V1.1 | 4/4 | 196608 | 0 |
| [GUI extendida corta](uart_simplex_echo_20261127_174318_122940.csv) | V1.1 | 40/40 | 1966080 | 0 |

El eco extendido V1.0 quedó en 485 de 2000 intercambios previstos. La prueba V1.1 contiene 10 repeticiones por modalidad, con 655360 bits de comparación directa por enlace y cero errores observados (límite unilateral 95 % ≈ 4,57e-6 si los errores son independientes y de probabilidad constante). Las comparaciones en el iniciador de eco corresponden a ida y retorno, no a BER independiente del retorno. No se afirma BER verdadera nula ni validación óptica o full-duplex. JSON original de la GUI básica incluido. No se dispone del CSV de la prueba de consola V1.1 ni del JSON de la extendida corta.
