"""Precalcula todas las recomendaciones y las guarda como JSON para la web.

La web es estática (Cloudflare Pages, sin servidor): no puede ejecutar Python. Por eso el
motor calcula aquí, de una vez, las recomendaciones de cada título del catálogo y la web
solo tiene que leerlas.

Genera en web/datos/<país>/:
- catalogo.json      lista ligera de los PRIMEROS títulos más votados (buscador, carteles,
                     minutos y en qué plataformas está cada uno): es lo único que la web
                     espera para arrancar, unos 500 KB comprimido.
- catalogo-2.json    el resto de títulos, con las mismas columnas. La web lo pide después,
                     en segundo plano: son los menos conocidos.
- fichas/NNN.json    detalle y recomendaciones, en bloques de POR_BLOQUE títulos para que
                     la web descargue solo el bloque que necesita. Los motivos («Temas»,
                     «Ciencia ficción», «Bryan Cranston»...) se repiten muchísimo, así que cada
                     bloque los guarda una vez en un vocabulario ("v") y las fichas ("f") solo
                     llevan su posición: ocupa casi la mitad.

Hay una web por país: la española (plataformas de España) y la inglesa (de USA, en /en/).

Filtrar por plataformas: quien visita la web marca las que tiene, y la web se queda con las
mejores recomendaciones que están en alguna de ellas. Para que eso salga exacto sin
precalcular cada combinación, cada lista guarda las RECOMENDACIONES mejores de todo el
catálogo y, además, las POR_PLATAFORMA mejores de cada plataforma. Las mejores entre las
plataformas elegidas siempre están entre las mejores de su propia plataforma.

Uso:
    python exportar_web.py            # España -> web/datos/es/
    python exportar_web.py --pais US  # USA    -> web/datos/us/
"""

import argparse

import json
import re
import shutil
import time
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

from descargar_catalogo import plataformas_del_pais
from recomendador import Recomendador, cargar_dataset

CARPETA = Path(__file__).parent
POR_BLOQUE = 50
VOTOS_PARA_NOTA = 20  # con menos votos, la nota no se muestra: no es fiable
RECOMENDACIONES = 12  # por cada lista: todo, películas y series
POR_PLATAFORMA = 12  # las mejores de cada plataforma, para poder filtrar sin perder ninguna
MIN_VOTOS = 1  # sin ningún voto en TMDb ni cartel, la ficha suele estar casi vacía: fuera
# Con menos votos se puede buscar, pero no se recomienda: son títulos casi desconocidos con
# fichas pobres, y colarían por delante de series conocidas solo por compartir géneros.
VOTOS_PARA_RECOMENDAR = 10
# Los títulos van de más a menos votados; los PRIMEROS van en catalogo.json y el resto en
# catalogo-2.json. Así en un móvil la web se puede usar en cuanto llegan los conocidos.
PRIMEROS = 10_000
TIPOS = {"Movie": "p", "TV Show": "s"}
# Cómo se llama cada motivo en la web de cada país (en las series, el director es quien la creó).
NOMBRES_MOTIVO = {
    "ES": {"director": ("Dirección", "Creación"), "reparto": ("Reparto",), "temas": ("Temas",),
           "generos": ("Géneros",), "pais": ("País",)},
    "US": {"director": ("Director", "Creator"), "reparto": ("Cast",), "temas": ("Themes",),
           "generos": ("Genres",), "pais": ("Country",)},
}


def texto(valor):
    return "" if pd.isna(valor) else str(valor).strip()


def minutos(duracion):
    """'120 min' -> 120; las series no tienen una duración comparable."""
    m = re.match(r"(\d+)\s*min", texto(duracion))
    return int(m.group(1)) if m else 0


def nota_publica(fila):
    """Nota del público con un decimal, o 0 si tiene muy pocos votos para fiarse de ella."""
    if pd.isna(fila["nota"]) or pd.isna(fila["votos"]) or fila["votos"] < VOTOS_PARA_NOTA:
        return 0
    return round(float(fila["nota"]), 1)


