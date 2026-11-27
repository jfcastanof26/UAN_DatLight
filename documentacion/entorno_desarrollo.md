# Entorno de desarrollo y reproducibilidad

## Firmware DatLight UART V1.1

| Componente | Versión / configuración |
|---|---|
| STM32CubeIDE | 1.17.0 |
| STM32CubeMX | 6.13.0 |
| Base de datos CubeMX | DB.6.0.130 |
| Paquete STM32Cube FW_F4 | 1.28.3 |
| Compilador | GNU ARM GCC (arm-none-eabi-gcc); versión exacta pendiente de registro |
| Microcontrolador | STM32F407VET6 (ARM Cortex-M4) |
| Lenguaje y arquitectura | C, bare metal |
| Bibliotecas | HAL, CMSIS, STM32 USB Device Library CDC incluidas en el proyecto |

Las versiones de CubeMX, base de datos y paquete de firmware proceden del archivo [DatLight_UART.ioc](../firmware/DatLight_UART/DatLight_UART.ioc). La configuración del compilador se conserva en [.cproject](../firmware/DatLight_UART/.cproject). La versión exacta de GCC deberá obtenerse de la herramienta utilizada realmente por CubeIDE, mediante `arm-none-eabi-gcc --version` con el ejecutable seleccionado por el IDE. No debe deducirse de la versión del IDE.

## DatLight TestBench V1.1

Registro del entorno local de Windows del 27 de noviembre de 2026, obtenido mediante `python --version`, `python -m pip --version` y `python -m pip freeze` en el entorno virtual de DatLight.

| Componente | Versión registrada |
|---|---|
| Python | 3.11.9 |
| pip | 24.0 |
| PySide6 | 6.12.0 |
| PySerial | 3.5 |
| Matplotlib | 3.11.2 |
| NumPy | 2.4.6 |
| Sistema operativo | Windows (edición y compilación exactas pendientes de registro) |
| Entorno virtual | .venv |

El [archivo requirements_lock.txt](../software/DatLight_TestBench/requirements_lock.txt) conserva las 18 entradas del resultado de pip freeze sin modificar sus versiones. Incluye paquetes auxiliares y componentes instalados que no necesariamente son dependencias directas de TestBench. El archivo [requirements_datlight.txt](../software/DatLight_TestBench/requirements_datlight.txt) conserva las tres dependencias directas sin fijar versiones. El BAT original permanece sin cambios: admite Python >= 3.10, busca preferentemente 3.12 y después 3.11 cuando crea un entorno nuevo; esto no equivale a una certificación de compatibilidad con todas las versiones.

## Reproducción del entorno registrado

Con Python 3.11.9 instalado, abrir CMD en la carpeta software/DatLight_TestBench y utilizar un entorno separado, sin modificar la instalación funcional:

```bat
py -3.11 -m venv .venv_repro
.venv_repro\Scripts\python.exe --version
.venv_repro\Scripts\python.exe -m pip install pip==24.0
.venv_repro\Scripts\python.exe -m pip install -r requirements_lock.txt
.venv_repro\Scripts\python.exe -m pip check
.venv_repro\Scripts\python.exe DatLight_TestBench.py
```

Verificar que el intérprete seleccionado sea exactamente 3.11.9 antes de instalar. Los paquetes deben estar disponibles para la plataforma y arquitectura utilizadas. El listado registra el entorno existente; la reinstalación limpia a partir del archivo lock, la compilación del firmware desde GitHub en otro equipo y la validación de la última revisión gráfica todavía están pendientes. No se han verificado la disponibilidad externa ni la resolución de todas las versiones fijadas.

## Referencias

- [STM32CubeIDE](https://www.st.com/en/development-tools/stm32cubeide.html)
- [STM32CubeMX](https://www.st.com/en/development-tools/stm32cubemx.html)
- [Python 3.11.9](https://www.python.org/downloads/release/python-3119/)
- [PySide6](https://pypi.org/project/PySide6/)
- [PySerial](https://pypi.org/project/pyserial/)
- [Matplotlib](https://pypi.org/project/matplotlib/)
