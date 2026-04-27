import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from datetime import datetime
import sys
import io
import time
import warnings
import logging

warnings.filterwarnings('ignore')
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logging.getLogger('tvDatafeed').setLevel(logging.ERROR)

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

try:
    from tvDatafeed import TvDatafeed, Interval
    TV = None
    USE_TV = True
except:
    USE_TV = False
    print("TradingView连接失败，使用备用数据源")

def get_tv_connection():
    global TV
    if TV is None:
        try:
            print("尝试连接 TradingView (无认证)...")
            TV = TvDatafeed()
            print("TradingView 连接成功! (公共数据)")
        except Exception as e:
            print(f"TradingView 连接失败: {e}")
            TV = False
    return TV if TV else None

SYMBOLS = {
    "AAPL": {"name": "Apple", "type": "stock", "yf": "AAPL", "tv_symbol": "AAPL", "tv_exchange": "NASDAQ"},
    "GOOGL": {"name": "Alphabet", "type": "stock", "yf": "GOOGL", "tv_symbol": "GOOGL", "tv_exchange": "NASDAQ"},
    "MSFT": {"name": "Microsoft", "type": "stock", "yf": "MSFT", "tv_symbol": "MSFT", "tv_exchange": "NASDAQ"},
    "TSLA": {"name": "Tesla", "type": "stock", "yf": "TSLA", "tv_symbol": "TSLA", "tv_exchange": "NASDAQ"},
    "NVDA": {"name": "NVIDIA", "type": "stock", "yf": "NVDA", "tv_symbol": "NVDA", "tv_exchange": "NASDAQ"},
    "AMZN": {"name": "Amazon", "type": "stock", "yf": "AMZN", "tv_symbol": "AMZN", "tv_exchange": "NASDAQ"},
    "META": {"name": "Meta", "type": "stock", "yf": "META", "tv_symbol": "META", "tv_exchange": "NASDAQ"},
    "SPX": {"name": "S&P 500", "type": "index", "yf": "^GSPC", "tv_symbol": "SPX", "tv_exchange": "CBOT"},
    "NASDAQ": {"name": "Nasdaq 100", "type": "index", "yf": "^NDX", "tv_symbol": "NDX", "tv_exchange": "NASDAQ"},
    "DJI": {"name": "Dow Jones", "type": "index", "yf": "^DJI", "tv_symbol": "DJI", "tv_exchange": "CBOT"},
    "EURUSD": {"name": "EUR/USD", "type": "forex", "yf": "EURUSD=X", "tv_symbol": "EURUSD", "tv_exchange": "FX"},
    "GBPUSD": {"name": "GBP/USD", "type": "forex", "yf": "GBPUSD=X", "tv_symbol": "GBPUSD", "tv_exchange": "FX"},
    "USDJPY": {"name": "USD/JPY", "type": "forex", "yf": "USDJPY=X", "tv_symbol": "USDJPY", "tv_exchange": "FX"},
    "XAUUSD": {"name": "Gold", "type": "commodity", "yf": "GC=F", "tv_symbol": "XAUUSD", "tv_exchange": "OANDA"},
    "XAGUSD": {"name": "Silver", "type": "commodity", "yf": "SI=F", "tv_symbol": "XAGUSD", "tv_exchange": "FX"},
    "USOIL": {"name": "WTI Oil", "type": "commodity", "yf": "CL=F", "tv_symbol": "USOIL", "tv_exchange": "FX"},
    "BTCUSD": {"name": "Bitcoin", "type": "crypto", "yf": "BTC-USD", "tv_symbol": "BTCUSD", "tv_exchange": "BINANCE"},
    "ETHUSD": {"name": "Ethereum", "type": "crypto", "yf": "ETH-USD", "tv_symbol": "ETHUSD", "tv_exchange": "BINANCE"},
}

TV_INTERVALS = {
    "1m": Interval.in_1_minute,
    "5m": Interval.in_5_minute,
    "15m": Interval.in_15_minute,
    "30m": Interval.in_30_minute,
    "1h": Interval.in_1_hour,
    "2h": Interval.in_2_hour,
    "4h": Interval.in_4_hour,
    "1d": Interval.in_daily,
    "1w": Interval.in_weekly,
    "1M": Interval.in_monthly,
}

def get_tv_data(symbol_key, interval="1d", n_bars=500):
    if symbol_key not in SYMBOLS:
        return None
    
    info = SYMBOLS[symbol_key]
    tv_symbol = info["tv_symbol"]
    tv_exchange = info["tv_exchange"]
    
    try:
        tv = get_tv_connection()
        if tv is None:
            print(f"  [错误] 无法连接 TradingView")
            return None
        
        tv_interval = TV_INTERVALS.get(interval, Interval.in_daily)
        print(f"  请求: {tv_symbol}@{tv_exchange} {interval} {n_bars}bars")
        df = tv.get_hist(symbol=tv_symbol, exchange=tv_exchange, interval=tv_interval, n_bars=n_bars)
        if df is not None and len(df) > 0:
            print(f"  收到 {len(df)} 条数据, 最新价格: {df['close'].iloc[-1]:.2f}")
            df = df.reset_index()
            df = df.rename(columns={'datetime': 'Date'})
            df = df.set_index('Date')
            df = df[['open', 'high', 'low', 'close', 'volume']]
            df.columns = ['Open', 'High', 'Low', 'Close', 'Volume']
            return df
        else:
            print(f"  [警告] {tv_symbol} 返回空数据")
    except Exception as e:
        print(f"  [错误] 获取数据失败: {e}")
    return None

