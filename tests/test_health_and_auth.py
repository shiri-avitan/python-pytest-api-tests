import pytest

from tests.conftest import PASSWORD, USERNAME


@pytest.mark.smoke
def test_api_is_up(api):
    response = api.ping()

    assert response.status_code == 201
    assert response.elapsed.total_seconds() < 5, "health check is too slow"


@pytest.mark.smoke
@pytest.mark.auth
def test_valid_credentials_return_a_token(api):
    response = api.create_token(USERNAME, PASSWORD)

    assert response.status_code == 200
    token = response.json()["token"]
    assert isinstance(token, str)
    assert len(token) >= 10
    assert token.isalnum()


@pytest.mark.auth
@pytest.mark.parametrize(
    "username, password",
    [
        (USERNAME, "wrong-password"),
        ("no-such-user", PASSWORD),
        ("", ""),
        (USERNAME.upper(), PASSWORD),  # username is case-sensitive
    ],
    ids=["wrong password", "unknown user", "empty fields", "uppercase username"],
)
def test_invalid_credentials_get_no_token(api, username, password):
    response = api.create_token(username, password)

    body = response.json()
    assert "token" not in body
    assert body["reason"] == "Bad credentials"
