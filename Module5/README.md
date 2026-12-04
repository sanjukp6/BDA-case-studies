# Big Data Analytics — Module 5 Case Studies (Apache Spark & PySpark)

This module covers batch DataFrame analytics, Structured Streaming with stateful sliding windows, and graph/NLP ranking pipelines (PageRank + TF-IDF) using **Apache Spark (PySpark)**.

See [INSTALLATION.md](INSTALLATION.md) for OpenJDK 17, `JAVA_HOME`, and PySpark/NumPy environment setup details.

## Repository Structure
```text
Module5/
├── README.md
├── INSTALLATION.md
├── Program1_Spark_Movie_Reviews/
│   ├── input/movie_reviews.csv
│   ├── code/movie_review_analysis.py
│   └── output/program1_output.txt
├── Program2_Page_Popularity/
│   ├── input/page_visits.csv
│   ├── code/page_popularity.py
│   └── output/program2_output.txt
├── CaseStudy1_Fraud_Detection_Stream/
│   ├── input_stream/batch_01.json
│   ├── code/fraud_detection_stream.py
│   └── output/case_study1_output.txt
└── CaseStudy2_Search_PageRank_Indexer/
    ├── input/wiki_docs.csv
    ├── code/pagerank_tfidf_indexer.py
    └── output/case_study2_output.txt
```

---

## Program 1: Movie Review Analysis using Spark
Ingests `movie_reviews.csv`, normalizes sentiment labels, counts positive vs. negative reviews, and summarizes sentiment counts by movie title.

**Run:**
```bash
python3 Module5/Program1_Spark_Movie_Reviews/code/movie_review_analysis.py
```

---

## Program 2: Website Page Popularity Analysis
Ingests `page_visits.csv`, aggregates visit counts per `page_url`, and ranks the top 5 most visited web pages.

**Run:**
```bash
python3 Module5/Program2_Page_Popularity/code/page_popularity.py
```

---

## Case Study 1: Real-Time Fraud Detection & Financial Stream Processing (Apache Spark)
* **Structured Streaming & Broadcast Join:** Ingests JSON card transaction micro-batches with watermarks and joins against in-memory customer risk limits (`F.broadcast`).
* **Stateful Sliding Window Velocity:** Aggregates transactions across 5-minute sliding windows (`F.window(event_time, "5 minutes", "1 minute")`) per `card_id` to detect multi-city swaps and threshold breaches.
* **Automated Card Suspension Trigger:** Scores risk in real time and flags anomalous windows with `SUSPEND_CARD_IMMEDIATE`.

**Run:**
```bash
python3 Module5/CaseStudy1_Fraud_Detection_Stream/code/fraud_detection_stream.py
```

---

## Case Study 2: Intelligent Search Engine & Core Authority Indexer (Link Analytics & PageRank)
* **Directed Document Graph:** Parses `wiki_docs.csv` outlinks into a directed vertex/edge graph.
* **Iterative PageRank (d = 0.85):** Computes authority scores across 15 iterations while redistributing dangling-node rank mass.
* **Hybrid PageRank + TF-IDF Index:** Extracts document body term weights via `Tokenizer`, `HashingTF`, and `IDF`, combining normalized PageRank (`0.6`) and TF-IDF (`0.4`) into a final search ranking index.

**Run:**
```bash
python3 Module5/CaseStudy2_Search_PageRank_Indexer/code/pagerank_tfidf_indexer.py
```
