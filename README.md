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

Dos estaciones, cada una con un STM32F407VET6, un transmisor DatLight LiTra y un receptor DatLight LiRe. USART1 opera a 2 Mbit/s en formato 8N1, con PA9 (TX), PA10 (RX), DMA independiente y USB CDC para control desde Python.

El enlace eléctrico de referencia se utiliza para verificar la implementación digital antes de sustituir las conexiones TX/RX cruzadas por los dos canales ópticos.

## Estado experimental — 27 de noviembre de 2026

| Prueba | Estado |
|---|---|
| Eco eléctrico A → B → A, 4096 bytes | Satisfactoria |
| Eco eléctrico B → A → B, 4096 bytes | Satisfactoria |
| Prueba extendida, 1000 ecos por iniciador | Procedimiento preparado; resultados pendientes |
| Eco óptico integrado | Pendiente de validación |
| Ethernet–UART óptico transparente | Desarrollo futuro |

En la prueba básica se transportaron 131 072 bits de datos en ambos sentidos, sin errores observados. El tiempo de ida y retorno registrado fue de 47 ms y 46 ms respectivamente. Esto no implica una BER real nula ni demuestra funcionamiento full-duplex.

## Organización del repositorio

- `propiedad_intelectual/`: referencias bibliográficas de las patentes (sin copias).
- `hardware/`: circuitos LiTra, LiRe PIN, LiRe S12, LiRe S13 y alimentación.
- `firmware/DatLight_UART/`: proyecto STM32CubeIDE completo.
- `pruebas/`: scripts Python y archivos BAT de eco básico y extendido.
- `resultados/`: datos experimentales eléctricos y ópticos.
- `documentacion/`: descripción técnica, metodología e informes.
- `fotografias/`: evidencia fotográfica original.

- `trabajo_de_grado/`: propuesta ajustada a STM32F407VET6 y futuro documento final.

Consultar el [inventario de actualización](documentacion/inventario.md) para conocer los archivos pendientes. La presencia de una sección no implica que todos sus materiales estén publicados.
