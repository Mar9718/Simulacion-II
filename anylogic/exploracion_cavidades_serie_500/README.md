# Exploración de cavidades en AnyLogic

> ¿Cambia la proporción de aciertos si varío el reparto entre las dos visitas y mantengo fija la distancia total?

En la primera visita se deja un rastro y en la segunda se registran los encuentros con ese rastro. Cada par compara una cavidad pequeña con una grande. Se cuenta un acierto cuando la pequeña registra más encuentros que la grande.

| Reparto | Primera visita | Segunda visita | Aciertos |
| --- | ---: | ---: | ---: |
| 25/75 | 1 250 mm | 3 750 mm | 368/500 (73,6 %) |
| 50/50 | 2 500 mm | 2 500 mm | 393/500 (78,6 %) |

Con 5 000 mm de recorrido total por cavidad, se observó una diferencia de **5,00 puntos porcentuales** a favor de 50/50. El intervalo del 95 % para la diferencia va de **−0,29 a +10,26 puntos** e incluye cero.

## Archivos de la entrega

- El [proyecto completo](ENTREGA_ANYLOGIC_SERIE500.zip) incluye el modelo editable, la guía, las salidas de AnyLogic, el reporte por par, la fuente LaTeX del informe y el acuerdo de usuario final.
- El [informe de cuatro páginas](Informe_AnyLogic.pdf) presenta el modelo matemático, su contraste con las salidas de AnyLogic y la vista 3D.
- La [captura del visor 3D ampliado](evidencia/vista_3d.png) muestra la vista actual. El [video de referencia](evidencia/Reproduccion_3D.mp4) muestra las dos visitas en el tablero anterior.

## Ejecución

1. Se extrae el ZIP y se abre `Exploradora3D_Serie500.alp` en AnyLogic 8.9.10 Personal Learning Edition.
2. Se ejecuta **Simulation** hasta que aparezca **Serie completa**.
3. Se selecciona el reparto y se pulsa **Reproducir visitas**. La opción **Ampliar 3D** permite explorar la escena. **Modelo matemático** abre las ecuaciones y sus comprobaciones.

La [entrega de 50 pares por reparto](../exploracion_cavidades/README.md) se encuentra en su carpeta original.
