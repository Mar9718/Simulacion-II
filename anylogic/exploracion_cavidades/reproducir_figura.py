#!/usr/bin/env python3
"""Calcula y grafica la coincidencia de dos visitas en un corte de AnyLogic."""

import argparse
import csv
from itertools import groupby
from pathlib import Path

import numpy as np


REPARTOS = ("25/75", "50/50")
CAVIDADES = ("pequena", "grande")
CUADRICULAS = (5, 10, 20)
COLUMNAS = [
    f"O_{cavidad}_{lado}x{lado}" for lado in CUADRICULAS for cavidad in CAVIDADES
]
ESTILOS = {
    "acierto": ("Acierto", "o", "#17679e"),
    "inversion": ("Inversión", "v", "#a44224"),
    "empate": ("Empate", "D", "#555e6d"),
}


def clave_par(fila):
    reparto = fila["reparto"]
    par = int(fila["par"])
    if reparto not in REPARTOS or par < 1:
        raise ValueError(f"Identificador de par fuera del diseño: {reparto}, {par}")
    return reparto, par


def estado_par(delta_n):
    if delta_n > 0:
        return "acierto"
    if delta_n < 0:
        return "inversion"
    return "empate"


def leer_cavidades(ruta):
    cavidades = {}
    with ruta.open(newline="", encoding="utf-8") as archivo:
        for fila in csv.DictReader(archivo):
            clave = (*clave_par(fila), fila["cavidad"])
            if clave in cavidades or clave[-1] not in CAVIDADES:
                raise ValueError(f"Cavidad duplicada o desconocida: {clave}")
            cavidades[clave] = fila
    return cavidades


def conteos_completos(cavidades):
    conteos = {}
    for par in sorted({clave[:2] for clave in cavidades}):
        filas = [cavidades.get((*par, lado)) for lado in CAVIDADES]
        if any(fila is None for fila in filas):
            raise ValueError(f"Falta una cavidad en el par {par}")
        if all(fila["estado"] == "completada" for fila in filas):
            valores = tuple(int(fila["N_encuentros"]) for fila in filas)
            if min(valores) < 0:
                raise ValueError(f"Conteo negativo en el par {par}")
            conteos[par] = valores
    return conteos


def contrastar_pares(ruta, conteos, cavidades):
    exportados = {}
    with ruta.open(newline="", encoding="utf-8") as archivo:
        for fila in csv.DictReader(archivo):
            par = clave_par(fila)
            if par in exportados:
                raise ValueError(f"Par duplicado en pares.csv: {par}")
            exportados[par] = fila

    if exportados.keys() != {clave[:2] for clave in cavidades}:
        raise ValueError("pares.csv y cavidades.csv contienen distintos pares")
    completos = {par for par, fila in exportados.items() if fila["estado"] == "completo"}
    if completos != conteos.keys():
        raise ValueError("pares.csv y cavidades.csv discrepan en pares completos")
    for par, (n_pequena, n_grande) in conteos.items():
        fila = exportados[par]
        if (
            int(fila["N_pequena"]) != n_pequena
            or int(fila["N_grande"]) != n_grande
            or fila["clasificacion"] != estado_par(n_pequena - n_grande)
        ):
            raise ValueError(f"Conteos o clasificación discordantes para {par}")
        for lado in CAVIDADES:
            if fila[f"id_{lado}"] != cavidades[(*par, lado)]["id_cavidad"]:
                raise ValueError(f"Identificador de cavidad discordante para {par}, {lado}")


def cortes_eje(inicio, fin, lado):
    bordes = np.arange(1, lado)[:, None]
    cruza = (np.minimum(inicio, fin) < bordes) & (bordes < np.maximum(inicio, fin))
    return np.divide(
        bordes - inicio, fin - inicio, out=np.ones(cruza.shape), where=cruza
    )


def distribucion_distancia(puntos, longitudes, lado):
    x0, y0 = puntos[:-1].T * lado
    x1, y1 = puntos[1:].T * lado
    cortes = np.vstack(
        (
            np.zeros_like(x0),
            cortes_eje(x0, x1, lado),
            cortes_eje(y0, y1, lado),
            np.ones_like(x0),
        )
    )
    cortes.sort(axis=0)
    pesos = np.diff(cortes, axis=0) * longitudes
    t = (cortes[1:] + cortes[:-1]) * 0.5

    # Se reparte longitud positiva. Un tramo sobre un borde interno pertenece
    # a la celda de índice mayor y el límite exterior se asigna a la última.
    celda_x = np.clip(np.floor(x0 + (x1 - x0) * t).astype(int), 0, lado - 1)
    celda_y = np.clip(np.floor(y0 + (y1 - y0) * t).astype(int), 0, lado - 1)
    distancia = np.bincount(
        (celda_x + lado * celda_y).ravel(), weights=pesos.ravel(), minlength=lado**2
    )
    if not np.isclose(distancia.sum(), longitudes.sum(), atol=1e-9, rtol=0):
        raise ValueError("La cuadrícula no conserva la distancia de la visita")
    return distancia / distancia.sum()


