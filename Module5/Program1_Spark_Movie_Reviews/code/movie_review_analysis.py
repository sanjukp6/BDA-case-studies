import os
from pyspark.sql import SparkSession
from pyspark.sql import functions as F

spark = (
    SparkSession.builder
    .appName("Module5-Program1-MovieReviewAnalysis")
    .master("local[*]")
    .getOrCreate()
)
spark.sparkContext.setLogLevel("WARN")

base_dir = os.path.abspath("Module5/Program1_Spark_Movie_Reviews")
input_path = f"file://{base_dir}/input/movie_reviews.csv"
output_path = os.path.join(base_dir, "output", "program1_output.txt")

df = (
    spark.read
    .option("header", "true")
    .option("inferSchema", "true")
    .csv(input_path)
)

normalized = df.withColumn(
    "clean_sentiment",
    F.lower(F.trim(F.col("sentiment")))
).filter(F.col("clean_sentiment").isin("positive", "negative"))

counts_df = (
    normalized.groupBy("clean_sentiment")
    .agg(F.count("*").alias("review_count"))
    .orderBy(F.desc("review_count"))
)

rows = counts_df.collect()
total_reviews = sum(r["review_count"] for r in rows)

lines = [
    "=== MOVIE REVIEW SENTIMENT SUMMARY ===",
    f"Total Analyzed Reviews: {total_reviews}",
    "",
]
for r in rows:
    lines.append(f"{r['clean_sentiment'].capitalize()} Reviews: {r['review_count']}")

lines.append("\n=== BREAKDOWN BY MOVIE & SENTIMENT ===")
movie_rows = (
    normalized.groupBy("movie_title", "clean_sentiment")
    .agg(F.count("*").alias("count"))
    .orderBy("movie_title")
    .collect()
)
for mr in movie_rows:
    lines.append(f"{mr['movie_title']} | {mr['clean_sentiment']} | {mr['count']}")

report = "\n".join(lines)
print(report)

os.makedirs(os.path.dirname(output_path), exist_ok=True)
with open(output_path, "w", encoding="utf-8") as f:
    f.write(report + "\n")

spark.stop()