def get_data(symbol_key, interval="1d", n_bars=500):
    name = SYMBOLS[symbol_key]["name"]
    print(f"\n获取 {name} ({symbol_key}) 数据...")
    
    df = get_tv_data(symbol_key, interval, n_bars)
    if df is not None:
        print(f"TradingView数据获取成功，共 {len(df)} 条")
        return df
    
    print(f"无法获取 {symbol_key} 数据")
    return None

def add_indicators(df):
    df = df.copy()
    
    df['MA20'] = df['Close'].rolling(20).mean()
    df['MA50'] = df['Close'].rolling(50).mean()
    df['MA200'] = df['Close'].rolling(200).mean()
    
    delta = df['Close'].diff()
    gain = delta.where(delta > 0, 0).rolling(14).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(14).mean()
    rs = gain / loss
    df['RSI'] = 100 - (100 / (1 + rs))
    
    ema12 = df['Close'].ewm(span=12).mean()
    ema26 = df['Close'].ewm(span=26).mean()
    df['MACD'] = ema12 - ema26
    df['MACD_Signal'] = df['MACD'].ewm(span=9).mean()
    df['MACD_Hist'] = df['MACD'] - df['MACD_Signal']
    
    df['BB_Middle'] = df['Close'].rolling(20).mean()
    df['BB_Upper'] = df['BB_Middle'] + 2 * df['Close'].rolling(20).std()
    df['BB_Lower'] = df['BB_Middle'] - 2 * df['Close'].rolling(20).std()
    
    high_low = df['High'] - df['Low']
    high_close = abs(df['High'] - df['Close'].shift())
    low_close = abs(df['Low'] - df['Close'].shift())
    tr = pd.concat([high_low, high_close, low_close], axis=1).max(axis=1)
    df['ATR'] = tr.rolling(14).mean()
    
    return df

def detect_smc_ict(df):
    df = df.copy()
    
    df['BOS_Bullish'] = df['High'] > df['High'].rolling(5).max().shift(1)
    df['BOS_Bearish'] = df['Low'] < df['Low'].rolling(5).min().shift(1)
    
    df['Bullish_OB'] = False
    df['Bearish_OB'] = False
    
    for i in range(5, len(df)):
        if df['Close'].iloc[i] > df['High'].iloc[i-5:i].max():
            for j in range(i-5, i):
                if df['Close'].iloc[j] < df['Open'].iloc[j]:
                    df.iloc[j, df.columns.get_loc('Bullish_OB')] = True
                    break
        if df['Close'].iloc[i] < df['Low'].iloc[i-5:i].min():
            for j in range(i-5, i):
                if df['Close'].iloc[j] > df['Open'].iloc[j]:
                    df.iloc[j, df.columns.get_loc('Bearish_OB')] = True
                    break
    
    df['Bullish_FVG'] = (df['Low'] > df['High'].shift(2)) & (df['Low'].shift(2) < df['High'])
    df['Bearish_FVG'] = (df['High'] < df['Low'].shift(2)) & (df['High'].shift(2) > df['Low'])
    
    df['FVG_High'] = np.where(df['Bullish_FVG'], df['Low'], 
                              np.where(df['Bearish_FVG'], df['Low'].shift(2), np.nan))
    df['FVG_Low'] = np.where(df['Bullish_FVG'], df['High'].shift(2), 
                             np.where(df['Bearish_FVG'], df['High'], np.nan))
    
    df['Liq_Sweep_Low'] = (df['Low'] < df['Low'].rolling(10).min().shift(1)) & \
                          (df['Close'] > df['Open']) & \
                          (df['Close'] > df['Low'].rolling(10).min().shift(1))
    df['Liq_Sweep_High'] = (df['High'] > df['High'].rolling(10).max().shift(1)) & \
                           (df['Close'] < df['Open']) & \
                           (df['Close'] < df['High'].rolling(10).max().shift(1))
    
    df['Mitigation_Long'] = df['Bullish_FVG'] | df['Liq_Sweep_Low']
    df['Mitigation_Short'] = df['Bearish_FVG'] | df['Liq_Sweep_High']
    
    return df

def market_maker_strategy(df):
    df = df.copy()
    
    df['MM_High'] = df['High'].rolling(8).max()
    df['MM_Low'] = df['Low'].rolling(8).min()
    df['MM_Range'] = df['MM_High'] - df['MM_Low']
    
    df['MM_Buy'] = (
        (df['Low'] <= df['MM_Low'] * 1.01) &
        (df['Close'] > df['Open']) &
        (df['Close'] > df['MM_Low'])
    )
    
    df['MM_Sell'] = (
        (df['High'] >= df['MM_High'] * 0.99) &
        (df['Close'] < df['Open']) &
        (df['Close'] < df['MM_High'])
    )
    
    df['Stop_Hunt_Buy'] = (
        (df['Low'] < df['Low'].rolling(5).min().shift(1)) &
        (df['Close'] > df['Open']) &
        (df['Close'] > df['Low'].rolling(5).min().shift(1))
    )
    df['Stop_Hunt_Sell'] = (
        (df['High'] > df['High'].rolling(5).max().shift(1)) &
        (df['Close'] < df['Open']) &
        (df['Close'] < df['High'].rolling(5).max().shift(1))
    )
    
    return df

def volume_profile(df, bins=50):
    price_min = df['Low'].min()
    price_max = df['High'].max()
    bin_size = (price_max - price_min) / bins
    
    vp = {}
    for i in range(bins):
        level = price_min + i * bin_size
        mask = (df['Low'] <= level + bin_size) & (df['High'] >= level)
        vp[level] = df.loc[mask, 'Volume'].sum()
    
    poc = max(vp, key=vp.get)
    
    total_vol = sum(vp.values())
    sorted_vp = sorted(vp.items(), key=lambda x: x[1], reverse=True)
    
    vol_sum = 0
    va_levels = []
    for level, vol in sorted_vp:
        vol_sum += vol
        va_levels.append(level)
        if vol_sum >= total_vol * 0.7:
            break
    
    vah = max(va_levels) + bin_size
    val = min(va_levels)
    
    return vp, poc, vah, val, price_min, price_max, bin_size

