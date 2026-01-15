import pandas as pd
import numpy as np
import ta
from typing import Dict, Tuple, List

def calculate_rsi(data: pd.DataFrame, period: int = 14) -> pd.Series:
    return ta.momentum.RSIIndicator(data['close'], window=period).rsi()

def calculate_stoch_rsi(data: pd.DataFrame, period: int = 14) -> Tuple[pd.Series, pd.Series]:
    stoch_rsi = ta.momentum.StochRSIIndicator(data['close'], window=period)
    return stoch_rsi.stochrsi_k() * 100, stoch_rsi.stochrsi_d() * 100

def calculate_sma(data: pd.DataFrame, period: int = 20) -> pd.Series:
    return ta.trend.SMAIndicator(data['close'], window=period).sma_indicator()

def calculate_ema(data: pd.DataFrame, period: int = 20) -> pd.Series:
    return ta.trend.EMAIndicator(data['close'], window=period).ema_indicator()

def calculate_macd(data: pd.DataFrame) -> Tuple[pd.Series, pd.Series, pd.Series]:
    macd = ta.trend.MACD(data['close'])
    return macd.macd(), macd.macd_signal(), macd.macd_diff()

def calculate_bollinger_bands(data: pd.DataFrame, period: int = 20) -> Tuple[pd.Series, pd.Series, pd.Series]:
    bb = ta.volatility.BollingerBands(data['close'], window=period)
    return bb.bollinger_hband(), bb.bollinger_lband(), bb.bollinger_mavg()

def calculate_kdj(data: pd.DataFrame, period: int = 14, k_period: int = 3, d_period: int = 3) -> Tuple[pd.Series, pd.Series, pd.Series]:
    lowest_low = data['low'].rolling(window=period).min()
    highest_high = data['high'].rolling(window=period).max()
    raw_k = 100 * (data['close'] - lowest_low) / (highest_high - lowest_low)
    k = raw_k.rolling(window=k_period).mean()
    d = k.rolling(window=d_period).mean()
    j = 3 * k - 2 * d
    return k, d, j

def calculate_williams_r(data: pd.DataFrame, period: int = 14) -> pd.Series:
    return ta.momentum.WilliamsRIndicator(data['high'], data['low'], data['close'], lbp=period).williams_r()

def calculate_cci(data: pd.DataFrame, period: int = 20) -> pd.Series:
    return ta.trend.CCIIndicator(data['high'], data['low'], data['close'], window=period).cci()

def calculate_stochastic_oscillator(data: pd.DataFrame, period: int = 14) -> Tuple[pd.Series, pd.Series]:
    stoch = ta.momentum.StochasticOscillator(data['high'], data['low'], data['close'], window=period)
    return stoch.stoch(), stoch.stoch_signal()

def calculate_atr(data: pd.DataFrame, period: int = 14) -> pd.Series:
    return ta.volatility.AverageTrueRange(data['high'], data['low'], data['close'], window=period).average_true_range()

def calculate_adx(data: pd.DataFrame, period: int = 14) -> Tuple[pd.Series, pd.Series, pd.Series]:
    adx = ta.trend.ADXIndicator(data['high'], data['low'], data['close'], window=period)
    return adx.adx(), adx.adx_pos(), adx.adx_neg()

def calculate_parabolic_sar(data: pd.DataFrame) -> pd.Series:
    return ta.trend.PSARIndicator(data['high'], data['low'], data['close']).psar()

def calculate_ichimoku(data: pd.DataFrame) -> Dict:
    ichimoku = ta.trend.IchimokuIndicator(data['high'], data['low'])
    return {
        'tenkan_sen': ichimoku.ichimoku_conversion_line(),
        'kijun_sen': ichimoku.ichimoku_base_line(),
        'senkou_span_a': ichimoku.ichimoku_a(),
        'senkou_span_b': ichimoku.ichimoku_b(),
        'chikou_span': data['close'].shift(-26)
    }

def calculate_aroon(data: pd.DataFrame, period: int = 14) -> Tuple[pd.Series, pd.Series]:
    aroon = ta.trend.AroonIndicator(data['high'], data['low'], window=period)
    return aroon.aroon_up(), aroon.aroon_down()

