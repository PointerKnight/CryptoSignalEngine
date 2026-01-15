import pandas as pd
import numpy as np
from typing import Dict, List, Tuple
from .indicators import calculate_atr

def calculate_pivot_points(data: pd.DataFrame) -> Dict:
    recent_data = data.tail(1)
    high = recent_data['high'].iloc[-1]
    low = recent_data['low'].iloc[-1]
    close = recent_data['close'].iloc[-1]
    pivot = (high + low + close) / 3
    r1 = 2 * pivot - low
    r2 = pivot + (high - low)
    r3 = high + 2 * (pivot - low)
    s1 = 2 * pivot - high
    s2 = pivot - (high - low)
    s3 = low - 2 * (high - pivot)
    return {
        'pivot': pivot,
        'resistance': [r1, r2, r3],
        'support': [s1, s2, s3]
    }

def calculate_fractal_levels(data: pd.DataFrame, window: int = 5) -> Dict:
    recent_data = data.tail(100)
    highs = recent_data['high']
    lows = recent_data['low']
    resistance_levels = []
    support_levels = []
    for i in range(window, len(highs) - window):
        is_fractal_high = True
        for j in range(i - window, i + window + 1):
            if j != i and highs.iloc[j] >= highs.iloc[i]:
                is_fractal_high = False
                break
        if is_fractal_high:
            resistance_levels.append(highs.iloc[i])
        is_fractal_low = True
        for j in range(i - window, i + window + 1):
            if j != i and lows.iloc[j] <= lows.iloc[i]:
                is_fractal_low = False
                break
        if is_fractal_low:
            support_levels.append(lows.iloc[i])
    return {
        'resistance': resistance_levels,
        'support': support_levels
    }

def calculate_volume_levels(data: pd.DataFrame) -> Dict:
    recent_data = data.tail(100)
    price_levels = {}
    for _, row in recent_data.iterrows():
        price_range = round(row['close'], -1)
        if price_range not in price_levels:
            price_levels[price_range] = 0
        price_levels[price_range] += row['volume']
    sorted_levels = sorted(price_levels.items(), key=lambda x: x[1], reverse=True)
    current_price = data['close'].iloc[-1]
    resistance_levels = [level for level, vol in sorted_levels if level > current_price][:3]
    support_levels = [level for level, vol in sorted_levels if level < current_price][:3]
    return {
        'resistance': resistance_levels,
        'support': support_levels
    }

def calculate_fibonacci_levels(data: pd.DataFrame) -> Dict:
    recent_data = data.tail(100)
    swing_high = recent_data['high'].max()
    swing_low = recent_data['low'].min()
    diff = swing_high - swing_low
    return {
        'resistance': [
            swing_low + 0.236 * diff,
            swing_low + 0.382 * diff,
            swing_low + 0.500 * diff,
            swing_low + 0.618 * diff,
            swing_low + 0.786 * diff,
            swing_high
        ],
        'support': [
            swing_high - 0.236 * diff,
            swing_high - 0.382 * diff,
            swing_high - 0.500 * diff,
            swing_high - 0.618 * diff,
            swing_high - 0.786 * diff,
            swing_low
        ]
    }

def filter_and_rank_levels(levels: List[float], current_price: float, level_type: str) -> List[float]:
    if not levels:
        return []
    unique_levels = list(set(levels))
    if level_type == 'resistance':
        relevant_levels = [level for level in unique_levels if level > current_price]
        relevant_levels.sort()
    else:
        relevant_levels = [level for level in unique_levels if level < current_price]
        relevant_levels.sort(reverse=True)
    grouped_levels = []
    for level in relevant_levels:
        if not grouped_levels:
            grouped_levels.append(level)
        else:
            is_close = False
            for existing_level in grouped_levels:
                if abs(level - existing_level) / existing_level < 0.01:
                    is_close = True
                    break
            if not is_close:
                grouped_levels.append(level)
    return grouped_levels

