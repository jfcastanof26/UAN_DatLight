# DatLight LiRe PIN — BPW34

Receptor de referencia con fotodiodo PIN, TIA y comparador. Pendientes de publicación: esquemático y PCB definitivos, fotografías y mediciones originales.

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
