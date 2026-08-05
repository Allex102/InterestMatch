"""Tests for PasswordService - infrastructure password hashing service."""

import pytest

from interest_match.src.domain.exceptions import PasswordStrengthException
from interest_match.src.infrastructure.services.password import PasswordService


class TestPasswordServiceHash:
    @pytest.mark.asyncio
    async def test_hash_returns_non_empty_string(self):
        service = PasswordService()
        hashed = await service.hash("SecurePass123!")
        assert isinstance(hashed, str)
        assert len(hashed) > 0

    @pytest.mark.asyncio
    async def test_hash_is_not_same_as_plain(self):
        service = PasswordService()
        password = "SecurePass123!"
        hashed = await service.hash(password)
        assert hashed != password

    @pytest.mark.asyncio
    async def test_hash_produces_different_outputs(self):
        service = PasswordService()
        hashed1 = await service.hash("SecurePass123!")
        hashed2 = await service.hash("SecurePass123!")
        assert hashed1 != hashed2  # salt makes it unique each time

    @pytest.mark.asyncio
    async def test_hash_various_lengths(self):
        service = PasswordService()
        for pw in ["Ab1!ab1!", "A" * 100, "Short1!a"]:
            hashed = await service.hash(pw)
            assert isinstance(hashed, str)
            assert len(hashed) > 0

    @pytest.mark.asyncio
    async def test_hash_unicode_password(self):
        service = PasswordService()
        hashed = await service.hash("Pässwörd123!")
        assert isinstance(hashed, str)
        assert len(hashed) > 0


class TestPasswordServiceVerify:
    @pytest.mark.asyncio
    async def test_verify_correct_password(self):
        service = PasswordService()
        password = "SecurePass123!"
        hashed = await service.hash(password)
        assert await service.verify(password, hashed) is True

    @pytest.mark.asyncio
    async def test_verify_wrong_password(self):
        service = PasswordService()
        hashed = await service.hash("CorrectPassword123!")
        assert await service.verify("WrongPassword123!", hashed) is False

    @pytest.mark.asyncio
    async def test_verify_empty_password(self):
        service = PasswordService()
        hashed = await service.hash("CorrectPassword123!")
        assert await service.verify("", hashed) is False

    @pytest.mark.asyncio
    async def test_verify_same_password_different_hashes(self):
        service = PasswordService()
        password = "TestPass1!"
        hashed1 = await service.hash(password)
        hashed2 = await service.hash(password)
        assert await service.verify(password, hashed1) is True
        assert await service.verify(password, hashed2) is True

    @pytest.mark.asyncio
    async def test_verify_case_sensitive(self):
        service = PasswordService()
        password = "Password1!"
        upper_password = "password1!"
        hashed = await service.hash(password)
        assert await service.verify(password, hashed) is True
        assert await service.verify(upper_password, hashed) is False

    @pytest.mark.asyncio
    async def test_verify_with_invalid_hash(self):
        service = PasswordService()
        # invalid hash should not raise but return False or raise
        with pytest.raises(Exception):
            await service.verify("Password1!", "invalid_hash_string")


class TestPasswordServiceValidateStrength:
    def test_strong_password_passes(self):
        service = PasswordService()
        # should not raise
        service.validate_strength("StrongP@ss1")

    def test_password_too_short_raises(self):
        service = PasswordService()
        with pytest.raises(PasswordStrengthException, match="at least 8 characters"):
            service.validate_strength("Ab1!abc")

    def test_password_no_uppercase_raises(self):
        service = PasswordService()
        with pytest.raises(PasswordStrengthException, match="uppercase"):
            service.validate_strength("lowercase1!")

    def test_password_no_lowercase_raises(self):
        service = PasswordService()
        with pytest.raises(PasswordStrengthException, match="lowercase"):
            service.validate_strength("UPPERCASE1!")

    def test_password_no_digit_raises(self):
        service = PasswordService()
        with pytest.raises(PasswordStrengthException, match="digit"):
            service.validate_strength("NoDigitHere!")

    def test_password_no_special_raises(self):
        service = PasswordService()
        with pytest.raises(PasswordStrengthException, match="special"):
            service.validate_strength("NoSpecial1a")

    def test_password_multiple_requirements_fail(self):
        service = PasswordService()
        with pytest.raises(PasswordStrengthException) as exc_info:
            service.validate_strength("short")
        error_msg = str(exc_info.value)
        # should have multiple errors
        assert "uppercase" in error_msg
        assert "digit" in error_msg

    def test_exactly_eight_chars_passes(self):
        service = PasswordService()
        # exactly 8 chars with all requirements
        service.validate_strength("Aa1!Aa1!")

    def test_all_requirements_met(self):
        service = PasswordService()
        result = service.validate_strength("SuperSecret9!")
        assert result is None

    def test_minimal_password_fails_multiple_rules(self):
        service = PasswordService()
        with pytest.raises(PasswordStrengthException) as exc_info:
            service.validate_strength("a")
        error_msg = str(exc_info.value)
        assert "uppercase" in error_msg
        assert "digit" in error_msg

    def test_only_special_chars_missing_other_rules(self):
        service = PasswordService()
        with pytest.raises(PasswordStrengthException) as exc_info:
            service.validate_strength("!@#$%^&*")
        error_msg = str(exc_info.value)
        assert "lowercase" in error_msg
        assert "uppercase" in error_msg
        assert "digit" in error_msg

    def test_special_characters_accepted(self):
        service = PasswordService()
        special_chars = "!@#$%^&*()-_=+[]{}|;:',.<>?"
        for char in special_chars:
            pw = f"Test{char}Pass1"
            # should not raise
            service.validate_strength(pw)