def get_all_signals(df):
    df = add_indicators(df)
    df = detect_smc_ict(df)
    df = market_maker_strategy(df)
    
    signals = pd.DataFrame(index=df.index)
    
    signals['MA_Cross'] = ((df['MA20'] > df['MA50']) & (df['MA20'].shift(1) <= df['MA50'].shift(1))).astype(int)
    signals['RSI_Oversold'] = (df['RSI'] < 30).astype(int)
    signals['MACD_Cross'] = ((df['MACD'] > df['MACD_Signal']) & (df['MACD'].shift(1) <= df['MACD_Signal'].shift(1))).astype(int)
    signals['BB_Bottom'] = (df['Close'] < df['BB_Lower']).astype(int)
    signals['BOS_Bull'] = df['BOS_Bullish'].astype(int)
    signals['OB_Bull'] = df['Bullish_OB'].astype(int)
    signals['FVG_Bull'] = df['Bullish_FVG'].astype(int)
    signals['Liq_Sweep_Low'] = df['Liq_Sweep_Low'].astype(int)
    signals['MM_Buy'] = df['MM_Buy'].astype(int)
    signals['Stop_Hunt_Buy'] = df['Stop_Hunt_Buy'].astype(int)
    
    signals['MA_Cross_Sell'] = ((df['MA20'] < df['MA50']) & (df['MA20'].shift(1) >= df['MA50'].shift(1))).astype(int)
    signals['RSI_Overbought'] = (df['RSI'] > 70).astype(int)
    signals['MACD_Cross_Sell'] = ((df['MACD'] < df['MACD_Signal']) & (df['MACD'].shift(1) >= df['MACD_Signal'].shift(1))).astype(int)
    signals['BB_Top'] = (df['Close'] > df['BB_Upper']).astype(int)
    signals['BOS_Bear'] = df['BOS_Bearish'].astype(int)
    signals['OB_Bear'] = df['Bearish_OB'].astype(int)
    signals['FVG_Bear'] = df['Bearish_FVG'].astype(int)
    signals['Liq_Sweep_High'] = df['Liq_Sweep_High'].astype(int)
    signals['MM_Sell'] = df['MM_Sell'].astype(int)
    signals['Stop_Hunt_Sell'] = df['Stop_Hunt_Sell'].astype(int)
    
    buy_cols = ['MA_Cross', 'RSI_Oversold', 'MACD_Cross', 'BB_Bottom', 
                'BOS_Bull', 'OB_Bull', 'FVG_Bull', 'Liq_Sweep_Low', 'MM_Buy', 'Stop_Hunt_Buy']
    sell_cols = ['MA_Cross_Sell', 'RSI_Overbought', 'MACD_Cross_Sell', 'BB_Top',
                 'BOS_Bear', 'OB_Bear', 'FVG_Bear', 'Liq_Sweep_High', 'MM_Sell', 'Stop_Hunt_Sell']
    
    signals['Buy_Score'] = signals[buy_cols].sum(axis=1)
    signals['Sell_Score'] = signals[sell_cols].sum(axis=1)
    
    signals['Signal'] = np.where(signals['Buy_Score'] >= 3, 'BUY',
                          np.where(signals['Sell_Score'] >= 3, 'SELL', 'HOLD'))
    
    return df, signals

def plot_analysis(df, signals, symbol_key):
    vp, poc, vah, val, p_min, p_max, b_size = volume_profile(df)
    
    fig = plt.figure(figsize=(18, 10))
    
    gs = fig.add_gridspec(3, 3, height_ratios=[3, 1, 1], width_ratios=[4, 1, 0.5])
    
    ax_price = fig.add_subplot(gs[0, 0])
    ax_vol_profile = fig.add_subplot(gs[0, 1])
    ax_rsi = fig.add_subplot(gs[1, 0])
    ax_macd = fig.add_subplot(gs[2, 0])
    
    ax_price.plot(df.index, df['Close'], 'k-', linewidth=1, label='Close')
    ax_price.plot(df.index, df['MA20'], 'b-', alpha=0.5, label='MA20')
    ax_price.plot(df.index, df['MA50'], 'r-', alpha=0.5, label='MA50')
    ax_price.fill_between(df.index, df['BB_Upper'], df['BB_Lower'], alpha=0.1, color='gray')
    
    ax_price.axhline(y=poc, color='orange', linestyle='--', label=f'POC: {poc:.2f}', linewidth=2)
    ax_price.axhline(y=vah, color='green', linestyle=':', alpha=0.5, label=f'VAH: {vah:.2f}')
    ax_price.axhline(y=val, color='red', linestyle=':', alpha=0.5, label=f'VAL: {val:.2f}')
    
    buy_signals = signals[signals['Signal'] == 'BUY']
    sell_signals = signals[signals['Signal'] == 'SELL']
    
    ax_price.scatter(buy_signals.index, df.loc[buy_signals.index, 'Close'], 
                     marker='^', color='green', s=100, label='BUY', zorder=5)
    ax_price.scatter(sell_signals.index, df.loc[sell_signals.index, 'Close'], 
                     marker='v', color='red', s=100, label='SELL', zorder=5)
    
    ax_price.set_title(f'{SYMBOLS[symbol_key]["name"]} ({symbol_key})', fontsize=14)
    ax_price.legend(loc='upper left')
    ax_price.grid(True, alpha=0.3)
    
    for price, vol in vp.items():
        color = 'orange' if abs(price - poc) < b_size else 'steelblue'
        ax_vol_profile.barh(price, vol, height=b_size*0.9, color=color, alpha=0.6)
    ax_vol_profile.axhline(y=poc, color='orange', linestyle='--', linewidth=2)
    ax_vol_profile.set_title('Volume Profile')
    
    ax_rsi.plot(df.index, df['RSI'], 'purple', linewidth=1)
    ax_rsi.axhline(y=70, color='red', linestyle='--', alpha=0.5)
    ax_rsi.axhline(y=30, color='green', linestyle='--', alpha=0.5)
    ax_rsi.fill_between(df.index, 30, 70, alpha=0.1, color='gray')
    ax_rsi.set_ylabel('RSI')
    ax_rsi.grid(True, alpha=0.3)
    
    ax_macd.bar(df.index, df['MACD_Hist'], color=np.where(df['MACD_Hist']>0, 'green', 'red'), alpha=0.5)
    ax_macd.plot(df.index, df['MACD'], 'b-', label='MACD')
    ax_macd.plot(df.index, df['MACD_Signal'], 'r-', label='Signal')
    ax_macd.set_ylabel('MACD')
    ax_macd.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.show()

