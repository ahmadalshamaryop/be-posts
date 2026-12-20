from types import SimpleNamespace
from unittest.mock import Mock, patch

import pytest
from fastapi import HTTPException

from app.core.enums import UserStatus
from app.services.usersService import authenticate_user


def test_approved_user_can_authenticate():
    user = SimpleNamespace(
        username="approved-user",
        password="hashed-password",
        status=UserStatus.APPROVED,
    )
    db = Mock()
    db.scalar.return_value = user

    with patch("app.services.usersService.verify_password", return_value=True):
        assert authenticate_user(db, "approved-user", "correct-password") is user


def test_missing_user_returns_unauthorized():
    db = Mock()
    db.scalar.return_value = None

    with pytest.raises(HTTPException) as error:
        authenticate_user(db, "missing-user", "password")

    assert error.value.status_code == 401
    assert error.value.detail == "Wrong username or password"


def test_invalid_password_returns_unauthorized():
    user = SimpleNamespace(
        username="approved-user",
        password="hashed-password",
        status=UserStatus.APPROVED,
    )
    db = Mock()
    db.scalar.return_value = user

    with patch("app.services.usersService.verify_password", return_value=False):
        with pytest.raises(HTTPException) as error:
            authenticate_user(db, "approved-user", "wrong-password")

    assert error.value.status_code == 401
    assert error.value.detail == "Wrong username or password"
