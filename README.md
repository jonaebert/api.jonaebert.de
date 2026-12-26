# 🌿 api.jonaebert.de

[![Lizenz: GPL v3](https://img.shields.io/github/license/jonaebert/api.jonaebert.de)](LICENSE)
[![Release](https://img.shields.io/github/v/release/jonaebert/api.jonaebert.de?logo=github)](https://github.com/jonaebert/api.jonaebert.de/releases)
![Python](https://img.shields.io/badge/python-3.15-blue?logo=python)

**API der persönlichen Website von Jona Ebert (they/them)**
Erstellt mit **FastAPI**. Sie holt Blogbeiträge, Termine und Bildrechte aus dem selbst gehosteten **Strapi**-CMS und stellt sie dem Frontend ([jonaebert/jonaebert.de](https://github.com/jonaebert/jonaebert.de)) bereit. Gehostet auf einem **Hetzner**-Server mit **Coolify**.

---

## 🚀 Endpunkte

| Pfad                          | Zweck                                |
| ----------------------------- | ------------------------------------ |
| `GET /blog/posts/`            | Blogbeiträge                         |
| `GET /blog/post/{id}`         | Ein Blogbeitrag                      |
| `GET /calendar/events/`       | Termine                              |
| `GET /calendar/event/{id}`    | Ein Termin                           |
| `GET /calendar/event/{id}/ics`| Termin als ICS-Datei                 |
| `GET /copyright/`             | Bildrechte                           |
| `GET /health/`                | Health-Check (inkl. Version)         |

Die interaktive Dokumentation (Swagger UI) liegt unter `/docs`, die OpenAPI-Beschreibung unter `/openapi.json`. Das Frontend erzeugt daraus seine Typen.

## ⚙️ Konfiguration

Die Konfiguration wird beim Start aus der Umgebung gelesen. Fehlt eine Pflichtvariable, startet die API nicht.

| Variable                    | Pflicht | Bedeutung                                                      |
| --------------------------- | :-----: | -------------------------------------------------------------- |
| `JE_CMS_API_BASE_URL`       |   ja    | Basis-URL des Strapi-CMS (ohne `/api`)                         |
| `JE_CMS_API_TOKEN`          |   ja    | API-Token des CMS (nur lesend)                                 |
| `JE_WEB_BASE_URL`           |   ja    | Basis-URL der Website                                          |
| `JE_API_CORS_ORIGINS`       |   ja    | Erlaubte Ursprünge, kommagetrennt (kein `*`)                   |
| `JE_API_CORS_ORIGINS_REGEX` |  nein   | Zusätzliche erlaubte Ursprünge als reguläre Ausdrücke          |
| `ROOT_PATH`                 |  nein   | Pfadpräfix hinter einem Reverse-Proxy                          |

Lokal werden die Werte aus `app/.env` geladen, sofern `COOLIFY_BRANCH` nicht gesetzt ist. `.env`-Dateien gehören nicht ins Repository.

## 💻 Lokale Entwicklung

```bash
git clone https://github.com/jonaebert/api.jonaebert.de.git
cd api.jonaebert.de
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
# Werte in app/.env eintragen (siehe Tabelle oben)
uvicorn app.main:app --reload
```

Die API läuft dann unter <http://localhost:8000>, die Dokumentation unter <http://localhost:8000/docs>.

## 🐳 Docker

Das [`Dockerfile`](Dockerfile) baut ein Production-Image (`python:3.15`, läuft als unprivilegierter Benutzer auf Port 8000). Es enthält keine Konfigurationswerte, diese werden beim Start als Umgebungsvariablen übergeben:

```bash
docker build -t api.jonaebert.de .
docker run --rm -p 8000:8000 \
  -e JE_CMS_API_BASE_URL=... -e JE_CMS_API_TOKEN=... \
  -e JE_WEB_BASE_URL=... -e JE_API_CORS_ORIGINS=... \
  api.jonaebert.de
```

## 🔄 Branches und Releases

- Feature-PRs gehen nach `preview`, von dort wird nach `production` gemergt. Dependabot läuft samstags um 06:00 Uhr (Europe/Berlin).
- Die Version steht in [`app/main.py`](app/main.py) (Schema `JJ.MM.N`) und wird vor dem Merge nach `production` angehoben.
- Bei jedem Push auf `production` legt [`release-on-production.yml`](.github/workflows/release-on-production.yml) Tag und GitHub-Release an (falls die Version neu ist; ist sie schon getaggt, wird sie automatisch erhöht) und zieht den Zweig `latest` nach.
- [`docker-image.yml`](.github/workflows/docker-image.yml) baut dabei das Image und pusht es nach `ghcr.io/jonaebert/api.jonaebert.de` (Tags: Version und `latest`).

## 📄 Lizenz

Der Quellcode steht unter der [GNU General Public License v3.0](LICENSE). **Ausgenommen** sind die Inhalte, die die API aus dem CMS ausliefert (Texte, Bilder, Namen, Logos). Dafür gilt: Alle Rechte vorbehalten, sofern nicht anders angegeben. Dasselbe gilt für die Rechte Dritter an Bildern und Logos, die in den Bildrechten (`/copyright/`) genannt werden.
