# bot/orders.py

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, Optional

from bot.client import BinanceFuturesClient
from bot.validators import OrderInput


@dataclass
class OrderResult:
    """
    Clean, printable order result returned by the service layer.
    """
    symbol: str
    side: str
    order_type: str
    order_id: Optional[int]
    status: Optional[str]
    executed_qty: Optional[str]
    avg_price: Optional[str]
    raw_response: Dict[str, Any]


def build_order_payload(order: OrderInput) -> Dict[str, Any]:
    """
    Convert validated order input into the Binance Futures request payload.
    """
    payload: Dict[str, Any] = {
        "symbol": order.symbol,
        "side": order.side,
        "type": order.order_type,
        "quantity": order.quantity,
    }

    if order.order_type == "LIMIT":
        if order.price is None:
            raise ValueError("price is required for LIMIT orders")
        payload["price"] = order.price
        payload["timeInForce"] = "GTC"

    return payload


def place_order(
    client: BinanceFuturesClient,
    order: OrderInput,
) -> OrderResult:
    """
    Place an order using the Binance client and return a normalized result.
    """
    payload = build_order_payload(order)
    response = client.place_order(
        symbol=payload["symbol"],
        side=payload["side"],
        order_type=payload["type"],
        quantity=payload["quantity"],
        price=payload.get("price"),
        time_in_force=payload.get("timeInForce", "GTC"),
    )

    return normalize_order_response(order, response)


def normalize_order_response(
    order: OrderInput,
    response: Dict[str, Any],
) -> OrderResult:
    """
    Extract the most useful fields from Binance's response.
    Missing fields are kept as None so printing stays safe.
    """
    return OrderResult(
        symbol=order.symbol,
        side=order.side,
        order_type=order.order_type,
        order_id=response.get("orderId"),
        status=response.get("status"),
        executed_qty=response.get("executedQty"),
        avg_price=response.get("avgPrice"),
        raw_response=response,
    )


def format_order_result(result: OrderResult) -> str:
    """
    Create a human-readable summary for CLI output.
    """
    lines = [
        "Order placed successfully",
        f"Symbol       : {result.symbol}",
        f"Side         : {result.side}",
        f"Type         : {result.order_type}",
        f"Order ID     : {result.order_id if result.order_id is not None else 'N/A'}",
        f"Status       : {result.status or 'N/A'}",
        f"Executed Qty : {result.executed_qty or 'N/A'}",
        f"Avg Price    : {result.avg_price or 'N/A'}",
    ]
    return "\n".join(lines)


def format_request_summary(order: OrderInput) -> str:
    """
    Create a clean summary before sending the order.
    """
    lines = [
        "Placing order with these details:",
        f"Symbol : {order.symbol}",
        f"Side   : {order.side}",
        f"Type   : {order.order_type}",
        f"Qty    : {order.quantity}",
    ]

    if order.order_type == "LIMIT":
        lines.append(f"Price  : {order.price}")

    return "\n".join(lines)