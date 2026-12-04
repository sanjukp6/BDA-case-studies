#!/bin/bash
set -e

BASE_DIR="Module2/Program2_Hashtag_Analysis"
STREAMING_JAR=$(ls "$HADOOP_HOME"/share/hadoop/tools/lib/hadoop-streaming-*.jar | head -n 1)

echo "=== 1. Preparing HDFS Input Directory ==="
hdfs dfs -rm -r -f /social_media
hdfs dfs -mkdir -p /social_media/input
hdfs dfs -put "$BASE_DIR/input/social_posts.txt" /social_media/input/

echo -e "\n=== 2. Running Hashtag Word Count MapReduce Job ==="
hadoop jar "$STREAMING_JAR" \
  -files "$BASE_DIR/code/hashtag_mapper.py,$BASE_DIR/code/hashtag_reducer.py" \
  -mapper "python3 hashtag_mapper.py" \
  -reducer "python3 hashtag_reducer.py" \
  -input /social_media/input \
  -output /social_media/output

echo -e "\n=== 3. Hashtag Frequencies (Sorted by Most Frequent) ==="
hdfs dfs -cat /social_media/output/part-00000 | sort -k2,2nr | tee "$BASE_DIR/output/program2_output.txt"