def calculate_support_resistance(data: pd.DataFrame) -> Dict:
    current_price = data['close'].iloc[-1]
    pivot_points = calculate_pivot_points(data)
    fractal_levels = calculate_fractal_levels(data)
    volume_levels = calculate_volume_levels(data)
    fib_levels = calculate_fibonacci_levels(data)
    all_resistance = (
        pivot_points['resistance'] +
        fractal_levels['resistance'] +
        volume_levels['resistance'] +
        fib_levels['resistance']
    )
    all_support = (
        pivot_points['support'] +
        fractal_levels['support'] +
        volume_levels['support'] +
        fib_levels['support']
    )
    return {
        'current_price': current_price,
        'resistance_levels': filter_and_rank_levels(all_resistance, current_price, 'resistance'),
        'support_levels': filter_and_rank_levels(all_support, current_price, 'support'),
        'pivot_points': pivot_points,
        'fibonacci_levels': fib_levels
    }

def calculate_optimal_entry_price(data: pd.DataFrame, signals: Dict, overall_signal: Dict) -> Dict:
    current_price = data['close'].iloc[-1]
    sr_data = signals.get('Support_Resistance', {})
    resistance_levels = sr_data.get('resistance_levels', [])
    support_levels = sr_data.get('support_levels', [])
    atr = calculate_atr(data, 14)
    atr_current = atr.iloc[-1]
    entry_levels = []
    ma_signals = signals.get('Moving_Averages', {})
    if ma_signals:
        for name in ['sma_20', 'sma_50', 'ema_20', 'hull_ma_21']:
            val = ma_signals.get(name, 0)
            if val > 0: entry_levels.append((name.upper(), val))
    bb_signals = signals.get('Bollinger_Bands', {})
    if bb_signals:
        for name in ['upper', 'lower']:
            val = bb_signals.get(name, 0)
            if val > 0: entry_levels.append((f'BB_{name.capitalize()}', val))
    for key in ['Supertrend', 'Parabolic_SAR']:
        val = signals.get(key, {}).get('value', 0)
        if val > 0: entry_levels.append((key, val))
    ichimoku = signals.get('Ichimoku', {})
    for name in ['tenkan_sen', 'kijun_sen']:
        val = ichimoku.get(name, 0)
        if val > 0: entry_levels.append((name.capitalize(), val))
    if overall_signal['signal'] == 'BUY':
        potential_entries = []
        for level in support_levels[:3]:
            if level < current_price:
                potential_entries.append(('Support', level, (current_price - level) / current_price * 100))
        for name, level in entry_levels:
            if level < current_price:
                potential_entries.append((name, level, (current_price - level) / current_price * 100))
        potential_entries.sort(key=lambda x: x[2])
        if potential_entries:
            optimal_price = potential_entries[0][1]
            entry_reason = potential_entries[0][0]
            if overall_signal['strength'] == 'Very Strong':
                optimal_price = min(optimal_price + atr_current * 0.25, current_price - atr_current * 0.1)
            elif overall_signal['strength'] == 'Strong':
                optimal_price = min(optimal_price + atr_current * 0.15, current_price - atr_current * 0.05)
        else:
            optimal_price = current_price - (atr_current * 0.1)
            entry_reason = "Current_Price_Discount"
        stop_loss = optimal_price - (atr_current * 2)
        tp1, tp2, tp3 = optimal_price + atr_current * 1.5, optimal_price + atr_current * 3, optimal_price + atr_current * 5
        if resistance_levels:
            tp1 = min(tp1, resistance_levels[0] * 0.99)
            if len(resistance_levels) > 1: tp2 = min(tp2, resistance_levels[1] * 0.99)
            if len(resistance_levels) > 2: tp3 = min(tp3, resistance_levels[2] * 0.99)
    elif overall_signal['signal'] == 'SELL':
        potential_entries = []
        for level in resistance_levels[:3]:
            if level > current_price:
                potential_entries.append(('Resistance', level, (level - current_price) / current_price * 100))
        for name, level in entry_levels:
            if level > current_price:
                potential_entries.append((name, level, (level - current_price) / current_price * 100))
        potential_entries.sort(key=lambda x: x[2])
        if potential_entries:
            optimal_price = potential_entries[0][1]
            entry_reason = potential_entries[0][0]
            if overall_signal['strength'] == 'Very Strong':
                optimal_price = max(optimal_price - atr_current * 0.25, current_price + atr_current * 0.1)
            elif overall_signal['strength'] == 'Strong':
                optimal_price = max(optimal_price - atr_current * 0.15, current_price + atr_current * 0.05)
        else:
            optimal_price = current_price + (atr_current * 0.1)
            entry_reason = "Current_Price_Premium"
        stop_loss = optimal_price + (atr_current * 2)
        tp1, tp2, tp3 = optimal_price - atr_current * 1.5, optimal_price - atr_current * 3, optimal_price - atr_current * 5
        if support_levels:
            tp1 = max(tp1, support_levels[0] * 1.01)
            if len(support_levels) > 1: tp2 = max(tp2, support_levels[1] * 1.01)
            if len(support_levels) > 2: tp3 = max(tp3, support_levels[2] * 1.01)
    else:
        return {
            'signal': 'NEUTRAL', 'recommendation': 'Wait for clearer signals',
            'current_price': current_price, 'optimal_entry': current_price,
            'entry_reason': 'No clear direction', 'stop_loss': None,
            'take_profit_levels': [], 'risk_reward_ratio': 0, 'position_size_suggestion': 0
        }
    risk = abs(optimal_price - stop_loss)
    reward = abs(tp1 - optimal_price)
    rr = reward / risk if risk > 0 else 0
    base_size = 100 * (overall_signal['confidence'] / 100)
    pos_size = base_size * (1.5 if rr >= 3 else 1.2 if rr >= 2 else 1.0 if rr >= 1.5 else 0.7)
    return {
        'signal': overall_signal['signal'], 'current_price': current_price,
        'optimal_entry': optimal_price, 'entry_reason': entry_reason,
        'distance_to_entry': abs(current_price - optimal_price) / current_price * 100,
        'stop_loss': stop_loss, 'take_profit_levels': [tp1, tp2, tp3],
        'risk_reward_ratio': rr, 'position_size_suggestion': pos_size, 'atr_value': atr_current
    }

