# Big Data Analytics — Module 2 Case Studies

This module covers Hadoop HDFS file operations, MapReduce word count analysis, and an enterprise-style Telecom Call Detail Record (CDR) archival and log analytics pipeline running on **Apache Hadoop 3.4.3 (HDFS + YARN + MapReduce)**.

See [INSTALLATION.md](INSTALLATION.md) for Hadoop installation and configuration steps.

## Repository Structure
```text
Module2/
├── README.md
├── INSTALLATION.md
├── Program1_University_Assignments/
│   ├── input/
│   ├── code/hdfs_assignment_ops.sh
│   └── output/program1_output.txt
├── Program2_Hashtag_Analysis/
│   ├── input/social_posts.txt
│   ├── code/
│   │   ├── hashtag_mapper.py
│   │   ├── hashtag_reducer.py
│   │   └── run_hashtag_mapreduce.sh
│   └── output/program2_output.txt
└── Project_Telecom_CDR_Analytics/
    ├── input/
    │   ├── cdr_2026_11.log
    │   └── cdr_2026_12.log
    ├── code/
    │   ├── cdr_mapper.py
    │   ├── cdr_combiner.py
    │   ├── cdr_reducer.py
    │   └── run_cdr_pipeline.sh
    └── output/cdr_analytics_output.txt
```

---

## Program 1: University Assignment Storage (HDFS)
Creates department directories (`/university/departments/{CSE,ISE,ECE,Archive}`), uploads sample assignment files, displays file contents (`-cat`), moves an ECE assignment to `Archive` (`-mv`), and deletes a temporary draft (`-rm`).

**Run:**
```bash
./Module2/Program1_University_Assignments/code/hdfs_assignment_ops.sh
```

---

## Program 2: Social Media Hashtag Analysis (MapReduce)
Extracts hashtags from sample social media posts using Python Hadoop Streaming (`hashtag_mapper.py` and `hashtag_reducer.py`) and computes frequency counts across HDFS.

**Run:**
```bash
./Module2/Program2_Hashtag_Analysis/code/run_hashtag_mapreduce.sh
```

---

## Project Blueprint: Distributed Telecom CDR Archival & Log Analytics Platform
Implements a scalable Call Detail Record (CDR) archival and dropped-call analytics pipeline across all three milestones:

1. **Distributed HDFS Storage Setup (Milestone 1):** Ingests raw CDR logs into year/month partitioned HDFS directories (`/telecom/cdr/archive/2026/11` and `/telecom/cdr/archive/2026/12`) configured with a 128 MB block size (`dfs.blocksize = 134217728`). *(Replication factor is set to `1` for single-node WSL2 and scales to `3` in multi-node production clusters.)*
2. **Custom MapReduce Pipeline (Milestone 2):**
   * **Mapper (`cdr_mapper.py`):** Filters out `COMPLETED` calls and emits `{tower_id, 1}` for `DROPPED` calls.
   * **Combiner (`cdr_combiner.py`):** Performs map-side pre-aggregation to minimize shuffle traffic.
   * **Partitioner (`KeyFieldBasedPartitioner`):** Hashes `tower_id` to balance records across 2 Reducers (`part-00000` and `part-00001`).
   * **Reducer (`cdr_reducer.py`):** Aggregates total dropped calls per cellular tower.
3. **Performance Optimization & Codec Integration (Milestone 3):** Enables intermediate shuffle compression using `GzipCodec` (`mapreduce.map.output.compress=true`) to reduce cluster network bandwidth.

**Run:**
```bash
./Module2/Project_Telecom_CDR_Analytics/code/run_cdr_pipeline.sh
```
