# Real-Time CityRide Bike Analytics 🚲

Near-real-time pipeline on Databricks that ingests CitiBike station status, lands it in Delta (Bronze → Silver → Gold), and powers a Tableau dashboard.

**Live dashboard:**  
https://public.tableau.com/app/profile/sai.praneeth.velaga/viz/Real-TimeCityRideBikeAnalytics/CityRide_Dashboard_twbx?publish=yes

---

## ✨ What it shows
- **Station Availability Map** – stations plotted by lat/lon; color/size by bikes/docks
- **Hourly Utilization Trend** – average bikes & docks by hour
- **Top-10 Busy Stations** – ranked by `total_availability = avg_bikes + avg_docks`

---

## 📥 Data
- **Source:** CityBike/CitiBike GBFS feeds  
  - `station_status.json` (frequent)  
  - `station_information.json` (metadata)
- **Frequency:** notebook scheduled ~every 39 minutes via Databricks Job

---

## 🧰 Stack
- **Compute & ETL:** Databricks (Spark, PySpark)
- **Storage/Format:** DBFS + Delta Lake (Bronze/Silver/Gold)
- **Orchestration:** Databricks Jobs (cron-like scheduler)
- **Visualization:** Tableau Public

---

## 🗺️ Architecture
CityBike GBFS → Databricks Notebook (scheduled)
→ Bronze Delta (raw + ingest_time)
→ Silver Delta (join with station_information for name/lat/lon)
→ Gold Delta/CSV:
• hourly_utilization (avg_bikes, avg_docks per hour)
• top10_busy (total_availability = avg_bikes + avg_docks)
→ Tableau Public dashboard (map + trend + bars)

notebooks/
CityRide_Pipeline.py # exported Databricks notebook
job_schedule.json # (optional) job export or screenshot

tableau/
CityRide_Dashboard.twbx # downloadable workbook
screenshots/
station_map.png
hourly_trend.png
top10_bars.png

data-samples/ # tiny sample CSVs for demo (no large data)
cityride_station_latest_sample.csv
cityride_top10_busy_sample.csv

docs/
architecture.png # diagram/screenshot
runbook.md # (optional) ops notes

README.md
.gitignore


> **Note:** Do not commit large raw datasets. Keep only small samples.

---

## 🚀 How to run
1. **Import notebook**  
   Upload `notebooks/CityRide_Pipeline.py` to Databricks Workspace.

2. **Configure paths**  
   At the top of the notebook, set your DBFS paths like:


/mnt/cityride/bronze/station_status
/mnt/cityride/silver/station_enriched
/mnt/cityride/gold/hourly_utilization
/mnt/cityride/gold/top10_busy

(Or use catalog/table names if you registered them in the metastore.)

3. **Run Bronze → Silver → Gold**  
Execute the notebook end-to-end to create/refresh Delta tables and (optionally) export small CSVs for Tableau.

4. **Schedule**  
Create a Databricks Job that runs every **39 minutes** (or 30/60). Attach to your cluster.

5. **Tableau**  
- Open `tableau/CityRide_Dashboard.twbx` locally **or** visit the [live dashboard](https://public.tableau.com/app/profile/sai.praneeth.velaga/viz/Real-TimeCityRideBikeAnalytics/CityRide_Dashboard_twbx?publish=yes).
- Data roles:
  - Map: `Lat` to **Rows**, `Lon` to **Columns**, mark type **Map**; size/color by bikes/docks; label by `Name`.
  - Hourly trend (or treemap): `Hour` on **Columns** (or Treemap tiles), `Avg Bikes` & `Avg Docks` on **Rows** (or Measure Values).
  - Top-10 bars: `Name` on **Rows**, `Total Availability` on **Columns**.

---

## 🔍 Gold layer details
- **Hourly Utilization**
- Grain: `station_id, hour(ingest_time)`
- Metrics: `avg_bikes`, `avg_docks`
- **Top-10 Busy Stations**
- Metric: `total_availability = avg_bikes + avg_docks`
- Returns top 10 by descending total availability

---

## 📈 Future enhancements
- Add alerts (Slack/webhook) for stations with critically low bikes/docks
- Persist a longer history and seasonal trend analysis
- Build a semantic layer (Databricks SQL) and connect Tableau live

---

## ⚖️ License
MIT (or your choice)