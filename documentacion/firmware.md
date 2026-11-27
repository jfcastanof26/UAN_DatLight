# Firmware DatLight UART V1.1 — Simplex & Echo

STM32CubeIDE 1.17.0, STM32F407VET6, USART1 a 2 Mbit/s 8N1, PA9 TX y PA10 RX, sobremuestreo 16. HSE 8 MHz, SYSCLK 168 MHz, APB2 84 MHz y USB 48 MHz. DMA2 Stream2 RX circular (8192 bytes) y DMA2 Stream7 TX normal (4096 bytes); sin FreeRTOS. El buffer RX es mayor que el bloque máximo y no debe dar una vuelta durante una prueba válida.

## Lógica y protocolo

El bucle cooperativo ejecuta Bridge_USB_Task(), Reply_Task() y Test_Task(). pattern() genera datos incrementales; snapshot_rx() verifica recepción y errores mediante XOR y popcount8(). launch_tx() inicia DMA TX. El respondedor de eco copia el bloque recibido y espera 3 ms antes de retornar exactamente sus bytes. Los callbacks contabilizan finalización y errores; finish_test() aborta UART/DMA al finalizar y conserva los resultados.

`ARM n seed role` configura el tamaño (1–4096), semilla (0–255) y rol (0 eco iniciador, 1 eco respondedor, 2 simplex transmisor, 3 simplex receptor). Otros comandos: `ID`, `START`, `STATUS`, `RESULTS`, `STOP`. Estados: 0 inactivo, 1 armado, 2 ejecutando, 3 terminado. El computador controla las pruebas por CDC y recupera los resultados; los bytes experimentales viajan exclusivamente por USART1. No se implementa transmisión simultánea de aplicación.

## Versiones

V1.1 conserva el diseño de DMA y de eco de la V1.0 e incorpora los roles simplex. El [proyecto completo](../firmware/DatLight_UART) contiene el código original entregado y el main.c V1.1. Se conserva la [V1.0 histórica](../firmware/versiones/echo_v1_0). La validación básica y extendida corta eléctrica de V1.1 fue satisfactoria; la óptica está pendiente.
