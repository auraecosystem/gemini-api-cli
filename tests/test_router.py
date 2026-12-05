import base64

import pytest
from fastapi.testclient import TestClient

from src.orchestrator import router


client = TestClient(router.app)


def message(role="user", content="hello", attachments=None):
    return router.ChatMessage(role=role, content=content, attachments=attachments or [])


def test_health_endpoint_reports_service():
    response = client.get("/healthz")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_provider_endpoint_has_local_and_google_entries():
    response = client.get("/api/providers")
    assert response.status_code == 200
    ids = {item["id"] for item in response.json()["providers"]}
    assert ids == {"google-genai", "local"}


def test_auto_backend_uses_google_only_for_gemini_when_configured(monkeypatch):
    request = router.ChatRequest(messages=[message()], model="gemini-2.5-pro")
    monkeypatch.setattr(router, "gemini_client", object())
    assert router.resolve_backend(request) == "google-genai"
    monkeypatch.setattr(router, "gemini_client", None)
    assert router.resolve_backend(request) == "local"


def test_explicit_backend_is_preserved():
    request = router.ChatRequest(
        messages=[message()],
        model="local-model",
        backend="google-genai",
    )
    assert router.resolve_backend(request) == "google-genai"


def test_attachment_decoding_accepts_data_uri():
    raw = b"image-bytes"
    attachment = router.Attachment(
        name="image.png",
        mime_type="image/png",
        data_base64="data:image/png;base64," + base64.b64encode(raw).decode(),
    )
    decoded, mime = router.decode_attachment(attachment)
    assert decoded == raw
    assert mime == "image/png"


def test_attachment_rejects_invalid_mime():
    attachment = router.Attachment(
        name="payload.bin",
        mime_type="application/octet-stream",
        data_base64=base64.b64encode(b"x").decode(),
    )
    with pytest.raises(router.HTTPException) as error:
        router.decode_attachment(attachment)
    assert error.value.status_code == 400


def test_attachment_rejects_invalid_base64():
    attachment = router.Attachment(
        name="image.png",
        mime_type="image/png",
        data_base64="not-base64!",
    )
    with pytest.raises(router.HTTPException):
        router.decode_attachment(attachment)


def test_local_message_conversion_preserves_image_data():
    raw = b"pixels"
    attachment = router.Attachment(
        name="sample.png",
        mime_type="image/png",
        data_base64=base64.b64encode(raw).decode(),
    )
    result = router.to_local_messages([
        message(content="describe this", attachments=[attachment])
    ])
    assert result[0]["role"] == "system"
    block = result[1]["content"][0]
    assert block["type"] == "image_url"
    assert block["image_url"]["url"].startswith("data:image/png;base64,")


def test_chat_request_requires_user_message():
    with pytest.raises(ValueError):
        router.ChatRequest(messages=[message(role="assistant", content="hello")])


def test_client_is_served_from_root():
    response = client.get("/")
    assert response.status_code == 200
    assert "AURA" in response.text