def show_signals(signals, df, symbol_key):
    print(f"\n{'='*60}")
    print(f" {SYMBOLS[symbol_key]['name']} ({symbol_key}) 交易信号分析")
    print(f"{'='*60}")
    
    latest = signals.iloc[-1]
    print(f"\n最新收盘价: {df['Close'].iloc[-1]:.2f}")
    print(f"日期: {signals.index[-1].strftime('%Y-%m-%d')}")
    print(f"\n买入信号得分: {latest['Buy_Score']}/10")
    print(f"卖出信号得分: {latest['Sell_Score']}/10")
    print(f"\n综合信号: {latest['Signal']}")
    
    recent_buy = signals[signals['Signal'] == 'BUY'].tail(5)
    recent_sell = signals[signals['Signal'] == 'SELL'].tail(5)
    
    if len(recent_buy) > 0:
        print(f"\n最近买入信号:")
        for date in recent_buy.index:
            print(f"  {date.strftime('%Y-%m-%d')} - 价格: {df.loc[date, 'Close']:.2f}")
    
    if len(recent_sell) > 0:
        print(f"\n最近卖出信号:")
        for date in recent_sell.index:
            print(f"  {date.strftime('%Y-%m-%d')} - 价格: {df.loc[date, 'Close']:.2f}")

def get_intraday_data(symbol_key, interval="15m", n_bars=500):
    return get_data(symbol_key, interval=interval, n_bars=n_bars)

