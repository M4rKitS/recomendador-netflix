# 🍿 ¿Qué veo ahora? · Recomendador de películas y series con Python

**🇪🇸 Español** · [🇬🇧 English](README.en.md)

**Dime una película o serie que te encantó y te digo qué ver ahora en tus plataformas de streaming, y por qué.**

[![Web en línea](https://img.shields.io/badge/web-queveoahora.pages.dev-ffd166?style=for-the-badge)](https://queveoahora.pages.dev)
![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Actualización](https://img.shields.io/badge/cat%C3%A1logo-se%20actualiza%20solo%20cada%20mes-2ea44f?style=for-the-badge)

👉 **Pruébala en https://queveoahora.pages.dev** · versión en inglés con las plataformas de USA:
**https://queveoahora.pages.dev/en/**

![Portada de la web: una pared de carteles del catálogo con el buscador encima](docs/portada.jpg)

Proyecto de portfolio del módulo de Python avanzado del **Máster Full Stack de Conquer Blocks**.

---

## 🎯 Qué problema resuelve

Todos hemos pasado veinte minutos saltando de una plataforma a otra sin decidirnos por nada.
Esta app parte de algo que ya sabes (una película o serie que te gustó) y busca en **el catálogo
real y actual de las plataformas de España** (unos 45.000 títulos de Netflix, Prime Video,
Disney+, HBO Max, Movistar Plus+, Filmin, SkyShowtime, Apple TV, MGM+ y Rakuten TV) los que más
se le parecen. Entra todo lo que hay en ellas, se vea con la suscripción, gratis con anuncios,
alquilado o comprado: la web solo dice en qué plataformas está.
Marcas las plataformas que tienes y solo te recomienda lo que puedes ver.

Cada recomendación lleva:

- un **porcentaje de afinidad** con una escala que explica qué significa;
- los **motivos concretos**: mismo director, actores en común, temas o géneros compartidos;
- si **el público también la recomienda** a quien vio tu título, y su nota (★ 8,2);
- **en qué plataformas está**;
- su ficha con sinopsis, reparto y nota.

Es un **recomendador híbrido** escrito desde cero con `pandas`, `numpy`, `re` y `nltk`: primero
mide cuánto se parecen los títulos por su contenido y después tiene en cuenta la opinión de la
gente para ordenarlos. Sin cajas negras: la web enseña en directo cómo ha decidido.

## ✨ Qué puedes hacer en la web

| | |
|---|---|
| ![Recomendaciones para Breaking Bad](docs/recomendaciones.jpg) | **Recomendaciones explicadas.** La más parecida en grande y diez más con su afinidad y sus motivos. Se pueden filtrar por películas o series, y cada resultado sirve como nueva búsqueda. La luz ambiente de la página toma el color del cartel que eliges. |
| ![Sección Cómo decide con el medidor de afinidad](docs/como-decide.jpg) | **Cómo decide.** Ilumina los grupos (géneros, temas, dirección, reparto…) en los que coinciden de verdad tu título y la primera recomendación, y sitúa tu búsqueda en un medidor que explica cómo leer el porcentaje. |

- 📺 **Tus plataformas**: marcas las que usas (se recuerdan para la próxima vez) y
  las recomendaciones y «Esta noche» se quedan con lo que puedes ver. Cada título dice en qué
  plataformas está.
- 🔎 **Buscador tolerante**: no importan mayúsculas, acentos, guiones ni espacios («spiderman»
  encuentra «Spider-Man»), y entiende el título original o el inglés («Money Heist» encuentra
  «La casa de papel»).
- 🌙 **«Esta noche»**: mueves una barra con el tiempo libre que tienes y te dice cuántas películas
  de tus plataformas te da tiempo a ver, con las cinco más populares en abanico.
- 🔗 **Enlaces para compartir**: `https://queveoahora.pages.dev/?t=Breaking Bad` abre directamente
  las recomendaciones de ese título.
- 🌍 **Dos idiomas, dos catálogos**: un selector con banderas cambia entre la web en castellano
  (plataformas de España) y la web en inglés (plataformas de USA, en `/en/`: Netflix, Prime Video,
  Disney+, HBO Max, Hulu, Paramount+, Peacock, Apple TV, MGM+, Google Play, Fandango at Home y
  YouTube). Las dos usan el mismo motor y el
  mismo código; cada una tiene su catálogo y sus recomendaciones.
- 📱 **Pensada también para el móvil**, accesible con teclado y respetuosa con quien prefiere
  menos animaciones.

<p align="center">
  <img src="docs/movil.jpg" alt="La portada en el móvil" width="260">
  &nbsp;&nbsp;
  <img src="docs/movil-resultado.jpg" alt="Recomendaciones de El juego del calamar en el móvil" width="260">
</p>

## 🏗️ Cómo está construida

```mermaid
flowchart LR
    A[API de TMDb<br/>+ JustWatch] -->|descargar_catalogo.py| B[(Catálogo CSV<br/>~45.000 ES · ~111.000 US)]
    B -->|recomendador.py<br/>pandas · re · nltk · numpy| C[Motor de<br/>recomendación]
    C -->|app.py| D[App de escritorio<br/>tkinter]
    C -->|exportar_web.py| E[(JSON precalculado<br/>catálogo + fichas)]
    E --> F[Web estática<br/>HTML · CSS · JS]
    F -->|Cloudflare Pages| G((queveoahora.pages.dev))
    H[GitHub Actions<br/>día 1 de cada mes] -.->|repite todo y publica| A
```

### ⚙️ Backend: el motor en Python

**1. Datos reales y actuales.** Los datasets de Netflix de Kaggle se quedaron en 2021, así que
`descargar_catalogo.py` genera su propio catálogo con la API de TMDb, que sabe qué hay en cada
plataforma y país gracias a JustWatch. De cada título descarga sinopsis, géneros, palabras
clave, país, reparto, dirección (o creadores, en las series), clasificación por edades, nota,
las recomendaciones de la comunidad de TMDb y **en qué plataformas está** (con la suscripción,
gratis con anuncios, alquilado o comprado), todo en una sola petición por título.
Usa varias peticiones en paralelo (`concurrent.futures`) y reintentos. Si falta la sinopsis en
castellano usa la inglesa, y los títulos en otros alfabetos (오징어 게임) se cambian por su
título en inglés.

**2. Limpieza.** Con `pandas` y `re`, cada título se convierte en grupos de etiquetas. Con
`nltk`, las sinopsis pierden las palabras vacías y cada palabra se reduce a su raíz
(`luchan` → `luch`). El idioma de cada sinopsis se detecta solo.

**3. Rareza de cada etiqueta (TF-IDF).** Compartir algo raro informa más que compartir algo
común: el mismo director pesa mucho más que ser ambos «Drama». Las etiquetas que solo tiene un
título se descartan, porque nunca pueden coincidir y solo rebajarían todas sus afinidades.

**4. Pesos por grupo.** Cada etiqueta vale *peso de su grupo × rareza*:

| Grupo | Peso | | Grupo | Peso |
|---|---|---|---|---|
| Géneros | 3 | | Palabras de la sinopsis | 1,5 |
| Temas (palabras clave de TMDb) | 2 | | País | 1 |
| Dirección | 2 | | Clasificación por edades | 0,75 |
| Reparto (seis primeros) | 2 | | Tipo (película o serie) | 0,5 |

**5. Afinidad: dos medidas en una.** El motor calcula con `numpy`:

- el **coseno** entre los vectores completos, que premia compartir lo raro;
- la **afinidad por aspectos**: cuánto se parecen grupo a grupo (sus géneros, su reparto…),
  en media ponderada por los pesos.

La afinidad final es la **media geométrica** de las dos, así que solo puntúa alto lo que destaca
en ambas. Con el coseno solo, la mejor recomendación de un título rondaba el 15 %; ahora ronda
el 36 %, con las mismas listas (las secuelas y spin-offs siguen arriba). Para que se entienda,
la web usa esta escala:

| Afinidad | Qué significa |
|---|---|
| **40 % o más** | De la misma familia: secuelas, spin-offs, mismo creador y reparto |
| **25–40 %** | Muy parecida: mismo tono y temas, a menudo la misma dirección |
| **Menos del 25 %** | Del mismo estilo: buena para descubrir algo distinto |

**6. Rápido.** Un **índice invertido** (etiqueta → títulos que la tienen) compara un título
contra todo el catálogo en un milisegundo. Los más vistos suben hasta un 15 %, porque es más
probable que gusten.

**7. La opinión del público.** Sobre la afinidad de contenido se añaden dos señales de la gente:

- **Lo que recomienda la comunidad de TMDb** a quien vio tu título («a quien le gustó X también
  le gustó Y»). Si una recomendación del motor está en esa lista, sube hasta un **20 %** en el
  orden y lleva la etiqueta «Recomendada por el público». Cuenta en los dos sentidos y pesa más
  cuanto más arriba aparece.
- **La nota del público, corregida por votos** con la fórmula del top 250 de IMDb
  (`(v·R + m·C) / (v + m)`): un 9,6 con 3 votos se queda cerca de la media; un 8,5 con 20.000
  votos se queda en 8,5.

La opinión **solo cambia el orden**: el porcentaje de afinidad sigue midiendo cuánto se parecen,
para que la escala de arriba siga significando lo mismo.

Los pesos están en el diccionario `PESOS` de `recomendador.py` y se pueden ajustar.

### 🎨 Frontend: la web

- **HTML, CSS y JavaScript puros**, sin frameworks ni dependencias.
- **Sin servidor.** Cloudflare Pages no ejecuta Python, así que `exportar_web.py` precalcula
  las recomendaciones de los ~45.000 títulos de España en unos 11 minutos (y los ~111.000 de USA
  en unos 55). Las guarda en JSON (el catálogo más un bloque de fichas por cada 50 títulos) y la
  web solo descarga el bloque que necesita, unos 110 KB comprimido.
- **Rápida también en el móvil.** Los títulos van de más a menos votados y el catálogo se parte
  en dos: los 10.000 más conocidos (~500 KB comprimido), que la web pide en cuanto empieza a
  cargar, y el resto, que llega después en segundo plano. El buscador une todos los nombres en un
  solo texto y busca con `indexOf`, así que recorre 100.000 títulos en milisegundos. Las fichas
  llevan la versión de los datos en la dirección y se quedan en la caché del navegador, y las
  fuentes no bloquean la página.
- **Filtrar por plataformas sin perder ninguna recomendación.** Cada lista guarda las mejores de
  todo el catálogo y, además, las mejores de cada plataforma: las mejores entre las plataformas
  que marques siempre están entre las mejores de su propia plataforma. La web solo filtra. Los
  títulos con menos de 10 votos se pueden buscar, pero no se recomiendan.
- **Diseño de sala de cine**: pared de carteles en 3D en la portada, luz ambiente que toma el
  color del cartel elegido, medidor animado con `@property` de CSS y entradas al hacer scroll
  con `IntersectionObserver`.
- **Accesible**: navegable con teclado, textos alternativos, contraste suficiente y
  `prefers-reduced-motion` respetado.

### 🤖 Automatización: se actualiza sola

[`.github/workflows/actualizar-web.yml`](.github/workflows/actualizar-web.yml) se ejecuta el
**día 1 de cada mes**. También se lanza cuando se sube un cambio a la web o al motor, y a mano
desde la pestaña *Actions*:

1. Instala las dependencias y pasa las **pruebas** del motor.
2. Descarga los catálogos actuales de las plataformas de España (en castellano) y de USA (en inglés),
   los dos a la vez.
3. **Comprueba que cada uno está completo** con `comprobar_catalogo.py`: si tiene menos de 5.000 títulos,
   un 5 % menos que el último publicado (TMDb a veces devuelve el catálogo a medias) o alguna
   plataforma se ha quedado casi vacía, no publica nada y la web se queda como estaba. Al lanzarlo a mano se puede marcar «forzar».
4. Precalcula todas las recomendaciones de los dos catálogos, también en paralelo. En serie, la
   actualización pasaba del límite de 4 horas de GitHub; así tarda unas 3.
5. Publica en **Cloudflare Pages** con Wrangler.
6. Anota la fecha en [`ULTIMA_ACTUALIZACION.md`](ULTIMA_ACTUALIZACION.md) con un pequeño commit.

Las claves (TMDb y Cloudflare) se guardan como **secretos de GitHub** y nunca se suben al código.

## 🧰 Tecnologías

| Herramienta | Para qué se usa |
|---|---|
| `pandas` | Leer el catálogo y limpiar los datos |
| `numpy` | Calcular las afinidades de todo el catálogo a la vez |
| `re` | Limpiar texto y separar listas (`"Dramas, Comedies"` → `["dramas", "comedies"]`) |
| `nltk` | Quitar palabras vacías y reducir palabras a su raíz |
| `tkinter` | App de escritorio: buscador con sugerencias, tabla de resultados y ficha |
| `urllib`, `json`, `concurrent.futures` | Descargar el catálogo de TMDb en paralelo |
| `unittest` | Pruebas del motor, del descargador y de la comprobación del catálogo, sin red ni claves |
| HTML, CSS, JavaScript | La web, sin frameworks |
| GitHub Actions + Cloudflare Pages | Actualización mensual y publicación automática |

## 🚀 Ejecutarlo en local

Hace falta **Python 3.10 o superior con Tk 8.6+**. En macOS, el Python del sistema (3.9 con
Tk 8.5) deja la ventana colgada, así que conviene instalar uno nuevo:

```bash
brew install python@3.13 python-tk@3.13
```

```bash
git clone https://github.com/M4rKitS/recomendador-netflix.git
cd recomendador-netflix
python3.13 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m nltk.downloader stopwords
```

**Clave de TMDb (gratis):** crea una cuenta en [themoviedb.org](https://www.themoviedb.org/signup),
pide una clave en [Ajustes → API](https://www.themoviedb.org/settings/api), copia `.env.example`
como `.env` y pégala en `TMDB_API_KEY`. El `.env` nunca se sube a GitHub.

```bash
python descargar_catalogo.py      # descarga el catálogo de las plataformas de España
python descargar_catalogo.py --pais US --idioma en-US   # el de las plataformas de USA, en inglés
python app.py                     # app de escritorio
python recomendador.py "La casa de papel"   # prueba rápida en la terminal
```

Para la web:

```bash
python exportar_web.py                          # precalcula las recomendaciones en web/datos/es/
python exportar_web.py --pais US                # y las de USA en web/datos/us/
python -m http.server 8000 --directory web      # y abre http://localhost:8000
```

> Sin clave de TMDb la app también acepta los CSV antiguos de Kaggle
> ([Netflix Movies and TV Shows 2021](https://www.kaggle.com/datasets/satpreetmakhija/netflix-movies-and-tv-shows-2021)),
> porque reconoce sus nombres de columna.

## 🧪 Pruebas

```bash
python -m unittest discover -s tests -t .
```

42 pruebas que no necesitan red ni clave. Usan CSV pequeños con títulos inventados (uno con el
formato de Kaggle y otro con el de TMDb) y un cliente de TMDb falso para el descargador.

## 📁 Estructura

```
.
├── recomendador.py         # Carga de datos y motor de recomendación
├── descargar_catalogo.py   # Descarga el catálogo actual de las plataformas desde TMDb
├── exportar_web.py         # Precalcula las recomendaciones en JSON para la web
├── comprobar_catalogo.py   # Para la publicación si el catálogo descargado está incompleto
├── app.py                  # App de escritorio con tkinter
├── web/                    # La web pública (index.html, estilo.css, app.js, favicon.svg)
│   └── en/                 # La versión en inglés (plataformas de USA), con el mismo app.js y estilo.css
├── tests/                  # Pruebas unitarias y CSV de ejemplo
├── docs/                   # Capturas de este README
├── .github/workflows/      # Actualización y publicación automática
├── .env.example            # Plantilla para la clave de TMDb
└── requirements.txt
```

## 🙌 Créditos

- Datos e imágenes de [TMDb](https://www.themoviedb.org/). Disponibilidad por país:
  [JustWatch](https://www.justwatch.com/).
- *Este producto usa la API de TMDb, pero no está avalado ni certificado por TMDb.*
- Proyecto educativo: no está afiliado a ninguna plataforma de streaming ni avalado por ellas.

Hecho por **Marcos** ([@M4rKitS](https://github.com/M4rKitS)) en el Máster Full Stack de Conquer Blocks.
