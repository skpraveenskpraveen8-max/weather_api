"""
visualise.py
Reads weather.db and prints an ASCII temperature trend chart.
Run after weather_pipeline.py.
"""

import sqlite3
import pandas as pd

DB_FILE = "weather.db"
TABLE   = "hourly_weather"
WIDTH   = 60   # chart width in characters
HEIGHT  = 15   # chart height in lines


def ascii_chart(values: list, title: str = "Temperature (°C)") -> None:
    if not values:
        print("No data to display.")
        return

    min_v = min(values)
    max_v = max(values)
    rng   = max_v - min_v or 1

    print(f"\n  {title}")
    print("  " + "─" * WIDTH)

    # Build chart rows top-to-bottom
    for row in range(HEIGHT, -1, -1):
        threshold = min_v + (row / HEIGHT) * rng
        line = ""
        step = max(1, len(values) // WIDTH)
        for i in range(0, len(values), step):
            line += "█" if values[i] >= threshold else " "
        label = f"{threshold:5.1f}│" if row % 5 == 0 else "     │"
        print(f"  {label}{line[:WIDTH]}")

    print("  " + "     └" + "─" * WIDTH)
    print(f"  {'':6}0{'':{WIDTH // 2 - 1}}hours →\n")


def main():
    try:
        with sqlite3.connect(DB_FILE) as conn:
            df = pd.read_sql(
                f"SELECT timestamp, temperature FROM {TABLE} ORDER BY timestamp",
                conn
            )
    except Exception as e:
        print(f"Error reading database: {e}")
        print("Run weather_pipeline.py first.")
        return

    if df.empty:
        print("No data found. Run weather_pipeline.py first.")
        return

    temps = df["temperature"].dropna().tolist()
    ascii_chart(temps, title=f"Temperature Trend — last {len(temps)} hours (°C)")
    print(f"  Min: {min(temps):.1f}°C  |  Max: {max(temps):.1f}°C  |  "
          f"Avg: {sum(temps)/len(temps):.1f}°C\n")


if __name__ == "__main__":
    main()