def scalper_scan(tf_high="4h", tf_low="15m", n_bars=300):
    print("\n" + "="*60)
    print(f"           Scalper扫描 ({tf_high} + {tf_low})")
    print("="*60)
    print("正在扫描，请稍候...")
    
    buy_cols = ['MA_Cross', 'RSI_Oversold', 'MACD_Cross', 'BB_Bottom', 
                'BOS_Bull', 'OB_Bull', 'FVG_Bull', 'Liq_Sweep_Low', 'MM_Buy', 'Stop_Hunt_Buy']
    sell_cols = ['MA_Cross_Sell', 'RSI_Overbought', 'MACD_Cross_Sell', 'BB_Top',
                 'BOS_Bear', 'OB_Bear', 'FVG_Bear', 'Liq_Sweep_High', 'MM_Sell', 'Stop_Hunt_Sell']
    
    buy_names = {
        'MA_Cross': 'MA金叉',
        'RSI_Oversold': 'RSI超卖',
        'MACD_Cross': 'MACD金叉',
        'BB_Bottom': '布林下轨',
        'BOS_Bull': 'SMC结构突破',
        'OB_Bull': 'ICT订单块',
        'FVG_Bull': 'ICT FVG',
        'Liq_Sweep_Low': '流动性扫荡',
        'MM_Buy': '做市商买入',
        'Stop_Hunt_Buy': '止损猎取'
    }
    
    sell_names = {
        'MA_Cross_Sell': 'MA死叉',
        'RSI_Overbought': 'RSI超买',
        'MACD_Cross_Sell': 'MACD死叉',
        'BB_Top': '布林上轨',
        'BOS_Bear': 'SMC结构跌破',
        'OB_Bear': 'ICT卖单块',
        'FVG_Bear': 'ICT FVG空头',
        'Liq_Sweep_High': '流动性扫荡高点',
        'MM_Sell': '做市商卖出',
        'Stop_Hunt_Sell': '止损猎取卖出'
    }
    
    results = []
    
    for symbol_key in SYMBOLS.keys():
        name = SYMBOLS[symbol_key]["name"]
        
        try:
            time.sleep(0.3)
            df_high = get_intraday_data(symbol_key, interval=tf_high, n_bars=n_bars)
            time.sleep(0.3)
            df_low = get_intraday_data(symbol_key, interval=tf_low, n_bars=n_bars)
            
            if df_high is None or df_low is None or len(df_high) < 50 or len(df_low) < 50:
                continue
            
            df_high, signals_high = get_all_signals(df_high)
            df_low, signals_low = get_all_signals(df_low)
            
            high_latest = signals_high.iloc[-1]
            low_latest = signals_low.iloc[-1]
            
            high_trend = "看涨" if high_latest['Buy_Score'] >= 2 else ("看跌" if high_latest['Sell_Score'] >= 2 else "震荡")
            
            low_triggered_buy = [buy_names[col] for col in buy_cols if low_latest[col] == 1]
            low_triggered_sell = [sell_names[col] for col in sell_cols if low_latest[col] == 1]
            
            signal = "HOLD"
            if high_trend == "看涨" and low_latest['Buy_Score'] >= 2:
                signal = "BUY"
            elif high_trend == "看跌" and low_latest['Sell_Score'] >= 2:
                signal = "SELL"
            
            current_price = df_low['Close'].iloc[-1]
            atr = df_low['ATR'].iloc[-1]
            recent_low = df_low['Low'].tail(10).min()
            recent_high = df_low['High'].tail(10).max()
            
            if signal == "BUY":
                entry = current_price
                sl = entry - 1 * atr
                tp1 = entry + 2 * atr
                tp2 = entry + 4 * atr
                tp3 = entry + 6 * atr
            elif signal == "SELL":
                entry = current_price
                sl = entry + 1 * atr
                tp1 = entry - 2 * atr
                tp2 = entry - 4 * atr
                tp3 = entry - 6 * atr
            else:
                entry = current_price
                sl = 0
                tp1 = 0
                tp2 = 0
                tp3 = 0
            
            results.append({
                'symbol': symbol_key,
                'name': name,
                'price': current_price,
                'high_trend': high_trend,
                'high_buy': high_latest['Buy_Score'],
                'high_sell': high_latest['Sell_Score'],
                'low_buy': low_latest['Buy_Score'],
                'low_sell': low_latest['Sell_Score'],
                'signal': signal,
                'triggered_buy': low_triggered_buy,
                'triggered_sell': low_triggered_sell,
                'entry': entry,
                'sl': sl,
                'tp1': tp1,
                'tp2': tp2,
                'tp3': tp3,
                'atr': atr
            })
            
            print(f"  {symbol_key:8} {tf_high}: {high_trend:4} | {tf_low}: 买入{low_latest['Buy_Score']}/10 卖出{low_latest['Sell_Score']}/10")
            
        except Exception as e:
            continue
    
    print("\n" + "="*60)
    print("           Scalper入场信号")
    print("="*60)
    
    buy_signals = [r for r in results if r['signal'] == 'BUY']
    sell_signals = [r for r in results if r['signal'] == 'SELL']
    
    if buy_signals:
        print(f"\n【做多机会】{tf_high}看涨 + {tf_low}触发买入")
        for r in buy_signals:
            risk = abs(r['entry'] - r['sl'])
            print(f"\n  {r['symbol']:8} {r['name']:15}")
            print(f"  ────────────────────────────────────")
            print(f"  入场价格: {r['entry']:.2f}")
            print(f"  止损 (SL): {r['sl']:.2f}  (风险: {risk:.2f})")
            print(f"  止盈1 (TP1): {r['tp1']:.2f}  (R:R = 1:2)")
            print(f"  止盈2 (TP2): {r['tp2']:.2f}  (R:R = 1:4)")
            print(f"  止盈3 (TP3): {r['tp3']:.2f}  (R:R = 1:6)")
            print(f"  触发策略: {', '.join(r['triggered_buy'])}")
    else:
        print(f"\n【做多机会】无")
    
    if sell_signals:
        print(f"\n【做空机会】{tf_high}看跌 + {tf_low}触发卖出")
        for r in sell_signals:
            risk = abs(r['entry'] - r['sl'])
            print(f"\n  {r['symbol']:8} {r['name']:15}")
            print(f"  ────────────────────────────────────")
            print(f"  入场价格: {r['entry']:.2f}")
            print(f"  止损 (SL): {r['sl']:.2f}  (风险: {risk:.2f})")
            print(f"  止盈1 (TP1): {r['tp1']:.2f}  (R:R = 1:2)")
            print(f"  止盈2 (TP2): {r['tp2']:.2f}  (R:R = 1:4)")
            print(f"  止盈3 (TP3): {r['tp3']:.2f}  (R:R = 1:6)")
            print(f"  触发策略: {', '.join(r['triggered_sell'])}")
    
    watch = [r for r in results if r['signal'] == 'HOLD' and (r['low_buy'] >= 2 or r['low_sell'] >= 2)]
    if watch:
        print(f"\n【观察列表】{tf_low}有信号但{tf_high}趋势不配合")
        for r in watch:
            trend_match = "买入" if r['low_buy'] >= 2 else "卖出"
            print(f"  {r['symbol']:8} {r['name']:15} | {tf_high}: {r['high_trend']} | {tf_low}: {trend_match}{r['low_buy'] if r['low_buy']>=2 else r['low_sell']}/10 | 价格: {r['price']:.2f}")
    
    return results

