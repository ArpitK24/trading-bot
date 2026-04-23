"""
Validators for trading bot order parameters.
Ensures all order parameters meet Binance API requirements.
"""


def validate_order_params(symbol: str, side: str, order_type: str, quantity: float, price: float = None) -> dict:
    """
    Validate and normalize order parameters.

    Args:
        symbol: Trading pair symbol (e.g., BTCUSDT)
        side: Order side (BUY or SELL)
        order_type: Order type (MARKET or LIMIT)
        quantity: Order quantity (positive float)
        price: Order price (required for LIMIT orders, positive float)

    Returns:
        dict: Cleaned and normalized values

    Raises:
        ValueError: If any parameter fails validation
    """
    errors = []

    # Validate and normalize symbol
    if not symbol or not isinstance(symbol, str):
        errors.append("Symbol must be a non-empty string")
    else:
        symbol = symbol.strip().upper()
        if not symbol:
            errors.append("Symbol cannot be empty or whitespace only")

    # Validate and normalize side
    if not side or not isinstance(side, str):
        errors.append("Side must be a non-empty string")
    else:
        side = side.strip().upper()
        if side not in ("BUY", "SELL"):
            errors.append("Side must be 'BUY' or 'SELL' (case-insensitive)")

    # Validate and normalize order_type
    if not order_type or not isinstance(order_type, str):
        errors.append("Order type must be a non-empty string")
    else:
        order_type = order_type.strip().upper()
        if order_type not in ("MARKET", "LIMIT"):
            errors.append("Order type must be 'MARKET' or 'LIMIT' (case-insensitive)")

    # Validate quantity
    try:
        quantity = float(quantity)
        if quantity <= 0:
            errors.append("Quantity must be a positive number greater than 0")
    except (ValueError, TypeError):
        errors.append("Quantity must be a valid number")

    # Validate price for LIMIT orders
    validated_price = None
    if order_type == "LIMIT":
        if price is None:
            errors.append("Price is required for LIMIT orders")
        else:
            try:
                validated_price = float(price)
                if validated_price <= 0:
                    errors.append("Price must be a positive number greater than 0")
            except (ValueError, TypeError):
                errors.append("Price must be a valid number")
    elif order_type == "MARKET" and price is not None:
        # Price is optional for MARKET orders, but we still validate if provided
        try:
            validated_price = float(price)
            # Silently ignore price for market orders
        except (ValueError, TypeError):
            pass

    # Raise error if any validations failed
    if errors:
        raise ValueError("; ".join(errors))

    return {
        "symbol": symbol,
        "side": side,
        "order_type": order_type,
        "quantity": quantity,
        "price": validated_price
    }
