from __future__ import annotations

from dataclasses import dataclass, field
from typing import ClassVar, Iterable


@dataclass(slots=True, frozen=True)
class CoffeeOrder:
    """Модель заказа кофе с расчетом цены и описания."""

    BASE_PRICES: ClassVar[dict[str, int]] = {
        "espresso": 200,
        "americano": 250,
        "latte": 300,
        "cappuccino": 320,
    }
    SIZE_MULTIPLIERS: ClassVar[dict[str, float]] = {
        "small": 1.0,
        "medium": 1.2,
        "large": 1.4,
    }
    MILK_SURCHARGES: ClassVar[dict[str, float]] = {
        "none": 0.0,
        "whole": 30.0,
        "skim": 30.0,
        "oat": 60.0,
        "soy": 50.0,
    }
    SYRUP_PRICE: ClassVar[float] = 40.0
    ICED_SURCHARGE: ClassVar[float] = 0.2
    MIN_SUGAR: ClassVar[int] = 0
    MAX_SUGAR: ClassVar[int] = 5
    MAX_SYRUPS: ClassVar[int] = 4

    base: str
    size: str
    milk: str = "none"
    syrups: tuple[str, ...] = field(default_factory=tuple)
    sugar: int = 0
    iced: bool = False
    price: float = field(init=False)
    description: str = field(init=False)

    def __post_init__(self) -> None:
        self._validate_required_choice("base", self.base, self.BASE_PRICES)
        self._validate_required_choice("size", self.size, self.SIZE_MULTIPLIERS)
        self._validate_choice("milk", self.milk, self.MILK_SURCHARGES)

        normalized_syrups = self._normalize_syrups(self.syrups)
        validated_sugar = self._validate_sugar(self.sugar)

        object.__setattr__(self, "syrups", normalized_syrups)
        object.__setattr__(self, "sugar", validated_sugar)
        object.__setattr__(self, "price", self._calculate_price())
        object.__setattr__(self, "description", self._build_description())

    @classmethod
    def _validate_required_choice(
        cls,
        field_name: str,
        value: str,
        allowed_values: dict[str, float] | dict[str, int],
    ) -> None:
        if not isinstance(value, str):
            raise TypeError(f"{field_name} must be a string")
        if not value:
            raise ValueError(f"{field_name} cannot be empty")
        if value not in allowed_values:
            raise ValueError(
                f"{field_name} must be one of {sorted(allowed_values)}"
            )

    @classmethod
    def _validate_choice(
        cls,
        field_name: str,
        value: str,
        allowed_values: dict[str, float] | dict[str, int],
    ) -> None:
        if not isinstance(value, str):
            raise TypeError(f"{field_name} must be a string")
        if value not in allowed_values:
            raise ValueError(
                f"{field_name} must be one of {sorted(allowed_values)}"
            )

    @classmethod
    def _normalize_syrups(cls, syrups: Iterable[str]) -> tuple[str, ...]:
        if isinstance(syrups, str):
            raise TypeError("syrups must be an iterable of strings, not a single string")

        try:
            normalized = tuple(syrups)
        except TypeError as exc:
            raise TypeError("syrups must be an iterable of strings") from exc

        if len(normalized) > cls.MAX_SYRUPS:
            raise ValueError(f"syrups cannot contain more than {cls.MAX_SYRUPS} items")
        if not all(isinstance(item, str) and item for item in normalized):
            raise TypeError("each syrup must be a non-empty string")
        return normalized

    @classmethod
    def _validate_sugar(cls, sugar: int) -> int:
        if isinstance(sugar, bool) or not isinstance(sugar, int):
            raise TypeError("sugar must be an integer")
        if not cls.MIN_SUGAR <= sugar <= cls.MAX_SUGAR:
            raise ValueError(
                f"sugar must be between {cls.MIN_SUGAR} and {cls.MAX_SUGAR}"
            )
        return sugar

    def _calculate_price(self) -> float:
        base_price = float(self.BASE_PRICES[self.base])
        size_multiplier = self.SIZE_MULTIPLIERS[self.size]
        milk_surcharge = self.MILK_SURCHARGES[self.milk]
        syrup_surcharge = len(self.syrups) * self.SYRUP_PRICE
        iced_surcharge = self.ICED_SURCHARGE if self.iced else 0.0

        total = base_price * size_multiplier + milk_surcharge + syrup_surcharge + iced_surcharge
        return round(total, 2)

    def _build_description(self) -> str:
        parts: list[str] = [f"{self.size} {self.base}"]

        if self.milk != "none":
            parts.append(f"with {self.milk} milk")
        if self.syrups:
            parts.append(f"+ {', '.join(self.syrups)}")
        if self.iced:
            parts.append("(iced)")
        if self.sugar > 0:
            parts.append(f"{self.sugar} tsp sugar")

        return " ".join(parts)

    def __str__(self) -> str:
        if self.description:
            return self.description
        return f"{self.size} {self.base} - {self.price:.2f}"


if __name__ == "__main__":
    order = CoffeeOrder(
        base="latte",
        size="large",
        milk="oat",
        syrups=("vanilla", "caramel"),
        sugar=2,
        iced=True,
    )

    assert isinstance(order.base, str)
    assert isinstance(order.size, str)
    assert isinstance(order.milk, str)
    assert isinstance(order.syrups, tuple)
    assert all(isinstance(item, str) for item in order.syrups)
    assert isinstance(order.sugar, int)
    assert isinstance(order.iced, bool)
    assert isinstance(order.price, float)
    assert isinstance(order.description, str)

    assert order.price > 0.0
    assert order.milk == "oat"
    assert order.syrups == ("vanilla", "caramel")
    assert order.sugar == 2
    assert order.iced is True

    print(order)
    print(f"Price: {order.price:.2f}")
