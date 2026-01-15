import sys
import os
from colorama import init, Fore
from src.core.trader import BinanceTrader
from config import Config

init(autoreset=True)

def main():
    print(f"{Fore.CYAN} Binance Trading Analysis Tool")
    print("=" * 50)
    
    api_key = Config.BINANCE_API_KEY
    api_secret = Config.BINANCE_API_SECRET
    
    symbol = input("Enter symbol (default BTCUSDT): ").strip().upper() or Config.DEFAULT_SYMBOL
    timeframe = input("Enter timeframe (1m, 5m, 15m, 1h, 4h, 1d) (default 1h): ").strip() or Config.DEFAULT_TIMEFRAME
    
    try:
        trader = BinanceTrader(api_key, api_secret)
        trader.run_analysis(symbol, timeframe)
    except KeyboardInterrupt:
        print(f"\n{Fore.YELLOW}  Analysis interrupted.")
    except Exception as e:
        print(f"{Fore.RED} Error: {e}")

if __name__ == "__main__":
    main()
