"""Reference implementation of the validation conventions."""

from __future__ import annotations

import operator
import reprlib
from dataclasses import dataclass
from datetime import date, datetime
from math import isfinite
from numbers import Integral, Real
from typing import TYPE_CHECKING, Self, TypeVar

if TYPE_CHECKING:
    from example._typing import FloatLike, IntLike

T = TypeVar("T")


# --- Tier 1 -----------------------------------------------------------------

def require_instance(value: object, expected: type[T], *, name: str) -> T:
    if not isinstance(value, expected):
        raise TypeError(
            f"{name}: expected {expected.__name__}, got {type(value).__name__}"
        )
    return value


def require_int(value: object, *, name: str) -> int:
    if isinstance(value, bool):
        raise TypeError(f"{name}: expected int, got bool")
    return require_instance(value, int, name=name)


def require_date(value: object, *, name: str) -> date:
    if isinstance(value, datetime):
        raise TypeError(f"{name}: expected date, got datetime")
    return require_instance(value, date, name=name)


def validate_integral(value: object, *, name: str) -> None:
    if isinstance(value, bool) or not isinstance(value, Integral):
        raise TypeError(
            f"{name}: expected an integer, got {type(value).__name__}"
        )


def validate_real(value: object, *, name: str) -> None:
    if isinstance(value, bool) or not isinstance(value, Real):
        raise TypeError(
            f"{name}: expected a real number, got {type(value).__name__}"
        )


def normalize_int(value: IntLike, *, name: str) -> int:
    validate_integral(value, name=name)      # type domain first (C1, G2, A3)
    return operator.index(value)             # then convert to canonical int


def normalize_float(value: FloatLike, *, name: str) -> float:
    validate_real(value, name=name)          # type domain first (C1, G2, A3)
    try:
        return float(value)                  # then convert to canonical float
    except OverflowError as exc:             # G4
        raise ValueError(
            f"{name}: expected a finite number, got {reprlib.repr(value)}"
        ) from exc


def require_finite(value: float, *, name: str) -> float:
    if not isfinite(value):
        raise ValueError(
            f"{name}: expected a finite number, got {reprlib.repr(value)}"
        )
    return value


def require_positive(value: float, *, name: str) -> float:
    if not value > 0:  # written so that NaN fails (G3)
        raise ValueError(
            f"{name}: expected a positive number, got {reprlib.repr(value)}"
        )
    return value


# --- Tier 2 -----------------------------------------------------------------

def normalize_mass_ratio(value: FloatLike, *, name: str = "q") -> float:
    q = normalize_float(value, name=name)    # type domain, then convert (C1)
    require_finite(q, name=name)             # then value checks (C1, G3)
    return require_positive(q, name=name)


def parse_date(text: str, *, name: str = "date") -> date:
    require_instance(text, str, name=name)
    try:
        return date.fromisoformat(text)
    except ValueError as exc:                # E2
        raise ValueError(
            f"{name}: expected an ISO 8601 date, got {reprlib.repr(text)}"
        ) from exc


def coerce_date(value: date | str, *, name: str = "date") -> date:
    if isinstance(value, datetime):          # must precede the date branch
        return value.date()
    if isinstance(value, date):
        return value
    if isinstance(value, str):
        return parse_date(value, name=name)
    raise TypeError(                         # C2
        f"{name}: expected a date, datetime or ISO 8601 string, "
        f"got {type(value).__name__}"
    )


# --- Domain types -----------------------------------------------------------

@dataclass(frozen=True, slots=True)
class DateRange:
    start: date
    end: date

    def __post_init__(self) -> None:
        require_date(self.start, name="start")
        require_date(self.end, name="end")
        if not self.start <= self.end:
            raise ValueError(
                f"date range: start {reprlib.repr(self.start)} "
                f"is after end {reprlib.repr(self.end)}"
            )


@dataclass(frozen=True, slots=True)
class Port:
    number: int

    def __post_init__(self) -> None:
        require_int(self.number, name="port")
        if not 0 <= self.number <= 65535:
            raise ValueError(
                f"port: expected an integer in 0..65535, "
                f"got {reprlib.repr(self.number)}"
            )

    @classmethod
    def parse(cls, text: str) -> Self:
        require_instance(text, str, name="port")
        message = f"port: expected a decimal integer, got {reprlib.repr(text)}"
        if not (text.isascii() and text.isdigit()):  # int() also accepts "8_0", " +80 "
            raise ValueError(message)
        try:
            number = int(text)
        except ValueError as exc:  # more digits than int() converts by default
            raise ValueError(message) from exc
        return cls(number)


def is_valid_port(text: str) -> bool:        # D3, P2
    try:
        Port.parse(text)
    except ValueError:
        return False
    return True
