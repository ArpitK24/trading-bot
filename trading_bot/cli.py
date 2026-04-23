#!/usr/bin/env python3
"""
CLI for Binance Futures Testnet Trading Bot.
Provides command-line interface for placing orders.
"""
import sys
import argparse
import logging
import requests

from bot.client import BinanceClient
from bot.orders import OrderManager
from bot.validators import validate_order_params
from bot.logging_config import setup_logger


def parse_args() -> argparse.Namespace:
    """
    Parse command-line arguments.

    Returns:
        Parsed arguments namespace
    """
    parser = argparse.ArgumentParser(
        description="Binance Futures Testnet Trading Bot",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  Place a MARKET BUY order:
    python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001

  Place a LIMIT SELL order:
    python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 80000

  Verbose mode (debug logging):
    python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001 --verbose
        """
    )

    parser.add_argument(
        "--symbol",
        required=True,
        help="Trading pair symbol (e.g., BTCUSDT)"
    )

    parser.add_argument(
        "--side",
        required=True,
        choices=["BUY", "SELL", "buy", "sell"],
        help="Order side: BUY or SELL"
    )

    parser.add_argument(
        "--type",
        required=True,
        dest="order_type",
        choices=["MARKET", "LIMIT", "market", "limit"],
        help="Order type: MARKET or LIMIT"
    )

    parser.add_argument(
        "--quantity",
        required=True,
        type=float,
        help="Order quantity (positive float)"
    )

    parser.add_argument(
        "--price",
        type=float,
        help="Order price (required for LIMIT orders)"
    )

    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Enable verbose (DEBUG) console logging"
    )

    return parser.parse_args()


def configure_logging(verbose: bool = False) -> None:
    """
    Configure root logger based on verbosity level.

    Args:
        verbose: If True, set console handler to DEBUG level
    """
    # Get the root logger
    root_logger = logging.getLogger()

    # Remove existing handlers to reconfigure
    for handler in root_logger.handlers[:]:
        if isinstance(handler, logging.StreamHandler) and not isinstance(handler, logging.FileHandler):
            root_logger.removeHandler(handler)

    # Add new console handler with appropriate level
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.DEBUG if verbose else logging.INFO)

    # Set format
    formatter = logging.Formatter(
        fmt='[%(asctime)s] [%(levelname)s] [%(name)s] - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    console_handler.setFormatter(formatter)

    # Add to root logger
    root_logger.addHandler(console_handler)

    # Ensure minimum level is DEBUG if verbose
    if verbose:
        root_logger.setLevel(logging.DEBUG)


def main() -> int:
    """
    Main entry point for the CLI.

    Returns:
        Exit code (0 for success, 1 for failure)
    """
    try:
        # Parse arguments
        args = parse_args()

        # Configure logging based on verbosity
        configure_logging(verbose=args.verbose)

        # Create a logger for main CLI operations
        main_logger = setup_logger("cli")

        # Validate order parameters
        try:
            validated = validate_order_params(
                symbol=args.symbol,
                side=args.side,
                order_type=args.order_type,
                quantity=args.quantity,
                price=args.price
            )
        except ValueError as e:
            print(f"\n❌ Validation Error: {str(e)}")
            return 1

        # Initialize client and order manager
        try:
            client = BinanceClient()
        except ValueError as e:
            print(f"\n❌ Configuration Error: {str(e)}")
            return 1

        order_manager = OrderManager(client)

        # Prepare order parameters
        symbol = validated["symbol"]
        side = validated["side"]
        order_type = validated["order_type"]
        quantity = validated["quantity"]
        price = validated["price"]

        # Build params for summary display
        summary_params = {
            "symbol": symbol,
            "side": side,
            "type": order_type,
            "quantity": quantity
        }
        if order_type == "LIMIT":
            summary_params["price"] = price

        # Print order summary BEFORE placing
        print(OrderManager.format_order_summary(summary_params))
        print("\nPlacing order...\n")

        # Place the order based on type
        try:
            if order_type == "MARKET":
                response = order_manager.place_market_order(
                    symbol=symbol,
                    side=side,
                    quantity=quantity
                )
            else:  # LIMIT
                response = order_manager.place_limit_order(
                    symbol=symbol,
                    side=side,
                    quantity=quantity,
                    price=price
                )
        except requests.HTTPError as e:
            print(f"\n❌ Order failed: {str(e)}")
            return 1

        # Print order response AFTER placing
        print(OrderManager.format_order_response(response))

        # Print success message
        print("\n✅ Order placed successfully!")
        return 0

    except KeyboardInterrupt:
        print("\n\n⚠️ Operation cancelled by user")
        return 1

    except requests.RequestException as e:
        print(f"\n❌ Network error: {str(e)}")
        return 1

    except Exception as e:
        print(f"\n❌ Unexpected error: {str(e)}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
