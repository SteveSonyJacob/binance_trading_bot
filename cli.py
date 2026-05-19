# cli.py

import os

import typer
from dotenv import load_dotenv

from bot.client import BinanceConfig, BinanceFuturesClient, BinanceAPIError, BinanceRequestError
from bot.logging_config import setup_logger
from bot.orders import place_order, format_order_result, format_request_summary
from bot.validators import validate_order_input, ValidationError

app = typer.Typer(add_completion=False, help="Binance Futures Testnet Trading Bot")


@app.command()
def run(
    symbol: str = typer.Option(..., "--symbol", help="Trading symbol, e.g. BTCUSDT"),
    side: str = typer.Option(..., "--side", help="BUY or SELL"),
    order_type: str = typer.Option(..., "--type", help="MARKET or LIMIT"),
    quantity: float = typer.Option(..., "--quantity", help="Order quantity"),
    price: float = typer.Option(None, "--price", help="Required for LIMIT orders"),
) -> None:
    load_dotenv()
    logger = setup_logger()

    api_key = os.getenv("BINANCE_API_KEY", "").strip()
    api_secret = os.getenv("BINANCE_API_SECRET", "").strip()
    base_url = os.getenv("BINANCE_BASE_URL", "https://testnet.binancefuture.com").strip()

    if not api_key or not api_secret:
        typer.echo("Missing BINANCE_API_KEY or BINANCE_API_SECRET in .env")
        raise typer.Exit(code=1)

    try:
        order = validate_order_input(
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=quantity,
            price=price,
        )
    except ValidationError as exc:
        typer.echo(f"Validation error: {exc}")
        logger.error("Validation error | %s", exc)
        raise typer.Exit(code=1)

    client = BinanceFuturesClient(
        BinanceConfig(
            api_key=api_key,
            api_secret=api_secret,
            base_url=base_url,
        ),
        logger=logger,
    )

    try:
        typer.echo(format_request_summary(order))
        logger.info(
            "Placing order | symbol=%s side=%s type=%s qty=%s price=%s",
            order.symbol,
            order.side,
            order.order_type,
            order.quantity,
            order.price,
        )

        result = place_order(client, order)

        typer.echo("")
        typer.echo(format_order_result(result))

        logger.info(
            "Order success | orderId=%s status=%s executedQty=%s avgPrice=%s",
            result.order_id,
            result.status,
            result.executed_qty,
            result.avg_price,
        )

    except BinanceAPIError as exc:
        typer.echo(f"API error: {exc}")
        logger.error("API error | %s", exc)
        raise typer.Exit(code=1)

    except BinanceRequestError as exc:
        typer.echo(f"Network error: {exc}")
        logger.error("Network error | %s", exc)
        raise typer.Exit(code=1)

    except Exception as exc:
        typer.echo(f"Unexpected error: {exc}")
        logger.exception("Unexpected error")
        raise typer.Exit(code=1)


if __name__ == "__main__":
    app()