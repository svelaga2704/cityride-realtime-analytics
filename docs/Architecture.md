## Project: Real-Time CityRide Bike Analytics

## Live dashboard:

 https://public.tableau.com/app/profile/sai.praneeth.velaga/viz/Real-TimeCityRideBikeAnalytics/CityRide_Dashboard_twbx?publish=yes

## Data source
## CityBike/CitiBike (GBFS) real-time feeds

station_status.json (counts change all day)
station_information.json (names/lat/lon, slower-changing)

## Tech stack
Ingestion/Compute: Databricks (Spark, PySpark)
Lake & Format: DBFS + Delta Lake (Bronze → Silver → Gold)
Orchestration: Databricks Job (scheduled every ~39 min)
Viz: Tableau Public
Flow (Bronze/Silver/Gold)

## Ingest (Bronze)
Pull station_status JSON → append to Delta at /mnt/cityride/bronze/station_status
Add ingest_time for time-series history

## Transform (Silver)
Read Bronze + join with station_information (name, lat, lon)
Keep tidy columns: station_id, name, lat, lon, num_bikes_available, num_docks_available, ingest_time
Write Delta to /mnt/cityride/silver/station_enriched

## Aggregate (Gold)
Hourly Utilization: average bikes/docks per station per hour
Top-10 Busy: total_availability = avg_bikes + avg_docks → top stations
Write Delta to /mnt/cityride/gold/{hourly_utilization, top10_busy}
(Optionally) export small CSV snapshots for Tableau

## Schedule
Databricks Job runs notebook every 30 minutes (cluster: cityride-realtime-cluster), refreshing Gold tables/files for Tableau

## High-level diagram (Markdown)

CityBike GBFS
  ├─ station_status.json  ──┐
  └─ station_information.json ─┐
                               │
                      Databricks Notebook (PySpark, scheduled)
                               │
                      Bronze (Delta: raw status + ingest_time)
                               │ join on station_id
                      Silver (Delta: name/coords + tidy fields)
                               │
                    Gold (Delta/CSV: hourly_trend, top10_busy)
                               │
                          Tableau Public Dashboard
                      (Map • Hourly trend • Top 10 bars)
