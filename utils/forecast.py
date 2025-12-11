import pandas as pd
import numpy as np
from typing import List, Dict
from statsmodels.tsa.holtwinters import ExponentialSmoothing
from statsmodels.tsa.statespace.sarimax import SARIMAX

def advanced_forecast(
    rows: List[Dict],
    date_col: str,
    value_col: str,
    periods: int = 12,
    freq: str = "M",
) -> pd.DataFrame:
    """
    Advanced time-series forecast using multiple fallback strategies:
    1. Try Holt-Winters with seasonality
    2. Fallback to Holt-Winters without seasonality  
    3. Fallback to SARIMAX
    4. Last resort: simple linear extrapolation
    """
    if not rows:
        return pd.DataFrame()

    df = pd.DataFrame(rows)
    df[date_col] = pd.to_datetime(df[date_col])
    df = df.sort_values(date_col)

    # Aggregate to regular frequency and ensure no gaps
    ts = (
        df.set_index(date_col)[value_col]
        .resample(freq)
        .sum()
        .fillna(0)  # fill gaps with 0
    )

    if len(ts) < 6:
        return pd.DataFrame()

    # Prepare historical dataframe
    hist_df = ts.reset_index()
    hist_df.columns = [date_col, "value"]
    hist_df["type"] = "historical"

    forecast_values = None
    
    # Strategy 1: Try seasonal Holt-Winters
    if len(ts) >= 24:  # need at least 2 years for monthly seasonality
        try:
            model = ExponentialSmoothing(
                ts,
                trend="add",
                seasonal="add",
                seasonal_periods=12,
            ).fit(optimized=True, remove_bias=True)
            forecast_values = model.forecast(periods)
            print("✓ Using Holt-Winters with seasonality")
        except Exception as e:
            print(f"Holt-Winters seasonal failed: {e}")
            forecast_values = None

    # Strategy 2: Try Holt-Winters without seasonality
    if forecast_values is None and len(ts) >= 12:
        try:
            model = ExponentialSmoothing(
                ts,
                trend="add",
                seasonal=None,
            ).fit(optimized=True)
            forecast_values = model.forecast(periods)
            print("✓ Using Holt-Winters without seasonality")
        except Exception as e:
            print(f"Holt-Winters no season failed: {e}")
            forecast_values = None

    # Strategy 3: Try SARIMAX (more robust to irregular data)
    if forecast_values is None and len(ts) >= 12:
        try:
            model = SARIMAX(
                ts,
                order=(1, 1, 1),  # ARIMA(1,1,1)
                seasonal_order=(0, 0, 0, 0),  # no seasonality
            ).fit(disp=False)
            forecast_values = model.forecast(steps=periods)
            print("✓ Using SARIMAX")
        except Exception as e:
            print(f"SARIMAX failed: {e}")
            forecast_values = None

    # Strategy 4: Simple linear extrapolation as last resort
    if forecast_values is None:
        print("⚠ Using simple linear extrapolation")
        # Fit linear trend
        x = np.arange(len(ts))
        y = ts.values
        coeffs = np.polyfit(x, y, 1)  # linear fit
        
        future_x = np.arange(len(ts), len(ts) + periods)
        forecast_values = pd.Series(
            np.polyval(coeffs, future_x),
            index=pd.date_range(ts.index[-1] + ts.index.freq, periods=periods, freq=freq)
        )

    # Ensure no negative forecasts
    forecast_values = forecast_values.clip(lower=0)

    # Build forecast dataframe
    fut_df = forecast_values.reset_index()
    fut_df.columns = [date_col, "value"]
    fut_df["type"] = "forecast"

    out = pd.concat([hist_df, fut_df], ignore_index=True)
    return out
