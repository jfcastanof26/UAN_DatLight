# UAN_DatLight

## Sistema de comunicación bidireccional por luz visible basado en SiPM

DatLight es una tecnología de comunicación óptica inalámbrica desarrollada en la Universidad Antonio Nariño (UAN), con origen en LabDet-UAN y continuidad experimental en la sede Villavicencio. Su desarrollo explora el uso de iluminación LED para transmitir información mediante luz visible (VLC), con receptores ópticos basados en fotomultiplicadores de silicio (SiPM).

El repositorio documenta el desarrollo científico y tecnológico, sus antecedentes de propiedad intelectual y el prototipo experimental punto a punto. La versión actual utiliza dos estaciones STM32 y comunicación UART asíncrona aplicada a modulación óptica OOK.

## Inventores originales

- Dr. Luis Fernando Castañeda (Q. E. P. D.), Profesor Asociado UAN.
- Dr. Javier Castaño, Profesor Asociado UAN.
- Dr. Rafael Gutiérrez, Profesor Titular UAN.

## Desarrollo de la versión actual

- Santiago Rodríguez Bohada, estudiante de Ingeniería Electrónica, Universidad Antonio Nariño, Sede Villavicencio.
- Karol Mancera, estudiante de Ingeniería Electrónica, Universidad Antonio Nariño, Sede Villavicencio.

Dirección: Dr. Javier Castaño.

El desarrollo de esta versión cuenta con asistencia de ChatGPT Plus en programación, documentación técnica, estructuración, organización, actualización y mantenimiento del repositorio GitHub. La concepción, dirección científica y tecnológica, decisiones de diseño y validación experimental corresponden al equipo de desarrollo de DatLight.

## Propiedad intelectual

El receptor óptico LiRe se relaciona con la familia de patentes sobre recepción de señales ópticas de baja potencia en condiciones de alta incidencia de luz de fondo:

- Estados Unidos: [US 11,177,882](https://patents.justia.com/patent/11177882), concedida el 16 de noviembre de 2021 a la Universidad Antonio Nariño.
- Colombia: expediente NC2018/0007716.
- México: expediente MX/a/2020/005408, publicación MX2020005408A.

La tecnología de acceso múltiple corresponde al expediente colombiano NC2017/0004818: dispositivo transceptor multiusuario óptico inalámbrico basado en SiPM y barrera opaca para separar los canales de subida y bajada.

Los tres inventores indicados anteriormente están asociados a estas referencias. Los números de expediente se distinguen de los números definitivos de concesión, cuya verificación está pendiente en Colombia y México. Referencia complementaria: [CvLAC](https://scienti.minciencias.gov.co/cvlac/visualizador/generarCurriculoCv.do?cod_rh=0000458279).

La publicación del repositorio no constituye una licencia de explotación de las patentes ni una autorización general para reutilizar el código. Las licencias originales de los componentes de terceros se conservan; la licencia del código propio está pendiente de definición.

## Arquitectura de la versión experimental

La arquitectura comprende dos estaciones STM32F407VET6, cada una prevista con un transmisor DatLight LiTra y un receptor DatLight LiRe. USART1 opera a 2 Mbit/s en formato 8N1 (PA9 TX, PA10 RX), con DMA independiente y USB CDC para el control de las estaciones desde un computador.

El firmware DatLight UART V1.1 implementa simplex A→B, simplex B→A y eco alternado A→B→A y B→A→B. La modalidad de eco devuelve exactamente el bloque recibido antes de iniciar el siguiente intercambio. Esta versión no implementa full-duplex de aplicación. El enlace eléctrico cableado constituye la referencia para la posterior integración óptica.

El firmware está desarrollado en C, con HAL y CMSIS, en una arquitectura bare metal que combina DMA, interrupciones y un bucle cooperativo. Las decisiones de diseño, el aprovechamiento de recursos y las posibilidades de optimización se detallan en la [documentación del firmware](documentacion/firmware.md).

La [justificación de la plataforma digital](documentacion/plataforma_digital.md) desarrolla las características del STM32F407VET6, la tarjeta utilizada, la selección de STM32CubeIDE y la comparación con un enfoque de programación convencional mediante Arduino.

## Etapas de desarrollo

La primera etapa corresponde al enlace UART–OOK punto a punto y a la caracterización de LiTra y LiRe mediante STM32F407VET6 y DatLight TestBench. La segunda comprende el puente bidireccional Ethernet–UART para transportar tramas Ethernet a través del enlace óptico, con NUCLEO-F767ZI como plataforma seleccionada para la interfaz Ethernet integrada. Esta segunda etapa es una ampliación del proyecto DatLight y queda fuera del alcance del trabajo de grado actual. Su implementación y validación están pendientes. Véase la [justificación de la plataforma digital](documentacion/plataforma_digital.md#desarrollo-en-dos-etapas).

## Estado experimental — 27 de noviembre de 2026

| Prueba | Firmware | Resultado |
|---|---|---|
| Eco eléctrico básico | Echo V1.0 | 2/2 intercambios satisfactorios |
| Eco eléctrico extendido parcial | Echo V1.0 | 485/485 intercambios completados; plan original de 2000 no completado |
| Simplex y eco por consola | V1.1 | 4/4 según salida de consola; CSV no disponible |
| Caracterización eléctrica básica desde GUI | V1.1 | 4/4 |
| Caracterización eléctrica extendida corta desde GUI | V1.1 | 40/40 (10 repeticiones por modalidad) |
| Última revisión gráfica de TestBench | V1.1 | Código disponible; validación en Windows pendiente |
| Caracterización óptica integrada | — | Pendiente |
| Ethernet–UART óptico transparente | — | Desarrollo futuro |

Los cuatro CSV originales disponibles de las pruebas de eco V1.0 y de GUI V1.1 se conservan en [resultados/enlace_electrico](resultados/enlace_electrico). Todos los intercambios registrados fueron satisfactorios. Estos resultados no constituyen una demostración de una BER verdadera nula, funcionamiento full-duplex ni validación del enlace óptico.

## Organización del repositorio

- [propiedad_intelectual/](propiedad_intelectual): referencias bibliográficas de las patentes (sin copias).
- [hardware/](hardware): LiTra, LiRe PIN, LiRe S12, LiRe S13 y alimentación.
- [firmware/DatLight_UART/](firmware/DatLight_UART): proyecto completo STM32CubeIDE V1.1, con archivos de configuración, código fuente, HAL, CMSIS, USB y licencias originales.
- [firmware/versiones/](firmware/versiones): fuente histórica Echo V1.0.
- [software/DatLight_TestBench/](software/DatLight_TestBench): aplicación gráfica, módulo de comunicación, lanzador BAT y dependencias.
- [pruebas/](pruebas): scripts de consola, eco V1.0 y simplex/eco V1.1.
- [resultados/](resultados): datos experimentales eléctricos y ópticos.
- [documentacion/](documentacion): arquitectura, circuitos, firmware, metodología, informes, guía de instalación y manuales.
- [fotografias/](fotografias): sección para evidencia fotográfica original.
- [trabajo_de_grado/](trabajo_de_grado): propuesta ajustada a STM32F407VET6 y futuro documento final.

El [inventario de actualización](documentacion/inventario.md) distingue los materiales publicados de los pendientes.

## Entorno de desarrollo

El firmware utiliza STM32CubeIDE 1.17.0, STM32CubeMX 6.13.0 y STM32Cube FW_F4 1.28.3 y GNU ARM GCC 12.3.1 (GNU Tools for STM32 12.3.rel1.20240926-1715). El sistema operativo registrado es Windows 10 Pro 22H2, compilación 19045.6466. El entorno local de DatLight TestBench registrado utiliza Python 3.11.9, pip 24.0, PySide6 6.12.0, PySerial 3.5, Matplotlib 3.11.2 y NumPy 2.4.6. Véase [entorno de desarrollo y reproducibilidad](documentacion/entorno_desarrollo.md).
