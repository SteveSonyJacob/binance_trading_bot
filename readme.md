# Binance Futures Testnet Trading Bot

A simple Python CLI application for placing MARKET and LIMIT orders on the Binance USDT-M Futures Testnet.

This project was built as part of a Python Developer internship assignment.

---

# Features

- Place MARKET orders
- Place LIMIT orders
- Supports BUY and SELL sides
- CLI-based order execution using Typer
- Input validation
- Structured project architecture
- API request/response logging
- Error handling for:
  - validation errors
  - Binance API errors
  - network failures

---

# Project Structure

```text
project/
├── bot/
│   ├── __init__.py
│   ├── client.py
│   ├── logging_config.py
│   ├── orders.py
│   └── validators.py
│
├── logs/
│   └── trading_bot.log
│
├── cli.py
├── README.md
├── requirements.txt
├── .gitignore
└── .env
```

---

# Requirements

- Python 3.9+
- Binance Futures Testnet account
- Binance Testnet API key and secret

---

# Installation

## 1. Clone the repository

```bash
git clone <your-repository-url>
cd <repository-name>
```

## 2. Create a virtual environment (optional but recommended)

### Windows

```bash
python -m venv venv
venv\Scripts\activate
```

### Linux / macOS

```bash
python3 -m venv venv
source venv/bin/activate
```

## 3. Install dependencies

```bash
pip install -r requirements.txt
```

---

# Binance Futures Testnet Setup

1. Create a Binance Futures Testnet account
2. Generate API credentials
3. Create a `.env` file in the project root

Example:

```env
BINANCE_API_KEY=your_api_key
BINANCE_API_SECRET=your_api_secret
BINANCE_BASE_URL=https://testnet.binancefuture.com
```

---

# Running the Application

## MARKET Order

```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

## LIMIT Order

```bash
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 70000
```

---

# Example Output

```text
Placing order with these details:
Symbol : BTCUSDT
Side   : BUY
Type   : MARKET
Qty    : 0.001

Order placed successfully
Symbol       : BTCUSDT
Side         : BUY
Type         : MARKET
Order ID     : 123456789
Status       : NEW
Executed Qty : 0.001
Avg Price    : 0.00000000
```

---

# Logging

Logs are automatically stored in:

```text
logs/trading_bot.log
```

Example log entries:

```text
2026-05-19 11:10:02 | INFO  | Placing order | symbol=BTCUSDT side=BUY type=MARKET qty=0.001 price=None
2026-05-19 11:10:03 | INFO  | Request sent | method=POST endpoint=/fapi/v1/order
2026-05-19 11:10:03 | INFO  | Response received | endpoint=/fapi/v1/order status=200
2026-05-19 11:10:03 | INFO  | Order success | orderId=123456789 status=NEW
```

---

# Validation Rules

The application validates:

- symbol
- side
- order type
- quantity
- price for LIMIT orders

## Allowed Side Values

- BUY
- SELL

## Allowed Order Types

- MARKET
- LIMIT

---

# Error Handling

The application handles:

- invalid CLI input
- missing LIMIT price
- Binance API errors
- invalid symbols
- network/request failures
- malformed API responses

---

# Technologies Used

- Python 3
- Typer
- Requests
- python-dotenv

---

# Assumptions

- Only Binance USDT-M Futures Testnet is supported
- Only MARKET and LIMIT orders are implemented
- Authentication uses Binance HMAC SHA256 signing
- This application is intended for testnet usage only

---

# Future Improvements

Possible enhancements:

- STOP / STOP-LIMIT orders
- account balance command
- cancel order support
- WebSocket price streaming
- improved CLI UX
- Docker support

---

# Author

Steve Sony Jacob
