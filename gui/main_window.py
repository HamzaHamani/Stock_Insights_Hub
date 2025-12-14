import customtkinter as ctk
import threading
from tkinter import messagebox
from datetime import datetime, timedelta
from core.api import (
    is_market_open,
    find_symbol,
    search_stocks,
    get_info_company,
    get_stock_price,
    get_metrics,
    get_recommendation_trends,
    get_peers,
    investment_projection,
    get_news,
    get_company_news,
)
from core.data_manager import (
    load_watchlist,
    save_watchlist,
    add_to_watchlist,
    remove_from_watchlist,
    is_in_watchlist,
    load_portfolio,
    save_portfolio,
    add_to_portfolio,
    remove_from_portfolio,
    calculate_portfolio_value,
    load_search_history,
    add_to_search_history,
    load_settings,
    save_settings,
    export_projection_to_csv,
)


class StockInsightsApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        # Load settings
        self.settings = load_settings()
        self.current_theme = self.settings.get('theme', 'dark')

        # Configure window
        self.title("Stock Insights Hub")
        self.geometry("1400x900")
        ctk.set_appearance_mode(self.current_theme)
        ctk.set_default_color_theme("blue")

        # Variables
        self.current_stock_symbol = None
        self.ws_thread = None
        self.ws = None
        self.market_status_label = None

        # Update market status
        self.update_market_status()

        # Show welcome screen
        self.show_welcome_screen()

    def update_market_status(self):
        """Update market status indicator"""
        if self.market_status_label:
            self.market_status_label.destroy()

        status = is_market_open()
        status_text = "● Market Open" if status else "● Market Closed"
        status_color = "#00FF00" if status else "#FF4444"

        self.market_status_label = ctk.CTkLabel(
            self,
            text=status_text,
            font=("Arial", 13, "bold"),
            text_color=status_color,
            fg_color="#1A1A1A",
            corner_radius=8,
            padx=15,
            pady=8
        )
        self.market_status_label.place(relx=0.98, rely=0.98, anchor="se")

        # Add pulsing animation if market is open
        if status:
            self.animate_market_status()

        # Update every 60 seconds
        self.after(60000, self.update_market_status)

    def animate_market_status(self):
        """Animate market status indicator with pulsing effect"""
        if not self.market_status_label or not is_market_open():
            return

        current_color = self.market_status_label.cget("text_color")

        # Pulse between bright green and dimmer green
        if current_color == "#00FF00":
            new_color = "#00AA00"
        else:
            new_color = "#00FF00"

        try:
            self.market_status_label.configure(text_color=new_color)
            # Continue animation every 1 second
            self.after(1000, self.animate_market_status)
        except:
            pass

    def clear_window(self):
        """Clear all widgets from window"""
        for widget in self.winfo_children():
            if widget != self.market_status_label:
                widget.destroy()

    def show_welcome_screen(self):
        """Display welcome screen with options"""
        self.clear_window()

        # Main container with gradient effect
        container = ctk.CTkFrame(self, fg_color="transparent")
        container.pack(expand=True, fill="both", padx=50, pady=50)

        # Title with modern styling
        title = ctk.CTkLabel(
            container,
            text="Stock Insights Hub",
            font=("Arial", 56, "bold"),
            text_color="#4A9EAF"
        )
        title.pack(pady=(20, 10))

        subtitle = ctk.CTkLabel(
            container,
            text="Real-time market data • AI-powered insights • Investment analytics",
            font=("Arial", 16),
            text_color="#888888"
        )
        subtitle.pack(pady=(0, 70))

        # Options frame with modern cards
        options_frame = ctk.CTkFrame(container, fg_color="transparent")
        options_frame.pack(pady=30)

        # Market News Button with hover effect
        news_btn = ctk.CTkButton(
            options_frame,
            text="📰\n\nMarket News\n\nBrowse latest financial updates",
            font=("Arial", 18, "bold"),
            width=400,
            height=130,
            command=self.show_market_news,
            corner_radius=20,
            fg_color="#1E3A5F",
            hover_color="#2A5080"
        )
        news_btn.grid(row=0, column=0, padx=25, pady=15)

        # Stock Search Button
        search_btn = ctk.CTkButton(
            options_frame,
            text="🔍\n\nSearch Stocks\n\nAnalyze any stock in detail",
            font=("Arial", 18, "bold"),
            width=400,
            height=130,
            command=self.show_stock_search,
            corner_radius=20,
            fg_color="#1E5F3A",
            hover_color="#2A8050"
        )
        search_btn.grid(row=0, column=1, padx=25, pady=15)

        # Compare Stocks Button
        compare_btn = ctk.CTkButton(
            options_frame,
            text="⚖️\n\nCompare Stocks\n\nSide-by-side comparison",
            font=("Arial", 18, "bold"),
            width=400,
            height=130,
            command=self.show_stock_comparison,
            corner_radius=20,
            fg_color="#5F1E3A",
            hover_color="#802A50"
        )
        compare_btn.grid(row=1, column=0, padx=25, pady=15)

        # Watchlist Button
        watchlist_btn = ctk.CTkButton(
            options_frame,
            text="⭐\n\nMy Watchlist\n\nTrack favorite stocks",
            font=("Arial", 18, "bold"),
            width=400,
            height=130,
            command=self.show_watchlist,
            corner_radius=20,
            fg_color="#5F3A1E",
            hover_color="#805028"
        )
        watchlist_btn.grid(row=1, column=1, padx=25, pady=15)

        # Portfolio Button
        portfolio_btn = ctk.CTkButton(
            options_frame,
            text="💼\n\nPortfolio\n\nTrack your investments",
            font=("Arial", 18, "bold"),
            width=400,
            height=130,
            command=self.show_portfolio,
            corner_radius=20,
            fg_color="#3A1E5F",
            hover_color="#5028A0"
        )
        portfolio_btn.grid(row=2, column=0, padx=25, pady=15)

        # Theme Toggle Button
        theme_icon = "🌙" if self.current_theme == "dark" else "☀️"
        theme_text = f"{theme_icon}\n\nTheme Toggle\n\nSwitch to {'Light' if self.current_theme == 'dark' else 'Dark'} Mode"
        theme_btn = ctk.CTkButton(
            options_frame,
            text=theme_text,
            font=("Arial", 18, "bold"),
            width=400,
            height=130,
            command=self.toggle_theme,
            corner_radius=20,
            fg_color="#3A3A3A",
            hover_color="#505050"
        )
        theme_btn.grid(row=2, column=1, padx=25, pady=15)

        # Features info with icons
        features_frame = ctk.CTkFrame(container, fg_color="transparent")
        features_frame.pack(pady=(50, 0))

        features = [
            ("💹", "Live Prices"),
            ("📊", "Market Metrics"),
            ("💰", "Projections"),
            ("📈", "Analysis")
        ]

        for i, (icon, text) in enumerate(features):
            feature_box = ctk.CTkFrame(features_frame, fg_color="#1A1A1A", corner_radius=10)
            feature_box.grid(row=0, column=i, padx=15, pady=10)
            ctk.CTkLabel(feature_box, text=icon, font=("Arial", 24)).pack(pady=(10, 5))
            ctk.CTkLabel(feature_box, text=text, font=("Arial", 12), text_color="#888888").pack(pady=(0, 10), padx=20)

    def show_market_news(self):
        """Display market news"""
        self.clear_window()

        # Modern Header
        header = ctk.CTkFrame(self, height=90, fg_color="#1A1A1A")
        header.pack(fill="x", padx=0, pady=0)

        back_btn = ctk.CTkButton(
            header,
            text="← Back",
            width=120,
            height=40,
            command=self.show_welcome_screen,
            corner_radius=10,
            fg_color="#2A2A2A",
            hover_color="#3A3A3A"
        )
        back_btn.pack(side="left", padx=20, pady=25)

        title = ctk.CTkLabel(
            header,
            text="📰 Market News",
            font=("Arial", 32, "bold"),
            text_color="#4A9EAF"
        )
        title.pack(side="left", padx=20, pady=25)

        # Filter frame with modern styling
        filter_frame = ctk.CTkFrame(self, fg_color="#1A1A1A")
        filter_frame.pack(fill="x", padx=20, pady=15)

        ctk.CTkLabel(filter_frame, text="Category:", font=("Arial", 14, "bold")).pack(side="left", padx=(15, 10))

        category_var = ctk.StringVar(value="general")
        categories = ["general", "forex", "crypto", "merger"]

        category_menu = ctk.CTkOptionMenu(
            filter_frame,
            variable=category_var,
            values=categories,
            width=150,
            height=35,
            corner_radius=8,
            fg_color="#2A2A2A",
            button_color="#4A9EAF",
            button_hover_color="#3D8595",
            command=lambda x: self.load_news(category_var.get(), news_container)
        )
        category_menu.pack(side="left", padx=10)

        # Time filter frame
        time_filter_frame = ctk.CTkFrame(self, fg_color="#1A1A1A")
        time_filter_frame.pack(fill="x", padx=20, pady=(0, 15))

        ctk.CTkLabel(time_filter_frame, text="Time Period:", font=("Arial", 14, "bold")).pack(side="left",
                                                                                              padx=(15, 10))

        # Store filter button references
        self.market_news_time_buttons = {}
        self.current_market_news_days = 7

        # News container with scrollbar
        news_container = ctk.CTkScrollableFrame(self, fg_color="#0A0A0A")
        news_container.pack(expand=True, fill="both", padx=20, pady=15)

        def load_market_news_by_time(days, category):
            self.current_market_news_days = days
            # Update button colors
            for btn_days, btn in self.market_news_time_buttons.items():
                if btn_days == days:
                    btn.configure(fg_color="#4A9EAF")
                else:
                    btn.configure(fg_color="#2A2A2A")
            self.load_news_with_time(category, days, news_container)

        # Time filter buttons
        for days, label in [(1, "Day"), (7, "Week"), (30, "Month"), (365, "Year")]:
            btn = ctk.CTkButton(
                time_filter_frame,
                text=label,
                width=70,
                height=30,
                font=("Arial", 11, "bold"),
                fg_color="#4A9EAF" if days == 7 else "#2A2A2A",
                hover_color="#3D8595",
                command=lambda d=days: load_market_news_by_time(d, category_var.get())
            )
            btn.pack(side="left", padx=2)
            self.market_news_time_buttons[days] = btn

        # Load initial news
        self.load_news_with_time("general", 7, news_container)

    def load_news(self, category, container):
        """Load news for category (kept for compatibility)"""
        self.load_news_with_time(category, self.current_market_news_days, container)

    def load_news_with_time(self, category, days, container):
        """Load news for category filtered by time period"""
        # Clear container
        for widget in container.winfo_children():
            widget.destroy()

        loading = ctk.CTkLabel(container, text=f"Loading {category} news from last {days} day(s)...",
                               font=("Arial", 14))
        loading.pack(pady=20)

        def fetch_news():
            all_news = get_news(category)
            # Filter by time period
            cutoff_time = datetime.now() - timedelta(days=days)
            filtered_news = [n for n in all_news if datetime.fromtimestamp(n.get('datetime', 0)) >= cutoff_time]
            self.after(0, lambda: self.display_news(filtered_news, container, loading))

        threading.Thread(target=fetch_news, daemon=True).start()

    def display_news(self, news, container, loading_label):
        """Display news items"""
        loading_label.destroy()

        if not news:
            ctk.CTkLabel(container, text="No news available", font=("Arial", 16)).pack(pady=20)
            return

        for item in news:
            news_frame = ctk.CTkFrame(container, fg_color="#1E1E1E", corner_radius=12)
            news_frame.pack(fill="x", pady=8, padx=5)

            # Title (bold headline)
            headline_text = item.get('headline', 'No title')
            title = ctk.CTkLabel(
                news_frame,
                text=headline_text,
                font=("Arial", 16, "bold"),
                anchor="w",
                wraplength=1100,
                text_color="#FFFFFF",
                justify="left"
            )
            title.pack(anchor="w", padx=20, pady=(15, 8))

            # Summary (if available)
            if item.get('summary'):
                summary_text = item['summary']
                summary = ctk.CTkLabel(
                    news_frame,
                    text=summary_text,
                    font=("Arial", 12),
                    text_color="#CCCCCC",
                    anchor="w",
                    wraplength=1100,
                    justify="left"
                )
                summary.pack(anchor="w", padx=20, pady=(0, 8))

            # Source and time
            meta = ctk.CTkLabel(
                news_frame,
                text=f"📡 {item.get('source', 'Unknown')} • 🕐 {datetime.fromtimestamp(item.get('datetime', 0)).strftime('%Y-%m-%d %H:%M')}",
                font=("Arial", 11),
                text_color="#888888",
                anchor="w"
            )
            meta.pack(anchor="w", padx=20, pady=(0, 5))

            # Link button
            if item.get('url'):
                link_btn = ctk.CTkButton(
                    news_frame,
                    text="Read Full Article →",
                    width=150,
                    height=30,
                    corner_radius=8,
                    fg_color="#4A9EAF",
                    hover_color="#3D8595",
                    font=("Arial", 11, "bold"),
                    command=lambda url=item['url']: self.open_link(url)
                )
                link_btn.pack(anchor="w", padx=20, pady=(5, 15))

    def open_link(self, url):
        """Open link in browser"""
        import webbrowser
        webbrowser.open(url)

    def show_stock_search(self):
        """Display stock search interface"""
        self.clear_window()

        # Header
        header = ctk.CTkFrame(self, height=80)
        header.pack(fill="x", padx=20, pady=(20, 10))

        back_btn = ctk.CTkButton(
            header,
            text="← Back",
            width=100,
            command=self.show_welcome_screen
        )
        back_btn.pack(side="left", padx=10, pady=10)

        title = ctk.CTkLabel(
            header,
            text="Search Stocks",
            font=("Helvetica", 28, "bold")
        )
        title.pack(side="left", padx=20, pady=10)

        # Search frame
        search_frame = ctk.CTkFrame(self)
        search_frame.pack(fill="x", padx=20, pady=10)

        search_entry = ctk.CTkEntry(
            search_frame,
            placeholder_text="Enter stock name or symbol (e.g., Apple, AAPL, Tesla)...",
            font=("Helvetica", 14),
            height=40
        )
        search_entry.pack(side="left", fill="x", expand=True, padx=(10, 5), pady=10)

        # Results container
        results_container = ctk.CTkScrollableFrame(self, fg_color="#0A0A0A")
        results_container.pack(expand=True, fill="both", padx=20, pady=10)

        # Show search history initially
        self.display_search_history(results_container)

        def perform_search():
            query = search_entry.get().strip()
            if not query:
                return
            self.search_stocks_display(query, results_container)

        search_btn = ctk.CTkButton(
            search_frame,
            text="🔍 Search",
            font=("Helvetica", 14, "bold"),
            width=120,
            height=40,
            command=perform_search
        )
        search_btn.pack(side="left", padx=(5, 10), pady=10)

        # Bind Enter key
        search_entry.bind("<Return>", lambda e: perform_search())

    def search_stocks_display(self, query, container):
        """Search and display stock results"""
        # Clear existing results
        for widget in container.winfo_children():
            widget.destroy()

        loading = ctk.CTkLabel(container, text="Searching...", font=("Helvetica", 16))
        loading.pack(pady=20)

        def fetch_results():
            results = search_stocks(query)
            self.after(0, lambda: self.display_search_results(results, container, loading))

        threading.Thread(target=fetch_results, daemon=True).start()

    def display_search_results(self, results, container, loading_label):
        """Display search results"""
        loading_label.destroy()

        if not results:
            ctk.CTkLabel(
                container,
                text=f"No stocks found",
                font=("Helvetica", 16),
                text_color="gray"
            ).pack(pady=20)
            return

        ctk.CTkLabel(
            container,
            text=f"{len(results)} results found",
            font=("Helvetica", 12),
            text_color="gray"
        ).pack(anchor="w", padx=10, pady=(0, 10))

        for stock in results:
            stock_frame = ctk.CTkFrame(container)
            stock_frame.pack(fill="x", pady=5)

            # Stock info
            info_frame = ctk.CTkFrame(stock_frame, fg_color="transparent")
            info_frame.pack(side="left", fill="both", expand=True, padx=15, pady=10)

            symbol_label = ctk.CTkLabel(
                info_frame,
                text=stock.get('symbol', 'N/A'),
                font=("Helvetica", 18, "bold"),
                anchor="w"
            )
            symbol_label.pack(anchor="w")

            desc_label = ctk.CTkLabel(
                info_frame,
                text=stock.get('description', 'No description'),
                font=("Helvetica", 12),
                text_color="gray",
                anchor="w"
            )
            desc_label.pack(anchor="w")

            # View button
            view_btn = ctk.CTkButton(
                stock_frame,
                text="View Details →",
                width=150,
                command=lambda s=stock['symbol']: self.show_stock_detail(s)
            )
            view_btn.pack(side="right", padx=15, pady=10)

    def show_stock_detail(self, symbol):
        """Display detailed stock information"""
        self.clear_window()
        self.current_stock_symbol = symbol

        # Header
        header = ctk.CTkFrame(self, height=80)
        header.pack(fill="x", padx=20, pady=(20, 10))

        back_btn = ctk.CTkButton(
            header,
            text="← Back",
            width=100,
            command=self.show_stock_search
        )
        back_btn.pack(side="left", padx=10, pady=10)

        title = ctk.CTkLabel(
            header,
            text=f"{symbol} - Stock Details",
            font=("Helvetica", 28, "bold")
        )
        title.pack(side="left", padx=20, pady=10)

        # Watchlist button
        in_watchlist = is_in_watchlist(symbol)
        watchlist_text = "⭐ Remove from Watchlist" if in_watchlist else "☆ Add to Watchlist"
        watchlist_btn = ctk.CTkButton(
            header,
            text=watchlist_text,
            width=180,
            height=40,
            fg_color="#4A9EAF" if in_watchlist else "#2A2A2A",
            hover_color="#3D8595",
            command=lambda: self.toggle_watchlist(symbol, watchlist_btn)
        )
        watchlist_btn.pack(side="right", padx=20, pady=10)

        # Main content with scrollbar
        main_container = ctk.CTkScrollableFrame(self, fg_color="#0A0A0A")
        main_container.pack(expand=True, fill="both", padx=20, pady=10)

        # Live Price Section
        self.create_live_price_section(main_container, symbol)

        # Recommendation Trends Section
        self.create_recommendation_section(main_container, symbol)

        # Company Info Section
        self.create_company_info_section(main_container, symbol)

        # Metrics Section
        self.create_metrics_section(main_container, symbol)

        # Peers/Competitors Section
        self.create_peers_section(main_container, symbol)

        # Projection Section
        self.create_projection_section(main_container, symbol)

        # Company News Section
        self.create_company_news_section(main_container, symbol)

        # Add to search history
        info = get_info_company(symbol)
        name = info.get('name', symbol) if info else symbol
        add_to_search_history(symbol, name)

    def create_live_price_section(self, parent, symbol):
        """Create live price display"""
        section = ctk.CTkFrame(parent, fg_color="#1A1A1A", corner_radius=15)
        section.pack(fill="x", pady=(0, 20))

        ctk.CTkLabel(
            section,
            text="💹 Live Price",
            font=("Arial", 22, "bold")
        ).pack(anchor="w", padx=20, pady=(15, 10))

        self.price_label = ctk.CTkLabel(
            section,
            text="Loading...",
            font=("Arial", 48, "bold")
        )
        self.price_label.pack(padx=20, pady=10)

        self.change_label = ctk.CTkLabel(
            section,
            text="",
            font=("Arial", 16)
        )
        self.change_label.pack(padx=20, pady=(0, 5))

        # Additional price info frame
        self.price_info_frame = ctk.CTkFrame(section, fg_color="transparent")
        self.price_info_frame.pack(fill="x", padx=20, pady=(10, 15))

        # Start price updates
        self.start_price_updates(symbol)

    def start_price_updates(self, symbol):
        """Start live price updates"""

        def update_price():
            try:
                price_data = get_stock_price(symbol)
                if price_data:
                    current = price_data.get('c', 0)
                    prev_close = price_data.get('pc', 0)
                    high = price_data.get('h', 0)
                    low = price_data.get('l', 0)
                    open_price = price_data.get('o', 0)
                    change = current - prev_close
                    change_percent = (change / prev_close * 100) if prev_close != 0 else 0

                    self.after(0,
                               lambda: self.update_price_display(current, change, change_percent, high, low, open_price,
                                                                 prev_close))
            except Exception as e:
                print(f"Error updating price: {e}")

        # Update every 5 seconds if market is open, otherwise every 60 seconds
        def price_loop():
            if self.current_stock_symbol == symbol:
                update_price()
                interval = 5000 if is_market_open() else 60000
                self.after(interval, price_loop)

        price_loop()

    def update_price_display(self, price, change, change_percent, high, low, open_price, prev_close):
        """Update price display"""
        self.price_label.configure(text=f"${price:.2f}")

        color = "#00FF00" if change >= 0 else "#FF4444"
        sign = "+" if change >= 0 else ""
        self.change_label.configure(
            text=f"{sign}${change:.2f} ({sign}{change_percent:.2f}%)",
            text_color=color
        )

        # Clear previous info
        for widget in self.price_info_frame.winfo_children():
            widget.destroy()

        # Display additional price data
        price_items = [
            ("Open", f"${open_price:.2f}"),
            ("High", f"${high:.2f}"),
            ("Low", f"${low:.2f}"),
            ("Prev Close", f"${prev_close:.2f}")
        ]

        for i, (label, value) in enumerate(price_items):
            item_card = ctk.CTkFrame(self.price_info_frame, fg_color="#2A2A2A", corner_radius=10)
            item_card.grid(row=0, column=i, padx=8, pady=5, sticky="ew")
            self.price_info_frame.grid_columnconfigure(i, weight=1)

            ctk.CTkLabel(
                item_card,
                text=label,
                font=("Arial", 11),
                text_color="gray"
            ).pack(padx=10, pady=(8, 2))

            ctk.CTkLabel(
                item_card,
                text=value,
                font=("Arial", 16, "bold")
            ).pack(padx=10, pady=(2, 8))

    def create_recommendation_section(self, parent, symbol):
        """Create analyst recommendation section"""
        section = ctk.CTkFrame(parent, fg_color="#1A1A1A", corner_radius=15)
        section.pack(fill="x", pady=(0, 20))

        ctk.CTkLabel(
            section,
            text="📈 Analyst Recommendations",
            font=("Arial", 22, "bold")
        ).pack(anchor="w", padx=20, pady=(15, 10))

        loading = ctk.CTkLabel(section, text="Loading recommendations...", font=("Arial", 14))
        loading.pack(padx=20, pady=20)

        def fetch_recommendation():
            rec_data = get_recommendation_trends(symbol)
            self.after(0, lambda: self.display_recommendation(rec_data, section, loading))

        threading.Thread(target=fetch_recommendation, daemon=True).start()

    def display_recommendation(self, rec_data, section, loading_label):
        """Display analyst recommendations"""
        loading_label.destroy()

        if not rec_data or not rec_data.get('details'):
            ctk.CTkLabel(section, text="No recommendation data available", font=("Arial", 14)).pack(padx=20, pady=20)
            return

        # Main suggestion with color
        suggestion = rec_data['suggestion']
        color_map = {
            "Strong Buy": "#00FF00",
            "Buy": "#7CFC00",
            "Hold": "#FFD700",
            "Sell": "#FF6347"
        }
        color = color_map.get(suggestion, "#FFFFFF")

        suggestion_label = ctk.CTkLabel(
            section,
            text=f"Overall: {suggestion}",
            font=("Arial", 28, "bold"),
            text_color=color
        )
        suggestion_label.pack(padx=20, pady=(10, 20))

        # Detailed breakdown
        details = rec_data['details']
        detail_frame = ctk.CTkFrame(section, fg_color="transparent")
        detail_frame.pack(fill="x", padx=20, pady=(0, 15))

        recommendations = [
            ("Strong Buy", details['strongBuy'], "#00FF00"),
            ("Buy", details['buy'], "#7CFC00"),
            ("Hold", details['hold'], "#FFD700"),
            ("Sell", details['sell'], "#FF6347"),
            ("Strong Sell", details['strongSell'], "#FF0000")
        ]

        for i, (label, count, color) in enumerate(recommendations):
            rec_card = ctk.CTkFrame(detail_frame, fg_color="#2A2A2A", corner_radius=10)
            rec_card.grid(row=0, column=i, padx=5, pady=5, sticky="ew")
            detail_frame.grid_columnconfigure(i, weight=1)

            ctk.CTkLabel(
                rec_card,
                text=label,
                font=("Arial", 11),
                text_color="gray"
            ).pack(padx=10, pady=(10, 2))

            ctk.CTkLabel(
                rec_card,
                text=str(count),
                font=("Arial", 24, "bold"),
                text_color=color
            ).pack(padx=10, pady=(2, 10))

        # Period info
        period_label = ctk.CTkLabel(
            section,
            text=f"Period: {details['period']}",
            font=("Arial", 11),
            text_color="gray"
        )
        period_label.pack(padx=20, pady=(5, 15))

    def create_company_info_section(self, parent, symbol):
        """Create company information section"""
        section = ctk.CTkFrame(parent, fg_color="#1A1A1A", corner_radius=15)
        section.pack(fill="x", pady=(0, 20))

        ctk.CTkLabel(
            section,
            text="🏢 Company Information",
            font=("Arial", 22, "bold")
        ).pack(anchor="w", padx=20, pady=(15, 10))

        loading = ctk.CTkLabel(section, text="Loading company info...", font=("Arial", 14))
        loading.pack(padx=20, pady=20)

        def fetch_info():
            info = get_info_company(symbol)
            self.after(0, lambda: self.display_company_info(info, section, loading))

        threading.Thread(target=fetch_info, daemon=True).start()

    def display_company_info(self, info, section, loading_label):
        """Display company information"""
        loading_label.destroy()

        if not info:
            ctk.CTkLabel(section, text="No company info available", font=("Arial", 14)).pack(padx=20, pady=20)
            return

        info_frame = ctk.CTkFrame(section, fg_color="transparent")
        info_frame.pack(fill="x", padx=20, pady=(0, 15))

        # Grid layout
        items = [
            ("Name", info.get('name', 'N/A')),
            ("Industry", info.get('finnhubIndustry', 'N/A')),
            ("Market Cap",
             f"${info.get('marketCapitalization', 0):.2f}B" if info.get('marketCapitalization') else 'N/A'),
            ("Country", info.get('country', 'N/A'))
        ]

        for i, (label, value) in enumerate(items):
            row = i // 2
            col = i % 2

            item_frame = ctk.CTkFrame(info_frame, fg_color="#2A2A2A", corner_radius=10)
            item_frame.grid(row=row, column=col, padx=10, pady=10, sticky="ew")
            info_frame.grid_columnconfigure(col, weight=1)

            ctk.CTkLabel(item_frame, text=label, font=("Arial", 12), text_color="gray").pack(anchor="w", padx=10,
                                                                                             pady=(10, 2))
            ctk.CTkLabel(item_frame, text=str(value), font=("Arial", 14, "bold")).pack(anchor="w", padx=10,
                                                                                       pady=(2, 10))

    def create_metrics_section(self, parent, symbol):
        """Create metrics section"""
        section = ctk.CTkFrame(parent, fg_color="#1A1A1A", corner_radius=15)
        section.pack(fill="x", pady=(0, 20))

        ctk.CTkLabel(
            section,
            text="📊 Market Metrics",
            font=("Arial", 22, "bold")
        ).pack(anchor="w", padx=20, pady=(15, 10))

        loading = ctk.CTkLabel(section, text="Loading metrics...", font=("Helvetica", 14))
        loading.pack(padx=20, pady=20)

        def fetch_metrics():
            metrics = get_metrics(symbol)
            recommendation = get_recommendation_trends(symbol)
            self.after(0, lambda: self.display_metrics(metrics, recommendation, section, loading))

        threading.Thread(target=fetch_metrics, daemon=True).start()

    def display_metrics(self, metrics, recommendation, section, loading_label):
        """Display metrics"""
        loading_label.destroy()

        if not metrics:
            ctk.CTkLabel(section, text="No metrics available", font=("Arial", 14)).pack(padx=20, pady=20)
            return

        metrics_frame = ctk.CTkFrame(section, fg_color="transparent")
        metrics_frame.pack(fill="x", padx=20, pady=(0, 15))

        rec_text = recommendation.get('suggestion', 'N/A') if isinstance(recommendation, dict) else recommendation
        current_price = metrics.get('Current', 0)
        week52_high = metrics.get('52W High', 0)
        week52_low = metrics.get('52W Low', 0)

        # Calculate distance from 52-week high/low
        if week52_high > 0:
            dist_from_high = ((current_price - week52_high) / week52_high) * 100
        else:
            dist_from_high = 0

        items = [
            ("Momentum", f"{metrics['Momentum %']:.2f}%", metrics['Momentum %'] >= 0),
            ("Volatility", f"{metrics['Volatility %']:.2f}%", None),
            ("52W High", f"${week52_high:.2f}", None),
            ("52W Low", f"${week52_low:.2f}", None),
            ("From High", f"{dist_from_high:.1f}%", dist_from_high >= -10),
            ("Recommendation", rec_text, "buy" in rec_text.lower())
        ]

        # Create grid with 3 columns
        for i, (label, value, is_positive) in enumerate(items):
            item_frame = ctk.CTkFrame(metrics_frame, fg_color="#2A2A2A", corner_radius=10)
            item_frame.grid(row=i // 3, column=i % 3, padx=10, pady=10, sticky="ew")
            metrics_frame.grid_columnconfigure(i % 3, weight=1)

            ctk.CTkLabel(item_frame, text=label, font=("Arial", 12), text_color="gray").pack(padx=10, pady=(10, 2))

            color = "#00FF00" if is_positive else ("#FF4444" if is_positive is False else "white")
            ctk.CTkLabel(item_frame, text=value, font=("Arial", 16, "bold"), text_color=color).pack(padx=10,
                                                                                                    pady=(2, 10))

        return  # Skip old loop

        for i, (label, value, is_positive) in enumerate(items):
            item_frame = ctk.CTkFrame(metrics_frame, fg_color="#2A2A2A", corner_radius=10)
            item_frame.grid(row=i // 4, column=i % 4, padx=10, pady=10, sticky="ew")
            metrics_frame.grid_columnconfigure(i % 4, weight=1)

            ctk.CTkLabel(item_frame, text=label, font=("Arial", 12), text_color="gray").pack(padx=10, pady=(10, 2))

            color = "#00FF00" if is_positive else ("#FF4444" if is_positive is False else "white")
            ctk.CTkLabel(item_frame, text=value, font=("Arial", 16, "bold"), text_color=color).pack(padx=10,
                                                                                                    pady=(2, 10))

    def create_projection_section(self, parent, symbol):
        """Create investment projection section"""
        section = ctk.CTkFrame(parent, fg_color="#1A1A1A", corner_radius=15)
        section.pack(fill="x", pady=(0, 20))

        ctk.CTkLabel(
            section,
            text="💰 Investment Projection",
            font=("Arial", 22, "bold")
        ).pack(anchor="w", padx=20, pady=(15, 10))

        # Input frame
        input_frame = ctk.CTkFrame(section, fg_color="#2A2A2A", corner_radius=10)
        input_frame.pack(fill="x", padx=20, pady=10)

        # Amount input
        ctk.CTkLabel(input_frame, text="Investment Amount ($):", font=("Arial", 12)).grid(row=0, column=0, padx=10,
                                                                                          pady=15, sticky="w")
        amount_entry = ctk.CTkEntry(input_frame, width=150, height=35, font=("Arial", 12))
        amount_entry.insert(0, "1000")
        amount_entry.grid(row=0, column=1, padx=10, pady=15)

        # Days input
        ctk.CTkLabel(input_frame, text="Holding Period (days):", font=("Arial", 12)).grid(row=0, column=2, padx=10,
                                                                                          pady=15, sticky="w")
        days_entry = ctk.CTkEntry(input_frame, width=150, height=35, font=("Arial", 12))
        days_entry.insert(0, "1")
        days_entry.grid(row=0, column=3, padx=10, pady=15)

        # Results frame
        results_frame = ctk.CTkFrame(section, fg_color="transparent")
        results_frame.pack(fill="x", padx=20, pady=(10, 15))

        def calculate_projection():
            try:
                amount = float(amount_entry.get())
                days = int(days_entry.get())

                # Clear previous results
                for widget in results_frame.winfo_children():
                    widget.destroy()

                loading = ctk.CTkLabel(results_frame, text="Calculating...", font=("Helvetica", 14))
                loading.pack(pady=10)

                def fetch_projection():
                    proj = investment_projection(symbol, amount, days)
                    self.after(0, lambda: self.display_projection(proj, results_frame, loading))

                threading.Thread(target=fetch_projection, daemon=True).start()
            except:
                messagebox.showerror("Error", "Please enter valid numbers")

        calc_btn = ctk.CTkButton(
            input_frame,
            text="Calculate",
            font=("Arial", 14, "bold"),
            width=120,
            height=35,
            fg_color="#4A9EAF",
            hover_color="#3D8595",
            command=calculate_projection
        )
        calc_btn.grid(row=0, column=4, padx=10, pady=15)

        # Export button (initially hidden)
        self.export_btn = ctk.CTkButton(
            input_frame,
            text="📥 Export CSV",
            font=("Arial", 14, "bold"),
            width=140,
            height=35,
            fg_color="#2A5F2A",
            hover_color="#3A7A3A",
            command=lambda: self.export_projection(symbol, amount_entry, days_entry)
        )
        # Don't place it yet - will be shown after calculation

    def display_projection(self, projection, results_frame, loading_label):
        """Display projection results"""
        loading_label.destroy()

        if not projection:
            ctk.CTkLabel(results_frame, text="Unable to calculate projection", font=("Arial", 14)).pack(pady=10)
            return

        # Store last projection for export
        self.last_projection = projection

        # Show export button
        if hasattr(self, 'export_btn'):
            self.export_btn.grid(row=0, column=5, padx=10, pady=15)

        profit = projection['Profit']
        profit_prefix = "+" if profit >= 0 else ""
        profit_color = "#00FF00" if profit >= 0 else "#FF4444"

        items = [
            ("Projected Value", f"${projection['Projected Value']:.2f}", "white"),
            ("Profit/Loss", f"{profit_prefix}${profit:.2f}", profit_color),
            ("Growth Rate", f"{projection['Growth Rate %']:.2f}%", "white"),
            ("Risk Level", f"{projection['Risk %']:.1f}%", "white")
        ]

        for i, (label, value, color) in enumerate(items):
            item_frame = ctk.CTkFrame(results_frame, fg_color="#2A2A2A", corner_radius=10)
            item_frame.grid(row=i // 4, column=i % 4, padx=10, pady=10, sticky="ew")
            results_frame.grid_columnconfigure(i % 4, weight=1)

            ctk.CTkLabel(item_frame, text=label, font=("Arial", 12), text_color="gray").pack(padx=10, pady=(10, 2))

            ctk.CTkLabel(item_frame, text=value, font=("Arial", 16, "bold"), text_color=color).pack(padx=10,
                                                                                                    pady=(2, 10))

    def create_company_news_section(self, parent, symbol):
        """Create company-specific news section with date filters"""
        section = ctk.CTkFrame(parent, fg_color="#1A1A1A", corner_radius=15)
        section.pack(fill="x", pady=(0, 20))

        # Header with filters
        header_frame = ctk.CTkFrame(section, fg_color="transparent")
        header_frame.pack(fill="x", padx=20, pady=(15, 10))

        ctk.CTkLabel(
            header_frame,
            text="📰 Company News",
            font=("Arial", 22, "bold")
        ).pack(side="left")

        # Date filter buttons
        filter_frame = ctk.CTkFrame(header_frame, fg_color="transparent")
        filter_frame.pack(side="right")

        # News container
        news_container = ctk.CTkScrollableFrame(section, height=400, fg_color="#0A0A0A")
        news_container.pack(fill="both", padx=20, pady=(10, 15))

        # Default to 7 days
        self.current_company_news_days = 7
        company_news_buttons = {}

        def load_news(days):
            self.current_company_news_days = days
            # Update button colors
            for btn_days, btn in company_news_buttons.items():
                if btn_days == days:
                    btn.configure(fg_color="#4A9EAF")
                else:
                    btn.configure(fg_color="#2A2A2A")

            # Clear container
            for widget in news_container.winfo_children():
                widget.destroy()

            loading = ctk.CTkLabel(news_container, text=f"Loading news from last {days} days...", font=("Arial", 14))
            loading.pack(pady=20)

            def fetch_news():
                news = get_company_news(symbol, days)
                self.after(0, lambda: self.display_company_news(news, news_container, loading))

            threading.Thread(target=fetch_news, daemon=True).start()

        # Filter buttons
        for days, label in [(7, "Week"), (30, "Month"), (365, "Year")]:
            btn = ctk.CTkButton(
                filter_frame,
                text=label,
                width=70,
                height=30,
                font=("Arial", 11, "bold"),
                fg_color="#4A9EAF" if days == 7 else "#2A2A2A",
                hover_color="#3D8595",
                command=lambda d=days: load_news(d)
            )
            btn.pack(side="left", padx=2)
            company_news_buttons[days] = btn

        # Load default news
        load_news(7)

    def display_company_news(self, news, container, loading_label):
        """Display company news articles"""
        loading_label.destroy()

        if not news:
            ctk.CTkLabel(
                container,
                text="No news articles found for this period",
                font=("Arial", 14),
                text_color="gray"
            ).pack(pady=20)
            return

        for item in news:
            news_card = ctk.CTkFrame(container, fg_color="#2A2A2A", corner_radius=10)
            news_card.pack(fill="x", pady=8)

            # Title (bold headline)
            headline_text = item.get('headline', 'No title')
            title = ctk.CTkLabel(
                news_card,
                text=headline_text,
                font=("Arial", 15, "bold"),
                anchor="w",
                wraplength=1050,
                justify="left"
            )
            title.pack(anchor="w", padx=15, pady=(12, 8))

            # Summary (full text with proper wrapping)
            if item.get('summary'):
                summary_text = item['summary']
                summary = ctk.CTkLabel(
                    news_card,
                    text=summary_text,
                    font=("Arial", 12),
                    text_color="#AAAAAA",
                    anchor="w",
                    wraplength=1050,
                    justify="left"
                )
                summary.pack(anchor="w", padx=15, pady=(0, 8))

            # Meta info
            meta = ctk.CTkLabel(
                news_card,
                text=f"{item.get('source', 'Unknown')} • {datetime.fromtimestamp(item.get('datetime', 0)).strftime('%B %d, %Y at %I:%M %p')}",
                font=("Arial", 10),
                text_color="#666666",
                anchor="w"
            )
            meta.pack(anchor="w", padx=15, pady=(0, 5))

            # Read more link
            if item.get('url'):
                link_btn = ctk.CTkButton(
                    news_card,
                    text="Read Full Article →",
                    fg_color="transparent",
                    hover_color="#2A2A2A",
                    text_color="#4A9EAF",
                    font=("Arial", 11, "bold"),
                    width=150,
                    height=25,
                    command=lambda url=item['url']: self.open_link(url)
                )
                link_btn.pack(anchor="w", padx=15, pady=(5, 12))

    def toggle_watchlist(self, symbol, button):
        """Toggle stock in watchlist"""
        if is_in_watchlist(symbol):
            if remove_from_watchlist(symbol):
                button.configure(text="☆ Add to Watchlist", fg_color="#2A2A2A")
                messagebox.showinfo("Success", f"{symbol} removed from watchlist")
        else:
            # Get stock name
            info = get_info_company(symbol)
            name = info.get('name', symbol) if info else symbol
            if add_to_watchlist(symbol, name):
                button.configure(text="⭐ Remove from Watchlist", fg_color="#4A9EAF")
                messagebox.showinfo("Success", f"{symbol} added to watchlist")

    def export_projection(self, symbol, amount_entry, days_entry):
        """Export projection to CSV"""
        if not hasattr(self, 'last_projection') or not self.last_projection:
            messagebox.showerror("Error", "Please calculate projection first")
            return

        try:
            amount = float(amount_entry.get())
            days = int(days_entry.get())

            if export_projection_to_csv(symbol, amount, days, self.last_projection):
                messagebox.showinfo("Success", "Projection exported to CSV successfully!")
            else:
                messagebox.showerror("Error", "Failed to export projection")
        except:
            messagebox.showerror("Error", "Please enter valid numbers")

    def show_watchlist(self):
        """Display watchlist"""
        self.clear_window()

        # Header
        header = ctk.CTkFrame(self, height=90, fg_color="#1A1A1A")
        header.pack(fill="x", padx=0, pady=0)

        back_btn = ctk.CTkButton(
            header,
            text="← Back",
            width=120,
            height=40,
            command=self.show_welcome_screen,
            corner_radius=10,
            fg_color="#2A2A2A",
            hover_color="#3A3A3A"
        )
        back_btn.pack(side="left", padx=20, pady=25)

        title = ctk.CTkLabel(
            header,
            text="⭐ My Watchlist",
            font=("Arial", 32, "bold"),
            text_color="#4A9EAF"
        )
        title.pack(side="left", padx=20, pady=25)

        # Main container
        container = ctk.CTkScrollableFrame(self, fg_color="#0A0A0A")
        container.pack(expand=True, fill="both", padx=20, pady=20)

        watchlist = load_watchlist()

        if not watchlist:
            ctk.CTkLabel(
                container,
                text="Your watchlist is empty\n\nAdd stocks from the search page to track them here",
                font=("Arial", 16),
                text_color="gray"
            ).pack(pady=50)
            return

        ctk.CTkLabel(
            container,
            text=f"{len(watchlist)} stocks in watchlist",
            font=("Arial", 14),
            text_color="gray"
        ).pack(anchor="w", padx=10, pady=(0, 15))

        for item in watchlist:
            self.create_watchlist_item(container, item)

    def create_watchlist_item(self, parent, item):
        """Create watchlist item with live price"""
        card = ctk.CTkFrame(parent, fg_color="#1A1A1A", corner_radius=12)
        card.pack(fill="x", pady=8)

        # Left side - stock info
        left_frame = ctk.CTkFrame(card, fg_color="transparent")
        left_frame.pack(side="left", fill="both", expand=True, padx=20, pady=15)

        symbol_label = ctk.CTkLabel(
            left_frame,
            text=item['symbol'],
            font=("Arial", 22, "bold"),
            anchor="w"
        )
        symbol_label.pack(anchor="w")

        name_label = ctk.CTkLabel(
            left_frame,
            text=item['name'],
            font=("Arial", 14),
            text_color="gray",
            anchor="w"
        )
        name_label.pack(anchor="w")

        # Center - price info
        price_frame = ctk.CTkFrame(card, fg_color="transparent")
        price_frame.pack(side="left", padx=20, pady=15)

        price_label = ctk.CTkLabel(
            price_frame,
            text="Loading...",
            font=("Arial", 20, "bold")
        )
        price_label.pack()

        change_label = ctk.CTkLabel(
            price_frame,
            text="",
            font=("Arial", 12)
        )
        change_label.pack()

        # Right side - buttons
        btn_frame = ctk.CTkFrame(card, fg_color="transparent")
        btn_frame.pack(side="right", padx=20, pady=15)

        view_btn = ctk.CTkButton(
            btn_frame,
            text="View Details",
            width=120,
            height=35,
            fg_color="#4A9EAF",
            hover_color="#3D8595",
            command=lambda s=item['symbol']: self.show_stock_detail(s)
        )
        view_btn.pack(pady=5)

        remove_btn = ctk.CTkButton(
            btn_frame,
            text="Remove",
            width=120,
            height=35,
            fg_color="#5F1E1E",
            hover_color="#7A2828",
            command=lambda s=item['symbol'], c=card: self.remove_from_watchlist_ui(s, c)
        )
        remove_btn.pack(pady=5)

        # Fetch live price
        def fetch_price():
            price_data = get_stock_price(item['symbol'])
            if price_data:
                current = price_data.get('c', 0)
                prev_close = price_data.get('pc', 0)
                change = current - prev_close
                change_percent = (change / prev_close * 100) if prev_close != 0 else 0

                color = "#00FF00" if change >= 0 else "#FF4444"
                sign = "+" if change >= 0 else ""

                self.after(0, lambda: price_label.configure(text=f"${current:.2f}"))
                self.after(0, lambda: change_label.configure(
                    text=f"{sign}${change:.2f} ({sign}{change_percent:.2f}%)",
                    text_color=color
                ))

        threading.Thread(target=fetch_price, daemon=True).start()

    def remove_from_watchlist_ui(self, symbol, card):
        """Remove stock from watchlist with UI update"""
        if remove_from_watchlist(symbol):
            card.destroy()
            messagebox.showinfo("Success", f"{symbol} removed from watchlist")

    def create_peers_section(self, parent, symbol):
        """Create peers/competitors section"""
        section = ctk.CTkFrame(parent, fg_color="#1A1A1A", corner_radius=15)
        section.pack(fill="x", pady=(0, 20))

        ctk.CTkLabel(
            section,
            text="🏭 Competitors & Peers",
            font=("Arial", 22, "bold")
        ).pack(anchor="w", padx=20, pady=(15, 10))

        loading = self.create_spinner(section)

        def fetch_peers():
            peers = get_peers(symbol)
            self.after(0, lambda: self.display_peers(peers, section, loading))

        threading.Thread(target=fetch_peers, daemon=True).start()

    def display_peers(self, peers, section, loading_frame):
        """Display peer stocks"""
        loading_frame.destroy()

        if not peers:
            ctk.CTkLabel(section, text="No peer data available", font=("Arial", 14)).pack(padx=20, pady=20)
            return

        peers_frame = ctk.CTkFrame(section, fg_color="transparent")
        peers_frame.pack(fill="x", padx=20, pady=(0, 15))

        for i, peer_symbol in enumerate(peers):
            peer_card = ctk.CTkFrame(peers_frame, fg_color="#2A2A2A", corner_radius=10)
            peer_card.grid(row=i // 3, column=i % 3, padx=8, pady=8, sticky="ew")
            peers_frame.grid_columnconfigure(i % 3, weight=1)

            ctk.CTkLabel(
                peer_card,
                text=peer_symbol,
                font=("Arial", 18, "bold")
            ).pack(padx=15, pady=(12, 5))

            view_btn = ctk.CTkButton(
                peer_card,
                text="View Details",
                width=120,
                height=30,
                font=("Arial", 11),
                fg_color="#4A9EAF",
                hover_color="#3D8595",
                command=lambda s=peer_symbol: self.show_stock_detail(s)
            )
            view_btn.pack(padx=15, pady=(5, 12))

    def show_portfolio(self):
        """Display portfolio"""
        self.clear_window()

        # Header
        header = ctk.CTkFrame(self, height=90, fg_color="#1A1A1A")
        header.pack(fill="x", padx=0, pady=0)

        back_btn = ctk.CTkButton(
            header,
            text="← Back",
            width=120,
            height=40,
            command=self.show_welcome_screen,
            corner_radius=10,
            fg_color="#2A2A2A",
            hover_color="#3A3A3A"
        )
        back_btn.pack(side="left", padx=20, pady=25)

        title = ctk.CTkLabel(
            header,
            text="💼 My Portfolio",
            font=("Arial", 32, "bold"),
            text_color="#4A9EAF"
        )
        title.pack(side="left", padx=20, pady=25)

        # Add stock button
        add_btn = ctk.CTkButton(
            header,
            text="+ Add Stock",
            width=140,
            height=40,
            fg_color="#2A5F2A",
            hover_color="#3A7A3A",
            command=self.show_add_to_portfolio_dialog
        )
        add_btn.pack(side="right", padx=20, pady=25)

        # Portfolio summary
        summary_frame = ctk.CTkFrame(self, fg_color="#1A1A1A")
        summary_frame.pack(fill="x", padx=20, pady=15)

        loading = ctk.CTkLabel(summary_frame, text="Loading...", font=("Arial", 14), text_color="gray")
        loading.pack(pady=20)

        # Main container
        container = ctk.CTkScrollableFrame(self, fg_color="#0A0A0A")
        container.pack(expand=True, fill="both", padx=20, pady=20)

        def load_portfolio_data():
            portfolio = load_portfolio()
            portfolio_value = calculate_portfolio_value()
            self.after(0, lambda: self.display_portfolio(portfolio, portfolio_value, summary_frame, loading, container))

        threading.Thread(target=load_portfolio_data, daemon=True).start()

    def display_portfolio(self, portfolio, portfolio_value, summary_frame, loading_frame, container):
        """Display portfolio holdings and summary"""
        try:
            if loading_frame.winfo_exists():
                loading_frame.destroy()
        except Exception:
            pass

        # Summary cards
        summary_items = [
            ("Total Value", f"${portfolio_value['total_value']:.2f}", "white"),
            ("Total Cost", f"${portfolio_value['total_cost']:.2f}", "white"),
            ("Profit/Loss", f"${portfolio_value['profit']:.2f}",
             "#00FF00" if portfolio_value['profit'] >= 0 else "#FF4444"),
            ("Return %", f"{portfolio_value['profit_percent']:.2f}%",
             "#00FF00" if portfolio_value['profit_percent'] >= 0 else "#FF4444")
        ]

        for i, (label, value, color) in enumerate(summary_items):
            card = ctk.CTkFrame(summary_frame, fg_color="#2A2A2A", corner_radius=10)
            card.grid(row=0, column=i, padx=10, pady=10, sticky="ew")
            summary_frame.grid_columnconfigure(i, weight=1)

            ctk.CTkLabel(card, text=label, font=("Arial", 12), text_color="gray").pack(padx=10, pady=(10, 2))
            ctk.CTkLabel(card, text=value, font=("Arial", 18, "bold"), text_color=color).pack(padx=10, pady=(2, 10))

        if not portfolio:
            ctk.CTkLabel(
                container,
                text="Your portfolio is empty\n\nClick '+ Add Stock' to start tracking your investments",
                font=("Arial", 16),
                text_color="gray"
            ).pack(pady=50)
            return

        # Display holdings
        for idx, holding in enumerate(portfolio):
            self.create_portfolio_item(container, holding, idx)

    def create_portfolio_item(self, parent, holding, index):
        """Create portfolio item card"""
        card = ctk.CTkFrame(parent, fg_color="#1A1A1A", corner_radius=12)
        card.pack(fill="x", pady=8)

        # Left side
        left_frame = ctk.CTkFrame(card, fg_color="transparent")
        left_frame.pack(side="left", fill="both", expand=True, padx=20, pady=15)

        ctk.CTkLabel(
            left_frame,
            text=f"{holding['symbol']} - {holding['name']}",
            font=("Arial", 18, "bold"),
            anchor="w"
        ).pack(anchor="w")

        ctk.CTkLabel(
            left_frame,
            text=f"Quantity: {holding['quantity']} @ ${holding['purchase_price']:.2f}",
            font=("Arial", 13),
            text_color="gray",
            anchor="w"
        ).pack(anchor="w")

        # Center - current value
        value_frame = ctk.CTkFrame(card, fg_color="transparent")
        value_frame.pack(side="left", padx=20, pady=15)

        price_label = ctk.CTkLabel(value_frame, text="Loading...", font=("Arial", 16, "bold"))
        price_label.pack()

        profit_label = ctk.CTkLabel(value_frame, text="", font=("Arial", 12))
        profit_label.pack()

        # Right side
        remove_btn = ctk.CTkButton(
            card,
            text="Remove",
            width=100,
            height=35,
            fg_color="#5F1E1E",
            hover_color="#7A2828",
            command=lambda: self.remove_from_portfolio_ui(index, card)
        )
        remove_btn.pack(side="right", padx=20, pady=15)

        # Fetch current price
        def fetch_price():
            price_data = get_stock_price(holding['symbol'])
            if price_data and price_data.get('c'):
                current_price = price_data['c']
                total_value = current_price * holding['quantity']
                total_cost = holding['purchase_price'] * holding['quantity']
                profit = total_value - total_cost
                profit_percent = (profit / total_cost * 100) if total_cost > 0 else 0

                color = "#00FF00" if profit >= 0 else "#FF4444"
                sign = "+" if profit >= 0 else ""

                self.after(0, lambda: price_label.configure(text=f"${total_value:.2f}"))
                self.after(0, lambda: profit_label.configure(
                    text=f"{sign}${profit:.2f} ({sign}{profit_percent:.2f}%)",
                    text_color=color
                ))

        threading.Thread(target=fetch_price, daemon=True).start()

    def show_add_to_portfolio_dialog(self):
        """Show dialog to add stock to portfolio"""
        dialog = ctk.CTkToplevel(self)
        dialog.title("Add to Portfolio")
        dialog.geometry("450x450")
        dialog.transient(self)
        dialog.grab_set()

        ctk.CTkLabel(dialog, text="Add Stock to Portfolio", font=("Arial", 20, "bold")).pack(pady=20)

        # Symbol/Name input
        ctk.CTkLabel(dialog, text="Stock Symbol or Company Name:", font=("Arial", 12)).pack(pady=(10, 5))
        symbol_entry = ctk.CTkEntry(dialog, width=300, height=35, placeholder_text="e.g., AAPL or Apple Inc")
        symbol_entry.pack(pady=5)

        # Quantity input
        ctk.CTkLabel(dialog, text="Quantity:", font=("Arial", 12)).pack(pady=(10, 5))
        quantity_entry = ctk.CTkEntry(dialog, width=300, height=35, placeholder_text="Number of shares")
        quantity_entry.pack(pady=5)

        # Purchase price input
        ctk.CTkLabel(dialog, text="Purchase Price ($):", font=("Arial", 12)).pack(pady=(10, 5))
        price_entry = ctk.CTkEntry(dialog, width=300, height=35, placeholder_text="Price per share")
        price_entry.pack(pady=5)

        def add_stock():
            try:
                search_term = symbol_entry.get().strip()
                quantity = float(quantity_entry.get())
                purchase_price = float(price_entry.get())

                if not search_term or quantity <= 0 or purchase_price <= 0:
                    messagebox.showerror("Error", "Please enter valid values")
                    return

                # Try to get symbol from company name or use as is
                symbol = search_term.upper()

                # If it looks like a company name (has spaces or lowercase), find the symbol
                if ' ' in search_term or any(c.islower() for c in search_term):
                    # Use find_symbol function which is more reliable
                    found_symbol = find_symbol(search_term)
                    if found_symbol:
                        symbol = found_symbol
                    else:
                        # Try search as fallback
                        search_results = search_stocks(search_term)
                        if search_results and len(search_results) > 0:
                            symbol = search_results[0].get('symbol', search_term.upper())
                        else:
                            messagebox.showerror("Error", f"Could not find stock symbol for '{search_term}'")
                            return

                # Get stock info to verify and get name
                info = get_info_company(symbol)
                if not info:
                    messagebox.showerror("Error", f"Could not find information for symbol '{symbol}'")
                    return

                name = info.get('name', symbol)

                if add_to_portfolio(symbol, name, quantity, purchase_price):
                    messagebox.showinfo("Success", f"{symbol} ({name}) added to portfolio")
                    dialog.destroy()
                    self.show_portfolio()  # Refresh
                else:
                    messagebox.showerror("Error", "Failed to add to portfolio")
            except ValueError:
                messagebox.showerror("Error", "Please enter valid numbers")
            except Exception as e:
                messagebox.showerror("Error", f"An error occurred: {str(e)}")

        ctk.CTkButton(
            dialog,
            text="Add to Portfolio",
            width=250,
            height=45,
            fg_color="#4A9EAF",
            hover_color="#3D8595",
            font=("Arial", 14, "bold"),
            command=add_stock
        ).pack(pady=25)

    def remove_from_portfolio_ui(self, index, card):
        """Remove stock from portfolio with UI update"""
        if remove_from_portfolio(index):
            messagebox.showinfo("Success", "Stock removed from portfolio")
            # Refresh the entire portfolio view to recalculate values
            self.show_portfolio()

    def display_search_history(self, container):
        """Display recent search history"""
        history = load_search_history()

        if not history:
            return

        history_frame = ctk.CTkFrame(container, fg_color="#1A1A1A", corner_radius=12)
        history_frame.pack(fill="x", pady=(0, 15))

        ctk.CTkLabel(
            history_frame,
            text="🕒 Recent Searches",
            font=("Arial", 16, "bold")
        ).pack(anchor="w", padx=15, pady=(12, 8))

        for item in history[:5]:  # Show last 5
            item_btn = ctk.CTkButton(
                history_frame,
                text=f"{item['symbol']} - {item['name']}",
                font=("Arial", 13),
                fg_color="#2A2A2A",
                hover_color="#3A3A3A",
                anchor="w",
                command=lambda s=item['symbol']: self.show_stock_detail(s)
            )
            item_btn.pack(fill="x", padx=15, pady=3)

        ctk.CTkLabel(history_frame, text="", height=10).pack()  # Spacing

    def toggle_theme(self):
        """Toggle between dark and light mode"""
        self.current_theme = "light" if self.current_theme == "dark" else "dark"
        ctk.set_appearance_mode(self.current_theme)

        # Save setting
        self.settings['theme'] = self.current_theme
        save_settings(self.settings)

        # Refresh screen
        self.show_welcome_screen()
        messagebox.showinfo("Theme Changed", f"Switched to {self.current_theme.title()} mode")

    def create_spinner(self, parent):
        """Create animated loading spinner"""
        spinner_frame = ctk.CTkFrame(parent, fg_color="transparent")
        spinner_frame.pack(pady=20)

        spinner_label = ctk.CTkLabel(
            spinner_frame,
            text="●○○",
            font=("Arial", 24),
            text_color="#4A9EAF"
        )
        spinner_label.pack()

        loading_text = ctk.CTkLabel(
            spinner_frame,
            text="Loading...",
            font=("Arial", 14),
            text_color="gray"
        )
        loading_text.pack()

        # Animate spinner
        self.animate_spinner(spinner_label, 0)

        return spinner_frame

    def animate_spinner(self, label, state):
        """Animate the spinner"""
        try:
            if not label.winfo_exists():
                return

            spinner_states = ["●○○", "○●○", "○○●", "○●○"]
            label.configure(text=spinner_states[state % len(spinner_states)])
            self.after(200, lambda: self.animate_spinner(label, state + 1))
        except Exception:
            # Widget was destroyed, stop animation
            return

    def show_stock_comparison(self):
        """Display stock comparison interface"""
        self.clear_window()

        # Header
        header = ctk.CTkFrame(self, height=90, fg_color="#1A1A1A")
        header.pack(fill="x", padx=0, pady=0)

        back_btn = ctk.CTkButton(
            header,
            text="← Back",
            width=120,
            height=40,
            command=self.show_welcome_screen,
            corner_radius=10,
            fg_color="#2A2A2A",
            hover_color="#3A3A3A"
        )
        back_btn.pack(side="left", padx=20, pady=25)

        title = ctk.CTkLabel(
            header,
            text="⚖️ Compare Stocks",
            font=("Arial", 32, "bold"),
            text_color="#4A9EAF"
        )
        title.pack(side="left", padx=20, pady=25)

        # Input frame
        input_frame = ctk.CTkFrame(self, fg_color="#1A1A1A")
        input_frame.pack(fill="x", padx=20, pady=20)

        ctk.CTkLabel(
            input_frame,
            text="Enter stock symbols to compare:",
            font=("Arial", 14, "bold")
        ).pack(side="left", padx=20, pady=15)

        stock1_entry = ctk.CTkEntry(
            input_frame,
            placeholder_text="Stock 1 (e.g., Apple or AAPL)",
            width=220,
            height=40,
            font=("Arial", 14)
        )
        stock1_entry.pack(side="left", padx=10, pady=15)

        stock2_entry = ctk.CTkEntry(
            input_frame,
            placeholder_text="Stock 2 (e.g., Microsoft or MSFT)",
            width=220,
            height=40,
            font=("Arial", 14)
        )
        stock2_entry.pack(side="left", padx=10, pady=15)

        stock3_entry = ctk.CTkEntry(
            input_frame,
            placeholder_text="Stock 3 (optional)",
            width=220,
            height=40,
            font=("Arial", 14)
        )
        stock3_entry.pack(side="left", padx=10, pady=15)

        # Results container
        results_container = ctk.CTkScrollableFrame(self, fg_color="#0A0A0A")
        results_container.pack(expand=True, fill="both", padx=20, pady=20)

        def compare_stocks():
            inputs = [
                stock1_entry.get().strip(),
                stock2_entry.get().strip(),
                stock3_entry.get().strip()
            ]
            inputs = [s for s in inputs if s]  # Remove empty

            if len(inputs) < 2:
                messagebox.showerror("Error", "Please enter at least 2 stocks to compare")
                return

            # Convert names to symbols
            symbols = []
            for inp in inputs:
                # If it's already uppercase and short, use it as symbol
                if inp.isupper() and len(inp) <= 5:
                    symbols.append(inp)
                else:
                    # Otherwise, find the symbol
                    symbol = find_symbol(inp)
                    if symbol:
                        symbols.append(symbol)
                    else:
                        messagebox.showerror("Error", f"Could not find stock: {inp}")
                        return

            self.display_comparison(symbols, results_container)

        compare_btn = ctk.CTkButton(
            input_frame,
            text="Compare",
            width=140,
            height=40,
            font=("Arial", 14, "bold"),
            fg_color="#4A9EAF",
            hover_color="#3D8595",
            command=compare_stocks
        )
        compare_btn.pack(side="left", padx=10, pady=15)

    def display_comparison(self, symbols, container):
        """Display side-by-side comparison of stocks"""
        # Clear container
        for widget in container.winfo_children():
            widget.destroy()

        loading = ctk.CTkLabel(
            container,
            text=f"Comparing {', '.join(symbols)}...",
            font=("Arial", 16)
        )
        loading.pack(pady=20)

        def fetch_all_data():
            stocks_data = []
            for symbol in symbols:
                try:
                    print(f"Fetching data for {symbol}...")

                    # Fetch each data type with error handling
                    price = None
                    info = None
                    metrics = None
                    recommendation = None

                    try:
                        price = get_stock_price(symbol)
                        print(f"{symbol} - Price: {price}")
                    except Exception as e:
                        print(f"Error fetching price for {symbol}: {e}")

                    try:
                        info = get_info_company(symbol)
                        print(f"{symbol} - Info: {info}")
                    except Exception as e:
                        print(f"Error fetching info for {symbol}: {e}")

                    try:
                        metrics = get_metrics(symbol)
                        print(f"{symbol} - Metrics: {metrics}")
                    except Exception as e:
                        print(f"Error fetching metrics for {symbol}: {e}")

                    try:
                        recommendation = get_recommendation_trends(symbol)
                        print(f"{symbol} - Recommendation: {recommendation}")
                    except Exception as e:
                        print(f"Error fetching recommendation for {symbol}: {e}")

                    data = {
                        'symbol': symbol,
                        'price': price,
                        'info': info,
                        'metrics': metrics,
                        'recommendation': recommendation
                    }
                    stocks_data.append(data)

                except Exception as e:
                    print(f"Error processing {symbol}: {e}")
                    # Add empty data for this symbol
                    stocks_data.append({
                        'symbol': symbol,
                        'price': None,
                        'info': None,
                        'metrics': None,
                        'recommendation': None
                    })

            print(f"Total stocks data collected: {len(stocks_data)}")
            self.after(0, lambda: self.show_comparison_results(stocks_data, container, loading))

        threading.Thread(target=fetch_all_data, daemon=True).start()

    def show_comparison_results(self, stocks_data, container, loading_label):
        """Show comparison results in a table format"""
        loading_label.destroy()

        if not stocks_data or len(stocks_data) == 0:
            ctk.CTkLabel(
                container,
                text="No data available for comparison",
                font=("Arial", 16),
                text_color="gray"
            ).pack(pady=20)
            return

        # Create header
        header_frame = ctk.CTkFrame(container, fg_color="#1A1A1A", corner_radius=10)
        header_frame.pack(fill="x", pady=(0, 15))

        ctk.CTkLabel(
            header_frame,
            text="Metric",
            font=("Arial", 16, "bold"),
            width=200
        ).grid(row=0, column=0, padx=15, pady=15, sticky="w")

        for i, stock in enumerate(stocks_data):
            ctk.CTkLabel(
                header_frame,
                text=stock.get('symbol', 'Unknown'),
                font=("Arial", 18, "bold"),
                text_color="#4A9EAF",
                width=200
            ).grid(row=0, column=i + 1, padx=15, pady=15)

        # Comparison rows
        metrics_to_compare = [
            ("Current Price",
             lambda d: f"${d.get('price', {}).get('c', 0):.2f}" if d.get('price') and d['price'].get('c') else "N/A"),
            ("Change %", lambda
                d: f"{((d.get('price', {}).get('c', 0) - d.get('price', {}).get('pc', 1)) / d.get('price', {}).get('pc', 1) * 100):.2f}%" if d.get(
                'price') and d['price'].get('pc') and d['price'].get('c') else "N/A"),
            ("Market Cap",
             lambda d: f"${d.get('info', {}).get('marketCapitalization', 0):.2f}B" if d.get('info') and d['info'].get(
                 'marketCapitalization') else "N/A"),
            ("Industry", lambda d: d.get('info', {}).get('finnhubIndustry', 'N/A') if d.get('info') else "N/A"),
            ("Momentum %",
             lambda d: f"{d.get('metrics', {}).get('Momentum %', 0):.2f}%" if d.get('metrics') and d['metrics'].get(
                 'Momentum %') is not None else "N/A"),
            ("Volatility %",
             lambda d: f"{d.get('metrics', {}).get('Volatility %', 0):.2f}%" if d.get('metrics') and d['metrics'].get(
                 'Volatility %') is not None else "N/A"),
            ("Recommendation",
             lambda d: d.get('recommendation', {}).get('suggestion', 'N/A') if d.get('recommendation') and isinstance(
                 d['recommendation'], dict) else "N/A"),
        ]

        for row_idx, (metric_name, value_func) in enumerate(metrics_to_compare, start=1):
            row_frame = ctk.CTkFrame(container, fg_color="#1E1E1E", corner_radius=10)
            row_frame.pack(fill="x", pady=5)

            ctk.CTkLabel(
                row_frame,
                text=metric_name,
                font=("Arial", 14, "bold"),
                text_color="gray",
                width=200
            ).grid(row=0, column=0, padx=15, pady=12, sticky="w")

            for col_idx, stock_data in enumerate(stocks_data):
                try:
                    value = value_func(stock_data)
                    color = "white"

                    # Color coding for specific metrics
                    if "Change %" in metric_name and value != "N/A":
                        color = "#00FF00" if float(value.replace('%', '')) >= 0 else "#FF4444"
                    elif "Recommendation" in metric_name:
                        if "Buy" in value:
                            color = "#00FF00"
                        elif "Sell" in value:
                            color = "#FF4444"
                        elif "Hold" in value:
                            color = "#FFD700"

                    ctk.CTkLabel(
                        row_frame,
                        text=value,
                        font=("Arial", 14),
                        text_color=color,
                        width=200
                    ).grid(row=0, column=col_idx + 1, padx=15, pady=12)
                except:
                    ctk.CTkLabel(
                        row_frame,
                        text="N/A",
                        font=("Arial", 14),
                        text_color="gray",
                        width=200
                    ).grid(row=0, column=col_idx + 1, padx=15, pady=12)
