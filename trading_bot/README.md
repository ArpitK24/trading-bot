# Binance Futures Testnet Trading Bot

A production-quality Python CLI application for trading on Binance Futures Testnet (USDT-M). This bot allows you to place market and limit orders through a command-line interface with comprehensive logging and validation.

## Overview

This trading bot provides a simple, secure, and well-documented interface for executing futures trades on Binance's Testnet. It's designed for educational purposes, testing trading strategies, and API exploration without risking real capital.

### Key Features

- **Market Orders**: Place instant buy/sell orders at current market price
- **Limit Orders**: Place orders with specific price targets (GTC time-in-force)
- **Input Validation**: Comprehensive parameter validation with clear error messages
- **Detailed Logging**: Full audit trail of all API requests and responses
- **HMAC Authentication**: Secure request signing using SHA256
- **Production Quality**: Type hints, comprehensive error handling, modular architecture

## Setup

### 1. Clone the repository

```bash
git clone <repo-url>
cd trading_bot
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure environment

```bash
cp .env.example .env
```

Then edit the `.env` file and add your Binance Futures Testnet API keys:

```
BINANCE_API_KEY=your_testnet_api_key_here
BINANCE_API_SECRET=your_testnet_api_secret_here
BASE_URL=https://testnet.binancefuture.com
```

### 4. Get your Testnet API keys

1. Go to [Binance Futures Testnet](https://testnet.binancefuture.com)
2. Create an account or log in
3. Navigate to API Management
4. Create a new API key with trading permissions
5. Copy the API Key and Secret Key to your `.env` file

## How to Run

### Place a MARKET BUY order

```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

### Place a MARKET SELL order

```bash
python cli.py --symbol BTCUSDT --side SELL --type MARKET --quantity 0.001
```

### Place a LIMIT BUY order

```bash
python cli.py --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.001 --price 80000
```

### Place a LIMIT SELL order

```bash
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 85000
```

### Verbose mode (debug logging)

```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001 --verbose
```

Verbose mode enables DEBUG-level console logging, showing all API request parameters and responses.

## Command-Line Arguments

| Argument | Required | Description |
|----------|----------|-------------|
| `--symbol` | Yes | Trading pair symbol (e.g., BTCUSDT, ETHUSDT) |
| `--side` | Yes | Order side: BUY or SELL |
| `--type` | Yes | Order type: MARKET or LIMIT |
| `--quantity` | Yes | Order quantity (positive float) |
| `--price` | Conditional | Required for LIMIT orders |
| `--verbose` | No | Enable DEBUG console logging |

## Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py          # Package initialization
│   ├── client.py            # Binance API client
│   ├── orders.py            # Order management
│   ├── validators.py        # Input validation
│   └── logging_config.py    # Logging configuration
├── logs/                    # Log files directory
│   └── trading_bot.log      # Application logs
├── cli.py                   # CLI entry point
├── .env.example             # Environment template
├── requirements.txt         # Python dependencies
└── README.md               # This file
```

## Logging

All logs are saved to `logs/trading_bot.log`. The application uses two logging handlers:

### Console Handler (INFO level by default)
- Shows order summaries and important status messages
- Useful for monitoring order execution

### File Handler (DEBUG level)
- Records all API requests and responses
- Full request parameters (with signature masked)
- Raw API response bodies
- Rotates when file exceeds 5MB (keeps 3 backup files)

### Viewing Logs

```bash
# View the latest logs
cat logs/trading_bot.log

# Follow logs in real-time
tail -f logs/trading_bot.log
```

## Architecture

### BinanceClient (`bot/client.py`)
- Handles all HTTP communication with Binance API
- Manages API key authentication
- Signs requests using HMAC SHA256
- Provides `place_order()` and `get_account_info()` methods

### OrderManager (`bot/orders.py`)
- High-level order operations
- Formats order summaries and responses for display
- Provides `place_market_order()` and `place_limit_order()` methods

### Validators (`bot/validators.py`)
- Validates all order parameters
- Normalizes inputs (uppercase, type conversion)
- Provides clear error messages for invalid inputs

### Logging Configuration (`bot/logging_config.py`)
- Centralized logger setup
- Automatic log directory creation
- Rotating file handler (5MB max, 3 backups)

## API Endpoints Used

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/fapi/v1/order` | POST | Place a futures order |
| `/fapi/v2/account` | GET | Get account information |

## Security Notes

- API keys are loaded from environment variables (never hardcoded)
- Request signatures are generated using HMAC SHA256
- Sensitive data (signatures) are masked in logs
- Use Testnet only - this bot is not intended for production trading

## Assumptions

- **USDT-M Futures Only**: This bot is designed for USDT-Margined futures, not COIN-M futures
- **Testnet Only**: All operations use the Binance Testnet, not the mainnet
- **Quantity Precision**: The bot formats quantities to avoid scientific notation. Always verify your symbol's minimum quantity requirements on Binance
- **Time-in-Force**: LIMIT orders use GTC (Good Till Cancelled) by default
- **Python Version**: Requires Python 3.10 or later

## Troubleshooting

### "Missing required environment variables" error
- Ensure you've created the `.env` file from `.env.example`
- Verify both `BINANCE_API_KEY` and `BINANCE_API_SECRET` are set

### "Price is required for LIMIT orders" error
- Add the `--price` argument when using `--type LIMIT`

### "Quantity must be a positive number" error
- Ensure `--quantity` is a valid positive number (e.g., 0.001)

### API errors (HTTP 4xx/5xx)
- Verify your API keys are valid and have trading permissions
- Check that your testnet account has sufficient testnet balance
- Ensure the symbol (trading pair) is valid on Binance Testnet

## License

This project is provided for educational purposes and hiring task demonstration.

## Disclaimer

This software is for educational and testing purposes only. Do not use it with real funds on the production Binance exchange. Always test thoroughly on Testnet before any real trading activity.
