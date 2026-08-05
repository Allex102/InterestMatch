"""Tests for AgeService - pure domain service for age validation."""

from datetime import date

import pytest

from interest_match.src.domain.exceptions import InvalidAgeException
from interest_match.src.domain.services.user.age import AgeService


class TestAgeServiceCalculate:
    def test_calculate_adult(self):
        dob = date(1990, 1, 1)
        age = AgeService.calculate(dob)
        assert age >= 34  # >= 2024 - 1990

    def test_calculate_exactly_18(self):
        today = date.today()
        dob = date(today.year - 18, today.month, today.day)
        age = AgeService.calculate(dob)
        assert age == 18

    def test_calculate_just_turned_18(self):
        today = date.today()
        dob = date(today.year - 18, today.month - 1, today.day)
        age = AgeService.calculate(dob)
        assert age == 18

    def test_calculate_not_yet_18(self):
        today = date.today()
        dob = date(today.year - 18, today.month + 1, today.day)
        age = AgeService.calculate(dob)
        assert age == 17

    def test_calculate_birthday_today(self):
        today = date.today()
        dob = date(today.year - 25, today.month, today.day)
        age = AgeService.calculate(dob)
        assert age == 25

    def test_calculate_newborn(self):
        dob = date(2024, 1, 1)
        age = AgeService.calculate(dob)
        assert 0 <= age <= 2

    def test_calculate_max_age(self):
        dob = date(1920, 6, 15)
        age = AgeService.calculate(dob)
        assert age >= 100


class TestAgeServiceValidate:
    def test_validate_adult_passes(self):
        dob = date(1990, 1, 1)
        # should not raise
        AgeService.validate(dob)

    def test_validate_exactly_min_age_passes(self):
        today = date.today()
        dob = date(today.year - AgeService.MIN_AGE, today.month, today.day)
        # should not raise
        AgeService.validate(dob)

    def test_validate_below_min_age_raises(self):
        today = date.today()
        dob = date(today.year - AgeService.MIN_AGE + 1, today.month + 2, today.day)
        with pytest.raises(InvalidAgeException, match=f"at least {AgeService.MIN_AGE}"):
            AgeService.validate(dob)

    def test_validate_newborn_raises(self):
        dob = date(2020, 1, 1)
        with pytest.raises(InvalidAgeException, match=f"at least {AgeService.MIN_AGE}"):
            AgeService.validate(dob)

    def test_validate_min_age_minus_one_raises(self):
        today = date.today()
        dob = date(today.year - AgeService.MIN_AGE + 1, today.month, today.day)
        with pytest.raises(InvalidAgeException):
            AgeService.validate(dob)

    def test_validate_message_contains_min_age(self):
        today = date.today()
        dob = date(today.year - AgeService.MIN_AGE + 1, today.month, today.day)
        with pytest.raises(InvalidAgeException) as exc_info:
            AgeService.validate(dob)
        assert str(AgeService.MIN_AGE) in str(exc_info.value)

    def test_validate_100_year_old_passes(self):
        dob = date(1920, 6, 15)
        # should not raise
        AgeService.validate(dob)
