# LinkHub Bio Studio — TechWithHanish

A clean, self-hosted **Linktree alternative** with **Click Analytics**, **CSV Export**, **3 Custom Themes**, and a built-in **QR Code Studio** — built by **TechWithHanish** (`techwithhanish`).

## Features

- **Public Bio Page (`/`)** — Mobile-friendly profile page with `Neon Dark`, `Glass Gradient`, and `Minimal Light` themes.
- **Click Analytics & Redirect Tracker (`/go/<id>`, `/admin`)** — Tracks per-link click counts, daily activity, and recent click events with **CSV export** (`/api/analytics/export`).
- **QR Code Studio (`/api/qr`)** — Generate and download crisp PNG QR codes for your bio page or any link.
- **SQLite Storage & Docker Ready** — Lightweight single-command deployment.

## Quick Start

```bash
python -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
cp .env.example .env
python main.py
```

Open `http://127.0.0.1:5060` for the public bio page or `http://127.0.0.1:5060/admin` for the Admin Studio.

## Docker

```bash
docker build -t techwithhanish-linkhub .
docker run -p 5060:5060 techwithhanish-linkhub
```

## Testing

```bash
pytest -v
```

## Author & License

Built by **TechWithHanish** (`techwithhanish`) under the [MIT License](LICENSE).
