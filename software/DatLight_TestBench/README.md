# DatLight TestBench V1.1

Aplicación desarrollada en Python con PySide6 para Windows. Permite seleccionar dos COM, ejecutar pruebas simplex y eco alternado, importar y exportar CSV, registrar condiciones experimentales, analizar BER y generar gráficas. Para instalarla, ejecutar `Ejecutar_DatLight_TestBench.bat` con los cuatro archivos de esta carpeta juntos. Se recomienda Python 3.11 o 3.12; la primera instalación puede requerir Internet. El BAT crea el entorno virtual y verifica dependencias.

La revisión gráfica actual incorpora mejoras de registro, perfil básico, análisis y gráficas. Su validación en Windows está pendiente. La [revisión gráfica de referencia validada](version_validada) se conserva íntegra y corresponde a las pruebas básica y extendida corta. Ambas revisiones emplean el mismo módulo de comunicación validado y firmware V1.1. El instalador definitivo, logo UAN 50 años y manuales completos están pendientes.

## Entorno registrado

Windows 10 Pro, versión 22H2, compilación 19045.6466. Python 3.11.9, pip 24.0, PySide6 6.12.0, PySerial 3.5, Matplotlib 3.11.2 y NumPy 2.4.6. El [archivo requirements_lock.txt](requirements_lock.txt) registra el entorno completo. El BAT continúa utilizando las dependencias flexibles originales. Véase [reproducibilidad](../../documentacion/entorno_desarrollo.md).
