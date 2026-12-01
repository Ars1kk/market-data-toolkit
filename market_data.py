"""Build a historical feature table from one instrument's candle CSV."""

import argparse
from pathlib import Path

import pandas as pd


def _rma(s, n): return s.ewm(alpha=1/n, adjust=False).mean()

def compute_rsi(df, n=14):
    delta = df["close"].diff()
    gain, loss = delta.clip(lower=0), (-delta).clip(lower=0)
    rs = _rma(gain, n) / _rma(loss, n)
    df["rsi"] = 100 - (100 / (1 + rs))
    return df

def compute_bollinger_bands(df, n=20, k=2):
    df["bb_middle"] = df["close"].rolling(window=n).mean()
    bb_std = df["close"].rolling(window=n).std()
    df["bb_upper"] = df["bb_middle"] + k * bb_std
    df["bb_lower"] = df["bb_middle"] - k * bb_std
    df["bb_position"] = (df["close"] - df["bb_lower"]) / (df["bb_upper"] - df["bb_lower"])
    return df

def compute_volume_indicators(df, n=20):
    df["volume_sma"] = df["volume"].rolling(window=n).mean()
    df["volume_ratio"] = df["volume"] / df["volume_sma"]
    return df

def compute_atr(df, n=14):
    h, l, c = df["high"], df["low"], df["close"]
    tr1 = h - l
    tr2 = (h - c.shift()).abs()
    tr3 = (l - c.shift()).abs()
    tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
    df["atr"] = _rma(tr, n)
    return df

def prepare_indicators(df):
    df = compute_rsi(df)
    df = compute_bollinger_bands(df)
    df = compute_volume_indicators(df)
    df = compute_atr(df)
    return df


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()

    try:
        candles = pd.read_csv(args.input)
        required = {"timestamp", "high", "low", "close", "volume"}
        missing = required.difference(candles.columns)
        if missing:
            raise ValueError(f"Missing columns: {', '.join(sorted(missing))}")
        candles["timestamp"] = pd.to_datetime(candles["timestamp"], utc=True)
        for column in ("high", "low", "close", "volume"):
            candles[column] = pd.to_numeric(candles[column])
        if candles.empty or candles[list(required)].isna().any().any():
            raise ValueError("Provide at least one candle with all required values")
        if candles["timestamp"].duplicated().any():
            raise ValueError("Timestamps must be unique")
        candles = candles.sort_values("timestamp")
        prepare_indicators(candles).to_csv(args.output, index=False)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