def calculate_money_flow_index(data: pd.DataFrame, period: int = 14) -> pd.Series:
    return ta.volume.MFIIndicator(data['high'], data['low'], data['close'], data['volume'], window=period).money_flow_index()

def calculate_ultimate_oscillator(data: pd.DataFrame) -> pd.Series:
    return ta.momentum.UltimateOscillator(data['high'], data['low'], data['close']).ultimate_oscillator()

def calculate_trix(data: pd.DataFrame, period: int = 14) -> pd.Series:
    return ta.trend.TRIXIndicator(data['close'], window=period).trix()

def calculate_mass_index(data: pd.DataFrame, period: int = 9) -> pd.Series:
    return ta.trend.MassIndex(data['high'], data['low'], window_fast=period, window_slow=25).mass_index()

def calculate_vortex(data: pd.DataFrame, period: int = 14) -> Tuple[pd.Series, pd.Series]:
    vortex = ta.trend.VortexIndicator(data['high'], data['low'], data['close'], window=period)
    return vortex.vortex_indicator_pos(), vortex.vortex_indicator_neg()

def calculate_roc(data: pd.DataFrame, period: int = 12) -> pd.Series:
    return ta.momentum.ROCIndicator(data['close'], window=period).roc()

def calculate_dpo(data: pd.DataFrame, period: int = 20) -> pd.Series:
    return ta.trend.DPOIndicator(data['close'], window=period).dpo()

def calculate_keltner_channel(data: pd.DataFrame, period: int = 20) -> Tuple[pd.Series, pd.Series, pd.Series]:
    kc = ta.volatility.KeltnerChannel(data['high'], data['low'], data['close'], window=period)
    return kc.keltner_channel_hband(), kc.keltner_channel_lband(), kc.keltner_channel_mband()

def calculate_donchian_channel(data: pd.DataFrame, period: int = 20) -> Tuple[pd.Series, pd.Series, pd.Series]:
    dc = ta.volatility.DonchianChannel(data['high'], data['low'], data['close'], window=period)
    return dc.donchian_channel_hband(), dc.donchian_channel_lband(), dc.donchian_channel_mband()

def _calculate_wma(data: pd.Series, period: int) -> pd.Series:
    weights = np.arange(1, period + 1)
    return data.rolling(window=period).apply(
        lambda x: np.dot(x, weights) / weights.sum(), raw=True
    )

def _calculate_hull_ma(data: pd.Series, period: int) -> pd.Series:
    half_period = period // 2
    sqrt_period = int(np.sqrt(period))
    wma_half = _calculate_wma(data, half_period)
    wma_full = _calculate_wma(data, period)
    hull_raw = 2 * wma_half - wma_full
    hull_ma = _calculate_wma(hull_raw, sqrt_period)
    return hull_ma

def _calculate_tema(data: pd.Series, period: int) -> pd.Series:
    ema1 = data.ewm(span=period).mean()
    ema2 = ema1.ewm(span=period).mean()
    ema3 = ema2.ewm(span=period).mean()
    return 3 * ema1 - 3 * ema2 + ema3

def _calculate_dema(data: pd.Series, period: int) -> pd.Series:
    ema1 = data.ewm(span=period).mean()
    ema2 = ema1.ewm(span=period).mean()
    return 2 * ema1 - ema2

def calculate_multiple_moving_averages(data: pd.DataFrame) -> Dict:
    return {
        'sma_5': data['close'].rolling(window=5).mean(),
        'sma_10': data['close'].rolling(window=10).mean(),
        'sma_20': data['close'].rolling(window=20).mean(),
        'sma_50': data['close'].rolling(window=50).mean(),
        'sma_100': data['close'].rolling(window=100).mean(),
        'sma_200': data['close'].rolling(window=200).mean(),
        'ema_5': data['close'].ewm(span=5).mean(),
        'ema_10': data['close'].ewm(span=10).mean(),
        'ema_20': data['close'].ewm(span=20).mean(),
        'ema_50': data['close'].ewm(span=50).mean(),
        'ema_100': data['close'].ewm(span=100).mean(),
        'ema_200': data['close'].ewm(span=200).mean(),
        'wma_10': _calculate_wma(data['close'], 10),
        'wma_20': _calculate_wma(data['close'], 20),
        'hull_ma_9': _calculate_hull_ma(data['close'], 9),
        'hull_ma_21': _calculate_hull_ma(data['close'], 21),
        'tema_21': _calculate_tema(data['close'], 21),
        'dema_21': _calculate_dema(data['close'], 21)
    }