def leer_visita(filas, cavidad, visita):
    dimensiones = [float(cavidad["ancho_mm"]), float(cavidad["alto_mm"])]
    if not np.isfinite(dimensiones).all() or min(dimensiones) <= 0:
        raise ValueError(f"Dimensiones inválidas para {cavidad['id_cavidad']}")

    registro = []
    for indice, fila in enumerate(filas):
        if int(fila["indice_punto"]) != indice:
            raise ValueError(f"Índices de punto fuera de orden en {cavidad['id_cavidad']}")
        identificada = (*clave_par(fila), fila["cavidad"])
        if identificada != (*clave_par(cavidad), cavidad["cavidad"]):
            raise ValueError(f"Trayectoria discordante con {cavidad['id_cavidad']}")
        registro.append(
            (float(fila["x_mm"]), float(fila["y_mm"]), float(fila["tramo_mm"]))
        )

    datos = np.array(registro)
    if len(datos) < 2 or not np.isfinite(datos).all() or datos[0, 2] != 0:
        raise ValueError(f"Origen o datos inválidos en {cavidad['id_cavidad']}, visita {visita}")
    puntos = datos[:, :2]
    longitud_geometrica = np.linalg.norm(np.diff(puntos, axis=0), axis=1)
    longitud_exportada = datos[1:, 2]
    longitud_visita = float(cavidad["L_real_mm" if visita == "1" else "S_real_mm"])
    if (
        longitud_visita <= 0
        or (longitud_exportada <= 0).any()
        or not np.allclose(longitud_geometrica, longitud_exportada, atol=1e-9, rtol=0)
        or not np.isclose(longitud_exportada.sum(), longitud_visita, atol=1e-8, rtol=0)
    ):
        raise ValueError(f"Longitudes discordantes en {cavidad['id_cavidad']}, visita {visita}")
    puntos_relativos = puntos / dimensiones
    if ((puntos_relativos < -1e-10) | (puntos_relativos > 1 + 1e-10)).any():
        raise ValueError(f"Puntos fuera de {cavidad['id_cavidad']}, visita {visita}")
    return np.clip(puntos_relativos, 0, 1), longitud_exportada


def calcular_coincidencias(corte, salida):
    cavidades = leer_cavidades(corte / "cavidades.csv")
    conteos = conteos_completos(cavidades)
    contrastar_pares(corte / "pares.csv", conteos, cavidades)
    por_id = {fila["id_cavidad"]: clave for clave, fila in cavidades.items()}
    if len(por_id) != len(cavidades):
        raise ValueError("Hay identificadores de cavidad duplicados")

    perfiles = {}
    with (corte / "trayectorias.csv").open(newline="", encoding="utf-8") as archivo:
        filas = csv.DictReader(archivo)
        for (identificador, visita), grupo in groupby(
            filas, key=lambda fila: (fila["id_cavidad"], fila["visita"])
        ):
            clave = por_id[identificador]
            if clave[:2] not in conteos:
                continue
            if visita not in ("1", "2") or (clave, visita) in perfiles:
                raise ValueError(f"Visita duplicada o desconocida en {identificador}: {visita}")
            puntos, longitudes = leer_visita(grupo, cavidades[clave], visita)
            perfiles[clave, visita] = [
                distribucion_distancia(puntos, longitudes, lado) for lado in CUADRICULAS
            ]

    esperadas = {
        ((*par, lado), visita)
        for par in conteos for lado in CAVIDADES for visita in ("1", "2")
    }
    if perfiles.keys() != esperadas:
        raise ValueError("Faltan visitas con trayectorias completas en el corte")

    salida.parent.mkdir(parents=True, exist_ok=True)
    with salida.open("w", newline="", encoding="utf-8") as archivo:
        escritor = csv.writer(archivo, lineterminator="\n")
        escritor.writerow(["reparto", "par", *COLUMNAS])
        for par in conteos:
            valores = []
            for indice in range(len(CUADRICULAS)):
                for lado in CAVIDADES:
                    clave = (*par, lado)
                    primera = perfiles[clave, "1"][indice]
                    segunda = perfiles[clave, "2"][indice]
                    valores.append(f"{np.minimum(primera, segunda).sum():.15g}")
            escritor.writerow([*par, *valores])


def leer_coincidencia(ruta, esperados):
    coincidencias = {}
    with ruta.open(newline="", encoding="utf-8") as archivo:
        for fila in csv.DictReader(archivo):
            par = clave_par(fila)
            valores = np.array([float(fila[columna]) for columna in COLUMNAS])
            if par in coincidencias or not np.isfinite(valores).all():
                raise ValueError(f"Coincidencia duplicada o inválida para {par}")
            if ((valores < 0) | (valores > 1 + 1e-12)).any():
                raise ValueError(f"Coincidencia fuera de [0, 1] para {par}")
            coincidencias[par] = (
                float(fila["O_pequena_10x10"]) - float(fila["O_grande_10x10"])
            )
    if coincidencias.keys() != esperados:
        raise ValueError("Los archivos de coincidencia y cavidades contienen distintos pares completos")
    return coincidencias


