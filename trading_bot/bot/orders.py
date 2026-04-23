"""
Order management for the trading bot.
Provides high-level order operations and formatting utilities.
"""
from typing import Optional
from bot.client import BinanceClient
from bot.logging_config import setup_logger


class OrderManager:
    """
    Manages order operations for the trading bot.
    Provides high-level interface for placing and formatting orders.
    """

    def __init__(self, client: BinanceClient):
        """
        Initialize the order manager.

        Args:
            client: BinanceClient instance for API communication
        """
        self.client = client
        self.logger = setup_logger("orders")

    def place_market_order(self, symbol: str, side: str, quantity: float) -> dict:
        """
        Place a market order.

        Args:
            symbol: Trading pair (e.g., BTCUSDT)
            side: Order side (BUY or SELL)
            quantity: Order quantity

        Returns:
            dict: API response containing order details
        """
        # Log order request summary
        params = {
            "symbol": symbol,
            "side": side,
            "type": "MARKET",
            "quantity": quantity
        }
        self.logger.info(self.format_order_summary(params))

        # Place the order
        self.logger.info("Placing market order...")
        response = self.client.place_order(
            symbol=symbol,
            side=side,
            order_type="MARKET",
            quantity=quantity
        )

        # Log order response
        self.logger.info(self.format_order_response(response))

        return response

    def place_limit_order(
        self,
        symbol: str,
        side: str,
        quantity: float,
        price: float
    ) -> dict:
        """
        Place a limit order.

        Args:
            symbol: Trading pair (e.g., BTCUSDT)
            side: Order side (BUY or SELL)
            quantity: Order quantity
            price: Limit price

        Returns:
            dict: API response containing order details
        """
        # Log order request summary
        params = {
            "symbol": symbol,
            "side": side,
            "type": "LIMIT",
            "quantity": quantity,
            "price": price
        }
        self.logger.info(self.format_order_summary(params))

        # Place the order
        self.logger.info("Placing limit order...")
        response = self.client.place_order(
            symbol=symbol,
            side=side,
            order_type="LIMIT",
            quantity=quantity,
            price=price
        )

        # Log order response
        self.logger.info(self.format_order_response(response))

        return response

    @staticmethod
    def format_order_summary(params: dict) -> str:
        """
        Format order parameters into a human-readable summary.

        Args:
            params: Dictionary containing order parameters

        Returns:
            Formatted string representation of the order
        """
        symbol = params.get("symbol", "N/A")
        side = params.get("side", "N/A")
        order_type = params.get("type", "N/A")
        quantity = params.get("quantity", "N/A")
        price = params.get("price")

        # Format price display
        if price is not None:
            price_display = f"{price:.2f}"
        else:
            price_display = "N/A (MARKET)"

        # Format quantity display
        quantity_display = f"{float(quantity):.8f}".rstrip('0').rstrip('.')

        summary = f"""
═══════════════════════════════════════════════════════════════════════════════
                              ORDER REQUEST SUMMARY
═══════════════════════════════════════════════════════════════════════════════
  Symbol    : {symbol}
  Side      : {side}
  Type      : {order_type}
  Quantity  : {quantity_display}
  Price     : {price_display}
═══════════════════════════════════════════════════════════════════════════════"""
        return summary.strip()

    @staticmethod
    def format_order_response(response: dict) -> str:
        """
        Format API order response into a human-readable summary.

        Args:
            response: API response dictionary

        Returns:
            Formatted string representation of the order response
        """
        order_id = response.get("orderId", "N/A")
        symbol = response.get("symbol", "N/A")
        status = response.get("status", "N/A")
        side = response.get("side", "N/A")
        order_type = response.get("type", "N/A")
        executed_qty = response.get("executedQty", "N/A")
        avg_price = response.get("avgPrice", "N/A")
        client_order_id = response.get("clientOrderId", "N/A")

        # Format average price
        if avg_price and avg_price != "N/A":
            try:
                avg_price = f"{float(avg_price):.2f}"
            except (ValueError, TypeError):
                pass

        # Format executed quantity
        executed_display = f"{float(executed_qty):.8f}".rstrip('0').rstrip('.') if executed_qty != "N/A" else executed_qty

        response_str = f"""
═══════════════════════════════════════════════════════════════════════════════
                                ORDER RESPONSE
═══════════════════════════════════════════════════════════════════════════════
  Order ID       : {order_id}
  Symbol         : {symbol}
  Status         : {status}
  Side           : {side}
  Type           : {order_type}
  Executed Qty   : {executed_display}
  Average Price  : {avg_price}
  Client Order ID: {client_order_id}
═══════════════════════════════════════════════════════════════════════════════"""
        return response_str.strip()
