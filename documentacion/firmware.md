# Firmware DatLight UART V1.1 — Simplex & Echo

Desarrollamos nuestro firmware en lenguaje C con STM32CubeIDE 1.17.0, STM32F407VET6, HAL y CMSIS. Configuramos USART1 a 2 Mbit/s 8N1, PA9 TX y PA10 RX, sobremuestreo 16. Utilizamos HSE de 8 MHz, SYSCLK de 168 MHz, APB2 de 84 MHz y USB de 48 MHz. Implementamos DMA2 Stream2 RX circular (8192 bytes) y DMA2 Stream7 TX normal (4096 bytes), sin FreeRTOS. Dimensionamos el buffer RX por encima del bloque máximo para evitar una vuelta durante una prueba válida.

## Lógica y protocolo

Organizamos el firmware en un bucle cooperativo que ejecuta `Bridge_USB_Task()`, `Reply_Task()` y `Test_Task()`. Generamos datos incrementales con `pattern()`, verificamos la recepción y los errores mediante XOR y `popcount8()` en `snapshot_rx()`, e iniciamos DMA TX mediante `launch_tx()`. En el respondedor de eco esperamos la guarda de 3 ms, copiamos el bloque recibido y retornamos exactamente sus bytes. Los callbacks contabilizan finalización y errores; `finish_test()` aborta UART/DMA al finalizar y conserva los resultados.

Con `ARM n seed role` configuramos el tamaño (1–4096), la semilla (0–255) y el rol (0 eco iniciador, 1 eco respondedor, 2 simplex transmisor, 3 simplex receptor). Otros comandos: `ID`, `START`, `STATUS`, `RESULTS`, `STOP`. Estados: 0 inactivo, 1 armado, 2 ejecutando, 3 terminado. Controlamos las pruebas desde el computador por CDC y recuperamos los resultados; los bytes experimentales viajan exclusivamente por USART1. No implementamos transmisión simultánea de aplicación.

## Versiones

En V1.1 conservamos el diseño de DMA y de eco de V1.0 e incorporamos los roles simplex. Publicamos nuestro [proyecto completo](../firmware/DatLight_UART) con el main.c V1.1 y conservamos la [V1.0 histórica](../firmware/versiones/echo_v1_0). Obtuvimos resultados satisfactorios en las pruebas eléctricas básica y extendida corta de V1.1; tenemos pendiente la integración óptica.

## Aprovechamiento de recursos del STM32F407VET6

**27 de noviembre de 2026.** Describimos el diseño a partir de nuestro código V1.1: [main.c](../firmware/DatLight_UART/Core/Src/main.c), [stm32f4xx_hal_msp.c](../firmware/DatLight_UART/Core/Src/stm32f4xx_hal_msp.c), [stm32f4xx_it.c](../firmware/DatLight_UART/Core/Src/stm32f4xx_it.c) y [usbd_cdc_if.c](../firmware/DatLight_UART/USB_DEVICE/App/usbd_cdc_if.c). Diferenciamos el aprovechamiento de recursos implementado de la eficiencia computacional y energética, que aún no hemos cuantificado.

| Recurso | Implementación | Evaluación de diseño |
|---|---|---|
| DMA RX | DMA2 Stream2, canal 4, circular, prioridad muy alta | Adecuado para bloques acotados |
| DMA TX | DMA2 Stream7, canal 4, normal, prioridad baja | Adecuado para transmisión de bloques |
| Interrupciones USART1, DMA y USB | Habilitadas; callbacks breves | Procesamiento diferido al bucle principal |
| SysTick | Base temporal de 1 ms | Suficiente para las pruebas actuales |
| TIMx | No inicializamos temporizadores de propósito general | Posible mejora de resolución |
| NVIC | USART1 y ambos streams DMA con prioridad 0 | Revisaremos si incorporamos más periféricos |
| Arquitectura | Bare metal, bucle cooperativo e interrupciones | Híbrida; mantiene sondeo continuo |
| Bajo consumo | Sin optimización específica | Pendiente de evaluar |

### DMA y memoria

Utilizamos `HAL_UART_Transmit_DMA()` y `HAL_UART_Receive_DMA()` para delegar el movimiento de bytes entre USART1 y la SRAM. Configuramos alineación por byte, incremento de memoria, dirección fija de periférico y FIFO deshabilitada. Reservamos estáticamente 4096 bytes para TX y 8192 para RX (12 KiB en total). No necesitamos una interrupción de aplicación por cada carácter.

