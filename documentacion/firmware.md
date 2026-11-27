# Firmware DatLight UART Echo V1.0

STM32CubeIDE 1.17.0, STM32F407VET6, USART1 2 Mbit/s 8N1, PA9 TX y PA10 RX, sobremuestreo 16. HSE 8 MHz, SYSCLK 168 MHz, APB2 84 MHz y USB 48 MHz. RX DMA2 Stream2 circular, buffer 8192 bytes; TX DMA2 Stream7 normal, buffer 4096 bytes. Sin FreeRTOS.

El bucle cooperativo llama a Bridge_USB_Task(), Reply_Task() y Test_Task(). pattern() genera datos incrementales; snapshot_rx() verifica recepción y errores mediante XOR y popcount8(). launch_tx() inicia DMA TX. El respondedor copia el bloque recibido y espera 3 ms antes de retornar el eco. No se requieren vueltas DMA RX en un intercambio válido. Los callbacks contabilizan finalización y errores. finish_test() conserva los resultados y finaliza el ensayo.

Comandos CDC: ID, ARM n seed role (0 iniciador, 1 respondedor), START, STATUS, RESULTS, STOP. Python no transporta los datos UART de prueba.

Importar proyecto existente en CubeIDE, ejecutar Clean y Build, programar ambas placas con el mismo firmware y desconectar ST-Link para las pruebas. No regenerar código sin verificar las secciones de usuario.
