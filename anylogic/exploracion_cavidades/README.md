# Exploración de cavidades en AnyLogic

**Simulación II · Entrega actualizada el 4 de diciembre de 2026**

> ¿Cambia la proporción de aciertos si varío el reparto entre las dos visitas y mantengo fija la distancia total?

## Abrir el proyecto

1. Descargar y extraer el [proyecto de AnyLogic](entrega/Proyecto_AnyLogic.zip). El ZIP incluye el modelo editable, la guía y el acuerdo de usuario final.
2. Abrir `Exploradora3D_Reporte50Pregunta.alp` en **AnyLogic 8.9.10 PLE** y ejecutar **Simulation**. El inicio calcula 50 pares por reparto.
3. Usar **Generar reporte PDF** para guardar el corte de la sesión activa. La guía del ZIP describe la carpeta de salida y los controles de recorrido.

## Informe del corte inicial

El [informe en PDF](documentos/Informe_AnyLogic.pdf) presenta el diseño, los resultados y sus gráficas. En las dos cavidades se recorren **5 000 mm** por par de visitas. En el corte inicial hubo 50 pares completos por reparto: **37/50 aciertos (74 %)** en 25/75 y **40/50 (80 %)** en 50/50.

Las cifras proceden de los archivos exportados por **AnyLogic 8.9.10 PLE** en la sesión `interactivo_10582431050241083962`, corte `0000` de la versión Reporte50 (B16). La copia incluida en el ZIP incorpora la redacción vigente de la pregunta. Los resultados describen ese lote y las reglas de movimiento usadas.

## Capturas de la simulación

El PDF incluye un anexo con la ventana completa de AnyLogic. Las capturas conservan las vistas en planta y en 3D, los controles, las estadísticas y las tres gráficas. Los pies identifican el corte de demostración y el corte que respalda el análisis.

- [Reparto 25/75 · recorridos completos](capturas/ventana_25_75.png).
- [Reparto 50/50 · recorridos completos](capturas/ventana_50_50.png).
- [Reparto 50/50 · reproducción de la visita 1](capturas/ventana_reproduccion.png).

## Coincidencia espacial

La figura relaciona, para cada par, la diferencia de coincidencia espacial entre las visitas con la diferencia de encuentros entre la cavidad pequeña y la grande. Es un diagnóstico descriptivo del corte.

![Diferencia de coincidencia espacial frente a diferencia de encuentros, por reparto](figuras/coincidencia_espacial.png)

## Datos y reproducción de la figura

- [Cavidades](datos/cavidades.csv). Una fila por ejecución, con longitudes, semillas, encuentros, estimación y estado.
- [Coincidencia por par](datos/coincidencia_por_par.csv). Una fila por par, con el índice de ambas cavidades en cuadrículas de 5 × 5, 10 × 10 y 20 × 20.

Desde esta carpeta:

```bash
python -m pip install -r requirements.txt
python reproducir_figura.py dibujar --cavidades datos/cavidades.csv --coincidencia datos/coincidencia_por_par.csv --salida figuras/coincidencia_espacial.png
```

El modo `calcular --corte RUTA --salida ARCHIVO` reconstruye el índice a partir de las trayectorias de un corte exportado por el modelo.

La [entrega del 26 de noviembre](https://github.com/Mar9718/Simulacion-II/tree/862bea1146be9b0752258f630f044896915fe56a/anylogic/exploracion_cavidades) se puede consultar en su commit.
