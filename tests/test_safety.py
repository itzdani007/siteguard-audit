import pytest

from siteguard.safety import UnsafeTarget, normalize_and_validate_url


def test_rejects_non_http():
    with pytest.raises(UnsafeTarget):
        normalize_and_validate_url("file:///etc/passwd")


def test_rejects_localhost():
    with pytest.raises(UnsafeTarget):
        normalize_and_validate_url("http://localhost")


def test_rejects_loopback():
    with pytest.raises(UnsafeTarget):
        normalize_and_validate_url("http://127.0.0.1")


def test_rejects_credentials():
    with pytest.raises(UnsafeTarget):
        normalize_and_validate_url("https://user:pass@example.com")


def test_rejects_non_standard_port():
    with pytest.raises(UnsafeTarget):
        normalize_and_validate_url("https://example.com:8443")


def test_rejects_hostname_with_any_non_public_dns_answer(monkeypatch):
    import siteguard.safety as safety

    monkeypatch.setattr(
        safety.socket,
        "getaddrinfo",
        lambda *args, **kwargs: [
            (2, 1, 6, "", ("93.184.216.34", 443)),
            (2, 1, 6, "", ("127.0.0.1", 443)),
        ],
    )

    with pytest.raises(UnsafeTarget, match="non-public"):
        normalize_and_validate_url("https://example.test")
