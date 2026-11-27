# Justificación de la plataforma digital y del enfoque de programación

## 1. Requisitos de diseño

DatLight utiliza comunicación asíncrona UART para representar la información binaria mediante modulación óptica OOK. La plataforma digital debe generar y recibir tramas con temporización estable, mantener la integridad de bloques, detectar errores y permitir la caracterización experimental desde un computador. La versión V1.1 opera a 2 Mbit/s, 8N1, con bloques de hasta 4096 bytes, en modalidades simplex y eco alternado. La meta de 4 Mbit/s corresponde a una ampliación de velocidad, condicionada por el desempeño de LiTra y LiRe y la validación del sistema integrado.

La selección del microcontrolador responde a estos requisitos y a la posibilidad de utilizar una arquitectura de procesamiento embebido con periféricos autónomos, sin depender de la ejecución de instrucciones por cada bit transmitido.

### Desarrollo en dos etapas

La selección de la plataforma digital se fundamenta en la arquitectura integral de DatLight y no únicamente en las necesidades del prototipo óptico inicial. El desarrollo se organiza en dos etapas complementarias:

| Etapa | Objetivo | Plataforma |
|---|---|---|
| 1. Enlace óptico UART–OOK | Integración y caracterización experimental de LiTra y LiRe, comunicación bidireccional punto a punto, BER, tasa útil y tiempos de intercambio | Dos tarjetas STM32F407VET6 y DatLight TestBench |
| 2. Puente Ethernet–UART | Transporte bidireccional de tramas Ethernet mediante el enlace óptico, con interfaces RJ45 en los extremos y transparencia de enlace para los equipos conectados | NUCLEO-F767ZI con interfaz Ethernet integrada, como selección vigente para esta etapa |

La primera etapa permite determinar las limitaciones físicas del canal óptico, la velocidad sostenible y la integridad de los datos antes de incorporar el tráfico de red. La segunda etapa incorpora el puente Ethernet–UART en ambos extremos: recepción de tramas Ethernet, almacenamiento temporal, transporte por UART sobre VLC/OOK y reconstrucción de las tramas en la estación remota. El objetivo es que los equipos externos puedan comunicarse mediante Ethernet sin tener que implementar una interfaz DatLight específica ni modificar sus aplicaciones.

```mermaid
flowchart LR
    A["Equipo Ethernet"] <-->|RJ45| B["Nodo A: Ethernet ↔ UART"]
    B <-->|UART| C["LiTra / LiRe A"]
    C <-->|VLC / OOK| D["LiTra / LiRe B"]
    D <-->|UART| E["Nodo B: UART ↔ Ethernet"]
    E <-->|RJ45| F["Router, switch o equipo Ethernet"]
```

La asimetría entre la velocidad del puerto Ethernet y el canal UART obliga a dimensionar colas, buffers, mecanismos de control de flujo o políticas de descarte y recuperación, y a evaluar la latencia y la tasa útil extremo a extremo. La transparencia de enlace no implica igualdad de velocidades ni ausencia de pérdidas bajo sobrecarga. A 2 Mbit/s con UART 8N1, el máximo nominal de datos útiles por sentido continuo es 1,6 Mbit/s; a 4 Mbit/s sería 3,2 Mbit/s, antes de descontar encapsulación, guardas y demás sobrecargas. La operación alternada puede reducir adicionalmente el rendimiento por sentido. La arquitectura de la segunda etapa deberá validarse con tráfico Ethernet real.

La presencia de USART, DMA, interrupciones, temporizadores y recursos de procesamiento en la familia STM32 permite transferir los principios de diseño de la primera etapa a la segunda, aunque el firmware del puente de red requerirá una implementación específica. La tarjeta NUCLEO-F767ZI se distingue de las STM32F407VET6 utilizadas en la primera etapa. La segunda etapa no forma parte del alcance del trabajo de grado actual, que se limita al enlace bidireccional punto a punto, ni se presenta como una implementación ya validada.

## 2. Microcontrolador STM32F407VET6

