# Firmware DatLight UART V1.1 — Simplex & Echo

El firmware está desarrollado en lenguaje C con STM32CubeIDE 1.17.0, STM32F407VET6, HAL y CMSIS. USART1 está configurada a 2 Mbit/s 8N1, PA9 TX y PA10 RX, sobremuestreo 16. La configuración de reloj comprende HSE de 8 MHz, SYSCLK de 168 MHz, APB2 de 84 MHz y USB de 48 MHz. La implementación utiliza DMA2 Stream2 RX circular (8192 bytes) y DMA2 Stream7 TX normal (4096 bytes), sin FreeRTOS. El buffer RX supera el tamaño máximo del bloque para evitar una vuelta durante una prueba válida.

## Lógica y protocolo

El firmware se organiza en un bucle cooperativo que ejecuta `Bridge_USB_Task()`, `Reply_Task()` y `Test_Task()`. La función `pattern()` genera datos incrementales; `snapshot_rx()` verifica la recepción y los errores mediante XOR y `popcount8()`; `launch_tx()` inicia DMA TX. El respondedor de eco espera la guarda de 3 ms, copia el bloque recibido y retorna exactamente sus bytes. Los callbacks contabilizan finalización y errores; `finish_test()` aborta UART/DMA al finalizar y conserva los resultados.

El comando `ARM n seed role` configura el tamaño (1–4096), la semilla (0–255) y el rol (0 eco iniciador, 1 eco respondedor, 2 simplex transmisor, 3 simplex receptor). Otros comandos: `ID`, `START`, `STATUS`, `RESULTS`, `STOP`. Estados: 0 inactivo, 1 armado, 2 ejecutando, 3 terminado. El computador controla las pruebas por CDC y recupera los resultados; los bytes experimentales viajan exclusivamente por USART1. La versión no implementa transmisión simultánea de aplicación.

## Versiones

V1.1 conserva el diseño de DMA y de eco de V1.0 e incorpora los roles simplex. El [proyecto completo](../firmware/DatLight_UART) incluye main.c V1.1 y el repositorio conserva la [V1.0 histórica](../firmware/versiones/echo_v1_0). Las pruebas eléctricas básica y extendida corta de V1.1 fueron satisfactorias; la integración óptica está pendiente.

## Aprovechamiento de recursos del STM32F407VET6

**27 de noviembre de 2026.** La descripción técnica se fundamenta en el código V1.1: [main.c](../firmware/DatLight_UART/Core/Src/main.c), [stm32f4xx_hal_msp.c](../firmware/DatLight_UART/Core/Src/stm32f4xx_hal_msp.c), [stm32f4xx_it.c](../firmware/DatLight_UART/Core/Src/stm32f4xx_it.c) y [usbd_cdc_if.c](../firmware/DatLight_UART/USB_DEVICE/App/usbd_cdc_if.c). El aprovechamiento de los recursos de hardware debe distinguirse de la eficiencia computacional y energética, todavía no cuantificada.

| Recurso | Implementación | Evaluación de diseño |
|---|---|---|
| DMA RX | DMA2 Stream2, canal 4, circular, prioridad muy alta | Adecuado para bloques acotados |
| DMA TX | DMA2 Stream7, canal 4, normal, prioridad baja | Adecuado para transmisión de bloques |
| Interrupciones USART1, DMA y USB | Habilitadas; callbacks breves | Procesamiento diferido al bucle principal |
| SysTick | Base temporal de 1 ms | Suficiente para las pruebas actuales |
| TIMx | Sin temporizadores de propósito general inicializados | Posible mejora de resolución |
| NVIC | USART1 y ambos streams DMA con prioridad 0 | Revisión pertinente al incorporar más periféricos |
| Arquitectura | Bare metal, bucle cooperativo e interrupciones | Híbrida; mantiene sondeo continuo |
| Bajo consumo | Sin optimización específica | Pendiente de evaluar |

### DMA y memoria

Las funciones `HAL_UART_Transmit_DMA()` y `HAL_UART_Receive_DMA()` permiten delegar el movimiento de bytes entre USART1 y la SRAM. La configuración incluye alineación por byte, incremento de memoria, dirección fija de periférico y FIFO deshabilitada. La implementación reserva estáticamente 4096 bytes para TX y 8192 para RX (12 KiB en total). No se requiere una interrupción de aplicación por cada carácter.

```mermaid
flowchart LR
    CPU["Cortex-M4 · 168 MHz"] -. configura .-> TX["Buffer TX · 4096 B"]
    TX --> DT["DMA2 Stream7 · normal"]
    DT --> U["USART1 · 2 Mbit/s"]
    U --> DR["DMA2 Stream2 · circular"]
    DR --> RX["Buffer RX · 8192 B"]
    RX -. verifica .-> CPU
```

La configuración nominal de 2 Mbit/s, 8N1 y CPU a 168 MHz permite obtener los siguientes valores teóricos:

| Magnitud teórica | Valor |
|---|---:|
| Duración de bit | 0,5 µs |
| Duración de carácter (10 bits) | 5 µs |
| Tasa máxima útil sin pausas | 200000 bytes/s = 1,6 Mbit/s |
| Ciclos de reloj por intervalo de carácter | 840 |
| Interrupciones por segundo en una solución hipotética de una IRQ por carácter | 200000 |
| Tiempo ideal de transmisión de 4096 bytes | 20,48 ms |

Estos valores son cálculos nominales, no mediciones de ocupación del procesador. El DMA evita la carga de atención individual de caracteres. La función `snapshot_rx()` consulta el contador residual, verifica el avance de recepción, emplea una barrera de memoria y compara los bytes nuevos. La función detecta exceso de datos y vueltas del buffer. En esta versión el buffer circular no funciona como cola de flujo continuo.

### Interrupciones y prioridades

Los callbacks de aplicación realizan operaciones breves: `HAL_UART_TxCpltCallback()` registra el instante de finalización y activa una bandera; `HAL_UART_RxCpltCallback()` contabiliza las vueltas del buffer; `HAL_UART_ErrorCallback()` registra los códigos y contadores PE, NE, FE, ORE y DMA. Los handlers USART1, DMA2 Stream2, DMA2 Stream7 y USB OTG FS delegan en HAL.

El procesamiento de comandos USB se realiza fuera del callback de recepción. Las secciones críticas protegen el estado USB y las copias mediante la deshabilitación temporal de interrupciones; su duración no se ha medido. USART1 y ambos streams DMA tienen prioridad NVIC 0 y subprioridad 0. Estas prioridades son independientes de las de arbitraje DMA (RX muy alta, TX baja). La configuración ha funcionado en las pruebas eléctricas, pero su optimalidad para futuras ampliaciones no está demostrada.

### Temporización

El firmware emplea SysTick mediante `HAL_GetTick()` para registrar TX_MS y TEST_MS, implementar la guarda de 3 ms y supervisar los timeout de armado (10000 ms) y ejecución (2500 ms). V1.1 no inicializa TIMx.

La resolución nominal de 1 ms limita la capacidad de distinguir variaciones pequeñas. TEST_MS incluye la lógica de finalización y guardas; en el iniciador de eco representa el intercambio completo según las marcas de tiempo del firmware, no exclusivamente la propagación óptica ni un RTT físico puro. Mediciones iguales a 47 ms no implican duraciones idénticas por debajo de la resolución.

Una posible ampliación para la caracterización de latencia consiste en utilizar TIM2 o TIM5, de 32 bits, con base de 1 MHz y marcas de 1 µs. Esta configuración mejoraría nominalmente la resolución 1000 veces, sin garantizar por sí sola exactitud de 1 µs. La evaluación deberá considerar el reloj, la latencia de captura y la definición de los eventos.

### Bucle cooperativo y eficiencia

```c
while (1)
{
    Bridge_USB_Task();
    Reply_Task();
    Test_Task();
}
```

La lógica normal de las pruebas no utiliza `HAL_Delay()`. La arquitectura combina interrupciones con sondeo continuo del estado y del contador DMA durante la prueba. El diseño prioriza la respuesta rápida y la sencillez de la máquina de estados; no implementa todavía modos de espera de bajo consumo.

### Posibilidades de optimización

Entre las posibilidades de optimización se encuentran el uso de TIM2/TIM5, la revisión de las prioridades NVIC y las latencias, el procesamiento mediante eventos DMA de media transferencia, transferencia completa y UART IDLE para reducir el sondeo, y una tabla de búsqueda para el conteo de bits si las mediciones justifican el cambio. El DMA y los buffers estáticos constituyen una base adecuada. También cabe evaluar modos de espera compatibles con USB y USART.

La decisión del equipo de desarrollo es conservar V1.1 para las pruebas ópticas inmediatas. La ocupación de CPU, los ciclos de ejecución, la latencia de interrupciones y el consumo energético aún no se han medido directamente. Las optimizaciones descritas son posibilidades de desarrollo, no mejoras implementadas ni experimentalmente validadas.

## Herramientas de desarrollo

STM32CubeIDE 1.17.0, STM32CubeMX 6.13.0, DB.6.0.130 y STM32Cube FW_F4 1.28.3. El compilador incluido en la instalación de STM32CubeIDE 1.17.0 es GNU ARM GCC 12.3.1 (GNU Tools for STM32 12.3.rel1.20240926-1715), confirmado mediante `--version`. El sistema operativo registrado es Windows 10 Pro 22H2, compilación 19045.6466. Véase [entorno de desarrollo](entorno_desarrollo.md).

La [justificación de la plataforma digital](plataforma_digital.md) complementa esta descripción con la selección del MCU, la tarjeta, STM32CubeIDE y el análisis comparativo de un sketch Arduino convencional.
