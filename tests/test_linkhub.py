"""Tests for TechWithHanish LinkHub Bio Studio."""

from __future__ import annotations

from pathlib import Path

from main import create_app


def test_profile_links_tracking_and_qr(tmp_path: Path) -> None:
    db_file = str(tmp_path / "test_linkhub.db")
    app = create_app(db_path=db_file)
    client = app.test_client()

    assert client.get("/").status_code == 200
    assert client.get("/admin").status_code == 200

    health = client.get("/api/health").get_json()
    assert health["author"] == "techwithhanish"

    prof = client.put(
        "/api/profile",
        json={
            "handle": "techwithhanish",
            "display_name": "TechWithHanish",
            "bio": "Open Source & Dev Tools",
            "theme": "glass",
        },
    ).get_json()
    assert prof["theme"] == "glass"

    bad = client.post("/api/links", json={"title": "Bad", "url": "not-a-url"})
    assert bad.status_code == 400

    created = client.post(
        "/api/links",
        json={"title": "GitHub", "url": "https://github.com/techwithhanish", "badge": "CODE"},
    )
    assert created.status_code == 201
    link_id = created.get_json()["id"]

    redir = client.get(f"/go/{link_id}", follow_redirects=False)
    assert redir.status_code == 302
    assert redir.headers["Location"] == "https://github.com/techwithhanish"

    analytics = client.get("/api/analytics").get_json()
    assert analytics["total_clicks"] == 1
    assert len(analytics["recent_events"]) == 1

    csv_res = client.get("/api/analytics/export")
    assert csv_res.status_code == 200
    assert b"GitHub" in csv_res.data

    qr_res = client.get("/api/qr?url=https://github.com")
    assert qr_res.status_code == 200
    assert qr_res.mimetype == "image/png"
    assert qr_res.data[:4] == b"\x89PNG"

    toggled = client.patch(f"/api/links/{link_id}/toggle").get_json()
    assert toggled["enabled"] == 0
    assert client.get(f"/go/{link_id}").status_code == 404

    assert client.delete(f"/api/links/{link_id}").status_code == 200