| Recurso | Característica | Pertinencia |
|---|---|---|
| Núcleo | ARM Cortex-M4 de 32 bits, hasta 168 MHz | Control, procesamiento de bloques y comunicación |
| FPU y DSP | FPU de precisión simple e instrucciones DSP | Capacidad disponible para procesamiento numérico y futuras funciones |
| Flash | 512 KiB | Almacenamiento del firmware y bibliotecas |
| SRAM | 192 KiB, incluidos 64 KiB CCM | Buffers y variables; CCM no accesible por DMA de propósito general |
| DMA | Dos controladores con ocho streams cada uno | Transferencia autónoma entre USART y memoria |
| Comunicación serial | Cuatro USART y dos UART | Generación y recepción asíncrona por hardware |
| Temporizadores | TIM2 y TIM5 de 32 bits, otros TIM de 16 bits y SysTick | Guardas, supervisión temporal y futura medición de latencia |
| USB | USB OTG FS con PHY integrado, 12 Mbit/s nominales | USB CDC independiente de USART1 |
| Ethernet | MAC 10/100 Mbit/s | Capacidad del silicio para futuras interfaces con PHY externo; no implementada en V1.1 |
| Encapsulado | LQFP100 | Integración en tarjeta de desarrollo |

Fuente: [STMicroelectronics, STM32F407VE](https://www.st.com/en/microcontrollers-microprocessors/stm32f407ve.html), [familia STM32F4](https://www.st.com/en/microcontrollers-microprocessors/stm32f4-series/products.html) y [manual de referencia RM0090](https://www.st.com/resource/en/reference_manual/rm0090-stm32f407-advanced-armbased-32bit-mcus-stmicroelectronics.pdf).

El enlace UART utiliza USART1, conectado a APB2 a 84 MHz. Con sobremuestreo por 16, el límite nominal de la interfaz a ese reloj es 5,25 Mbit/s; por tanto, existe margen teórico para la meta de 4 Mbit/s. Este margen no demuestra funcionamiento óptico a esa velocidad. La generación de tramas por hardware libera al núcleo de la temporización individual de los bits. La SRAM accesible por DMA permite alojar los buffers actuales de 8192 bytes RX y 4096 bytes TX; los 192 KiB totales no deben interpretarse como memoria íntegramente accesible por DMA.

## 3. Tarjeta de desarrollo utilizada

La plataforma experimental emplea dos tarjetas de desarrollo basadas en STM32F407VET6, una por estación. No corresponde identificar estas tarjetas como NUCLEO ni atribuirles un fabricante, revisión, regulador, conectores adicionales o PHY Ethernet sin verificar físicamente la referencia comercial y su esquema.

La configuración efectiva del proyecto y las pruebas permiten identificar los siguientes recursos:

| Recurso utilizado | Configuración o función |
|---|---|
| Microcontrolador | STM32F407VET6 |
| Referencia de reloj HSE | 8 MHz configurados en el firmware |
| Reloj del núcleo | 168 MHz |
| Reloj APB2 | 84 MHz |
| Reloj USB | 48 MHz |
| PA9 | USART1 TX hacia LiTra |
| PA10 | USART1 RX desde LiRe; pull-up configurado |
| PA11 / PA12 | USB OTG FS DM / DP |
| Alimentación y lógica | Interfaz de señales de 3,3 V; alimentación por USB en las pruebas eléctricas |
| Programación y depuración | ST-Link empleado durante el desarrollo; desconectado en las pruebas funcionales indicadas |
| Control experimental | USB CDC, puertos COM independientes en un mismo computador |

Fuentes internas: [archivo IOC](../firmware/DatLight_UART/DatLight_UART.ioc), [main.c](../firmware/DatLight_UART/Core/Src/main.c) y [metodología](metodologia.md).

La tarjeta evita el diseño inicial de una PCB digital específica, facilita la conexión de los módulos ópticos, la sustitución de estaciones y la depuración del firmware. El acceso independiente a USB y USART evita utilizar la misma interfaz para datos experimentales y comandos de control. La disponibilidad de un MAC Ethernet en el microcontrolador no implica que la tarjeta disponga de RJ45, PHY o un enlace Ethernet funcional. La referencia comercial exacta, fotografía, esquema de alimentación y pinout completo de la tarjeta están pendientes de incorporación.

## 4. Justificación de STM32CubeIDE

El entorno seleccionado es STM32CubeIDE 1.17.0, con STM32CubeMX 6.13.0, STM32Cube FW_F4 1.28.3 y GNU Tools for STM32 12.3.rel1 (GCC 12.3.1). La versión del entorno, las dependencias y las condiciones de reproducción se detallan en [entorno_desarrollo.md](entorno_desarrollo.md).

La ventaja principal no reside en que el IDE ejecute el firmware más rápido por sí mismo, sino en la posibilidad de configurar y documentar de forma explícita el hardware, utilizar HAL y CMSIS, administrar clocks y prioridades NVIC, asignar streams DMA y gestionar el proyecto C completo. El archivo IOC conserva las decisiones de configuración; los archivos del compilador, linker, startup y bibliotecas permiten inspeccionar la composición del firmware. La depuración por SWD con ST-Link, los breakpoints, registros y vistas de memoria facilitan el diagnóstico, aunque detener el procesador durante una comunicación altera el comportamiento temporal.

Estas características favorecen la trazabilidad de la implementación y el análisis de errores de comunicación. No sustituyen las mediciones físicas ni garantizan por sí mismas una implementación eficiente.

Referencia: [STM32CubeIDE — STMicroelectronics](https://www.st.com/en/development-tools/stm32cubeide.html).

## 5. Arquitectura de programación: interrupciones, temporización y DMA

La versión actual se desarrolla en C, sin sistema operativo ni FreeRTOS. El bucle cooperativo ejecuta las tareas de USB, respuestas y supervisión de prueba. El USART genera y recibe las tramas; DMA2 Stream7 transmite en modo normal y DMA2 Stream2 recibe en modo circular, con prioridad de arbitraje RX muy alta y TX baja. Las interrupciones USART, DMA y USB permiten atender eventos; los callbacks de aplicación registran banderas y errores, mientras la comparación de bytes y el protocolo se procesan fuera de ellos.

SysTick, con resolución nominal de 1 ms, se utiliza para guardas, timeout y marcas de tiempo. No se han implementado TIM2/TIM5 en V1.1. Su uso futuro permitiría mejorar la resolución temporal y facilitar una arquitectura más orientada a eventos. El sondeo del contador DMA continúa presente en la versión actual; no se trata de una implementación exclusivamente por interrupciones.

```mermaid
flowchart LR
    PC["DatLight TestBench"] <-->|USB CDC| USB["Control y resultados"]
    USB <--> CPU["Cortex-M4: máquina de estados"]
    CPU --> TX["Buffer TX"]
    TX --> DT["DMA TX"]
    DT --> UART["USART1"]
    UART --> DR["DMA RX"]
    DR --> RX["Buffer RX"]
    RX --> CPU
    UART -. eventos y errores .-> CPU
    DT -. finalización .-> CPU
    DR -. eventos .-> CPU
    CLK["SysTick 1 ms"] -. tiempo y guardas .-> CPU
```

## 6. Comparación con un enfoque convencional basado en Arduino IDE

Arduino IDE y STM32CubeIDE son entornos de desarrollo, no arquitecturas de hardware. En el mismo STM32, Arduino mediante STM32duino puede utilizar UART por hardware, interrupciones, temporizadores y también HAL/DMA mediante una implementación específica. Por ello, no es técnicamente correcto afirmar que Arduino IDE sea intrínsecamente incapaz de implementar DatLight. La comparación se refiere a un sketch convencional basado en setup/loop, Serial.available(), Serial.read(), Serial.write(), retardos bloqueantes y buffers pequeños, sin diseño explícito de concurrencia ni transferencia por DMA.

A modo ilustrativo, un esquema simplificado de eco sería:

```cpp
// Ejemplo hipotético; no corresponde al firmware DatLight.
void loop() {
    while (Serial1.available() > 0) {
        int dato = Serial1.read();
        Serial1.write((uint8_t)dato);
    }
    delay(3);
}
```

Este ejemplo devuelve cada byte inmediatamente, no implementa eco alternado por bloques ni el protocolo experimental. La UART hardware puede conservar el ritmo de bits, pero el software debe vaciar y alimentar sus colas. Si el buffer RX de un sketch hipotético fuera de 64 bytes útiles, sin atención del consumidor se llenaría en aproximadamente 320 µs a 2 Mbit/s (8N1). Una pausa de 3 ms permitiría la llegada de 600 caracteres si el flujo permanece continuo. Sin capacidad de almacenamiento suficiente ni control de flujo, habría riesgo de pérdida de datos por saturación. Estos valores son cálculos ilustrativos, no mediciones de Arduino ni tamaños afirmados para todas las bibliotecas.

| Magnitud nominal | 2 Mbit/s | 4 Mbit/s (meta) |
|---|---:|---:|
| Duración de bit | 0,5 µs | 0,25 µs |
| Duración de carácter 8N1 | 5 µs | 2,5 µs |
| Caracteres por segundo | 200000 | 400000 |
| Ciclos de CPU de 168 MHz por carácter | 840 | 420 |
| Tiempo para llenar 64 bytes útiles sin consumo | 320 µs | 160 µs |
| Caracteres durante una pausa de 3 ms | 600 | 1200 |
| Tiempo ideal para transmitir 4096 bytes | 20,48 ms | 10,24 ms |

La hipótesis de una interrupción por carácter implicaría hasta 200000 eventos/s por sentido a 2 Mbit/s, o 400000 a 4 Mbit/s. No se trata de una carga medida ni de una prueba de imposibilidad: el costo real depende de la implementación de la ISR, las colas y las demás tareas. Un enfoque de bit-banging añade dependencia directa del software a la temporización de cada bit, por lo que resulta menos adecuado para el enlace que el USART por hardware.

| Aspecto | Sketch convencional hipotético | DatLight V1.1 |
|---|---|---|
| Transferencia UART | API de lectura/escritura por byte y colas | USART con DMA por bloques |
| Atención de datos | Dependiente de la frecuencia de servicio y de la biblioteca | Movimiento autónomo DMA; verificación en bucle principal |
| Esperas | delay o lecturas bloqueantes, si se utilizan | Máquina de estados y comprobaciones de tiempo sin HAL_Delay en operación normal |
| Almacenamiento | Depende del core y de los buffers configurados | RX 8192 y TX 4096 bytes estáticos |
| Errores | Requiere instrumentación adicional para contadores específicos | PE, NE, FE, ORE, DMA, discrepancias y errores de bit |
| Eco | El ejemplo devuelve bytes de inmediato | Eco de bloques completos con guarda y roles definidos |
| Trazabilidad | Depende de la configuración del core y del proyecto | IOC, configuración HAL/NVIC/DMA, compilador y fuentes publicados |

El escenario simplificado no constituye una implementación funcional equivalente para los requisitos de DatLight: carece de protocolo de control, gestión de bloques, guardas controladas, detección detallada de errores y medición BER; además, puede perder bytes bajo las condiciones de saturación descritas. No se ha realizado una prueba comparativa Arduino frente a CubeIDE ni se atribuyen resultados experimentales de fallo a Arduino. Un firmware Arduino avanzado que emplease los mismos recursos de hardware y una arquitectura equivalente podría ser funcional; el entorno CubeIDE se seleccionó por el control explícito y reproducible de la implementación.

Referencias: [STM32duino](https://github.com/stm32duino/Arduino_Core_STM32), [API STM32duino](https://github.com/stm32duino/Arduino_Core_STM32/wiki/API), [implementación UART](https://github.com/stm32duino/Arduino_Core_STM32/blob/main/cores/arduino/Serial.h).

## 7. Alcance de la validación

Los resultados eléctricos publicados establecen la referencia funcional de firmware y TestBench a 2 Mbit/s. La etapa eléctrica de referencia se considera concluida; las pruebas cableadas adicionales se reservan para diagnóstico. La prioridad experimental es la integración óptica LiTra–LiRe y la caracterización de las tres variantes de receptor. La eficiencia de CPU, consumo, latencias de interrupción y operación a 4 Mbit/s no se han cuantificado todavía. El diseño actual no se presenta como full-duplex de aplicación ni como interfaz Ethernet terminada.

## Desarrollo y financiación institucional

La primera etapa de DatLight corresponde al trabajo de grado **DatLight: prototipo de sistema de comunicación bidireccional por luz visible basado en SiPM**, desarrollado por Santiago Rodríguez Bohada y Karol Mancera, estudiantes de Ingeniería Electrónica de la Universidad Antonio Nariño, Sede Villavicencio, bajo la dirección del Dr. Javier Castaño, Profesor Asociado. Su alcance comprende el enlace óptico bidireccional punto a punto y su caracterización experimental, sin exigir Ethernet/TCP-IP.

El desarrollo del prototipo integral de DatLight, con capacidad proyectada de navegación en Internet mediante una interfaz transparente Ethernet–Luz, es financiado por la Universidad Antonio Nariño a través de la **Convocatoria de Prototipos 2026**. La segunda etapa completa está a cargo del Dr. Javier Castaño y se fundamenta en los resultados de la primera etapa. Incluye la integración del puente Ethernet–UART en ambos extremos del enlace VLC/OOK, con NUCLEO-F767ZI como plataforma seleccionada. La navegación en Internet constituye un objetivo de esta etapa y no un resultado validado hasta la fecha.

La financiación institucional y la responsabilidad de la segunda etapa se registran conforme a la información del equipo de desarrollo; no se consigna número de contrato, monto ni fechas administrativas no aportadas.

Véase [créditos y referencias de fabricantes](creditos_tecnologicos.md).
