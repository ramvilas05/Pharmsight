from datetime import timedelta

import pytest
from jose import JWTError

from app.auth.jwt import create_access_token, decode_access_token


def test_access_token_round_trip_and_expiration():
    token = create_access_token(
        subject="user-id",
        tenant_id="tenant-id",
        role="Admin",
        secret="a" * 32,
        issuer="pharmsight-mvp",
        expires_delta=timedelta(minutes=5),
    )

    payload = decode_access_token(
        token,
        secret="a" * 32,
        issuer="pharmsight-mvp",
    )

    assert payload["sub"] == "user-id"
    assert payload["tenant_id"] == "tenant-id"
    assert payload["role"] == "Admin"


def test_expired_token_is_rejected():
    token = create_access_token(
        subject="user-id",
        tenant_id="tenant-id",
        role="Admin",
        secret="a" * 32,
        issuer="pharmsight-mvp",
        expires_delta=timedelta(seconds=-1),
    )

    with pytest.raises(JWTError):
        decode_access_token(
            token,
            secret="a" * 32,
            issuer="pharmsight-mvp",
        )
