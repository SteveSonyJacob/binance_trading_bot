from dataclasses import dataclass
from typing import Optional


class ValidationError(Exception):
    """Raised when user input is invalid."""
    pass


@dataclass
class OrderInput:
    symbol: str
    side: str
    order_type: str
    quantity: float
    price: Optional[float] = None


ALLOWED_SIDES = {"BUY", "SELL"}
ALLOWED_ORDER_TYPES = {"MARKET", "LIMIT"}


def validate_symbol(symbol: str) -> str:
    symbol = symbol.strip().upper()

    if not symbol:
        raise ValidationError("Symbol cannot be empty.")

    if not symbol.endswith("USDT"):
        raise ValidationError("Symbol must end with USDT, for example BTCUSDT.")

    if len(symbol) < 6:
        raise ValidationError("Symbol looks invalid.")

    return symbol


def validate_side(side: str) -> str:
    side = side.strip().upper()

    if side not in ALLOWED_SIDES:
        raise ValidationError("Side must be either BUY or SELL.")

    return side


def validate_order_type(order_type: str) -> str:
    order_type = order_type.strip().upper()

    if order_type not in ALLOWED_ORDER_TYPES:
        raise ValidationError("Order type must be either MARKET or LIMIT.")

    return order_type


def validate_quantity(quantity: float) -> float:
    try:
        quantity = float(quantity)
    except (TypeError, ValueError):
        raise ValidationError("Quantity must be a valid number.")

    if quantity <= 0:
        raise ValidationError("Quantity must be greater than 0.")

    return quantity


def validate_price(price: Optional[float], order_type: str) -> Optional[float]:
    order_type = order_type.strip().upper()

    if order_type == "LIMIT":
        if price is None:
            raise ValidationError("Price is required for LIMIT orders.")

        try:
            price = float(price)
        except (TypeError, ValueError):
            raise ValidationError("Price must be a valid number.")

        if price <= 0:
            raise ValidationError("Price must be greater than 0.")

        return price

    return None


def validate_order_input(
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: Optional[float] = None,
) -> OrderInput:
    symbol = validate_symbol(symbol)
    side = validate_side(side)
    order_type = validate_order_type(order_type)
    quantity = validate_quantity(quantity)
    price = validate_price(price, order_type)

    return OrderInput(
        symbol=symbol,
        side=side,
        order_type=order_type,
        quantity=quantity,
        price=price,
    )