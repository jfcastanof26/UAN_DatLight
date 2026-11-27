# Arquitectura

Concebimos dos estaciones STM32F407VET6. Cada PA9 (TX) alimenta LiTra local; cada PA10 (RX) recibe la salida de LiRe local. Cruzamos los dos canales ópticos A→B y B→A. Utilizamos USB CDC para conectar ambas estaciones a un computador que controla las pruebas y recupera los resultados. En el ensayo de referencia sustituimos los canales ópticos por cables TX/RX cruzados y GND común.

En la versión de eco transmitimos un bloque completo, esperamos su recepción y devolvemos los bytes recibidos sin regenerarlos; alternamos los iniciadores. No implementamos full-duplex en esta etapa. La interfaz Ethernet transparente constituye una etapa futura de nuestro desarrollo.