def calculate_supertrend(data: pd.DataFrame, period: int = 10, multiplier: float = 3.0) -> pd.Series:
    atr = calculate_atr(data, period)
    hl2 = (data['high'] + data['low']) / 2
    upper_band = hl2 + (multiplier * atr)
    lower_band = hl2 - (multiplier * atr)
    supertrend = pd.Series(index=data.index, dtype=float)
    direction = pd.Series(index=data.index, dtype=int)
    for i in range(len(data)):
        if i == 0:
            supertrend.iloc[i] = upper_band.iloc[i]
            direction.iloc[i] = 1
        else:
            if data['close'].iloc[i] > upper_band.iloc[i-1]:
                supertrend.iloc[i] = lower_band.iloc[i]
                direction.iloc[i] = -1
            elif data['close'].iloc[i] < lower_band.iloc[i-1]:
                supertrend.iloc[i] = upper_band.iloc[i]
                direction.iloc[i] = 1
            else:
                supertrend.iloc[i] = supertrend.iloc[i-1]
                direction.iloc[i] = direction.iloc[i-1]
    return supertrend

def calculate_tsi(data: pd.DataFrame, long_period: int = 25, short_period: int = 13) -> pd.Series:
    price_change = data['close'].diff()
    pc_smooth1 = price_change.ewm(span=long_period).mean()
    pc_smooth2 = pc_smooth1.ewm(span=short_period).mean()
    abs_pc_smooth1 = price_change.abs().ewm(span=long_period).mean()
    abs_pc_smooth2 = abs_pc_smooth1.ewm(span=short_period).mean()
    return 100 * (pc_smooth2 / abs_pc_smooth2)

def calculate_cmo(data: pd.DataFrame, period: int = 14) -> pd.Series:
    close_change = data['close'].diff()
    up_sum = close_change.where(close_change > 0, 0).rolling(window=period).sum()
    down_sum = close_change.where(close_change < 0, 0).abs().rolling(window=period).sum()
    return 100 * (up_sum - down_sum) / (up_sum + down_sum)

def calculate_coppock_curve(data: pd.DataFrame) -> pd.Series:
    roc_14 = calculate_roc(data, 14)
    roc_11 = calculate_roc(data, 11)
    roc_sum = roc_14 + roc_11
    return roc_sum.ewm(span=10).mean()

def calculate_ppo(data: pd.DataFrame, fast: int = 12, slow: int = 26, signal: int = 9) -> Tuple[pd.Series, pd.Series]:
    ema_fast = data['close'].ewm(span=fast).mean()
    ema_slow = data['close'].ewm(span=slow).mean()
    ppo = 100 * (ema_fast - ema_slow) / ema_slow
    ppo_signal = ppo.ewm(span=signal).mean()
    return ppo, ppo_signal

def calculate_elder_ray(data: pd.DataFrame, period: int = 13) -> Tuple[pd.Series, pd.Series]:
    ema = calculate_ema(data, period)
    bull_power = data['high'] - ema
    bear_power = data['low'] - ema
    return bull_power, bear_power

def calculate_force_index(data: pd.DataFrame, period: int = 13) -> pd.Series:
    fi = data['close'].diff(1) * data['volume']
    return fi.ewm(span=period).mean()

def calculate_ease_of_movement(data: pd.DataFrame, period: int = 14) -> pd.Series:
    distance_moved = ((data['high'] + data['low']) / 2) - ((data['high'].shift(1) + data['low'].shift(1)) / 2)
    box_ratio = (data['volume'] / 1000000) / (data['high'] - data['low'])
    emv = distance_moved / box_ratio
    return emv.rolling(window=period).mean()

def calculate_volume_indicators(data: pd.DataFrame) -> Dict:
    return {
        'obv': ta.volume.OnBalanceVolumeIndicator(data['close'], data['volume']).on_balance_volume(),
        'mfi': ta.volume.MFIIndicator(data['high'], data['low'], data['close'], data['volume']).money_flow_index(),
        'avg_volume': data['volume'].rolling(window=20).mean().iloc[-1],
        'current_volume': data['volume'].iloc[-1]
    }