def backtest(symbol_key, tf="15m", n_bars=500, min_score=3):
    print("\n" + "="*60)
    print(f"           回测 {symbol_key} ({tf})")
    print("="*60)
    print("正在获取数据...")
    
    df = get_data(symbol_key, interval=tf, n_bars=n_bars)
    
    if df is None or len(df) < 100:
        print("无法获取足够数据")
        return None
    
    print(f"获取成功，共 {len(df)} 条数据")
    print("正在计算信号...")
    
    df, signals = get_all_signals(df)
    
    trades = []
    
    for i in range(50, len(df) - 50):
        signal = signals.iloc[i]
        price = df.iloc[i]
        
        atr = df['ATR'].iloc[i]
        if pd.isna(atr) or atr == 0:
            continue
        
        entry_price = price['Close']
        rsi = df['RSI'].iloc[i]
        bb_middle = df['BB_Middle'].iloc[i]
        volume = df['Volume'].iloc[i]
        
        if i >= 20:
            avg_volume = df['Volume'].iloc[i-20:i].mean()
        else:
            avg_volume = volume
        
        vol_filter = volume > avg_volume * 1.2
        rsi_buy_ok = rsi < 60
        rsi_sell_ok = rsi > 40
        bb_buy_ok = entry_price <= bb_middle * 1.01
        bb_sell_ok = entry_price >= bb_middle * 0.99
        
        trade_type = None
        sl = 0
        tp1 = 0
        tp2 = 0
        
        if signal['Buy_Score'] >= min_score and rsi_buy_ok and bb_buy_ok and vol_filter:
            trade_type = "BUY"
            sl = entry_price - 1 * atr
            tp1 = entry_price + 2 * atr
            tp2 = entry_price + 4 * atr
        elif signal['Sell_Score'] >= min_score and rsi_sell_ok and bb_sell_ok and vol_filter:
            trade_type = "SELL"
            sl = entry_price + 1 * atr
            tp1 = entry_price - 2 * atr
            tp2 = entry_price - 4 * atr
        
        if trade_type is None:
            continue
        
        for j in range(i+1, min(i+50, len(df))):
            future = df.iloc[j]
            
            if trade_type == "BUY":
                if future['Low'] <= sl:
                    trades.append({
                        'type': 'BUY',
                        'entry': entry_price,
                        'sl': sl,
                        'tp1': tp1,
                        'tp2': tp2,
                        'result': 'LOSS',
                        'exit_price': sl,
                        'pnl': sl - entry_price,
                        'bars': j - i
                    })
                    break
                elif future['High'] >= tp2:
                    trades.append({
                        'type': 'BUY',
                        'entry': entry_price,
                        'sl': sl,
                        'tp1': tp1,
                        'tp2': tp2,
                        'result': 'WIN2',
                        'exit_price': tp2,
                        'pnl': tp2 - entry_price,
                        'bars': j - i
                    })
                    break
                elif future['High'] >= tp1:
                    trades.append({
                        'type': 'BUY',
                        'entry': entry_price,
                        'sl': sl,
                        'tp1': tp1,
                        'tp2': tp2,
                        'result': 'WIN1',
                        'exit_price': tp1,
                        'pnl': tp1 - entry_price,
                        'bars': j - i
                    })
                    break
            
            elif trade_type == "SELL":
                if future['High'] >= sl:
                    trades.append({
                        'type': 'SELL',
                        'entry': entry_price,
                        'sl': sl,
                        'tp1': tp1,
                        'tp2': tp2,
                        'result': 'LOSS',
                        'exit_price': sl,
                        'pnl': entry_price - sl,
                        'bars': j - i
                    })
                    break
                elif future['Low'] <= tp2:
                    trades.append({
                        'type': 'SELL',
                        'entry': entry_price,
                        'sl': sl,
                        'tp1': tp1,
                        'tp2': tp2,
                        'result': 'WIN2',
                        'exit_price': tp2,
                        'pnl': entry_price - tp2,
                        'bars': j - i
                    })
                    break
                elif future['Low'] <= tp1:
                    trades.append({
                        'type': 'SELL',
                        'entry': entry_price,
                        'sl': sl,
                        'tp1': tp1,
                        'tp2': tp2,
                        'result': 'WIN1',
                        'exit_price': tp1,
                        'pnl': entry_price - tp1,
                        'bars': j - i
                    })
                    break
    
    if len(trades) == 0:
        print("没有找到交易机会")
        return None
    
    wins = len([t for t in trades if t['result'] in ['WIN1', 'WIN2']])
    losses = len([t for t in trades if t['result'] == 'LOSS'])
    win_rate = wins / len(trades) * 100
    
    total_pnl = sum([t['pnl'] for t in trades])
    avg_win = np.mean([t['pnl'] for t in trades if t['result'] in ['WIN1', 'WIN2']]) if wins > 0 else 0
    avg_loss = np.mean([abs(t['pnl']) for t in trades if t['result'] == 'LOSS']) if losses > 0 else 0
    
    profit_factor = (avg_win * wins) / (avg_loss * losses) if losses > 0 and avg_loss > 0 else 0
    
    print(f"\n【回测结果】")
    print(f"  总交易次数: {len(trades)}")
    print(f"  盈利次数: {wins}  亏损次数: {losses}")
    print(f"  胜率: {win_rate:.1f}%")
    print(f"  平均盈利: {avg_win:.2f}")
    print(f"  平均亏损: {avg_loss:.2f}")
    print(f"  盈亏比: {avg_win/avg_loss:.2f}" if avg_loss > 0 else "  盈亏比: N/A")
    print(f"  盈利因子: {profit_factor:.2f}")
    print(f"  总盈亏: {total_pnl:.2f}")
    
    print(f"\n【最近10笔交易】")
    for t in trades[-10:]:
        result_str = "✓ 盈利" if t['result'] in ['WIN1', 'WIN2'] else "✗ 亏损"
        print(f"  {t['type']:4} 入场:{t['entry']:>8.2f} 出场:{t['exit_price']:>8.2f} {result_str} PnL:{t['pnl']:>7.2f}")
    
    return trades

def backtest_all(tf="15m", n_bars=500, min_score=3):
    print("\n" + "="*60)
    print(f"           回测所有品种 ({tf})")
    print("="*60)
    
    results = []
    
    for symbol_key in SYMBOLS.keys():
        name = SYMBOLS[symbol_key]["name"]
        print(f"\n回测 {name} ({symbol_key})...")
        
        try:
            time.sleep(0.5)
            trades = backtest(symbol_key, tf, n_bars, min_score)
            
            if trades and len(trades) > 0:
                wins = len([t for t in trades if t['result'] in ['WIN1', 'WIN2']])
                losses = len([t for t in trades if t['result'] == 'LOSS'])
                win_rate = wins / len(trades) * 100
                
                results.append({
                    'symbol': symbol_key,
                    'name': name,
                    'trades': len(trades),
                    'wins': wins,
                    'losses': losses,
                    'win_rate': win_rate
                })
        except:
            continue
    
    print("\n" + "="*60)
    print("           回测汇总")
    print("="*60)
    
    results = sorted(results, key=lambda x: x['win_rate'], reverse=True)
    
    print(f"\n{'品种':10} {'交易次数':>8} {'盈利':>6} {'亏损':>6} {'胜率':>8}")
    print("-" * 45)
    for r in results:
        print(f"{r['symbol']:10} {r['trades']:>8} {r['wins']:>6} {r['losses']:>6} {r['win_rate']:>7.1f}%")
    
    if len(results) > 0:
        total_trades = sum([r['trades'] for r in results])
        total_wins = sum([r['wins'] for r in results])
        total_losses = sum([r['losses'] for r in results])
        avg_win_rate = total_wins / total_trades * 100 if total_trades > 0 else 0
        
        print("-" * 45)
        print(f"{'总计':10} {total_trades:>8} {total_wins:>6} {total_losses:>6} {avg_win_rate:>7.1f}%")
    
    return results

