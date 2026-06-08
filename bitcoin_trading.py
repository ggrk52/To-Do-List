import pandas as pd
import numpy as np

def simulate_bitcoin_prices(days=60, start_price=60000, mu=0.001, sigma=0.04):
    """Simulate Bitcoin prices using Geometric Brownian Motion."""
    prices = [start_price]
    for _ in range(1, days):
        dt = 1
        Z = np.random.normal(0, 1)
        price = prices[-1] * np.exp((mu - 0.5 * sigma**2) * dt + sigma * np.sqrt(dt) * Z)
        prices.append(price)

    dates = pd.date_range(start='2023-01-01', periods=days)
    df = pd.DataFrame({'Date': dates, 'Price': prices})
    return df

def run_trading_simulation(df):
    # Calculate Moving Averages
    df['7_MA'] = df['Price'].rolling(window=7).mean()
    df['30_MA'] = df['Price'].rolling(window=30).mean()

    # Starting portfolio
    initial_cash = 100000
    cash = initial_cash
    btc_holdings = 0

    print("--- Daily Ledger ---")
    trades_executed = 0

    for i in range(1, len(df)):
        if pd.isna(df['30_MA'].iloc[i]) or pd.isna(df['30_MA'].iloc[i-1]):
            continue

        prev_7_ma = df['7_MA'].iloc[i-1]
        prev_30_ma = df['30_MA'].iloc[i-1]
        curr_7_ma = df['7_MA'].iloc[i]
        curr_30_ma = df['30_MA'].iloc[i]

        current_price = df['Price'].iloc[i]
        current_date = df['Date'].iloc[i].strftime('%Y-%m-%d')

        # Golden Cross (Buy Signal): 7-day MA crosses above 30-day MA
        if prev_7_ma <= prev_30_ma and curr_7_ma > curr_30_ma:
            if cash > 0:
                btc_to_buy = cash / current_price
                btc_holdings += btc_to_buy
                print(f"{current_date}: BUY  {btc_to_buy:.4f} BTC at ${current_price:,.2f} | Total Cost: ${cash:,.2f}")
                cash = 0
                trades_executed += 1

        # Death Cross (Sell Signal): 7-day MA crosses below 30-day MA
        elif prev_7_ma >= prev_30_ma and curr_7_ma < curr_30_ma:
            if btc_holdings > 0:
                sale_revenue = btc_holdings * current_price
                cash += sale_revenue
                print(f"{current_date}: SELL {btc_holdings:.4f} BTC at ${current_price:,.2f} | Total Revenue: ${sale_revenue:,.2f}")
                btc_holdings = 0
                trades_executed += 1

    if trades_executed == 0:
        print("No trades executed during this period.")

    # Calculate final portfolio performance
    final_price = df['Price'].iloc[-1]
    final_portfolio_value = cash + (btc_holdings * final_price)
    roi = ((final_portfolio_value - initial_cash) / initial_cash) * 100

    print("\n--- Final Portfolio Performance ---")
    print(f"Initial Investment: ${initial_cash:,.2f}")
    print(f"Final Cash Balance: ${cash:,.2f}")
    print(f"Final BTC Holdings: {btc_holdings:.4f} BTC (Value: ${btc_holdings * final_price:,.2f})")
    print(f"Final Portfolio Value: ${final_portfolio_value:,.2f}")
    print(f"Return on Investment (ROI): {roi:.2f}%")

if __name__ == "__main__":
    # Simulate realistic 60 days of data
    df_prices = simulate_bitcoin_prices(days=60)
    run_trading_simulation(df_prices)
