# bot/client.py

import hashlib
import hmac
import logging
import time
from dataclasses import dataclass
from typing import Any, Dict, Optional
from urllib.parse import urlencode

import requests


class BinanceClientError(Exception):
    pass


class BinanceAPIError(BinanceClientError):
    pass


class BinanceRequestError(BinanceClientError):
    pass


@dataclass
class BinanceConfig:
    api_key: str
    api_secret: str
    base_url: str = "https://testnet.binancefuture.com"
    timeout: int = 15


class BinanceFuturesClient:
    def __init__(self, config: BinanceConfig, logger: Optional[logging.Logger] = None) -> None:
        self.config = config
        self.logger = logger or logging.getLogger("trading_bot")
        self.session = requests.Session()
        self.session.headers.update(
            {
                "X-MBX-APIKEY": self.config.api_key,
            }
        )

    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: float,
        price: Optional[float] = None,
        time_in_force: str = "GTC",
    ) -> Dict[str, Any]:
        params: Dict[str, Any] = {
            "symbol": symbol.upper(),
            "side": side.upper(),
            "type": order_type.upper(),
            "quantity": quantity,
        }

        if order_type.upper() == "LIMIT":
            if price is None:
                raise ValueError("price is required for LIMIT orders")
            params["price"] = price
            params["timeInForce"] = time_in_force

        return self._request("POST", "/fapi/v1/order", signed=True, params=params)

    def _request(
        self,
        method: str,
        path: str,
        *,
        signed: bool,
        params: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        url = f"{self.config.base_url.rstrip('/')}{path}"
        params = params or {}

        if signed:
            params = self._add_signature(params)

        self.logger.info(
            "Request sent | method=%s endpoint=%s params=%s",
            method.upper(),
            path,
            self._safe_log_params(params),
        )

        try:
            if method.upper() == "GET":
                response = self.session.get(url, params=params, timeout=self.config.timeout)
            elif method.upper() == "POST":
                response = self.session.post(url, params=params, timeout=self.config.timeout)
            else:
                raise ValueError(f"Unsupported HTTP method: {method}")

        except requests.RequestException as exc:
            self.logger.error("Network error | endpoint=%s error=%s", path, str(exc))
            raise BinanceRequestError(str(exc)) from exc

        preview = response.text[:500].replace("\n", " ")
        self.logger.info(
            "Response received | endpoint=%s status=%s body=%s",
            path,
            response.status_code,
            preview,
        )

        try:
            data = response.json()
        except ValueError as exc:
            self.logger.error("Invalid JSON response | endpoint=%s", path)
            raise BinanceAPIError(f"Non-JSON response from Binance: {response.text[:200]}") from exc

        if not response.ok:
            code = data.get("code", response.status_code)
            msg = data.get("msg", "Unknown Binance API error")
            self.logger.error("API error | code=%s msg=%s", code, msg)
            raise BinanceAPIError(f"Binance API error {code}: {msg}")

        return data

    def _add_signature(self, params: Dict[str, Any]) -> Dict[str, Any]:
        signed_params = dict(params)
        signed_params["timestamp"] = int(time.time() * 1000)

        query_string = urlencode(signed_params, doseq=True)
        signature = hmac.new(
            self.config.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()

        signed_params["signature"] = signature
        return signed_params

    @staticmethod
    def _safe_log_params(params: Dict[str, Any]) -> Dict[str, Any]:
        safe = dict(params)
        safe.pop("signature", None)
        return safe