def motivos(motor, origen, j, etiquetas):
    """Las tres razones más fuertes por las que j se parece a origen, en orden de peso."""
    rec = motor._crear_recomendacion(origen, j, 0)
    es_serie = motor.datos.at[j, "tipo"] == "TV Show"
    salida = []
    for grupo in ("director", "reparto", "temas", "generos", "pais"):
        if grupo in rec.coincidencias:
            nombres = etiquetas[grupo]
            etiqueta = nombres[1] if grupo == "director" and es_serie and len(nombres) > 1 else nombres[0]
            salida.append([etiqueta, rec.coincidencias[grupo][:3]])
        if len(salida) == 3:
            break
    return salida


def mascara_plataformas(valores, claves):
    """'netflix max' -> 0b101 si claves = [netflix, prime, max]: un bit por plataforma."""
    return [sum(1 << k for k, clave in enumerate(claves) if clave in texto(v).split()) for v in valores]


def mejores(puntos, cantidad, mascara=None):
    """Índices de los `cantidad` títulos con más puntos (> 0), solo entre los de la máscara."""
    p = puntos if mascara is None else np.where(mascara, puntos, -1)
    cantidad = min(cantidad, len(p) - 1)
    elegidos = np.argpartition(-p, cantidad)[:cantidad]
    return [int(j) for j in elegidos if p[j] > 0]


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--pais", default="ES", choices=sorted(NOMBRES_MOTIVO), type=str.upper)
    args = parser.parse_args()
    pais = args.pais
    ruta = CARPETA / "data" / f"catalogo_{pais.lower()}.csv"
    if not ruta.exists():
        raise SystemExit(f"Falta {ruta.relative_to(CARPETA)}: descárgalo con descargar_catalogo.py --pais {pais}.")
    salida = CARPETA / "web" / "datos" / pais.lower()
    etiquetas = NOMBRES_MOTIVO[pais]
    print(f"Cargando {ruta.name}…")
    datos = cargar_dataset(ruta)
    completos = (datos["votos"].fillna(0) >= MIN_VOTOS) & datos["cartel"].notna()
    print(f"  {len(datos)} títulos; se quedan {completos.sum()} con votos y cartel.")
    # De más a menos votados: el índice de cada título es también su orden de popularidad.
    ordenados = datos[completos].sort_values("votos", ascending=False, kind="stable", na_position="last")
    motor = Recomendador(ordenados.reset_index(drop=True))
    datos = motor.datos
    posters, fondos = [texto(v) for v in datos["cartel"]], [texto(v) for v in datos["fondo"]]
    tmdb = [texto(v).split(".")[0] for v in datos["tmdb_id"]]
    duraciones = [texto(v) for v in datos["duracion"]]
    plataformas = plataformas_del_pais(pais)
    claves = [clave for clave, _, _ in plataformas]
    bits = np.array(mascara_plataformas(datos["plataformas"], claves))
    en_plataforma = [(bits >> k) & 1 == 1 for k in range(len(claves))]

    if salida.exists():
        shutil.rmtree(salida)
    (salida / "fichas").mkdir(parents=True)

    # --- catalogo.json -------------------------------------------------------- #
    titulos = []
    for i, fila in datos.iterrows():
        alias = {texto(fila["titulo_original"]), texto(fila["titulo_ingles"])} - {"", fila["titulo"]}
        titulos.append([
            fila["titulo"],
            " | ".join(sorted(alias)),
            texto(fila["anio"]),
            TIPOS.get(fila["tipo"], "p"),
            posters[i],
            int(fila["votos"]) if pd.notna(fila["votos"]) else 0,
            minutos(duraciones[i]) if fila["tipo"] == "Movie" else 0,
            nota_publica(fila),
            int(bits[i]),
        ])
    peliculas = sum(t[3] == "p" for t in titulos)
    catalogo = {
        "actualizado": date.fromtimestamp(ruta.stat().st_mtime).isoformat(),
        # Cambia en cada exportación: la web la pone en las direcciones de las fichas y de
        # catalogo-2.json, que así se pueden guardar en la caché del navegador para siempre.
        "version": str(int(time.time())),
        "pais": pais,
        "plataformas": [[clave, nombre] for clave, nombre, _ in plataformas],
        "columnas": ["titulo", "alias", "anio", "tipo", "poster", "votos", "minutos", "nota", "plataformas"],
        # Las cifras de todo el catálogo, para mostrarlas antes de que llegue catalogo-2.json.
        "total": {"titulos": len(titulos), "peliculas": peliculas, "series": len(titulos) - peliculas},
        "titulos": titulos[:PRIMEROS],
    }
    for nombre, contenido in (("catalogo.json", catalogo), ("catalogo-2.json", {"titulos": titulos[PRIMEROS:]})):
        (salida / nombre).write_text(json.dumps(contenido, ensure_ascii=False, separators=(",", ":")))

    # --- fichas/NNN.json ------------------------------------------------------ #
    recomendable = (datos["votos"].fillna(0) >= VOTOS_PARA_RECOMENDAR).to_numpy()
    es_peli = (datos["tipo"] == "Movie").to_numpy() & recomendable
    es_serie = (datos["tipo"] == "TV Show").to_numpy() & recomendable
    inicio = time.time()
    bloque, vocabulario = {}, {}

    def codigo(palabra):
        return vocabulario.setdefault(palabra, len(vocabulario))

    def codificar(lista_motivos):
        return [[codigo(grupo), [codigo(v) for v in valores]] for grupo, valores in lista_motivos]
    for i in range(len(datos)):
        afinidad, orden = motor.puntuar(i)
        listas = {}
        for clave, mascara in (("t", recomendable), ("p", es_peli), ("s", es_serie)):
            p = orden if mascara is None else np.where(mascara, orden, -1)
            elegidos = set(mejores(p, RECOMENDACIONES))
            for disponible in en_plataforma:
                elegidos.update(mejores(p, POR_PLATAFORMA, disponible))
            listas[clave] = sorted(elegidos, key=lambda j: -p[j])  # en orden: la web solo filtra

        recomendados = {}
        for j in dict.fromkeys(listas["t"] + listas["p"] + listas["s"]):
            # [afinidad en %, motivos, 1 si la comunidad de TMDb también lo recomienda]
            recomendados[j] = [
                round(min(float(afinidad[j]), 1.0) * 100), codificar(motivos(motor, i, j, etiquetas)), int(j in motor.publico[i]),
            ]

        fila = datos.iloc[i]
        reparto = [r for r in texto(fila["reparto"]).split(", ") if r][:5]
        bloque[i] = {
            "d": texto(fila["descripcion"]),
            "g": texto(fila["generos"]),
            "dir": texto(fila["director"]),
            "rep": reparto,
            "dur": duraciones[i],
            "nota": round(float(fila["nota"]), 1) if pd.notna(fila["nota"]) else None,
            "bd": fondos[i],
            "tmdb": tmdb[i],
            "r": {str(j): v for j, v in recomendados.items()},
            "l": listas,
        }
        if (i + 1) % POR_BLOQUE == 0 or i == len(datos) - 1:
            numero = i // POR_BLOQUE
            (salida / "fichas" / f"{numero:03d}.json").write_text(
                json.dumps({"v": list(vocabulario), "f": bloque}, ensure_ascii=False, separators=(",", ":"))
            )
            bloque, vocabulario = {}, {}
            print(f"\r  {i + 1}/{len(datos)} títulos ({time.time() - inicio:.0f} s)", end="", flush=True)

    total = sum(f.stat().st_size for f in salida.rglob("*.json")) / 1e6
    print(f"\nListo: {len(datos)} títulos exportados a {salida.relative_to(CARPETA)} ({total:.1f} MB).")


if __name__ == "__main__":
    main()
