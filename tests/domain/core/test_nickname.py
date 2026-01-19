# tests/domain/core/test_nickname.py

import pytest
import sys
import os

# Ensure nexus is in path
sys.path.append(os.getcwd())

from nexus.contexts.core.domain.exceptions import DomainException
from nexus.contexts.core.domain.value_objects.nickname import Nickname


def test_nickname_rejects_empty() -> None:
    with pytest.raises(DomainException):
        Nickname("")

    with pytest.raises(DomainException):
        Nickname("   ")


def test_nickname_rejects_too_long() -> None:
    with pytest.raises(DomainException):
        Nickname("a" * 16)  # max = 15


def test_nickname_rejects_invalid_chars_xss_like() -> None:
    with pytest.raises(DomainException):
        Nickname("<script>alert(1)</script>")


def test_nickname_rejects_profanity_token() -> None:
    with pytest.raises(DomainException):
        Nickname("neo porra")


def test_nickname_normalizes_spaces() -> None:
    n = Nickname("  Neo    Underground  ")
    assert n.value == "Neo Underground"
