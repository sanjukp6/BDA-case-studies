import os
from pyspark.sql import SparkSession
from pyspark.sql import functions as F

spark = (
    SparkSession.builder
    .appName("Module5-Program2-WebsitePagePopularity")
    .master("local[*]")
    .getOrCreate()
)
spark.sparkContext.setLogLevel("WARN")

base_dir = os.path.abspath("Module5/Program2_Page_Popularity")
input_path = f"file://{base_dir}/input/page_visits.csv"
output_path = os.path.join(base_dir, "output", "program2_output.txt")

df = (
    spark.read
    .option("header", "true")
    .option("inferSchema", "true")
    .csv(input_path)
)

page_counts = (
    df.withColumn("clean_page", F.trim(F.col("page_url")))
    .filter(F.col("clean_page").isNotNull() & (F.col("clean_page") != ""))
    .groupBy("clean_page")
    .agg(F.count("*").alias("visit_count"))
    .orderBy(F.desc("visit_count"), F.asc("clean_page"))
)

top_5 = page_counts.limit(5).collect()
all_rows = page_counts.collect()

lines = [
    "=== TOP 5 MOST VISITED WEB PAGES ===",
]
for idx, row in enumerate(top_5, start=1):
    lines.append(f"{idx}. {row['clean_page']} — {row['visit_count']} visits")

lines.append("\n=== ALL PAGE VISIT COUNTS ===")
for row in all_rows:
    lines.append(f"{row['clean_page']} | {row['visit_count']}")

report = "\n".join(lines)
print(report)

os.makedirs(os.path.dirname(output_path), exist_ok=True)
with open(output_path, "w", encoding="utf-8") as f:
    f.write(report + "\n")

spark.stop()
