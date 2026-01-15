import json
from datetime import datetime
from typing import Dict
from colorama import Fore
from tabulate import tabulate

def format_indicator_values(indicator: str, data: Dict) -> str:
    if indicator == 'RSI': return f"RSI: {data['value']:.2f}"
    if indicator == 'StochRSI': return f"K: {data['k_value']:.2f}, D: {data['d_value']:.2f}"
    if indicator == 'Moving_Averages': return f"SMA20: {data['sma_20']:.4f}, SMA50: {data['sma_50']:.4f}"
    if indicator == 'MACD': return f"MACD: {data['macd']:.6f}, Signal: {data['signal']:.6f}"
    if indicator == 'Bollinger_Bands': return f"Upper: {data['upper']:.4f}, Lower: {data['lower']:.4f}"
    if indicator == 'KDJ': return f"K: {data['k']:.2f}, D: {data['d']:.2f}, J: {data['j']:.2f}"
    if indicator == 'Volume': return f"Ratio: {data['ratio']:.2f}x"
    if indicator == 'Williams_R': return f"Williams %R: {data['value']:.2f}"
    if indicator == 'CCI': return f"CCI: {data['value']:.2f}"
    if indicator == 'ADX': return f"ADX: {data['adx']:.2f}, +DI: {data['adx_pos']:.2f}, -DI: {data['adx_neg']:.2f}"
    if indicator == 'Parabolic_SAR': return f"SAR: {data['value']:.4f}"
    if indicator == 'Money_Flow_Index': return f"MFI: {data['value']:.2f}"
    if indicator == 'Ultimate_Oscillator': return f"UO: {data['value']:.2f}"
    if indicator == 'Stochastic_Oscillator': return f"K: {data['k_value']:.2f}, D: {data['d_value']:.2f}"
    if indicator == 'ATR': return f"ATR: {data['value']:.4f}, Avg: {data['average']:.4f}"
    if indicator == 'Aroon': return f"Up: {data['up']:.2f}, Down: {data['down']:.2f}"
    if indicator == 'Ichimoku': return f"Tenkan: {data['tenkan_sen']:.4f}, Kijun: {data['kijun_sen']:.4f}"
    return "N/A"

