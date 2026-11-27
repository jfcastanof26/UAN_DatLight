# Arquitectura

La arquitectura comprende dos estaciones STM32F407VET6. Cada PA9 (TX) alimenta el LiTra local; cada PA10 (RX) recibe la salida del LiRe local. Los canales ópticos se cruzan A→B y B→A. USB CDC conecta ambas estaciones a un computador para el control de las pruebas y la recuperación de resultados. En el ensayo eléctrico de referencia, los canales ópticos se sustituyen por cables TX/RX cruzados y GND común.

La versión de eco transmite un bloque completo, espera su recepción y devuelve los bytes recibidos sin regenerarlos. Los iniciadores se alternan. Esta etapa no implementa full-duplex de aplicación. La interfaz Ethernet transparente constituye una etapa futura del desarrollo.

La selección del microcontrolador, la tarjeta y el entorno de programación se fundamenta en la [justificación de la plataforma digital](plataforma_digital.md).
