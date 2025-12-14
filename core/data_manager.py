"""
Data management functions for watchlist, portfolio, search history, and settings
"""

import json
import os
import csv
from datetime import datetime
from tkinter import filedialog
from .config import WATCHLIST_FILE, PORTFOLIO_FILE, SEARCH_HISTORY_FILE, SETTINGS_FILE
from .api import get_stock_price


# ==================== WATCHLIST FUNCTIONS ====================

def load_watchlist():
    """Load watchlist from JSON file"""
    try:
        if os.path.exists(WATCHLIST_FILE):
            with open(WATCHLIST_FILE, 'r') as f:
                return json.load(f)
        return []
    except:
        return []


def save_watchlist(watchlist):
    """Save watchlist to JSON file"""
    try:
        with open(WATCHLIST_FILE, 'w') as f:
            json.dump(watchlist, f, indent=2)
        return True
    except:
        return False


def add_to_watchlist(symbol, name):
    """Add stock to watchlist"""
    watchlist = load_watchlist()
    # Check if already exists
    for item in watchlist:
        if item['symbol'] == symbol:
            return False
    watchlist.append({'symbol': symbol, 'name': name, 'added': datetime.now().isoformat()})
    return save_watchlist(watchlist)


def remove_from_watchlist(symbol):
    """Remove stock from watchlist"""
    watchlist = load_watchlist()
    watchlist = [item for item in watchlist if item['symbol'] != symbol]
    return save_watchlist(watchlist)


def is_in_watchlist(symbol):
    """Check if stock is in watchlist"""
    watchlist = load_watchlist()
    return any(item['symbol'] == symbol for item in watchlist)


# ==================== PORTFOLIO FUNCTIONS ====================

def load_portfolio():
    """Load portfolio from JSON file"""
    try:
        if os.path.exists(PORTFOLIO_FILE):
            with open(PORTFOLIO_FILE, 'r') as f:
                return json.load(f)
        return []
    except:
        return []


def save_portfolio(portfolio):
    """Save portfolio to JSON file"""
    try:
        with open(PORTFOLIO_FILE, 'w') as f:
            json.dump(portfolio, f, indent=2)
        return True
    except:
        return False


def add_to_portfolio(symbol, name, quantity, purchase_price):
    """Add stock to portfolio"""
    portfolio = load_portfolio()
    portfolio.append({
        'symbol': symbol,
        'name': name,
        'quantity': quantity,
        'purchase_price': purchase_price,
        'added': datetime.now().isoformat()
    })
    return save_portfolio(portfolio)


def remove_from_portfolio(index):
    """Remove stock from portfolio by index"""
    portfolio = load_portfolio()
    if 0 <= index < len(portfolio):
        portfolio.pop(index)
        return save_portfolio(portfolio)
    return False


def calculate_portfolio_value():
    """Calculate total portfolio value"""
    portfolio = load_portfolio()

    if not portfolio:
        return {
            'total_value': 0.0,
            'total_cost': 0.0,
            'profit': 0.0,
            'profit_percent': 0.0
        }

    total_value = 0.0
    total_cost = 0.0

    for item in portfolio:
        try:
            price_data = get_stock_price(item['symbol'])
            if price_data and price_data.get('c'):
                current_price = float(price_data['c'])
                total_value += current_price * float(item['quantity'])
            else:
                # If can't get current price, use purchase price as fallback
                total_value += float(item['purchase_price']) * float(item['quantity'])

            total_cost += float(item['purchase_price']) * float(item['quantity'])
        except (ValueError, TypeError, KeyError) as e:
            print(f"Error calculating value for {item.get('symbol', 'unknown')}: {e}")
            continue

    profit = total_value - total_cost
    profit_percent = (profit / total_cost * 100) if total_cost > 0 else 0.0

    return {
        'total_value': total_value,
        'total_cost': total_cost,
        'profit': profit,
        'profit_percent': profit_percent
    }


# ==================== SEARCH HISTORY FUNCTIONS ====================

def load_search_history():
    """Load search history from JSON file"""
    try:
        if os.path.exists(SEARCH_HISTORY_FILE):
            with open(SEARCH_HISTORY_FILE, 'r') as f:
                return json.load(f)
        return []
    except:
        return []


def save_search_history(history):
    """Save search history to JSON file"""
    try:
        with open(SEARCH_HISTORY_FILE, 'w') as f:
            json.dump(history, f, indent=2)
        return True
    except:
        return False


def add_to_search_history(symbol, name):
    """Add stock to search history"""
    history = load_search_history()
    # Remove if already exists
    history = [item for item in history if item['symbol'] != symbol]
    # Add to beginning
    history.insert(0, {'symbol': symbol, 'name': name, 'timestamp': datetime.now().isoformat()})
    # Keep only last 10
    history = history[:10]
    return save_search_history(history)


# ==================== SETTINGS FUNCTIONS ====================

def load_settings():
    """Load app settings from JSON file"""
    try:
        if os.path.exists(SETTINGS_FILE):
            with open(SETTINGS_FILE, 'r') as f:
                return json.load(f)
        return {'theme': 'dark'}
    except:
        return {'theme': 'dark'}


def save_settings(settings):
    """Save app settings to JSON file"""
    try:
        with open(SETTINGS_FILE, 'w') as f:
            json.dump(settings, f, indent=2)
        return True
    except:
        return False


# ==================== CSV EXPORT FUNCTION ====================

def export_projection_to_csv(symbol, amount, days, projection):
    """Export projection data to CSV file"""
    try:
        filename = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
            initialfile=f"{symbol}_projection_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        )

        if not filename:
            return False

        # Format profit with +/- sign
        profit = projection['Profit']
        profit_str = f"+${profit:.2f}" if profit >= 0 else f"-${abs(profit):.2f}"

        with open(filename, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['STOCK INVESTMENT PROJECTION REPORT'])
            writer.writerow([])
            writer.writerow(['Report Generated', datetime.now().strftime('%Y-%m-%d %H:%M:%S')])
            writer.writerow([])
            writer.writerow(['INPUT PARAMETERS'])
            writer.writerow(['Stock Symbol', symbol])
            writer.writerow(['Investment Amount', f'{amount:.2f}'])
            writer.writerow(['Holding Period (days)', days])
            writer.writerow([])
            writer.writerow(['PROJECTION RESULTS'])
            writer.writerow(['Metric', 'Value'])
            writer.writerow(['Projected Value', f'{projection["Projected Value"]:.2f}'])
            writer.writerow(['Profit/Loss', f'{profit:.2f}'])
            writer.writerow(['Growth Rate', f'{projection["Growth Rate %"]:.2f}'])
            writer.writerow(['Risk Level', f'{projection["Risk %"]:.1f}'])
            writer.writerow(['Expected Daily Return', f'{projection["Expected Daily Return"]:.6f}'])
            writer.writerow([])
            writer.writerow(['Note: All monetary values are in USD'])
            writer.writerow(['Projection based on current market data and historical trends'])

        return True
    except Exception as e:
        print(f"Error exporting to CSV: {e}")
        return False
