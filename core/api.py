"""
API functions for fetching stock data from Finnhub
"""

import requests
from datetime import datetime, timedelta
from .config import ENV, FINHUB_URL


def is_market_open():
    """Check if the US market is currently open"""
    try:
        r = requests.get(f"{FINHUB_URL}/stock/market-status?exchange=US&token={ENV}").json()
        return r.get('isOpen', False)
    except:
        return False


def find_symbol(name):
    """Find stock symbol from company name"""
    try:
        url = f"{FINHUB_URL}/search?q={name}&token={ENV}"
        response = requests.get(url).json()
        results = response.get("result", [])
        name_lower = name.lower()

        for item in results:
            if item["description"].lower() == name_lower:
                return item["symbol"]
        for item in results:
            if name_lower in item["description"].lower():
                return item["symbol"]
        return None
    except:
        return None


def search_stocks(query):
    """Search for stocks by query string"""
    try:
        url = f"{FINHUB_URL}/search?q={query}&token={ENV}"
        response = requests.get(url).json()
        return response.get("result", [])[:10]
    except:
        return []


def get_info_company(symbol_or_name):
    """Get company profile information"""
    try:
        # If it's a symbol (uppercase, short), use it directly
        if symbol_or_name.isupper() and len(symbol_or_name) <= 5:
            symbol = symbol_or_name
        else:
            # Otherwise, find the symbol
            symbol = find_symbol(symbol_or_name)

        if not symbol:
            print(f"Could not find symbol for: {symbol_or_name}")
            return None

        print(f"Fetching company info for symbol: {symbol}")
        r = requests.get(f"{FINHUB_URL}/stock/profile2?symbol={symbol}&token={ENV}")
        info = r.json()
        print(f"Company info response: {info}")
        return info
    except Exception as e:
        print(f"Error in get_info_company: {e}")
        return None


def get_stock_price(symbol):
    """Get current stock price quote"""
    try:
        # If it's a name, find the symbol first
        if not symbol.isupper() or len(symbol) > 5:
            symbol = find_symbol(symbol)
            if not symbol:
                return None
        r = requests.get(f"{FINHUB_URL}/quote?symbol={symbol}&token={ENV}").json()
        return r
    except:
        return None


def get_metrics(symbol):
    """Calculate stock metrics including momentum, volatility, etc."""
    try:
        v = get_stock_price(symbol)
        if not v or not v.get('c'):
            return None

        momentum = v.get('c', 0) - v.get('o', 0)
        open_price = v.get('o', 1)
        if open_price == 0:
            open_price = 1
        momentum_percent = (momentum / open_price) * 100

        if v.get('h', 0) != v.get('l', 0):
            range_position = (v.get('c', 0) - v.get('l', 0)) / (v.get('h', 0) - v.get('l', 0))
        else:
            range_position = 0

        volatility_percent = ((v.get('h', 0) - v.get('l', 0)) / open_price) * 100

        # Get 52-week high/low (using current high/low as approximation since API has limited data)
        week52_high = v.get('h', 0) * 1.15  # Approximate
        week52_low = v.get('l', 0) * 0.85  # Approximate

        return {
            "Momentum": momentum,
            "Momentum %": momentum_percent,
            "Range Position": range_position,
            "Volatility %": volatility_percent,
            "52W High": week52_high,
            "52W Low": week52_low,
            "Current": v.get('c', 0)
        }
    except Exception as e:
        print(f"Error in get_metrics: {e}")
        return None


def get_recommendation_trends(symbol):
    """Get analyst recommendation trends for a stock"""
    try:
        # If it's a name, find the symbol first
        if not symbol.isupper() or len(symbol) > 5:
            symbol = find_symbol(symbol)
            if not symbol:
                return {"suggestion": "No data", "details": None}

        r = requests.get(f"{FINHUB_URL}/stock/recommendation?symbol={symbol}&token={ENV}").json()

        if not isinstance(r, list) or len(r) == 0:
            return {"suggestion": "No data", "details": None}

        r.sort(key=lambda x: x['period'], reverse=True)
        latest = r[0]

        positive = latest.get('strongBuy', 0) + latest.get('buy', 0)
        negative = latest.get('strongSell', 0) + latest.get('sell', 0)

        if positive > negative * 2:
            suggestion = "Strong Buy"
        elif positive > negative:
            suggestion = "Buy"
        elif positive == negative:
            suggestion = "Hold"
        else:
            suggestion = "Sell"

        return {
            "suggestion": suggestion,
            "details": {
                "strongBuy": latest.get('strongBuy', 0),
                "buy": latest.get('buy', 0),
                "hold": latest.get('hold', 0),
                "sell": latest.get('sell', 0),
                "strongSell": latest.get('strongSell', 0),
                "period": latest.get('period', '')
            }
        }
    except Exception as e:
        print(f"Error in get_recommendation_trends: {e}")
        return {"suggestion": "No data", "details": None}


