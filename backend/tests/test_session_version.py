from types import SimpleNamespace
import jwt
from app.auth import create_access_token

def test_access_token_contains_revocation_version(monkeypatch):
    from app import auth
    monkeypatch.setattr(auth.settings, 'jwt_secret', 'test-secret-long-enough-for-unit-tests')
    user = SimpleNamespace(id='00000000-0000-0000-0000-000000000001', role='user', token_version=12)
    token = create_access_token(user)
    payload = jwt.decode(token, 'test-secret-long-enough-for-unit-tests', algorithms=['HS256'], audience='shiliu-web', issuer='shiliu-api')
    assert payload['ver'] == 12