def scan_all(days=365):
    print("\n" + "="*60)
    print("           扫描所有品种...")
    print("="*60)
    
    results = []
    
    buy_cols = ['MA_Cross', 'RSI_Oversold', 'MACD_Cross', 'BB_Bottom', 
                'BOS_Bull', 'OB_Bull', 'FVG_Bull', 'Liq_Sweep_Low', 'MM_Buy', 'Stop_Hunt_Buy']
    sell_cols = ['MA_Cross_Sell', 'RSI_Overbought', 'MACD_Cross_Sell', 'BB_Top',
                 'BOS_Bear', 'OB_Bear', 'FVG_Bear', 'Liq_Sweep_High', 'MM_Sell', 'Stop_Hunt_Sell']
    
    buy_names = {
        'MA_Cross': 'MA金叉',
        'RSI_Oversold': 'RSI超卖',
        'MACD_Cross': 'MACD金叉',
        'BB_Bottom': '布林下轨',
        'BOS_Bull': 'SMC结构突破',
        'OB_Bull': 'ICT订单块',
        'FVG_Bull': 'ICT FVG',
        'Liq_Sweep_Low': '流动性扫荡',
        'MM_Buy': '做市商买入',
        'Stop_Hunt_Buy': '止损猎取'
    }
    
    sell_names = {
        'MA_Cross_Sell': 'MA死叉',
        'RSI_Overbought': 'RSI超买',
        'MACD_Cross_Sell': 'MACD死叉',
        'BB_Top': '布林上轨',
        'BOS_Bear': 'SMC结构跌破',
        'OB_Bear': 'ICT卖单块',
        'FVG_Bear': 'ICT FVG空头',
        'Liq_Sweep_High': '流动性扫荡高点',
        'MM_Sell': '做市商卖出',
        'Stop_Hunt_Sell': '止损猎取卖出'
    }
    
    for symbol_key in SYMBOLS.keys():
        name = SYMBOLS[symbol_key]["name"]
        
        try:
            df = get_data(symbol_key, n_bars=min(days, 500))
            if df is None or len(df) == 0:
                continue
            
            df, signals = get_all_signals(df)
            latest = signals.iloc[-1]
            
            triggered_buy = [buy_names[col] for col in buy_cols if latest[col] == 1]
            triggered_sell = [sell_names[col] for col in sell_cols if latest[col] == 1]
            
            results.append({
                'symbol': symbol_key,
                'name': name,
                'price': df['Close'].iloc[-1],
                'buy_score': latest['Buy_Score'],
                'sell_score': latest['Sell_Score'],
                'signal': latest['Signal'],
                'triggered_buy': triggered_buy,
                'triggered_sell': triggered_sell
            })
            
            print(f"  {symbol_key:8} - 买入: {latest['Buy_Score']}/10  卖出: {latest['Sell_Score']}/10  信号: {latest['Signal']}")
            
        except Exception as e:
            continue
    
    print("\n" + "="*60)
    print("           买入信号汇总")
    print("="*60)
    
    buy_signals = [r for r in results if r['signal'] == 'BUY']
    strong_buy = [r for r in results if r['buy_score'] >= 2 and r['signal'] != 'BUY']
    
    if buy_signals:
        print("\n【强烈买入】(得分>=3)")
        for r in buy_signals:
            print(f"\n  {r['symbol']:8} {r['name']:15} 价格: {r['price']:>10.2f}")
            print(f"           买入得分: {r['buy_score']}/10")
            print(f"           触发策略: {', '.join(r['triggered_buy'])}")
    else:
        print("\n【强烈买入】无")
    
    if strong_buy:
        print("\n【值得关注】(买入得分>=2)")
        for r in sorted(strong_buy, key=lambda x: x['buy_score'], reverse=True):
            print(f"\n  {r['symbol']:8} {r['name']:15} 价格: {r['price']:>10.2f}")
            print(f"           买入得分: {r['buy_score']}/10")
            print(f"           触发策略: {', '.join(r['triggered_buy'])}")
    
    sell_signals = [r for r in results if r['signal'] == 'SELL']
    if sell_signals:
        print("\n【强烈卖出】(得分>=3)")
        for r in sell_signals:
            print(f"\n  {r['symbol']:8} {r['name']:15} 价格: {r['price']:>10.2f}")
            print(f"           卖出得分: {r['sell_score']}/10")
            print(f"           触发策略: {', '.join(r['triggered_sell'])}")
    
    return results

def run_analysis(symbol, days=365, show_plot=True):
    if symbol not in SYMBOLS:
        print(f"未知品种: {symbol}")
        return
    
    df = get_data(symbol)
    if df is None:
        return
    
    df, signals = get_all_signals(df)
    show_signals(signals, df, symbol)
    
    if show_plot:
        plot_analysis(df, signals, symbol)