def display_results(symbol: str, timeframe: str, signals: Dict, overall: Dict, entry_analysis: Dict):
    print(f"\n{Fore.CYAN}{'='*80}")
    print(f"{Fore.CYAN} TRADING ANALYSIS REPORT")
    print(f"{Fore.CYAN}{'='*80}")
    print(f"{Fore.WHITE}Symbol: {Fore.YELLOW}{symbol}")
    print(f"{Fore.WHITE}Timeframe: {Fore.YELLOW}{timeframe}")
    print(f"{Fore.WHITE}Analysis Time: {Fore.YELLOW}{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{Fore.WHITE}Current Price: {Fore.YELLOW}{signals.get('Support_Resistance', {}).get('current_price', 'N/A')}")
    print(f"\n{Fore.CYAN} OVERALL SIGNAL")
    print(f"{Fore.CYAN}{'-'*50}")
    sig_color = Fore.GREEN if overall['signal'] == 'BUY' else Fore.RED if overall['signal'] == 'SELL' else Fore.YELLOW
    print(f"{sig_color}Signal: {overall['signal']}")
    print(f"{Fore.WHITE}Strength: {overall['strength']}")
    print(f"{Fore.WHITE}Confidence: {overall['confidence']:.1f}%")
    print(f"\n{Fore.CYAN} INDIVIDUAL INDICATORS")
    print(f"{Fore.CYAN}{'-'*50}")
    indicator_signals = []
    for indicator, data in signals.items():
        if indicator == 'Support_Resistance' or 'signal' not in data: continue
        sig_color_icon = "🟢" if data['signal'] == 'BUY' else "🔴" if data['signal'] == 'SELL' else "🟡"
        indicator_signals.append({
            'name': indicator.replace('_', ' '),
            'signal': data['signal'],
            'icon': sig_color_icon,
            'strength': data['strength'],
            'values': format_indicator_values(indicator, data),
            'sort': 1 if data['signal'] == 'BUY' else 2 if data['signal'] == 'NEUTRAL' else 3,
            'strength_sort': 1 if data['strength'] == 'Very Strong' else 2 if data['strength'] == 'Strong' else 3 if data['strength'] == 'Moderate' else 4
        })
    indicator_signals.sort(key=lambda x: (x['sort'], x['strength_sort']))
    table = [[i['name'], f"{i['icon']} {i['signal']}", i['strength'], i['values']] for i in indicator_signals]
    print(tabulate(table, headers=['Indicator', 'Signal', 'Strength', 'Values'], tablefmt='grid'))
    if 'Support_Resistance' in signals:
        sr = signals['Support_Resistance']
        print(f"\n{Fore.CYAN} SUPPORT & RESISTANCE LEVELS")
        print(f"{Fore.CYAN}{'-'*50}")
        print(f"{Fore.WHITE}Current Price: {Fore.YELLOW}{sr['current_price']:.4f}")
        for i, lvl in enumerate(sr['resistance_levels'], 1):
            dist = (lvl - sr['current_price']) / sr['current_price'] * 100
            print(f"{Fore.RED}   R{i}: {lvl:.4f} (+{dist:.2f}%)")
        for i, lvl in enumerate(sr['support_levels'], 1):
            dist = (sr['current_price'] - lvl) / sr['current_price'] * 100
            print(f"{Fore.GREEN}   S{i}: {lvl:.4f} (-{dist:.2f}%)")
    print(f"\n{Fore.CYAN} OPTIMAL ENTRY ANALYSIS")
    print(f"{Fore.CYAN}{'-'*50}")
    print(f"{Fore.WHITE}Current Price: {Fore.YELLOW}{entry_analysis['current_price']:.4f}")
    print(f"{Fore.WHITE}Optimal Entry: {Fore.CYAN}{entry_analysis['optimal_entry']:.4f}")
    print(f"{Fore.WHITE}Entry Reason: {Fore.MAGENTA}{entry_analysis['entry_reason']}")
    print(f"{Fore.WHITE}Distance: {Fore.YELLOW}{entry_analysis['distance_to_entry']:.2f}%")
    if entry_analysis['signal'] != 'NEUTRAL':
        print(f"{Fore.WHITE}Stop Loss: {Fore.RED}{entry_analysis['stop_loss']:.4f}")
        for i, tp in enumerate(entry_analysis['take_profit_levels'], 1):
            print(f"{Fore.WHITE}Take Profit {i}: {Fore.GREEN}{tp:.4f}")
        print(f"{Fore.WHITE}Risk/Reward: {Fore.CYAN}{entry_analysis['risk_reward_ratio']:.2f}")
    print(f"\n{Fore.CYAN💡 RECOMMENDATION")
    print(f"{Fore.CYAN}{'-'*50}")
    if overall['signal'] == 'BUY': print(f"{Fore.GREEN}📈 Consider BUYING at {entry_analysis['optimal_entry']:.4f}")
    elif overall['signal'] == 'SELL': print(f"{Fore.RED}📉 Consider SELLING at {entry_analysis['optimal_entry']:.4f}")
    else: print(f"{Fore.YELLOW} NEUTRAL - Wait for clearer signals")
    print(f"\n{Fore.CYAN}{'='*80}")

def save_results(symbol: str, timeframe: str, signals: Dict, overall: Dict):
    try:
        ts = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"analysis_{symbol}_{timeframe}_{ts}.json"
        with open(filename, 'w') as f:
            json.dump({'symbol': symbol, 'timeframe': timeframe, 'timestamp': datetime.now().isoformat(), 'overall': overall, 'indicators': signals}, f, indent=2, default=str)
        print(f"{Fore.GREEN}✓ Results saved to {filename}")
    except Exception as e:
        print(f"{Fore.RED} Error saving results: {e}")
