# Indian Cities Air Quality Pipeline

Collects hourly PM10, PM2.5, NO2 and ozone values for Bengaluru, Delhi, Mumbai and Chennai.

Python extracts from the Open-Meteo API, keeps the raw JSON, cleans it with pandas and
loads MySQL. Reruns update existing rows instead of duplicating them. GitHub Actions runs
a CSV version every six hours.

## Run it
1. `pip install -r requirements.txt`
2. `mysql -u root -p < sql/schema.sql`
3. `export DB_PASSWORD=your_password` (PowerShell: `$env:DB_PASSWORD="your_password"`)
4. `python pipeline.py`, then run the queries in `sql/analysis.sql`

## Limitations
The values are modelled estimates, not ground sensor readings. Raw files are kept only
on the machine that runs the pipeline.

Data: [Open-Meteo](https://open-meteo.com/), using CAMS forecasts.
