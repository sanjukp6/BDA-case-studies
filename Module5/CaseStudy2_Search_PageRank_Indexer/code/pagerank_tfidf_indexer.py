import os
from pyspark.sql import SparkSession
from pyspark.sql import functions as F
from pyspark.sql.window import Window
from pyspark.ml.feature import Tokenizer, HashingTF, IDF
from pyspark.ml.linalg import Vector

spark = (
    SparkSession.builder
    .appName("Module5-CaseStudy2-SearchPageRankTFIDF")
    .master("local[*]")
    .config("spark.sql.shuffle.partitions", "4")
    .getOrCreate()
)
spark.sparkContext.setLogLevel("WARN")

base_dir = os.path.abspath("Module5/CaseStudy2_Search_PageRank_Indexer")
input_path = f"file://{base_dir}/input/wiki_docs.csv"
output_path = os.path.join(base_dir, "output", "case_study2_output.txt")

docs_df = (
    spark.read
    .option("header", "true")
    .csv(input_path)
    .withColumn("doc_id", F.trim(F.col("doc_id")))
    .withColumn("title", F.trim(F.col("title")))
    .withColumn("outlinks_clean", F.trim(F.coalesce(F.col("outlinks"), F.lit(""))))
    .withColumn("body_text", F.lower(F.trim(F.coalesce(F.col("body_text"), F.lit("")))))
    .cache()
)

vertices = docs_df.select("doc_id", "title").distinct()
num_docs = vertices.count()

# Directed edges (src -> dst) where dst is a valid vertex in the corpus
edges_raw = (
    docs_df
    .withColumn("dst", F.explode(F.split(F.col("outlinks_clean"), "\\s+")))
    .withColumn("dst", F.trim(F.col("dst")))
    .filter(F.col("dst") != "")
    .select(F.col("doc_id").alias("src"), "dst")
    .join(vertices.select(F.col("doc_id").alias("dst")), on="dst", how="inner")
    .distinct()
)

out_deg = edges_raw.groupBy("src").agg(F.count("dst").alias("out_degree"))
adj_df = edges_raw.join(out_deg, on="src", how="inner")  # src, dst, out_degree

# Iterative PageRank with damping factor d = 0.85
damping = 0.85
iterations = 15

ranks = vertices.select("doc_id").withColumn("rank", F.lit(1.0 / num_docs))

for _ in range(iterations):
    dangling_mass = (
        ranks.join(out_deg, ranks.doc_id == out_deg.src, "left_anti")
        .agg(F.coalesce(F.sum("rank"), F.lit(0.0)))
        .collect()[0][0]
    )
    contributions = (
        ranks.join(adj_df, ranks.doc_id == adj_df.src, "inner")
        .withColumn("contrib", F.col("rank") / F.col("out_degree"))
        .groupBy("dst")
        .agg(F.sum("contrib").alias("incoming_rank"))
    )
    ranks = (
        vertices.select("doc_id")
        .join(contributions.withColumnRenamed("dst", "doc_id"), on="doc_id", how="left")
        .withColumn("incoming", F.coalesce(F.col("incoming_rank"), F.lit(0.0)))
        .withColumn(
            "rank",
            F.lit((1.0 - damping) / num_docs)
            + F.lit(damping) * (F.col("incoming") + F.lit(dangling_mass / num_docs))
        )
        .select("doc_id", "rank")
    )

# TF-IDF relevance score across document bodies
tokenizer = Tokenizer(inputCol="body_text", outputCol="tokens")
words_df = tokenizer.transform(docs_df)

hashing_tf = HashingTF(inputCol="tokens", outputCol="raw_features", numFeatures=256)
featurized_df = hashing_tf.transform(words_df)

idf = IDF(inputCol="raw_features", outputCol="tfidf_features")
idf_model = idf.fit(featurized_df)
tfidf_df = idf_model.transform(featurized_df)

def vector_l2_norm(vec: Vector) -> float:
    return float(vec.norm(2.0)) if vec is not None else 0.0

norm_udf = F.udf(vector_l2_norm, "double")
tfidf_scored = tfidf_df.withColumn("tfidf_score", norm_udf(F.col("tfidf_features")))

# Normalize PageRank and TF-IDF [0, 1] and combine into Hybrid Ranking Score
combined = (
    ranks.join(tfidf_scored, on="doc_id", how="inner")
    .withColumn("max_pr", F.max("rank").over(Window.partitionBy()))
    .withColumn("max_tfidf", F.max("tfidf_score").over(Window.partitionBy()))
    .withColumn(
        "norm_pagerank",
        F.when(F.col("max_pr") > 0, F.col("rank") / F.col("max_pr")).otherwise(0.0)
    )
    .withColumn(
        "norm_tfidf",
        F.when(F.col("max_tfidf") > 0, F.col("tfidf_score") / F.col("max_tfidf")).otherwise(0.0)
    )
    .withColumn(
        "hybrid_score",
        F.round(0.6 * F.col("norm_pagerank") + 0.4 * F.col("norm_tfidf"), 4)
    )
    .orderBy(F.desc("hybrid_score"), F.desc("rank"))
)

rows = combined.select(
    "doc_id", "title", "rank", "tfidf_score", "hybrid_score"
).collect()

lines = [
    f"=== PAGERANK (d={damping}, iters={iterations}) + TF-IDF HYBRID SEARCH INDEX ===",
]
for idx, r in enumerate(rows, start=1):
    lines.append(
        f"{idx}. {r['doc_id']} ({r['title']}) | "
        f"PageRank={r['rank']:.4f} | TF-IDF={r['tfidf_score']:.4f} | "
        f"HybridScore={r['hybrid_score']:.4f}"
    )

report = "\n".join(lines)
print(report)

os.makedirs(os.path.dirname(output_path), exist_ok=True)
with open(output_path, "w", encoding="utf-8") as f:
    f.write(report + "\n")

spark.stop()
