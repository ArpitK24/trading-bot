"""
Binance Futures API client for trading operations.
Handles authentication, request signing, and API communication.
"""
import hashlib
import hmac
import time
import requests
from typing import Optional
from dotenv import load_dotenv

from bot.logging_config import setup_logger


class BinanceClient:
    """
    Client for interacting with Binance Futures Testnet API.
    Handles authentication, request signing, and HTTP operations.
    """

    def __init__(self):
        """Initialize the Binance client with credentials from environment."""
        # Load environment variables from .env file
        load_dotenv()

        # Load credentials
        self.api_key = _get_env("BINANCE_API_KEY")
        self.api_secret = _get_env("BINANCE_API_SECRET")
        self.base_url = _get_env("BASE_URL", default="https://testnet.binancefuture.com")

        # Validate required credentials
        if not self.api_key or not self.api_secret:
            raise ValueError(
                "Missing required environment variables: "
                "BINANCE_API_KEY and BINANCE_API_SECRET must be set"
            )

        # Initialize logger
        self.logger = setup_logger("client")

        # Session for connection pooling
        self.session = requests.Session()

    def _sign_request(self, params: dict) -> dict:
        """
        Sign a request using HMAC SHA256.

        Args:
            params: Dictionary of parameters to sign

        Returns:
            Dictionary with signature appended
        """
        # Add timestamp to params
        params["timestamp"] = int(time.time() * 1000)

        # Create query string for signing
        query_string = "&".join([f"{k}={v}" for k, v in sorted(params.items())])

        # Generate HMAC SHA256 signature
        signature = hmac.new(
            self.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256
        ).hexdigest()

        # Append signature to params
        params["signature"] = signature

        return params

    def _get_headers(self) -> dict:
        """
        Get HTTP headers for API requests.

        Returns:
            Dictionary of HTTP headers
        """
        return {
            "X-MBX-APIKEY": self.api_key,
            "Content-Type": "application/x-www-form-urlencoded"
        }

    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: float,
        price: Optional[float] = None
    ) -> dict:
        """
        Place a futures order on Binance.

        Args:
            symbol: Trading pair (e.g., BTCUSDT)
            side: Order side (BUY or SELL)
            order_type: Order type (MARKET or LIMIT)
            quantity: Order quantity
            price: Order price (required for LIMIT orders)

        Returns:
            dict: API response containing order details

        Raises:
            requests.HTTPError: If API returns an error
            requests.RequestException: If network request fails
        """
        # Build request parameters
        params = {
            "symbol": symbol,
            "side": side,
            "type": order_type,
            "quantity": _format_quantity(quantity)
        }

        # Add timeInForce for LIMIT orders
        if order_type == "LIMIT":
            params["timeInForce"] = "GTC"
            params["price"] = _format_price(price)

        # Log the request parameters
        self.logger.debug(f"Placing order with params: {params}")

        # Sign the request
        signed_params = self._sign_request(params)

        # Log the signed parameters (excluding signature for security)
        loggable_params = {k: v if k != "signature" else "***" for k, v in signed_params.items()}
        self.logger.debug(f"Signed request params: {loggable_params}")

        # Make the API request
        url = f"{self.base_url}/fapi/v1/order"

        try:
            response = self.session.post(
                url,
                data=signed_params,
                headers=self._get_headers(),
                timeout=30
            )

            # Log the raw response
            self.logger.debug(f"Raw API response: {response.text}")

            # Check for HTTP errors
            if not response.ok:
                error_msg = f"HTTP {response.status_code}: {response.text}"
                self.logger.error(f"API error response: {error_msg}")
                raise requests.HTTPError(
                    error_msg,
                    response=response
                )

            # Parse and return JSON response
            return response.json()

        except requests.RequestException as e:
            self.logger.error(f"Network error during order placement: {str(e)}")
            raise

    def get_account_info(self) -> dict:
        """
        Get account information from Binance.

        Returns:
            dict: Account information including balances and positions
        """
        # Create signed params
        params = {}
        signed_params = self._sign_request(params)

        # Make the API request
        url = f"{self.base_url}/fapi/v2/account"

        try:
            response = self.session.get(
                url,
                params=signed_params,
                headers=self._get_headers(),
                timeout=30
            )

            # Log the raw response
            self.logger.debug(f"Account info response: {response.text}")

            # Check for HTTP errors
            if not response.ok:
                error_msg = f"HTTP {response.status_code}: {response.text}"
                self.logger.error(f"API error: {error_msg}")
                raise requests.HTTPError(
                    error_msg,
                    response=response
                )

            return response.json()

        except requests.RequestException as e:
            self.logger.error(f"Network error fetching account info: {str(e)}")
            raise


def _get_env(key: str, default: Optional[str] = None) -> Optional[str]:
    """Get environment variable value."""
    import os
    return os.environ.get(key, default)


def _format_quantity(quantity: float) -> str:
    """
    Format quantity to avoid scientific notation.

    Args:
        quantity: Quantity value

    Returns:
        Formatted string representation
    """
    # Use repr for full precision, strip trailing zeros
    formatted = f"{quantity:.8f}".rstrip('0').rstrip('.')
    return formatted


def _format_price(price: float) -> str:
    """
    Format price to avoid scientific notation.

    Args:
        price: Price value

    Returns:
        Formatted string representation
    """
    # Format with appropriate precision
    formatted = f"{price:.8f}".rstrip('0').rstrip('.')
    return formatted