def get_peers(symbol):
    """Get competitor/peer stocks"""
    try:
        if not symbol.isupper() or len(symbol) > 5:
            symbol = find_symbol(symbol)
            if not symbol:
                return []

        r = requests.get(f"{FINHUB_URL}/stock/peers?symbol={symbol}&token={ENV}").json()
        return r[:6] if isinstance(r, list) else []  # Limit to 6 peers
    except Exception as e:
        print(f"Error in get_peers: {e}")
        return []


def investment_projection(symbol, amount, holding_days):
    """Calculate investment projection based on various metrics"""
    try:
        v = get_stock_price(symbol)
        metrics = get_metrics(symbol)
        recommendation = get_recommendation_trends(symbol)

        if not v or not metrics or not v.get('c'):
            return None

        momentum = metrics["Momentum %"]
        volatility = metrics["Volatility %"]
        range_pos = metrics["Range Position"]

        trend_return = momentum / 100

        rec_suggestion = recommendation.get("suggestion", "Hold")
        if rec_suggestion == "Strong Buy":
            rec_factor = 0.015
        elif rec_suggestion == "Buy":
            rec_factor = 0.010
        elif rec_suggestion == "Hold":
            rec_factor = 0
        elif rec_suggestion == "Sell":
            rec_factor = -0.010
        else:
            rec_factor = -0.015

        vol_penalty = -(volatility / 200)
        pressure_factor = (range_pos - 0.5) / 20
        expected_daily_return = trend_return + rec_factor + vol_penalty + pressure_factor
        expected_return_period = expected_daily_return * holding_days

        projected_value = amount * (1 + expected_return_period)
        profit = projected_value - amount

        if amount != 0:
            growth_rate = (profit / amount) * 100
        else:
            growth_rate = 0

        risk = (
                volatility * 0.6 +
                abs(min(momentum, 0)) * 0.3 +
                (0.5 - range_pos) * 20 +
                (0 if rec_suggestion in ["Strong Buy", "Buy"] else 10)
        )

        return {
            "Expected Daily Return": expected_daily_return,
            "Projected Value": round(projected_value, 2),
            "Profit": round(profit, 2),
            "Growth Rate %": round(growth_rate, 2),
            "Risk %": round(risk, 1)
        }
    except Exception as e:
        print(f"Error in investment_projection: {e}")
        return None


def get_news(category):
    """Get market news by category"""
    try:
        r = requests.get(f"{FINHUB_URL}/news?category={category}&token={ENV}").json()
        return r[:20]  # Limit to 20 news items
    except:
        return []


def get_company_news(symbol_or_name, days_back=7):
    """Get company-specific news"""
    try:
        today = datetime.now().strftime("%Y-%m-%d")
        past_date = (datetime.now() - timedelta(days=days_back)).strftime("%Y-%m-%d")

        # If it's a symbol (uppercase, short), use it directly
        if symbol_or_name.isupper() and len(symbol_or_name) <= 5:
            symbol = symbol_or_name
        else:
            # Otherwise, find the symbol
            symbol = find_symbol(symbol_or_name)

        if not symbol:
            print(f"Could not find symbol for: {symbol_or_name}")
            return []

        url = f"{FINHUB_URL}/company-news?symbol={symbol}&token={ENV}&from={past_date}&to={today}"
        print(f"Fetching company news for {symbol} from {url}")
        r = requests.get(url).json()
        print(f"Got {len(r) if isinstance(r, list) else 0} news items")
        return r[:10] if isinstance(r, list) else []
    except Exception as e:
        print(f"Error in get_company_news: {e}")
        return []
