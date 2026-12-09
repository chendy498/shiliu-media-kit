import pytest
from app.security import validate_public_url

@pytest.mark.parametrize('url', ['http://127.0.0.1/', 'http://localhost/', 'http://169.254.169.254/latest/meta-data/', 'http://example.com/', 'file:///etc/passwd', 'http://youtube.com:8080/', 'https://user:pass@youtube.com/'])
def test_rejects_unsafe_or_unapproved_urls(url):
    with pytest.raises(ValueError):
        validate_public_url(url)

def test_allowlisted_public_domain(monkeypatch):
    import socket
    monkeypatch.setattr(socket, 'getaddrinfo', lambda *a, **k: [(socket.AF_INET, socket.SOCK_STREAM, 6, '', ('142.250.72.14', 443))])
    assert validate_public_url('https://www.youtube.com/watch?v=x') == 'www.youtube.com'
