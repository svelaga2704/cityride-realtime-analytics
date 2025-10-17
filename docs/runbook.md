# 🧭 CityRide Real-Time Bike Analytics – Runbook

## 1️⃣ Overview
This runbook provides quick operational guidance for maintaining and troubleshooting the **CityRide Real-Time Bike Analytics** pipeline.

**Goal:**  
Automate ingestion of CitiBike station data into Databricks (Bronze → Silver → Gold), and refresh Tableau dashboards with near real-time metrics.

---

## 2️⃣ Daily Health Checks

### ✅ Databricks Job
| Check | What to Do | Expected Result |
|--------|-------------|----------------|
| Job status | Open **Databricks → Jobs & Pipelines → CityRide_Realtime_Pipeline** | Last run = ✅ Successful |
| Schedule | Verify the **frequency (every 39 minutes)** | Notebook runs automatically |
| Cluster | Confirm **cityride-realtime-cluster** is active & terminated after idle period | Cluster auto-terminates after 120 mins inactivity |
| Logs | Click “View details” → check for PySpark or Delta write errors | No exceptions |

---

## 3️⃣ Troubleshooting Common Errors

| Issue | Possible Cause | Fix |
|-------|----------------|-----|
| ❌ *Missing cloud file scheme (DBFS)* | Unity Catalog table creation using `LOCATION 'dbfs:/...'` | Use `USING DELTA LOCATION '/mnt/...'` instead |
| ⚠️ *Invalid parameter value / Missing path* | DBFS mount or path not found | Recreate mount point or adjust file path |
| ⚠️ *Unresolved column (e.g., `name` not found)* | Mismatch between Bronze schema and join columns | Re-run Bronze load to ensure `station_information` joined |
| 💤 *Job didn’t trigger on schedule* | Job paused / cluster terminated | Resume job, ensure schedule active |
| 📉 *No new rows in Gold layer* | API feed not updated / network lag | Validate API URL manually in browser |

---

## 4️⃣ Manual Run Procedure

If automation fails, run the notebook manually:

1. Go to **Databricks → Workspace → Notebooks → CityRide_Pipeline**  
2. Attach cluster: `cityride-realtime-cluster`
3. Run all cells (Shift + Enter through the notebook)
4. Verify table counts:
   ```sql
   SELECT COUNT(*) FROM cityride_bronze_station_status;
   SELECT COUNT(*) FROM cityride_silver_station_enriched;
   SELECT COUNT(*) FROM cityride_gold_top10_busy;
5. Check DBFS paths:
dbutils.fs.ls("/mnt/cityride/gold/")

5️⃣ Tableau Dashboard Refresh

If data seems stale:
Confirm latest CSV exports exist in gold layer.
If using Tableau Public, click “Edit → Refresh Data” on your workbook.
Re-publish if needed.

6️⃣ Maintenance
Task	Frequency	Notes
✅ Verify Databricks job success	Daily	Quick scan of last 5 runs
🔁 Refresh Tableau extract	Weekly (auto if live)	Recheck Tableau link post-refresh
🧹 Cleanup old cluster logs	Monthly	Use dbutils.fs.rm() for outdated logs
🔒 Review permissions	Quarterly	Confirm correct IAM or DBFS access roles


7️⃣ Key Paths
Layer	DBFS Path	Description
Bronze	/mnt/cityride/bronze/station_status	Raw JSON + ingest timestamp
Silver	/mnt/cityride/silver/station_enriched	Joined station + status data
Gold (hourly)	/mnt/cityride/gold/hourly_utilization	Aggregated by hour
Gold (top10)	/mnt/cityride/gold/top10_busy	Top 10 by total availability


8️⃣ Quick Validation Queries
Example (Gold - Top 10 Busy Stations)

SELECT name, total_availability
FROM cityride_gold_top10_busy
ORDER BY total_availability DESC
LIMIT 10;


Example (Hourly Trend)

SELECT hour(ingest_time) AS hour, avg(num_bikes_available) AS avg_bikes
FROM cityride_silver_station_enriched
GROUP BY hour(ingest_time)
ORDER BY hour;



9️⃣ Escalation
Contact	Role	Responsibility
Sai Praneeth Velaga	Data Engineer / Project Owner	Databricks notebook & job management
(Optional teammate)	Dashboard Analyst	Tableau maintenance
Databricks Support	Cloud platform	Cluster / job runtime issues


10️⃣ Version History
Date	Change	Author
Oct 2025	Initial pipeline & Tableau dashboard setup	Sai Praneeth Velaga
Oct 2025	Added scheduler + real-time feed integration	Sai Praneeth
Oct 2025	Documentation & runbook added	ChatGPT