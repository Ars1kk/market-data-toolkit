# Market Data Toolkit

A Python command-line tool that turns a candle CSV into a feature table for historical price analysis. It computes relative strength (RSI), Bollinger Bands, average true range (ATR), and relative volume.

The indicator functions come from my backtesting project. This version makes the feature calculation easy to run and inspect on its own.

## Run the example

```sh
python -m pip install -r requirements.txt
python market_data.py examples/candles.csv features.csv
```

The example contains 48 synthetic hourly candles. The output keeps the original columns and adds the indicator columns. Rolling values are blank until enough observations are available. RSI and ATR use exponential smoothing with `alpha = 1 / window`. The output can be opened in Excel or used as input to a notebook.

For your own data, provide `timestamp`, `high`, `low`, `close`, and `volume` columns. Timestamps are parsed as UTC and sorted before calculating features. Use one instrument and a consistent interval per input file.
