# UAN_DatLight

## Sistema de comunicación bidireccional por luz visible basado en SiPM

DatLight es una tecnología de comunicación óptica inalámbrica desarrollada en la Universidad Antonio Nariño (UAN), con origen en LabDet-UAN y continuidad experimental en la sede Villavicencio. Explora el uso de iluminación LED para transmitir información mediante luz visible (VLC), con receptores ópticos basados en fotomultiplicadores de silicio (SiPM).

El repositorio documenta el desarrollo científico y tecnológico, sus antecedentes de propiedad intelectual y el prototipo experimental punto a punto. La versión actual utiliza dos estaciones STM32 y comunicación UART asíncrona aplicada a modulación óptica OOK.

## Inventores originales

- Dr. Luis Fernando Castañeda (Q. E. P. D.), Profesor Asociado UAN.
- Dr. Javier Castaño, Profesor Asociado UAN.
- Dr. Rafael Gutiérrez, Profesor Titular UAN.

## Desarrollo de la versión actual

- Santiago Rodríguez Bohada, estudiante de Ingeniería Electrónica, Universidad Antonio Nariño, Sede Villavicencio.
- Karol Mancera, estudiante de Ingeniería Electrónica, Universidad Antonio Nariño, Sede Villavicencio.

Dirección: Dr. Javier Castaño.

El desarrollo de la versión actual ha contado con asistencia de ChatGPT Plus para programación y documentación.

## Propiedad intelectual

El receptor óptico LiRe se relaciona con la familia de patentes sobre recepción de señales ópticas de baja potencia en condiciones de alta incidencia de luz de fondo:

- Estados Unidos: [US 11,177,882](https://patents.justia.com/patent/11177882), concedida el 16 de noviembre de 2021 a la Universidad Antonio Nariño.
- Colombia: expediente NC2018/0007716.
- México: expediente MX/a/2020/005408, publicación MX2020005408A.

La tecnología de acceso múltiple corresponde al expediente colombiano NC2017/0004818: dispositivo transceptor multiusuario óptico inalámbrico basado en SiPM y barrera opaca para separar los canales de subida y bajada.

Los tres inventores indicados anteriormente están asociados a estas referencias. Los expedientes no se presentan como números definitivos de concesión cuando estos no han sido verificados. Referencia complementaria: [CvLAC](https://scienti.minciencias.gov.co/cvlac/visualizador/generarCurriculoCv.do?cod_rh=0000458279).

La publicación del repositorio no constituye una licencia de explotación de las patentes ni una autorización general para reutilizar el código. Se conservan las licencias originales de los componentes de terceros; la licencia propia está pendiente de definición.

## Arquitectura de la versión experimental

Dos estaciones STM32F407VET6, cada una con un transmisor DatLight LiTra y un receptor DatLight LiRe. USART1 opera a 2 Mbit/s en formato 8N1 (PA9 TX, PA10 RX), con DMA independiente y USB CDC para el control desde un computador.

El firmware DatLight UART V1.1 soporta simplex A→B, simplex B→A y eco alternado A→B→A y B→A→B. La modalidad de eco devuelve exactamente el bloque recibido antes de iniciar el siguiente intercambio. No se implementa full-duplex de aplicación en esta versión. El enlace eléctrico cableado es la referencia para la posterior integración óptica.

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

Los cuatro CSV originales disponibles de las pruebas de eco V1.0 y de GUI V1.1 se conservan en [resultados/enlace_electrico](resultados/enlace_electrico). Todos los intercambios registrados fueron satisfactorios. No se afirma una BER verdadera nula, funcionamiento full-duplex ni validación del enlace óptico.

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

Consultar el [inventario de actualización](documentacion/inventario.md) para conocer los archivos pendientes. La presencia de una sección no implica que todos sus materiales estén publicados.
