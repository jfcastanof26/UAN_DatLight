# DatLight LiRe: receptores ópticos y fotodetectores SiPM

## Antecedente científico y tecnológico

DatLight LiRe es la denominación reservada al receptor de comunicaciones VLC del proyecto DatLight. Su desarrollo se relaciona con la patente estadounidense [US11177882B2](https://patents.google.com/patent/US11177882B2/en), concedida el 16 de noviembre de 2021 a la Universidad Antonio Nariño, cuyos inventores son Luis Fernando Castañeda Melo, Javier Fernando Castaño Forero y Rafael María Gutiérrez Salamanca. Véase [propiedad intelectual](../propiedad_intelectual/README.md). No se confunde el receptor VLC con plataformas independientes de caracterización de SiPM.

## Principio de funcionamiento

Los SiPM de Hamamatsu Photonics K.K., comercializados como MPPC, contienen microceldas de avalancha operadas en modo Geiger con extinción individual. La suma de las respuestas produce una señal eléctrica dependiente de los eventos de detección, con ganancia interna elevada. La respuesta también depende de la sobretensión respecto a ruptura, temperatura, recuperación de microceldas, ruido oscuro, eventos correlacionados, iluminación de fondo y saturación. En comunicaciones OOK interesa recuperar la modulación sobre la componente de fondo, no únicamente detectar fotones aislados.

## Modelos empleados y características nominales

| Característica | S12571-010C (LiRe S12) | S13360-6025CS (LiRe S13) |
|---|---:|---:|
| Área activa | 1 × 1 mm | 6 × 6 mm |
| Paso de microcelda | 10 µm | 25 µm |
| Microceldas | 10 000 | 57 600 |
| Ganancia típica | 1,35 × 10⁵ | 7,0 × 10⁵ |
| Capacitancia terminal típica | 35 pF | 1280 pF |
| Encapsulado | Cerámico | Cerámico |

Valores de catálogo, no mediciones de los dispositivos individuales. Fuentes: Hamamatsu Photonics, ficha histórica S12571-010/-015 C/P (KAPD1044E, [copia de la ficha del fabricante alojada por tercero](https://hamamatsu.su/files/uploads/pdf/3_mppc/s12571-010_015_c_p_kapd1044e.pdf)); [S13360-6025CS, página oficial](https://hep.hamamatsu.com/eu/en/products/S13360-6025CS.html); [catálogo oficial MPPC](https://www.hamamatsu.com/us/en/product/optical-sensors/mppc/mppc_mppc-array/s13360_s13362_series.html). No se ha localizado una página oficial vigente específica del S12571-010C.

El S13 ofrece 36 veces el área activa y mayor ganancia típica, pero también mayor capacitancia terminal. En igualdad de irradiancia uniforme y geometría compatible, su área favorece la captación de flujo óptico, incluida la luz de fondo. El S12 ofrece menor capacitancia y microceldas más pequeñas, favorables para explorar respuestas rápidas y amplio rango dinámico. La capacitancia del detector influye en estabilidad, ruido y ancho de banda de la etapa TIA; por ello no es adecuado trasladar automáticamente el mismo dimensionamiento de realimentación entre ambos modelos. No se infiere una relación directa entre el área, la ganancia y la BER ni se establece una superioridad experimental anticipada.

## Variantes LiRe y arquitectura electrónica

| Variante | Fotodetector | Función |
|---|---|---|
| LiRe PIN | Fotodiodo PIN BPW34 | Referencia comparativa, sin multiplicación Geiger |
| LiRe S12 | Hamamatsu S12571-010C | Evaluar un SiPM de área reducida y baja capacitancia |
| LiRe S13 | Hamamatsu S13360-6025CS | Evaluar un SiPM de área mayor y mayor capacitancia |

La arquitectura funcional incluye fotodetector, amplificador de transimpedancia (LMH6643), discriminación por comparador y salida digital compatible con la lógica de 3,3 V de los STM32. La polarización de los SiPM se genera mediante conversión DC-DC; la tensión de operación debe establecerse para cada dispositivo a partir de su ruptura, sobretensión y condiciones de temperatura. El rizado de alimentación y su acoplamiento a la señal deben caracterizarse. Los esquemáticos definitivos y los valores de componentes se incorporarán tras verificar los archivos fabricados.

La comparación experimental deberá considerar distancia, iluminación, polarización, integridad de datos, BER, tasa útil y estabilidad. Las especificaciones del detector no equivalen a prestaciones del receptor completo. La integración óptica con DatLight UART V1.1 permanece como etapa de validación; el puente Ethernet–UART de la segunda etapa dependerá de sus resultados.

## Fotodiodo PIN BPW34

DatLight LiRe PIN utiliza el fotodiodo de silicio BPW34, sin multiplicación interna por avalancha. Como referencia técnica se utiliza la [ficha BPW34 de Vishay Semiconductors](https://www.vishay.com/docs/81521/bpw34.pdf); el fabricante de la unidad físicamente instalada aún no se ha confirmado.

| Parámetro de catálogo | Valor |
|---|---|
| Área sensible | 7,5 mm² |
| Rango espectral (10 % de sensibilidad relativa) | 430–1100 nm |
| Pico de sensibilidad | 900 nm |
| Capacitancia típica a 0 V, 1 MHz, oscuridad | 70 pF |
| Capacitancia típica a 3 V, 1 MHz, oscuridad | 25 pF |

Estos valores son de referencia, no mediciones del receptor. El BPW34 permite contrastar la respuesta de un detector PIN con los SiPM, teniendo en cuenta la distinta ganancia interna, área, capacitancia, ruido y polarización. La velocidad del receptor completo depende también del TIA y comparador y requiere validación experimental.

## Créditos

Hamamatsu Photonics K.K. es el fabricante de los dispositivos MPPC empleados. STMicroelectronics es el fabricante de los microcontroladores y proveedor del entorno STM32 utilizado. Véase [reconocimientos tecnológicos](creditos_tecnologicos.md).

Los antecedentes científicos publicados en 2015 y 2016 se recogen en [publicaciones](publicaciones.md).
