# 🍿 ¿Qué veo ahora? · A film and series recommender built with Python

[🇪🇸 Español](README.md) · **🇬🇧 English**

**Tell it a film or series you loved, and it tells you what to watch now on your streaming services, and why.**

*«¿Qué veo ahora?» is Spanish for "What should I watch now?", and the English site is called "What should I watch?". The site has a Spanish version
(streaming services in Spain) and an English one that uses the US services.*

[![Live site](https://img.shields.io/badge/live-queveoahora.pages.dev-ffd166?style=for-the-badge)](https://queveoahora.pages.dev)
![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Updates](https://img.shields.io/badge/catalogue-updates%20itself%20monthly-2ea44f?style=for-the-badge)

👉 **Try it in English (US services) at https://queveoahora.pages.dev/en/** · Spanish version
(services in Spain): **https://queveoahora.pages.dev**

![Home page: a wall of posters from the catalogue with the search box on top](docs/portada-en.jpg)

Portfolio project for the advanced Python module of the **Conquer Blocks Full Stack Master's**.

---

## 🎯 The problem it solves

We have all spent twenty minutes hopping from one streaming service to another without picking
anything. This app starts from something you already know (a film or series you liked) and
searches **the real, current catalogue of the main streaming services** for the ones most like
it: about 111,000 titles on Netflix, Prime Video, Disney+, HBO Max, Hulu, Paramount+, Peacock,
Apple TV, MGM+, Google Play, Fandango at Home and YouTube in the US, and about 45,000 in Spain.
Everything on them counts, whether it comes with the subscription, free with ads, to rent or to
buy: the site only says which services have it. You tick the services you have and it only
recommends what you can watch.

Every recommendation comes with:

- an **affinity percentage**, with a scale that explains what it means;
- the **concrete reasons**: same director, shared cast, shared themes or genres;
- whether **audiences also recommend it** to people who watched your title, and its rating (★ 8.2);
- **which services it is on**;
- a detail card with the synopsis, cast and rating.

It is a **hybrid recommender** written from scratch with `pandas`, `numpy`, `re` and `nltk`: it
first measures how alike titles are by their content, then uses what people think to rank
them. No black boxes: the website shows live how it reached each decision.

## ✨ What you can do on the site

| | |
|---|---|
| ![Recommendations for Breaking Bad](docs/recomendaciones.jpg) | **Explained recommendations.** The closest match shown large, plus ten more with their affinity and reasons. Filter by films or series, and use any result as a new search. The page's ambient light takes on the colour of the poster you pick. |
| ![The "How it decides" section with the affinity gauge](docs/como-decide.jpg) | **How it decides.** Lights up the groups (genres, themes, director, cast…) that your title and the top recommendation really share, and places your search on a gauge that explains how to read the percentage. |

- 📺 **Your services**: tick the ones you use (remembered for next time) and the
  recommendations and "Tonight" stick to what you can watch. Every title says which services
  it is on.
- 🔎 **Forgiving search**: case, accents, hyphens and spaces don't matter ("spiderman" finds
  "Spider-Man"), and it understands original or English titles ("Money Heist" finds
  «La casa de papel»).
- 🌙 **"Tonight"**: drag a slider to the free time you have and it tells you how many films on your
  services you can watch in full, with the five most popular fanned out.
- 🔗 **Shareable links**: `https://queveoahora.pages.dev/?t=Breaking Bad` opens that title's
  recommendations directly.
- 🌍 **Two languages, two catalogues**: a flag switcher moves between the Spanish site (services
  in Spain) and the English site (US services, at `/en/`). Both run the same engine and the same code;
  each has its own catalogue and recommendations.
- 📱 **Designed for phones too**, usable from the keyboard and respectful of reduced-motion
  preferences.

<p align="center">
  <img src="docs/movil-en.jpg" alt="The home page on a phone" width="260">
  &nbsp;&nbsp;
  <img src="docs/movil-resultado.jpg" alt="Recommendations for Squid Game on a phone" width="260">
</p>

## 🏗️ How it is built

```mermaid
flowchart LR
    A[TMDb API<br/>+ JustWatch] -->|descargar_catalogo.py| B[(Catalogue CSV<br/>~45,000 ES · ~111,000 US)]
    B -->|recomendador.py<br/>pandas · re · nltk · numpy| C[Recommendation<br/>engine]
    C -->|app.py| D[Desktop app<br/>tkinter]
    C -->|exportar_web.py| E[(Precomputed JSON<br/>catalogue + cards)]
    E --> F[Static site<br/>HTML · CSS · JS]
    F -->|Cloudflare Pages| G((queveoahora.pages.dev))
    H[GitHub Actions<br/>1st of every month] -.->|reruns everything and publishes| A
```

### ⚙️ Backend: the Python engine

**1. Real, current data.** The Netflix datasets on Kaggle stopped in 2021, so
`descargar_catalogo.py` builds its own catalogue from the TMDb API, which knows what is on
each service in each country thanks to JustWatch. For every title it downloads the synopsis,
genres, keywords, country, cast, director (or creators, for series), age rating, score, the TMDb
community's recommendations and **which services have it** (with the subscription, free
with ads, to rent or to buy), all in a single request per title. It runs
several requests in parallel (`concurrent.futures`) and retries on failure. When there is no
Spanish synopsis it falls back to English, and titles in other scripts (오징어 게임) are replaced
by their English title.

**2. Cleaning.** With `pandas` and `re`, each title becomes groups of tags. With `nltk`, synopses
lose their stop words and each word is reduced to its stem (`luchan` → `luch`). The language of
each synopsis is detected automatically.

**3. How rare each tag is (TF-IDF).** Sharing something rare says more than sharing something
common: the same director weighs far more than both being "Drama". Tags that only one title has
are dropped, since they can never match and would only lower all of its affinities.

**4. Weights per group.** Each tag is worth *its group's weight × rarity*:

| Group | Weight | | Group | Weight |
|---|---|---|---|---|
| Genres | 3 | | Synopsis words | 1.5 |
| Themes (TMDb keywords) | 2 | | Country | 1 |
| Director | 2 | | Age rating | 0.75 |
| Cast (top six) | 2 | | Type (film or series) | 0.5 |

**5. Affinity: two measures in one.** The engine computes, with `numpy`:

- the **cosine** between the full vectors, which rewards sharing rare things;
- the **per-aspect affinity**: how alike they are group by group (their genres, their cast…),
  averaged by the weights.

The final affinity is the **geometric mean** of the two, so only what stands out in both scores
high. With cosine alone, a title's best recommendation sat around 15 %; now it sits around 36 %,
with the same lists (sequels and spin-offs still come first). To make it readable, the site uses
this scale:

| Affinity | What it means |
|---|---|
| **40 % or more** | Same family: sequels, spin-offs, same creator and cast |
| **25–40 %** | Very similar: same tone and themes, often the same director |
| **Under 25 %** | Same style: good for discovering something different |

**6. Fast.** An **inverted index** (tag → titles that have it) compares one title against the
whole catalogue in a millisecond. The most watched titles get up to 15 % extra, since people
are more likely to enjoy them.

**7. What audiences think.** Two signals from people are added on top of content affinity:

- **What the TMDb community recommends** to people who watched your title ("people who liked X
  also liked Y"). If one of the engine's picks is on that list, it moves up by as much as
  **20 %** and is labelled "Recommended by audiences". It works in both directions and weighs
  more the higher it appears.
- **The audience rating, adjusted for votes** with IMDb's top 250 formula
  (`(v·R + m·C) / (v + m)`): a 9.6 with 3 votes stays close to the average; an 8.5 with 20,000
  votes stays at 8.5.

Audience opinion **only changes the order**: the affinity percentage still measures how alike
two titles are, so the scale above keeps its meaning.

The weights live in the `PESOS` dictionary in `recomendador.py` and can be tuned.

### 🎨 Frontend: the website

- **Plain HTML, CSS and JavaScript**, with no frameworks or dependencies.
- **No server.** Cloudflare Pages does not run Python, so `exportar_web.py` precomputes the
  recommendations for the ~111,000 US titles in about 55 minutes (and the ~45,000 in Spain in
  about 11). They are saved as JSON (the catalogue plus one chunk of cards per 50 titles) and the
  site only downloads the chunk it needs, about 110 KB compressed.
- **Fast on mobile too.** Titles are sorted from most to least voted and the catalogue is split
  in two: the 10,000 best-known ones (~500 KB compressed), which the site requests as soon as it
  starts loading, and the rest, which arrives later in the background. The search joins every
  name into a single string and searches it with `indexOf`, so it scans 100,000 titles in
  milliseconds. Cards carry the data version in their URL and stay in the browser cache, and
  fonts don't block the page.
- **Filtering by service without losing a recommendation.** Every list stores the best matches in
  the whole catalogue plus the best on each service: the best among the services you tick are
  always among the best on their own service, so the site only has to filter. Titles with
  fewer than 10 votes can be searched but are never recommended.
- **Cinema-style design**: a 3D wall of posters on the home page, ambient light that takes on the
  colour of the chosen poster, a gauge animated with CSS `@property`, and scroll-in reveals with
  `IntersectionObserver`.
- **Accessible**: keyboard navigation, alt text, sufficient contrast and
  `prefers-reduced-motion` respected.

### 🤖 Automation: it updates itself

[`.github/workflows/actualizar-web.yml`](.github/workflows/actualizar-web.yml) runs on the
**1st of every month**. It also runs whenever a change to the site or the engine is pushed, and
manually from the *Actions* tab:

1. Installs the dependencies and runs the engine's **tests**.
2. Downloads the current catalogues of the services in Spain (in Spanish) and the US (in English),
   both at once.
3. **Checks each one is complete** with `comprobar_catalogo.py`: if it has fewer than 5,000 titles,
   5 % fewer than the last published one (TMDb sometimes returns a partial catalogue) or a
   service has come back almost empty, nothing is published and the site stays as it was. Manual runs can tick "force".
4. Precomputes every recommendation for both catalogues, also in parallel. One after the other,
   the update went over GitHub's 4-hour limit; this way it takes about 3.
5. Publishes to **Cloudflare Pages** with Wrangler.
6. Records the date in [`ULTIMA_ACTUALIZACION.md`](ULTIMA_ACTUALIZACION.md) with a small commit.

The keys (TMDb and Cloudflare) are stored as **GitHub secrets** and never reach the code.

## 🧰 Tech stack

| Tool | What it is used for |
|---|---|
| `pandas` | Reading the catalogue and cleaning the data |
| `numpy` | Computing affinities for the whole catalogue at once |
| `re` | Cleaning text and splitting lists (`"Dramas, Comedies"` → `["dramas", "comedies"]`) |
| `nltk` | Removing stop words and stemming |
| `tkinter` | Desktop app: search with suggestions, results table and detail card |
| `urllib`, `json`, `concurrent.futures` | Downloading the catalogue from TMDb in parallel |
| `unittest` | Tests for the engine, the downloader and the catalogue check, with no network or keys |
| HTML, CSS, JavaScript | The website, without frameworks |
| GitHub Actions + Cloudflare Pages | Monthly update and automatic publishing |

## 🚀 Running it locally

You need **Python 3.10 or later with Tk 8.6+**. On macOS, the system Python (3.9 with Tk 8.5)
freezes the window, so install a newer one:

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

**TMDb key (free):** create an account at [themoviedb.org](https://www.themoviedb.org/signup),
request a key under [Settings → API](https://www.themoviedb.org/settings/api), copy
`.env.example` to `.env` and paste it into `TMDB_API_KEY`. The `.env` file is never pushed to GitHub.

```bash
python descargar_catalogo.py      # downloads the catalogue of the services in Spain
python descargar_catalogo.py --pais US --idioma en-US   # the US one, in English
python app.py                     # desktop app
python recomendador.py "La casa de papel"   # quick test in the terminal
```

For the website:

```bash
python exportar_web.py                          # precomputes the recommendations into web/datos/es/
python exportar_web.py --pais US                # and the US ones into web/datos/us/
python -m http.server 8000 --directory web      # then open http://localhost:8000
```

> Without a TMDb key, the app also accepts the old Kaggle CSVs
> ([Netflix Movies and TV Shows 2021](https://www.kaggle.com/datasets/satpreetmakhija/netflix-movies-and-tv-shows-2021)),
> because it recognises their column names.

## 🧪 Tests

```bash
python -m unittest discover -s tests -t .
```

42 tests that need no network or key. They use small CSVs with made-up titles (one in Kaggle's
format and one in TMDb's) and a fake TMDb client for the downloader.

## 📁 Structure

```
.
├── recomendador.py         # Data loading and recommendation engine
├── descargar_catalogo.py   # Downloads the current streaming catalogue from TMDb
├── exportar_web.py         # Precomputes the recommendations as JSON for the site
├── comprobar_catalogo.py   # Stops publishing if the downloaded catalogue is incomplete
├── app.py                  # Desktop app with tkinter
├── web/                    # The public site (index.html, estilo.css, app.js, favicon.svg)
│   └── en/                 # The English version (US services), sharing app.js and estilo.css
├── tests/                  # Unit tests and sample CSVs
├── docs/                   # Screenshots for this README
├── .github/workflows/      # Automatic update and publishing
├── .env.example            # Template for the TMDb key
└── requirements.txt
```

The code and comments are in Spanish, as the project was built for a Spanish-speaking course.

## 🙌 Credits

- Data and images from [TMDb](https://www.themoviedb.org/). Availability by country:
  [JustWatch](https://www.justwatch.com/).
- *This product uses the TMDb API but is not endorsed or certified by TMDb.*
- An educational project, not affiliated with or endorsed by any streaming service.

Made by **Marcos** ([@M4rKitS](https://github.com/M4rKitS)) during the Conquer Blocks Full Stack Master's.
