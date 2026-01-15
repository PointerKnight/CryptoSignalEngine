import pandas as pd
from binance.client import Client
from colorama import Fore
from .indicators import *
from .analysis import calculate_support_resistance, calculate_overall_signal, calculate_optimal_entry_price
from ..utils.display import display_results, save_results

class BinanceTrader:
    def __init__(self, api_key=None, api_secret=None):
        try:
            self.client = Client(api_key, api_secret)
            self.client.ping()
            print(f"{Fore.GREEN}✓ Connected to Binance API successfully!")
        except Exception:
            print(f"{Fore.YELLOW}⚠ Using public API (no keys provided)")
            self.client = Client()

    def get_klines_data(self, symbol, interval, limit=500):
        try:
            print(f"{Fore.CYAN} Fetching {symbol} data for {interval} timeframe...")
            klines = self.client.get_klines(symbol=symbol, interval=interval, limit=limit)
            df = pd.DataFrame(klines, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume', 'close_time', 'quote_asset_volume', 'number_of_trades', 'taker_buy_base_asset_volume', 'taker_buy_quote_asset_volume', 'ignore'])
            df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
            for col in ['open', 'high', 'low', 'close', 'volume']: df[col] = df[col].astype(float)
            df.set_index('timestamp', inplace=True)
            return df
        except Exception as e:
            print(f"{Fore.RED}Error fetching data: {e}")
            return pd.DataFrame()

    def run_analysis(self, symbol='BTCUSDT', timeframe='1h', limit=500):
        data = self.get_klines_data(symbol, timeframe, limit)
        if data.empty: return
        
        current_price = data['close'].iloc[-1]
        signals = {}
        
        rsi = calculate_rsi(data)
        rsi_val = rsi.iloc[-1]
        signals['RSI'] = {'value': rsi_val, 'signal': 'SELL' if rsi_val > 70 else 'BUY' if rsi_val < 30 else 'SELL' if rsi_val > 60 else 'BUY' if rsi_val < 40 else 'NEUTRAL', 'strength': 'Strong' if rsi_val > 70 or rsi_val < 30 else 'Moderate' if rsi_val > 60 or rsi_val < 40 else 'Weak'}
        
        sk, sd = calculate_stoch_rsi(data)
        skc, sdc = sk.iloc[-1], sd.iloc[-1]
        signals['StochRSI'] = {'k_value': skc, 'd_value': sdc, 'signal': 'SELL' if skc > 80 and sdc > 80 else 'BUY' if skc < 20 and sdc < 20 else 'BUY' if skc > sdc else 'SELL', 'strength': 'Strong' if (skc > 80 and sdc > 80) or (skc < 20 and sdc < 20) else 'Moderate'}
        
        ma_data = calculate_multiple_moving_averages(data)
        curr_mas = {k: v.iloc[-1] for k, v in ma_data.items()}
        total_score = 0
        if current_price > curr_mas['sma_5'] > curr_mas['sma_10'] > curr_mas['sma_20']: total_score += 3
        elif current_price < curr_mas['sma_5'] < curr_mas['sma_10'] < curr_mas['sma_20']: total_score -= 3
        if curr_mas['sma_20'] > curr_mas['sma_50'] > curr_mas['sma_100']: total_score += 3
        elif curr_mas['sma_20'] < curr_mas['sma_50'] < curr_mas['sma_100']: total_score -= 3
        signals['Moving_Averages'] = {'total_score': total_score, 'sma_20': curr_mas['sma_20'], 'sma_50': curr_mas['sma_50'], 'ema_20': curr_mas['ema_20'], 'hull_ma_21': curr_mas['hull_ma_21'], 'signal': 'BUY' if total_score > 0 else 'SELL' if total_score < 0 else 'NEUTRAL', 'strength': 'Strong' if abs(total_score) >= 3 else 'Moderate' if abs(total_score) >= 1 else 'Weak'}
        
        ml, ms, mh = calculate_macd(data)
        mlc, msc, mhc = ml.iloc[-1], ms.iloc[-1], mh.iloc[-1]
        signals['MACD'] = {'macd': mlc, 'signal': msc, 'histogram': mhc, 'signal': 'BUY' if mlc > msc and mhc > 0 else 'SELL' if mlc < msc and mhc < 0 else 'BUY' if mlc > msc else 'SELL', 'strength': 'Strong' if abs(mhc) > 0 else 'Moderate'}
        
        bu, bl, bm = calculate_bollinger_bands(data)
        buc, blc, bmc = bu.iloc[-1], bl.iloc[-1], bm.iloc[-1]
        signals['Bollinger_Bands'] = {'upper': buc, 'lower': blc, 'middle': bmc, 'signal': 'SELL' if current_price > buc else 'BUY' if current_price < blc else 'BUY' if current_price > bmc else 'SELL', 'strength': 'Strong' if current_price > buc or current_price < blc else 'Moderate'}
        
        k, d, j = calculate_kdj(data)
        jc = j.iloc[-1]
        signals['KDJ'] = {'k': k.iloc[-1], 'd': d.iloc[-1], 'j': jc, 'signal': 'SELL' if jc > 100 else 'BUY' if jc < 0 else 'BUY' if k.iloc[-1] > d.iloc[-1] else 'SELL', 'strength': 'Strong' if jc > 100 or jc < 0 else 'Moderate'}
        
        vol = calculate_volume_indicators(data)
        ratio = vol['current_volume'] / vol['avg_volume']
        signals['Volume'] = {'current': vol['current_volume'], 'average': vol['avg_volume'], 'ratio': ratio, 'signal': 'BUY' if ratio > 1 else 'SELL', 'strength': 'Strong' if ratio > 2 else 'Moderate'}
        
        signals['Support_Resistance'] = calculate_support_resistance(data)
        overall = calculate_overall_signal(signals)
        entry = calculate_optimal_entry_price(data, signals, overall)
        
        display_results(symbol, timeframe, signals, overall, entry)
        save_results(symbol, timeframe, signals, overall)