def calculate_overall_signal(signals: Dict) -> Dict:
    if not signals: return {'signal': 'NEUTRAL', 'strength': 'Weak', 'confidence': 0}
    weights = {
        'Moving_Averages': 2.5, 'Supertrend': 2.2, 'Ichimoku': 2.0, 'MACD': 1.9,
        'ADX': 1.8, 'Parabolic_SAR': 1.6, 'RSI': 1.5, 'Elder_Ray': 1.5, 'TSI': 1.4,
        'Bollinger_Bands': 1.3, 'Money_Flow_Index': 1.3, 'Force_Index': 1.3,
        'PPO': 1.2, 'KDJ': 1.2, 'Stochastic_Oscillator': 1.2, 'CCI': 1.2,
        'StochRSI': 1.2, 'CMO': 1.2, 'Aroon': 1.1, 'Williams_R': 1.1,
        'Ultimate_Oscillator': 1.1, 'Coppock_Curve': 1.1, 'Keltner_Channel': 1.0,
        'Donchian_Channel': 1.0, 'Ease_of_Movement': 1.0, 'Volume': 1.0, 'ATR': 0.8
    }
    buy_score = sell_score = total_weight = 0
    for ind, data in signals.items():
        if ind in weights and 'signal' in data:
            w = weights[ind]
            total_weight += w
            mult = 2 if data['strength'] == 'Strong' else 1.5 if data['strength'] == 'Moderate' else 1
            if data['signal'] == 'BUY': buy_score += w * mult
            elif data['signal'] == 'SELL': sell_score += w * mult
    if buy_score > sell_score * 1.2:
        sig, conf = 'BUY', (buy_score / (buy_score + sell_score)) * 100
    elif sell_score > buy_score * 1.2:
        sig, conf = 'SELL', (sell_score / (buy_score + sell_score)) * 100
    else: sig, conf = 'NEUTRAL', 50
    strength = 'Very Strong' if conf > 80 else 'Strong' if conf > 65 else 'Moderate' if conf > 55 else 'Weak'
    return {'signal': sig, 'strength': strength, 'confidence': conf, 'buy_score': buy_score, 'sell_score': sell_score}
