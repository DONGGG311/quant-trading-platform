import numpy as np
import pandas as pd


REQUIRED_COLUMNS = ['date', 'open', 'high', 'low', 'close', 'volume']

RISK_FREE_RATE = 0.03
TRADING_DAYS_PER_YEAR = 252


def run_ma_crossover_backtest(df, initial_capital, commission_rate,
                              short_period=5, long_period=20):
    df = _validate_and_prepare(df, short_period, long_period)

    df = _calculate_ma(df, short_period, long_period)
    df = _generate_signals(df)

    trade_records, df = _simulate_trades(df, initial_capital, commission_rate)

    equity_curve = _build_equity_curve(df)
    daily_returns = _calculate_daily_returns(equity_curve)

    metrics = {
        'summary': _build_summary(equity_curve, trade_records, initial_capital),
        'equity_curve': equity_curve.to_dict(orient='records'),
        'trade_records': trade_records.to_dict(orient='records'),
        'buy_points': _extract_signal_points(df, 'buy'),
        'sell_points': _extract_signal_points(df, 'sell'),
        'daily_returns': _format_daily_returns(daily_returns),
    }

    return metrics


def _validate_and_prepare(df, short_period, long_period):
    if short_period >= long_period:
        raise ValueError(f'short_period({short_period}) 必须小于 long_period({long_period})')

    df = df.copy()

    for col in REQUIRED_COLUMNS:
        if col not in df.columns:
            raise ValueError(f'DataFrame 缺少必要列: {col}')

    df['date'] = pd.to_datetime(df['date'])
    df = df.sort_values('date').reset_index(drop=True)

    for col in ['open', 'high', 'low', 'close', 'volume']:
        df[col] = pd.to_numeric(df[col], errors='coerce')

    df = df.dropna(subset=['open', 'high', 'low', 'close'])
    df['volume'] = df['volume'].fillna(0).astype(int)

    if len(df) < long_period:
        raise ValueError(
            f'数据行数({len(df)})不足，至少需要 {long_period} 行用于计算长周期均线'
        )

    return df


def _calculate_ma(df, short_period, long_period):
    df['ma_short'] = df['close'].rolling(window=short_period).mean()
    df['ma_long'] = df['close'].rolling(window=long_period).mean()
    return df


def _generate_signals(df):
    prev_short = df['ma_short'].shift(1)
    prev_long = df['ma_long'].shift(1)
    curr_short = df['ma_short']
    curr_long = df['ma_long']

    golden_cross = (prev_short <= prev_long) & (curr_short > curr_long)
    death_cross = (prev_short >= prev_long) & (curr_short < curr_long)

    df['signal'] = 0
    df.loc[golden_cross, 'signal'] = 1
    df.loc[death_cross, 'signal'] = -1

    return df


def _simulate_trades(df, initial_capital, commission_rate):
    cash = initial_capital
    shares = 0
    trades = []

    df['position'] = 0.0
    df['cash'] = cash
    df['shares'] = 0
    df['trade_action'] = ''

    for i in range(len(df)):
        signal = df.loc[i, 'signal']
        price = df.loc[i, 'close']
        date = df.loc[i, 'date']

        if signal == 1 and shares == 0:
            trade_value = cash * (1 - commission_rate)
            shares = trade_value // price
            if shares > 0:
                cost = shares * price
                commission = cost * commission_rate
                cash = cash - cost - commission
                trades.append({
                    'date': date,
                    'action': 'buy',
                    'price': price,
                    'shares': int(shares),
                    'cost': round(cost, 4),
                    'commission': round(commission, 4),
                    'cash_after': round(cash, 4),
                })
                df.loc[i, 'trade_action'] = 'buy'

        elif signal == -1 and shares > 0:
            proceeds = shares * price
            commission = proceeds * commission_rate
            cash = cash + proceeds - commission
            trades.append({
                'date': date,
                'action': 'sell',
                'price': price,
                'shares': int(shares),
                'proceeds': round(proceeds, 4),
                'commission': round(commission, 4),
                'cash_after': round(cash, 4),
            })
            df.loc[i, 'trade_action'] = 'sell'
            shares = 0

        df.loc[i, 'shares'] = shares
        df.loc[i, 'cash'] = round(cash, 4)
        df.loc[i, 'position'] = round(shares * price + cash, 4)

    trade_records = pd.DataFrame(trades) if trades else pd.DataFrame(
        columns=['date', 'action', 'price', 'shares', 'cost', 'commission', 'cash_after']
    )
    return trade_records, df


def _build_equity_curve(df):
    equity = df[['date', 'position']].rename(columns={'position': 'equity'}).copy()
    equity['date'] = equity['date'].dt.strftime('%Y-%m-%d')
    equity['equity'] = equity['equity'].round(4)
    return equity


def _calculate_daily_returns(equity_curve):
    equity = equity_curve['equity'].values
    daily_ret = np.diff(equity) / equity[:-1]
    daily_ret = np.insert(daily_ret, 0, 0.0)
    return daily_ret


def _extract_signal_points(df, action):
    mask = df['trade_action'] == action
    if not mask.any():
        return []
    points = df.loc[mask, ['date', 'close']].copy()
    points['date'] = points['date'].dt.strftime('%Y-%m-%d')
    points = points.rename(columns={'close': 'price'})
    return points.to_dict(orient='records')


def _format_daily_returns(daily_returns):
    return [round(float(r), 6) for r in daily_returns]


def _build_summary(equity_curve, trade_records, initial_capital):
    equity_values = equity_curve['equity'].values
    final_equity = equity_values[-1]
    total_return = (final_equity - initial_capital) / initial_capital

    max_drawdown = _calculate_max_drawdown(equity_values)
    sharpe_ratio = _calculate_sharpe_ratio(equity_values)
    win_rate = _calculate_win_rate(trade_records)

    return {
        'initial_capital': initial_capital,
        'final_equity': round(float(final_equity), 4),
        'total_return': round(float(total_return), 6),
        'total_return_pct': round(float(total_return * 100), 2),
        'max_drawdown': round(float(max_drawdown), 6),
        'max_drawdown_pct': round(float(max_drawdown * 100), 2),
        'sharpe_ratio': round(float(sharpe_ratio), 4),
        'total_trades': len(trade_records),
        'win_trades': int((trade_records['action'] == 'sell').sum()) if not trade_records.empty else 0,
        'win_rate': round(float(win_rate), 4),
        'win_rate_pct': round(float(win_rate * 100), 2),
    }


def _calculate_max_drawdown(equity_values):
    peak = np.maximum.accumulate(equity_values)
    drawdown = (equity_values - peak) / peak
    return float(np.min(drawdown))


def _calculate_sharpe_ratio(equity_values):
    daily_returns = np.diff(equity_values) / equity_values[:-1]
    if len(daily_returns) == 0:
        return 0.0

    excess_returns = daily_returns - RISK_FREE_RATE / TRADING_DAYS_PER_YEAR
    mean_excess = np.mean(excess_returns)
    std_excess = np.std(excess_returns, ddof=1)

    if std_excess == 0:
        return 0.0

    return float(mean_excess / std_excess * np.sqrt(TRADING_DAYS_PER_YEAR))


def _calculate_win_rate(trade_records):
    if trade_records.empty:
        return 0.0
    sell_trades = trade_records[trade_records['action'] == 'sell']
    if sell_trades.empty:
        return 0.0
    return 1.0