def dibujar(cavidades, coincidencia, salida):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    from matplotlib.ticker import FuncFormatter, MaxNLocator

    conteos = conteos_completos(leer_cavidades(cavidades))
    if not conteos:
        raise ValueError("La figura requiere al menos un par completo")
    coincidencias = leer_coincidencia(coincidencia, conteos.keys())
    deltas_n = {
        par: n_pequena - n_grande for par, (n_pequena, n_grande) in conteos.items()
    }
    limite_x = max(0.01, 1.12 * max(map(abs, coincidencias.values())))
    limite_y = max(1, 1.12 * max(map(abs, deltas_n.values())))

    fig, ejes = plt.subplots(1, 2, figsize=(10.4, 5.55), sharex=True, sharey=True)
    fig.subplots_adjust(left=0.125, right=0.975, top=0.805, bottom=0.248, wspace=0.13)
    fig.text(
        0.125, 0.943, "Coincidencia espacial y encuentros",
        fontsize=22, weight="bold", color="#18253b",
    )
    fig.text(
        0.125, 0.891, "Un punto por par completo · cuadrícula relativa de 10 × 10",
        fontsize=11, color="#43516a",
    )

    for eje, reparto in zip(ejes, REPARTOS):
        pares = [par for par in conteos if par[0] == reparto]
        eje.set_title(
            f"{reparto}  ·  {len(pares)} pares",
            fontsize=13, weight="bold", color="#18253b", pad=12,
        )
        eje.set_axisbelow(True)
        eje.grid(color="#e5ebf2", linewidth=0.8)
        eje.axhline(0, color="#7a8496", linewidth=1.15, zorder=2)
        eje.axvline(0, color="#7a8496", linewidth=1.15, zorder=2)
        for estado, (_, marcador, color) in ESTILOS.items():
            grupo = [par for par in pares if estado_par(deltas_n[par]) == estado]
            eje.scatter(
                [coincidencias[par] for par in grupo], [deltas_n[par] for par in grupo],
                s=40 if estado != "empate" else 53, marker=marcador, color=color,
                edgecolors="white", linewidths=0.55, alpha=0.9, zorder=3,
            )
        eje.set_xlim(-limite_x, limite_x)
        eje.set_ylim(-limite_y, limite_y)
        eje.xaxis.set_major_locator(MaxNLocator(nbins=6, symmetric=True))
        eje.yaxis.set_major_locator(MaxNLocator(nbins=6, symmetric=True, integer=True))
        eje.xaxis.set_major_formatter(FuncFormatter(
            lambda valor, _: f"{valor:g}".replace("-", "−").replace(".", ",")
        ))
        eje.yaxis.set_major_formatter(FuncFormatter(
            lambda valor, _: f"{valor:,.0f}".replace("-", "−").replace(",", " ")
        ))
        eje.tick_params(length=0, pad=7, labelsize=10, colors="#43516a")
        for borde in ("top", "right"):
            eje.spines[borde].set_visible(False)
        for borde in ("left", "bottom"):
            eje.spines[borde].set_color("#bac5d3")

    fig.supxlabel(
        "Diferencia de coincidencia, ΔO  (pequeña − grande)",
        x=0.55, y=0.168, fontsize=12, color="#18253b",
    )
    fig.supylabel(
        "Diferencia de encuentros, ΔN  (pequeña − grande)",
        x=0.04, y=0.525, fontsize=11, color="#18253b",
    )
    leyenda = [
        Line2D([], [], color=color, marker=marcador, linestyle="none", markersize=7, label=etiqueta)
        for etiqueta, marcador, color in ESTILOS.values()
    ]
    fig.legend(
        handles=leyenda, loc="lower center", bbox_to_anchor=(0.55, 0.047),
        ncols=3, frameon=False, fontsize=11, labelcolor="#18253b",
    )
    salida.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(salida, dpi=220, facecolor="white")
    plt.close(fig)


def main():
    opciones = argparse.ArgumentParser(description=__doc__)
    acciones = opciones.add_subparsers(dest="accion", required=True)
    calculo = acciones.add_parser("calcular", help="regenera la tabla desde un corte de AnyLogic")
    calculo.add_argument("--corte", type=Path, required=True)
    calculo.add_argument("--salida", type=Path, required=True)
    grafica = acciones.add_parser("dibujar", help="regenera la figura desde las dos tablas")
    grafica.add_argument("--cavidades", type=Path, required=True)
    grafica.add_argument("--coincidencia", type=Path, required=True)
    grafica.add_argument("--salida", type=Path, required=True)
    args = opciones.parse_args()
    if args.accion == "calcular":
        calcular_coincidencias(args.corte, args.salida)
    else:
        dibujar(args.cavidades, args.coincidencia, args.salida)


if __name__ == "__main__":
    main()