def main():
    import argparse
    parser = argparse.ArgumentParser(description='多策略交易信号分析系统')
    parser.add_argument('--symbol', '-s', type=str, help='品种代码 (如 AAPL, XAUUSD)')
    parser.add_argument('--days', '-d', type=int, default=365, help='分析天数 (默认365)')
    parser.add_argument('--no-plot', action='store_true', help='不显示图表')
    parser.add_argument('--scan', action='store_true', help='扫描所有品种(日线)')
    parser.add_argument('--scalp', action='store_true', help='Scalper模式扫描')
    parser.add_argument('--backtest', '-b', type=str, help='回测指定品种')
    parser.add_argument('--backtest-all', action='store_true', help='回测所有品种')
    parser.add_argument('--tf-high', type=str, default="4h", help='高时间框架')
    parser.add_argument('--tf-low', type=str, default="15m", help='低时间框架')
    parser.add_argument('--min-score', type=int, default=3, help='最低信号分数')
    args = parser.parse_args()
    
    print("\n" + "="*60)
    print("           多策略交易信号分析系统")
    print("="*60)
    
    if args.backtest:
        backtest(args.backtest, args.tf_low, 500, args.min_score)
        return
    
    if args.backtest_all:
        backtest_all(args.tf_low, 500, args.min_score)
        return
    
    if args.scalp:
        scalper_scan(args.tf_high, args.tf_low)
        return
    
    if args.scan:
        scan_all(args.days)
        return
    
    if args.symbol:
        run_analysis(args.symbol, args.days, not args.no_plot)
        return
    
    while True:
        print("\n" + "="*60)
        print("                 主菜单")
        print("="*60)
        print("\n【Scalper 多时间框架扫描】")
        print("  1. 4H + 15M  (波段剥头皮)")
        print("  2. 1H + 5M   (日内剥头皮)")
        print("  3. 1H + 15M  (短线交易)")
        print("  4. 4H + 1H   (波段交易)")
        print("  5. 15M + 5M  (超短线)")
        print("\n【回测模式】")
        print("  6. 回测所有品种 (4H + 15M)")
        print("  7. 回测单个品种")
        print("\n【其他模式】")
        print("  8. 日线扫描 (所有品种)")
        print("  9. 单品种分析")
        print("  0. 退出")
        
        choice = input("\n请选择 (0-9): ").strip()
        
        if choice == '0':
            print("再见!")
            break
        
        elif choice == '1':
            scalper_scan("4h", "15m")
        
        elif choice == '2':
            scalper_scan("1h", "5m")
        
        elif choice == '3':
            scalper_scan("1h", "15m")
        
        elif choice == '4':
            scalper_scan("4h", "1h")
        
        elif choice == '5':
            scalper_scan("15m", "5m")
        
        elif choice == '6':
            backtest_all("15m", 500, 3)
        
        elif choice == '7':
            print("\n可用品种:")
            print("\n【美股】")
            for s in ["AAPL", "GOOGL", "MSFT", "TSLA", "NVDA", "AMZN", "META"]:
                print(f"  {s:8} - {SYMBOLS[s]['name']}")
            print("\n【指数】")
            for s in ["SPX", "NASDAQ", "DJI"]:
                print(f"  {s:8} - {SYMBOLS[s]['name']}")
            print("\n【外汇】")
            for s in ["EURUSD", "GBPUSD", "USDJPY"]:
                print(f"  {s:8} - {SYMBOLS[s]['name']}")
            print("\n【商品】")
            for s in ["XAUUSD", "XAGUSD", "USOIL"]:
                print(f"  {s:8} - {SYMBOLS[s]['name']}")
            print("\n【加密货币】")
            for s in ["BTCUSD", "ETHUSD"]:
                print(f"  {s:8} - {SYMBOLS[s]['name']}")
            
            symbol = input("\n输入品种代码: ").strip().upper()
            
            if symbol not in SYMBOLS:
                print(f"未知品种: {symbol}")
                continue
            
            backtest(symbol, "15m", 500, 3)
        
        elif choice == '8':
            days = input("分析天数 (默认365): ").strip()
            days = int(days) if days else 365
            scan_all(days)
        
        elif choice == '9':
            print("\n可用品种:")
            print("\n【美股】")
            for s in ["AAPL", "GOOGL", "MSFT", "TSLA", "NVDA", "AMZN", "META"]:
                print(f"  {s:8} - {SYMBOLS[s]['name']}")
            print("\n【指数】")
            for s in ["SPX", "NASDAQ", "DJI"]:
                print(f"  {s:8} - {SYMBOLS[s]['name']}")
            print("\n【外汇】")
            for s in ["EURUSD", "GBPUSD", "USDJPY"]:
                print(f"  {s:8} - {SYMBOLS[s]['name']}")
            print("\n【商品】")
            for s in ["XAUUSD", "XAGUSD", "USOIL"]:
                print(f"  {s:8} - {SYMBOLS[s]['name']}")
            print("\n【加密货币】")
            for s in ["BTCUSD", "ETHUSD"]:
                print(f"  {s:8} - {SYMBOLS[s]['name']}")
            
            symbol = input("\n输入品种代码: ").strip().upper()
            
            if symbol not in SYMBOLS:
                print(f"未知品种: {symbol}")
                continue
            
            days = input("分析天数 (默认365): ").strip()
            days = int(days) if days else 365
            
            df = get_data(symbol, n_bars=min(days, 500))
            if df is None:
                continue
            
            df, signals = get_all_signals(df)
            show_signals(signals, df, symbol)
            
            plot_choice = input("\n显示图表? (y/n): ").strip().lower()
            if plot_choice == 'y':
                plot_analysis(df, signals, symbol)
        
        else:
            print("无效选择，请重新输入")
        
        input("\n按 Enter 继续...")

if __name__ == "__main__":
    main()
