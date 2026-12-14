# LinkHub Bio Studio — self-hosted Linktree alternative with analytics & QR codes

**Open-source link-in-bio page you host yourself.** One mobile-friendly profile page for all your
links, with per-link click analytics, CSV export, three ready themes and a built-in QR code
generator for any link.

A free, self-hosted alternative to Linktree, Beacons, Bio.link and Taplink — no monthly fee, no
branding you cannot remove, and the click data stays in your own database.

[![Python](https://img.shields.io/badge/python-3.10%2B-blue)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/flask-3.x-black)](https://flask.palletsprojects.com/)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)
[![Stars](https://img.shields.io/github/stars/techwithhanis/linkhub-bio-studio?style=social)](https://github.com/techwithhanis/linkhub-bio-studio/stargazers)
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


## FAQ

**Is this a free Linktree alternative?**
Yes. MIT licensed and self-hosted — unlimited links, no subscription, no platform branding.

**Does it track clicks?**
Yes. Every link redirects through `/go/<id>`, which records click counts, daily activity and
recent events. Export the lot as CSV from `/api/analytics/export`.

**Can I generate a QR code for my bio page?**
Yes, `/api/qr` returns a downloadable PNG QR code for your page or any individual link.

**Can I change the look?**
Three themes ship with it — Neon Dark, Glass Gradient and Minimal Light — and the templates are
plain HTML/CSS you can edit.

**Where is my data?**
In a local SQLite file on your own server. Nothing is sent to a third party.

---

**Keywords:** self-hosted Linktree alternative, open source link in bio, link-in-bio page,
bio link tool, click analytics, QR code generator, creator tools, Beacons alternative, Bio.link
alternative, Taplink alternative, Python Flask, micro SaaS starter.

Built by [TechWithHanish](https://github.com/techwithhanis). If this replaced a paid plan for you, a star helps.
