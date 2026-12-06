import pytest
from siteguard.safety import normalize_and_validate_url, UnsafeTarget

def test_rejects_non_http():
    with pytest.raises(UnsafeTarget): normalize_and_validate_url("file:///etc/passwd")
def test_rejects_localhost():
    with pytest.raises(UnsafeTarget): normalize_and_validate_url("http://localhost")
def test_rejects_loopback():
    with pytest.raises(UnsafeTarget): normalize_and_validate_url("http://127.0.0.1")
def test_rejects_credentials():
    with pytest.raises(UnsafeTarget): normalize_and_validate_url("https://user:pass@example.com")
