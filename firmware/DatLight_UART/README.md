# DatLight_UART V1.1

Proyecto completo para STM32F407VET6 con STM32CubeIDE 1.17.0, USART1 2 Mbit/s 8N1. Roles 0/1 iniciador/respondedor de eco, 2/3 transmisor/receptor simplex. Identificación `DATLIGHT UART V1.1 2000000 8N1`.

La versión conserva el proyecto Echo V1.0 y sustituye únicamente `Core/Src/main.c` por la V1.1 compilada y validada experimentalmente. Los 120 archivos de proyecto corresponden a esta composición. El repositorio excluye salidas de compilación y metadata de workspace e incluye `.project`, `.cproject`, `.mxproject`, `.settings`, `.ioc`, scripts de linker y bibliotecas de terceros.

Para reproducir el proyecto, importar como proyecto existente en STM32CubeIDE, ejecutar Clean y Build y programar ambas placas con el mismo firmware. No regenerar las secciones de código de usuario sin revisión. Consultar la [descripción técnica](../../documentacion/firmware.md). La comprobación de recompilación a partir de una descarga de GitHub en otro computador está pendiente.
