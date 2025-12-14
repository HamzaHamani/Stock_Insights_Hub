# Stock Insights Hub

Stock Insights Hub is a comprehensive desktop application for real-time stock market analysis, providing AI-powered insights and investment analytics.

## Features

- **Real-time Market Data**: Get live stock prices and market status.
- **In-depth Stock Analysis**: Search for any stock and get detailed information, including:
    - Company profile
    - Live price updates
    - Analyst recommendations
    - Key market metrics (Momentum, Volatility, etc.)
    - Competitor/peer stocks
- **Investment Projections**: AI-powered projections to estimate potential returns and risks.
- **Market News**: Browse the latest financial news, filterable by category and time period.
- **Stock Comparison**: Compare up to 3 stocks side-by-side across various metrics.
- **Personalized Watchlist**: Keep track of your favorite stocks with live price updates.
- **Portfolio Management**: Track your investments, view total value, cost, and profit/loss.
- **Data Export**: Export investment projections to CSV for further analysis.
- **Customizable Theme**: Switch between dark and light modes.

## Project Structure

```
.
├── core/
│   ├── __init__.py
│   ├── api.py              # Functions for interacting with the Finnhub API
│   ├── config.py           # API keys and file paths
│   └── data_manager.py     # Functions for managing local data (watchlist, portfolio, etc.)
├── gui/
│   ├── __init__.py
│   └── main_window.py      # Main application window and UI components
├── main.py                 # Entry point of the application
├── search_history.json     # Stores recent stock searches
├── watchlist.json          # Stores user's watchlist
├── portfolio.json          # Stores user's portfolio
└── README.md
```

## How to Run

1.  **Install dependencies:**

    ```bash
    pip install customtkinter requests
    ```

2.  **Run the application:**

    ```bash
    python main.py
    ```

## API Configuration

The application uses the [Finnhub API](https://finnhub.io/) for stock data. The API key is located in `core/config.py`. You can replace the existing key with your own.
