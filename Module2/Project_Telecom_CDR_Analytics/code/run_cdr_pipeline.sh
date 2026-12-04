#!/bin/bash
set -e

BASE_DIR="Module2/Project_Telecom_CDR_Analytics"
STREAMING_JAR=$(ls "$HADOOP_HOME"/share/hadoop/tools/lib/hadoop-streaming-*.jar | head -n 1)

echo "=== MILESTONE 1: Partitioned HDFS Archival Setup (Year/Month) ==="
hadoop fs -rm -r -f /telecom
hadoop fs -mkdir -p /telecom/cdr/archive/2026/11 /telecom/cdr/archive/2026/12
hadoop fs -copyFromLocal "$BASE_DIR/input/cdr_2026_11.log" /telecom/cdr/archive/2026/11/
hadoop fs -copyFromLocal "$BASE_DIR/input/cdr_2026_12.log" /telecom/cdr/archive/2026/12/
hadoop fs -ls -R /telecom/cdr/archive

echo -e "\n=== MILESTONES 2 & 3: MapReduce (Mapper + Combiner + Hash Partitioner + 2 Reducers + Gzip Shuffle Compression) ==="
hadoop jar "$STREAMING_JAR" \
  -D mapreduce.job.name="Telecom_CDR_Dropped_Calls_Analytics" \
  -D mapreduce.job.reduces=2 \
  -D mapreduce.partition.keypartitioner.options=-k1,1 \
  -D mapreduce.map.output.compress=true \
  -D mapreduce.map.output.compress.codec=org.apache.hadoop.io.compress.GzipCodec \
  -files "$BASE_DIR/code/cdr_mapper.py,$BASE_DIR/code/cdr_combiner.py,$BASE_DIR/code/cdr_reducer.py" \
  -mapper "python3 cdr_mapper.py" \
  -combiner "python3 cdr_combiner.py" \
  -reducer "python3 cdr_reducer.py" \
  -partitioner org.apache.hadoop.mapred.lib.KeyFieldBasedPartitioner \
  -input "/telecom/cdr/archive/*/*" \
  -output /telecom/cdr/output

echo -e "\n=== Reducer Partition Files in HDFS ==="
hadoop fs -ls /telecom/cdr/output

echo -e "\n=== Total Dropped Calls Per Cellular Tower (Sorted) ==="
hadoop fs -cat /telecom/cdr/output/part-* | sort -k2,2nr | tee "$BASE_DIR/output/cdr_analytics_output.txt"
