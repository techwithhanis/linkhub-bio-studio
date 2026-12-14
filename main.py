"""TechWithHanish — Self-Hosted Link-in-Bio, Click Analytics & QR Code Studio."""

from __future__ import annotations

import csv
import io
import os
from typing import Any
from urllib.parse import urlparse

from dotenv import load_dotenv
from flask import Flask, Response, jsonify, redirect, render_template, request

from services.qr_studio import generate_qr_png
from services.storage import BioStorage


def _is_valid_url(url: str) -> bool:
    parsed = urlparse((url or "").strip())
    return parsed.scheme in {"http", "https"} and bool(parsed.netloc)


def create_app(db_path: str | None = None) -> Flask:
    """Create and configure the LinkHub Bio Studio Flask application."""
    load_dotenv()

    app = Flask(__name__)
    resolved_db = db_path or os.getenv("LINKHUB_DB_PATH", "linkhub.db")
    storage = BioStorage(db_path=resolved_db)
    app.config["STORAGE"] = storage

    @app.get("/")
    def public_bio() -> str:
        profile = storage.get_profile()
        links = storage.list_links(enabled_only=True)
        return render_template("bio.html", profile=profile, links=links)

    @app.get("/admin")
    def admin_studio() -> str:
        return render_template("admin.html", brand="TechWithHanish")

    @app.get("/go/<int:link_id>")
    def track_and_redirect(link_id: int) -> Any:
        target = storage.record_click(
            link_id=link_id,
            referer=request.headers.get("Referer", ""),
            user_agent=request.headers.get("User-Agent", ""),
        )
        if not target:
            return jsonify({"error": "Link not found or disabled"}), 404
        return redirect(target, code=302)

    @app.get("/api/health")
    def health() -> Any:
        return jsonify(
            {
                "service": "TechWithHanish LinkHub Bio Studio",
                "author": "techwithhanish",
                "status": "ok",
            }
        )

    @app.get("/api/profile")
    def get_profile() -> Any:
        return jsonify(storage.get_profile())

    @app.put("/api/profile")
    def update_profile() -> Any:
        data = request.get_json(silent=True) or {}
        updated = storage.update_profile(
            handle=str(data.get("handle", "techwithhanish")),
            display_name=str(data.get("display_name", "TechWithHanish")),
            bio=str(data.get("bio", "")),
            theme=str(data.get("theme", "neon-dark")),
            avatar_url=str(data.get("avatar_url", "")),
        )
        return jsonify(updated)

    @app.get("/api/links")
    def list_links() -> Any:
        return jsonify({"links": storage.list_links(enabled_only=False)})

    @app.post("/api/links")
    def add_link() -> Any:
        data = request.get_json(silent=True) or {}
        title = str(data.get("title", "")).strip()
        url = str(data.get("url", "")).strip()
        badge = str(data.get("badge", "")).strip()
        if not title:
            return jsonify({"error": "Link title is required"}), 400
        if not _is_valid_url(url):
            return jsonify({"error": "Valid http:// or https:// URL is required"}), 400
        try:
            sort_order = int(data.get("sort_order", 0))
        except (TypeError, ValueError):
            sort_order = 0
        created = storage.create_link(title=title, url=url, badge=badge, sort_order=sort_order)
        return jsonify(created), 201

    @app.patch("/api/links/<int:link_id>/toggle")
    def toggle_link(link_id: int) -> Any:
        updated = storage.toggle_link(link_id)
        if not updated:
            return jsonify({"error": "Link not found"}), 404
        return jsonify(updated)

    @app.delete("/api/links/<int:link_id>")
    def delete_link(link_id: int) -> Any:
        if not storage.delete_link(link_id):
            return jsonify({"error": "Link not found"}), 404
        return jsonify({"status": "deleted", "id": link_id})

    @app.get("/api/analytics")
    def analytics() -> Any:
        return jsonify(storage.analytics_summary())

    @app.get("/api/analytics/export")
    def export_csv() -> Response:
        links = storage.list_links(enabled_only=False)
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(["id", "title", "url", "badge", "enabled", "clicks", "created_at"])
        for link in links:
            writer.writerow(
                [
                    link["id"],
                    link["title"],
                    link["url"],
                    link["badge"],
                    link["enabled"],
                    link["clicks"],
                    link["created_at"],
                ]
            )
        return Response(
            output.getvalue(),
            mimetype="text/csv",
            headers={"Content-Disposition": "attachment; filename=techwithhanish-link-analytics.csv"},
        )

    @app.get("/api/qr")
    def qr_code() -> Any:
        url = (request.args.get("url") or request.host_url).strip()
        if not _is_valid_url(url):
            return jsonify({"error": "Valid http:// or https:// URL required for QR"}), 400
        png_bytes = generate_qr_png(url)
        return Response(png_bytes, mimetype="image/png")

    return app


if __name__ == "__main__":
    application = create_app()
    host = os.getenv("APP_HOST", "127.0.0.1")
    port = int(os.getenv("APP_PORT", "5060"))
    application.run(host=host, port=port, debug=False)
