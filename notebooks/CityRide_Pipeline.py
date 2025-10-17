# Databricks notebook source
import requests
from pyspark.sql import functions as F

url = "https://gbfs.citibikenyc.com/gbfs/en/station_status.json"
data = requests.get(url, timeout=10).json()

df = spark.createDataFrame(data["data"]["stations"])
df = df.withColumn("ingest_time", F.current_timestamp())

display(df.limit(10))

import requests
from pyspark.sql import functions as F

# CitiBike station_information (NYC)
info_url = "https://gbfs.citibikenyc.com/gbfs/en/station_information.json"
info_resp = requests.get(info_url, timeout=30)
info_payload = info_resp.json()

info_df = spark.createDataFrame(info_payload["data"]["stations"]).select(
    "station_id", "name", "lat", "lon"
)
info_df = info_df.dropDuplicates(["station_id"])  # just in case

display(info_df.limit(5))
from pyspark.sql import functions as F

# Bronze status
bronze_df = spark.table("hive_metastore.cityride.bronze_station_status")

# Join status with station info on station_id, then aggregate
silver_df = (
    bronze_df.alias("st")
    .join(info_df.alias("si"), on="station_id", how="left")
    .groupBy("station_id", "name", "lat", "lon")
    .agg(
        F.avg("num_bikes_available").alias("avg_bikes"),
        F.avg("num_docks_available").alias("avg_docks")
    )
)

display(silver_df.limit(10))

silver_path = "/mnt/cityride/silver/station_aggregates"

(
    silver_df.write
    .format("delta")
    .mode("overwrite")
    .save(silver_path)
)

spark.sql(f"""
CREATE TABLE IF NOT EXISTS hive_metastore.cityride.silver_station_aggregates
USING DELTA
LOCATION '{silver_path}'
""")

print("✅ Silver layer (with names/coords) created successfully.")

from pyspark.sql import functions as F

# Read from the Silver layer
silver_df = spark.table("hive_metastore.cityride.silver_station_aggregates")

# Compute Top 10 Busy Stations (based on total availability)
gold_df = (
    silver_df
    .withColumn("total_availability", F.col("avg_bikes") + F.col("avg_docks"))
    .orderBy(F.desc("total_availability"))
    .limit(10)
)

display(gold_df)

# Save Gold table
gold_path = "dbfs:/FileStore/cityride/gold/top10_busy_stations"

(
    gold_df.write
    .format("delta")
    .mode("overwrite")
    .save(gold_path)
)

# Register in metastore for SQL access
spark.sql(f"""
CREATE TABLE IF NOT EXISTS hive_metastore.cityride.gold_top10_busy_stations
USING DELTA
LOCATION '{gold_path}'
""")

print("🏅 Gold layer created successfully.")








