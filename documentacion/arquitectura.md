# Arquitectura

Dos estaciones STM32F407VET6. Cada PA9 (TX) alimenta LiTra local; cada PA10 (RX) recibe la salida de LiRe local. Los dos canales ópticos se cruzan A→B y B→A. USB CDC conecta ambas estaciones a un computador para control y resultados. En el ensayo de referencia se sustituyen los canales ópticos por cables TX/RX cruzados y GND común.

La versión de eco transmite un bloque completo, espera la recepción, lo devuelve sin regenerarlo y alterna iniciadores. No es full-duplex. Ethernet transparente constituye una etapa futura.
