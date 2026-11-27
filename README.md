# UAN_DatLight

## Sistema de comunicación bidireccional por luz visible basado en SiPM

Con DatLight desarrollamos una tecnología de comunicación óptica inalámbrica en la Universidad Antonio Nariño (UAN), con origen en LabDet-UAN y continuidad experimental en la sede Villavicencio. Exploramos el uso de iluminación LED para transmitir información mediante luz visible (VLC), con receptores ópticos basados en fotomultiplicadores de silicio (SiPM).

En este repositorio documentamos nuestro desarrollo científico y tecnológico, sus antecedentes de propiedad intelectual y el prototipo experimental punto a punto. En la versión actual utilizamos dos estaciones STM32 y comunicación UART asíncrona aplicada a modulación óptica OOK.

## Inventores originales

- Dr. Luis Fernando Castañeda (Q. E. P. D.), Profesor Asociado UAN.
- Dr. Javier Castaño, Profesor Asociado UAN.
- Dr. Rafael Gutiérrez, Profesor Titular UAN.

## Desarrollo de la versión actual

- Santiago Rodríguez Bohada, estudiante de Ingeniería Electrónica, Universidad Antonio Nariño, Sede Villavicencio.
- Karol Mancera, estudiante de Ingeniería Electrónica, Universidad Antonio Nariño, Sede Villavicencio.

Dirección: Dr. Javier Castaño.

En el desarrollo de esta versión contamos con asistencia de ChatGPT Plus para programación y documentación.

## Propiedad intelectual

Relacionamos el receptor óptico LiRe con la familia de patentes sobre recepción de señales ópticas de baja potencia en condiciones de alta incidencia de luz de fondo:

- Estados Unidos: [US 11,177,882](https://patents.justia.com/patent/11177882), concedida el 16 de noviembre de 2021 a la Universidad Antonio Nariño.
- Colombia: expediente NC2018/0007716.
- México: expediente MX/a/2020/005408, publicación MX2020005408A.

La tecnología de acceso múltiple corresponde al expediente colombiano NC2017/0004818: dispositivo transceptor multiusuario óptico inalámbrico basado en SiPM y barrera opaca para separar los canales de subida y bajada.

Los tres inventores indicados anteriormente están asociados a estas referencias. Distinguimos los números de expediente de los números definitivos de concesión, cuya verificación está pendiente en Colombia y México. Referencia complementaria: [CvLAC](https://scienti.minciencias.gov.co/cvlac/visualizador/generarCurriculoCv.do?cod_rh=0000458279).

La publicación de nuestro repositorio no constituye una licencia de explotación de las patentes ni una autorización general para reutilizar el código. Conservamos las licencias originales de los componentes de terceros; tenemos pendiente definir la licencia de nuestro código.

## Arquitectura de la versión experimental

Empleamos dos estaciones STM32F407VET6, cada una prevista con un transmisor DatLight LiTra y un receptor DatLight LiRe. Configuramos USART1 a 2 Mbit/s en formato 8N1 (PA9 TX, PA10 RX), con DMA independiente y USB CDC para controlar las estaciones desde un computador.

En nuestro firmware DatLight UART V1.1 implementamos simplex A→B, simplex B→A y eco alternado A→B→A y B→A→B. En eco devolvemos exactamente el bloque recibido antes de iniciar el siguiente intercambio. En esta versión no implementamos full-duplex de aplicación. Utilizamos el enlace eléctrico cableado como referencia para la posterior integración óptica.

Desarrollamos el firmware en C, con HAL y CMSIS, en una arquitectura bare metal que combina DMA, interrupciones y un bucle cooperativo. Detallamos las decisiones de diseño, el aprovechamiento de recursos y las posibilidades de optimización en nuestra [documentación del firmware](documentacion/firmware.md).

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

Conservamos los cuatro CSV originales disponibles de nuestras pruebas de eco V1.0 y de GUI V1.1 en [resultados/enlace_electrico](resultados/enlace_electrico). Todos los intercambios registrados fueron satisfactorios. No interpretamos estos resultados como demostración de una BER verdadera nula, funcionamiento full-duplex ni validación del enlace óptico.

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

En nuestro [inventario de actualización](documentacion/inventario.md) distinguimos los materiales publicados de los pendientes.
