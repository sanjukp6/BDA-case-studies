import os
import shutil
from pyspark.sql import SparkSession
from pyspark.sql import functions as F
from pyspark.sql.types import StructType, StructField, StringType, DoubleType, TimestampType

spark = (
    SparkSession.builder
    .appName("Module5-CaseStudy1-RealTimeFraudDetection")
    .master("local[*]")
    .config("spark.sql.shuffle.partitions", "4")
    .config("spark.sql.tungsten.enabled", "true")
    .getOrCreate()
)
spark.sparkContext.setLogLevel("WARN")

base_dir = os.path.abspath("Module5/CaseStudy1_Fraud_Detection_Stream")
stream_dir = os.path.join(base_dir, "input_stream")
checkpoint_dir = os.path.join(base_dir, "checkpoint")
output_txt = os.path.join(base_dir, "output", "case_study1_output.txt")

shutil.rmtree(checkpoint_dir, ignore_errors=True)
os.makedirs(checkpoint_dir, exist_ok=True)
os.makedirs(os.path.dirname(output_txt), exist_ok=True)

# Historical customer risk profiles (in-memory DataFrame for dynamic join)
profiles_data = [
    ("CARD-101", 1500.0, "Bengaluru"),
    ("CARD-102", 800.0, "Davangere"),
    ("CARD-103", 5000.0, "Chennai"),
]
profiles_df = spark.createDataFrame(
    profiles_data,
    ["card_id", "max_single_txn_limit", "home_city"]
)

txn_schema = StructType([
    StructField("txn_id", StringType(), True),
    StructField("card_id", StringType(), True),
    StructField("amount", DoubleType(), True),
    StructField("location_gps", StringType(), True),
    StructField("city", StringType(), True),
    StructField("timestamp", StringType(), True),
])

raw_stream = (
    spark.readStream
    .schema(txn_schema)
    .json(f"file://{stream_dir}")
    .withColumn("event_time", F.to_timestamp(F.col("timestamp")))
    .withWatermark("event_time", "10 minutes")
)

enriched_stream = raw_stream.join(
    F.broadcast(profiles_df),
    on="card_id",
    how="left"
)

# 5-minute sliding velocity window per card (slides every 1 minute)
velocity_windowed = (
    enriched_stream
    .groupBy(
        F.window(F.col("event_time"), "5 minutes", "1 minute"),
        F.col("card_id"),
        F.col("home_city"),
        F.col("max_single_txn_limit")
    )
    .agg(
        F.count("txn_id").alias("txn_count_5m"),
        F.approx_count_distinct("city").alias("distinct_cities_5m"),
        F.sum("amount").alias("total_spend_5m"),
        F.max("amount").alias("max_txn_amount"),
        F.collect_list("txn_id").alias("txn_ids")
    )
    .withColumn(
        "fraud_risk_score",
        F.round(
            (F.col("distinct_cities_5m") * 35.0)
            + (F.col("txn_count_5m") * 15.0)
            + F.when(F.col("max_txn_amount") > F.col("max_single_txn_limit"), 35.0).otherwise(0.0),
            2
        )
    )
    .withColumn(
        "action_trigger",
        F.when(
            (F.col("distinct_cities_5m") >= 2) | (F.col("fraud_risk_score") >= 70.0),
            F.lit("SUSPEND_CARD_IMMEDIATE")
        ).otherwise(F.lit("ALLOW"))
    )
)

# Write flagged alerts to memory sink for inspection & output report
query = (
    velocity_windowed.writeStream
    .outputMode("update")
    .format("memory")
    .queryName("fraud_velocity_alerts")
    .trigger(availableNow=True)
    .option("checkpointLocation", f"file://{checkpoint_dir}")
    .start()
)
query.awaitTermination()

result_df = spark.sql("""
    SELECT
        CAST(window.start AS STRING) AS window_start,
        CAST(window.end AS STRING) AS window_end,
        card_id,
        home_city,
        txn_count_5m,
        distinct_cities_5m,
        ROUND(total_spend_5m, 2) AS total_spend_5m,
        fraud_risk_score,
        action_trigger,
        txn_ids
    FROM fraud_velocity_alerts
    ORDER BY fraud_risk_score DESC, card_id
""")

rows = result_df.collect()
lines = [
    "=== REAL-TIME FRAUD VELOCITY WINDOW EVALUATION (5m WINDOW) ===",
]
for r in rows:
    lines.append(
        f"{r['card_id']} | window=[{r['window_start']} -> {r['window_end']}] | "
        f"txns={r['txn_count_5m']} | cities={r['distinct_cities_5m']} | "
        f"spend={r['total_spend_5m']} | risk={r['fraud_risk_score']} | "
        f"action={r['action_trigger']} | txns_list={r['txn_ids']}"
    )

report = "\n".join(lines)
print(report)

with open(output_txt, "w", encoding="utf-8") as f:
    f.write(report + "\n")

spark.stop()
