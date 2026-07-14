"""Currency exchange tool."""

_RATES = {
    "USD": 7.25,
    "EUR": 7.85,
    "JPY": 0.048,
    "KRW": 0.0054,
    "THB": 0.20,
    "GBP": 9.20,
    "HKD": 0.93,
    "TWD": 0.23,
}


def convert_currency(amount: float, from_currency: str, to_currency: str = "CNY") -> dict:
    """货币换算."""
    from_currency = from_currency.upper()
    to_currency = to_currency.upper()

    if from_currency == to_currency:
        return {"amount": amount, "from": from_currency, "to": to_currency, "result": amount}

    # Convert to CNY first, then to target
    cny_amount = amount
    if from_currency != "CNY":
        rate = _RATES.get(from_currency)
        if not rate:
            return {"error": f"Unsupported currency: {from_currency}"}
        cny_amount = amount * rate

    if to_currency == "CNY":
        result = cny_amount
    else:
        rate = _RATES.get(to_currency)
        if not rate:
            return {"error": f"Unsupported currency: {to_currency}"}
        result = cny_amount / rate

    return {
        "amount": amount,
        "from": from_currency,
        "to": to_currency,
        "result": round(result, 2),
    }
