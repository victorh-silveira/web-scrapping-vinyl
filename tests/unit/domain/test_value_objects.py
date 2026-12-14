from datetime import UTC, datetime
from decimal import Decimal

import pytest

from vinyl_scraper.domain.exceptions import InvalidAsinError, InvalidMoneyError
from vinyl_scraper.domain.value_objects import (
    ASIN,
    BlackFridayWindow,
    Money,
    PriceWindowTag,
)


def test_money_creation_and_rounding() -> None:
    price = Money.brl("199.995")
    assert price.amount == Decimal("200.00")
    assert price.currency == "BRL"
    assert str(price) == "R$ 200.00"
    assert Money.brl(Decimal("10.125")).amount == Decimal("10.13")
    assert Money(Decimal("0")).amount == Decimal("0.00")
    usd = Money(Decimal("12.3"), currency="USD")
    assert str(usd) == "USD 12.30"


def test_money_rejects_invalid_and_negative() -> None:
    with pytest.raises(InvalidMoneyError, match=r"^Money amount must be a Decimal\.$"):
        Money(amount=10)  # type: ignore[arg-type]
    with pytest.raises(InvalidMoneyError, match="Money amount cannot be negative: -10.00"):
        Money.brl("-10.00")
    with pytest.raises(InvalidMoneyError, match="Invalid monetary value: 'abc'"):
        Money.brl("abc")


def test_money_discount_percentage() -> None:
    original = Money.brl("200.00")
    discounted = Money.brl("150.00")
    assert discounted.discount_percentage_from(original) == Decimal("25.00")
    assert Money.brl("100.00").discount_percentage_from(Money.brl("0")) == Decimal("0.00")
    assert Money.brl("1.00").discount_percentage_from(Money.brl("3.00")) == Decimal("66.67")
    assert Money.brl("2.00").discount_percentage_from(Money.brl("3.00")) == Decimal("33.33")
    assert Money.brl("1999.50").discount_percentage_from(Money.brl("2000.00")) == Decimal("0.03")


def test_money_discount_percentage_when_more_expensive() -> None:
    original = Money.brl("200.00")
    higher = Money.brl("220.00")
    assert higher.discount_percentage_from(original) == Decimal("-10.00")


def test_asin_validation_and_normalization() -> None:
    asin = ASIN(" b0b6x9v123 ")
    assert asin.value == "B0B6X9V123"


@pytest.mark.parametrize("bad_asin", ["", "123", "B0B6X9V1234", "B0B6X9V12!"])
def test_asin_rejects_invalid_values(bad_asin: str) -> None:
    with pytest.raises(InvalidAsinError, match="Invalid ASIN:"):
        ASIN(bad_asin)


def test_black_friday_window_classification() -> None:
    window = BlackFridayWindow(
        start=datetime(2026, 11, 20, 0, 0, tzinfo=UTC).date(),
        end=datetime(2026, 11, 30, 23, 59, tzinfo=UTC).date(),
        pre_bf_days=30,
    )
    assert (
        BlackFridayWindow(
            start=datetime(2026, 11, 20, tzinfo=UTC).date(),
            end=datetime(2026, 11, 30, tzinfo=UTC).date(),
        ).pre_bf_days
        == 30
    )
    assert window.classify(datetime(2026, 10, 20, tzinfo=UTC)) == PriceWindowTag.REGULAR
    assert window.classify(datetime(2026, 10, 21, tzinfo=UTC)) == PriceWindowTag.PRE_BLACK_FRIDAY
    assert window.classify(datetime(2026, 11, 19, tzinfo=UTC)) == PriceWindowTag.PRE_BLACK_FRIDAY
    assert window.classify(datetime(2026, 11, 20, tzinfo=UTC)) == PriceWindowTag.BLACK_FRIDAY
    assert window.classify(datetime(2026, 11, 25, tzinfo=UTC)) == PriceWindowTag.BLACK_FRIDAY
    assert window.classify(datetime(2026, 11, 30, tzinfo=UTC)) == PriceWindowTag.BLACK_FRIDAY
    assert window.classify(datetime(2026, 12, 1, tzinfo=UTC)) == PriceWindowTag.REGULAR
