from __future__ import annotations

import json

from PerfectLab.perfectlab_studio import compose
from PerfectLab.server_routes import compose_http


def test_compose_returns_adherence_lint_issues() -> None:
    payload = {
        "session": {"model_profile": "sdxl", "count": 1},
        "persona": {
            "fields": {
                "figure": [
                    "a very slim figure",
                    "a plus-size figure",
                    "a large bust",
                    "a small bust",
                ],
                "makeup": ["a no-makeup natural look", "glossy pink lips"],
            }
        },
        "negative": {"enabled": True, "text": "", "presets": []},
    }
    res = compose(json.dumps(payload), mode="session", seed=7)
    types = {item["t"] for item in res["issues"]}
    assert "density" in types
    assert "conflict" in types
    assert "negative" in types


def test_compose_http_exposes_issues_and_structured_profile_budget() -> None:
    payload = {
        "session": {"model_profile": "custom", "token_budget": 10, "count": 1},
        "scene": {
            "location": " ".join(["marble"] * 30),
            "lighting": "warm rim light",
            "style": "35mm candid",
        },
    }
    status, body = compose_http("127.0.0.1", {"node_data": json.dumps(payload)})
    assert status == 200
    assert isinstance(body["issues"], list)
    assert any(item["t"] in ("tokens", "trimmed") for item in body["issues"])
    assert any("10 token budget" in item["d"] for item in body["issues"])
