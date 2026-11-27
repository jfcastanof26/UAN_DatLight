# DatLight_UART V1.1

Proyecto completo STM32F407VET6, STM32CubeIDE 1.17.0, USART1 2 Mbit/s 8N1. Roles 0/1 iniciador/respondedor de eco, 2/3 transmisor/receptor simplex. Identificación `DATLIGHT UART V1.1 2000000 8N1`.

Se conserva el proyecto de la versión Echo V1.0 entregado por el equipo, sustituyendo únicamente `Core/Src/main.c` por la V1.1 que compiló y se validó experimentalmente. Los 120 archivos de proyecto coinciden con esta composición local. No se incluyen salidas de compilación ni metadata de workspace. Los archivos `.project`, `.cproject`, `.mxproject`, `.settings`, `.ioc`, scripts de linker y bibliotecas de terceros se incluyen.

Importar como proyecto existente en STM32CubeIDE, ejecutar Clean y Build y programar ambas placas con el mismo firmware. No regenerar las secciones de código de usuario sin revisión. Consultar [descripción técnica](../../documentacion/firmware.md). No se ha recompilado aquí el proyecto descargado desde GitHub; esa comprobación se efectuará durante la verificación de reproducibilidad.
