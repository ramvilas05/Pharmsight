"""Run the MVP evaluation set against a live seeded API/database."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from fastapi.testclient import TestClient

from app.core.config import get_settings
from app.main import app
from app.services.providers.factory import get_embedding_provider, get_llm_provider


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--live",
        action="store_true",
        help="Require and use configured OpenAI-compatible provider credentials",
    )
    args = parser.parse_args()
    settings = get_settings()
    live_requested = args.live
    if live_requested and not settings.use_openai():
        print(
            json.dumps(
                {
                    "provider_status": "skipped",
                    "reason": (
                        "Live evaluation requires PROVIDER_MODE=openai "
                        "and OPENAI_API_KEY"
                    ),
                }
            )
        )
        return 2

    client = TestClient(app)
    login = client.post(
        "/api/auth/login",
        json={
            "username": "tenant-a-admin",
            "password": settings.demo_password_tenant_a_admin.get_secret_value(),
        },
    )
    login.raise_for_status()
    token = login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    questions = json.loads(
        (Path(__file__).parent / "questions.json").read_text(encoding="utf-8")
    )
    results = []
    passed = 0

    for item in questions:
        response = client.post(
            "/api/questions",
            headers=headers,
            json={"question": item["question"]},
        )
        payload = response.json()
        ok = response.status_code == 200
        checks = []
        if item.get("expect_route"):
            route_ok = payload.get("route") == item["expect_route"]
            checks.append(route_ok)
        if item.get("expect_citations"):
            checks.append(bool(payload.get("citations")))
        if item.get("expect_analytics"):
            checks.append(bool(payload.get("analytics")))
        if item.get("expect_insufficient"):
            text = (payload.get("answer") or "").lower()
            checks.append(
                "enough authorized document evidence" in text or "insufficient" in text
            )
        item_pass = ok and all(checks) if checks else ok
        passed += int(item_pass)
        results.append(
            {
                "id": item["id"],
                "category": item["category"],
                "pass": item_pass,
                "route": payload.get("route"),
                "citation_count": len(payload.get("citations") or []),
                "has_analytics": bool(payload.get("analytics")),
                "answer_preview": (payload.get("answer") or "")[:180],
            }
        )

    embedding = get_embedding_provider(settings)
    llm = get_llm_provider(settings)
    report = {
        "model": {
            "embedding": embedding.model_name,
            "llm": llm.model_name,
            "provider_mode": settings.provider_mode,
        },
        "provider_status": "live" if live_requested else "deterministic",
        "passed": passed,
        "total": len(questions),
        "results": results,
    }
    out = Path(__file__).resolve().parents[3] / "docs" / "evaluation-results.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0 if passed == len(questions) else 1


if __name__ == "__main__":
    raise SystemExit(main())
