# 🌦️ Weather API Data Pipeline

Fetches real-time weather data from a public API, stores it in SQLite, and generates daily trend reports. Demonstrates API ingestion — a core Data Engineering skill.

## 📌 What This Project Does
- Calls the **Open-Meteo** public weather API (no API key needed!)
- Fetches hourly temperature, humidity & wind speed for any city
- Stores data in a SQLite database with timestamps
- Visualises temperature trends as a simple ASCII chart
- Can be scheduled to run repeatedly (simulates a real pipeline)

## 🛠️ Tech Stack
- Python 3.x
- Requests
- Pandas
- SQLite3
- Schedule (optional, for automated runs)

## 📁 Project Structure
```
project2_weather_api/
│
├── weather_pipeline.py    # Main pipeline script
├── visualise.py           # ASCII chart of temperature trend
├── requirements.txt
└── README.md
```

## ▶️ How to Run

```bash
# Install dependencies
pip install -r requirements.txt

# Fetch and store weather data
python weather_pipeline.py

# View temperature trend chart
python visualise.py
```

## 🌍 Change the City
Edit the `CITY` and coordinates in `weather_pipeline.py`:
```python
CITY = "Chennai"
LATITUDE  = 13.0827
LONGITUDE = 80.2707
```

## 💡 Key Concepts Demonstrated
- REST API consumption
- JSON parsing & flattening
- Incremental data loading (no duplicates on re-run)
- Time-series data storage
- Scheduling / automation basics