```mermaid
flowchart LR
    CPU["Cortex-M4 · 168 MHz"] -. configura .-> TX["Buffer TX · 4096 B"]
    TX --> DT["DMA2 Stream7 · normal"]
    DT --> U["USART1 · 2 Mbit/s"]
    U --> DR["DMA2 Stream2 · circular"]
    DR --> RX["Buffer RX · 8192 B"]
    RX -. verifica .-> CPU
```

A partir de la configuración nominal de 2 Mbit/s, 8N1 y CPU a 168 MHz, calculamos:

| Magnitud teórica | Valor |
|---|---:|
| Duración de bit | 0,5 µs |
| Duración de carácter (10 bits) | 5 µs |
| Tasa máxima útil sin pausas | 200000 bytes/s = 1,6 Mbit/s |
| Ciclos de reloj por intervalo de carácter | 840 |
| Interrupciones por segundo en una solución hipotética de una IRQ por carácter | 200000 |
| Tiempo ideal de transmisión de 4096 bytes | 20,48 ms |

Estos valores son cálculos nominales, no mediciones de ocupación del procesador. Con DMA evitamos la carga de atención individual de caracteres. En `snapshot_rx()` consultamos el contador residual, verificamos el avance de recepción, empleamos una barrera de memoria y comparamos los bytes nuevos. Detectamos exceso de datos y vueltas del buffer. No utilizamos el buffer circular como cola de flujo continuo en esta versión.

### Interrupciones y prioridades

Mantenemos breves los callbacks de aplicación: `HAL_UART_TxCpltCallback()` registra el instante de finalización y activa una bandera; `HAL_UART_RxCpltCallback()` contabiliza las vueltas del buffer; `HAL_UART_ErrorCallback()` registra los códigos y contadores PE, NE, FE, ORE y DMA. Los handlers USART1, DMA2 Stream2, DMA2 Stream7 y USB OTG FS delegan en HAL.

Procesamos los comandos USB fuera del callback de recepción. Protegemos el estado USB y las copias mediante secciones críticas con interrupciones temporalmente deshabilitadas; todavía no hemos medido su duración. Configuramos USART1 y los dos streams DMA con prioridad NVIC 0 y subprioridad 0. Distinguimos estas prioridades de las de arbitraje DMA (RX muy alta, TX baja). La configuración ha funcionado en las pruebas eléctricas, pero no afirmamos que sea óptima para futuras ampliaciones.

### Temporización

Empleamos SysTick mediante `HAL_GetTick()` para registrar TX_MS y TEST_MS, implementar la guarda de 3 ms y supervisar los timeout de armado (10000 ms) y ejecución (2500 ms). No inicializamos TIMx en V1.1.

La resolución nominal de 1 ms limita la capacidad de distinguir variaciones pequeñas. TEST_MS incluye la lógica de finalización y guardas; en el iniciador de eco representa el intercambio completo según nuestras marcas de tiempo, no exclusivamente la propagación óptica ni un RTT físico puro. Mediciones iguales a 47 ms no implican duraciones idénticas por debajo de la resolución.

Para una futura caracterización de latencia consideramos TIM2 o TIM5, de 32 bits, con base de 1 MHz y marcas de 1 µs. Esta configuración mejoraría nominalmente la resolución 1000 veces, sin garantizar por sí sola exactitud de 1 µs. Deberemos evaluar el reloj, la latencia de captura y la definición de los eventos.

### Bucle cooperativo y eficiencia

```c
while (1)
{
    Bridge_USB_Task();
    Reply_Task();
    Test_Task();
}
```

Evitamos `HAL_Delay()` en la lógica normal de las pruebas. Combinamos interrupciones con sondeo continuo del estado y del contador DMA durante la prueba. Priorizamos la respuesta rápida y la sencillez de la máquina de estados; todavía no implementamos modos de espera de bajo consumo.

### Posibilidades de optimización

Consideramos conservar DMA y los buffers estáticos; evaluar TIM2/TIM5, las prioridades NVIC y las latencias; estudiar eventos DMA de media transferencia, transferencia completa y UART IDLE para reducir el sondeo; y valorar una tabla de búsqueda para el conteo de bits si las mediciones justifican esa modificación. También podremos evaluar modos de espera compatibles con USB y USART.

Por ahora conservamos V1.1 para las pruebas ópticas. No hemos medido directamente ocupación de CPU, ciclos de ejecución, latencia de interrupciones ni consumo energético. No presentamos estas propuestas como mejoras implementadas o experimentalmente validadas.
