#!/bin/bash
set -e

INPUT_DIR="Module2/Program1_University_Assignments/input"

echo "=== 1. Cleaning up previous /university directory (if any) ==="
hdfs dfs -rm -r -f /university

echo -e "\n=== 2. Creating Department Directories in HDFS ==="
hdfs dfs -mkdir -p /university/departments/CSE \
                   /university/departments/ISE \
                   /university/departments/ECE \
                   /university/departments/Archive
hdfs dfs -ls /university/departments

echo -e "\n=== 3. Uploading Assignment Files to HDFS ==="
hdfs dfs -put "$INPUT_DIR/cse_assignment1.txt" /university/departments/CSE/
hdfs dfs -put "$INPUT_DIR/temp_draft.txt" /university/departments/CSE/
hdfs dfs -put "$INPUT_DIR/ise_assignment1.txt" /university/departments/ISE/
hdfs dfs -put "$INPUT_DIR/ece_assignment1.txt" /university/departments/ECE/
hdfs dfs -ls -R /university

echo -e "\n=== 4. Displaying Assignment File Content (CSE) ==="
hdfs dfs -cat /university/departments/CSE/cse_assignment1.txt

echo -e "\n=== 5. Moving ECE Assignment to Archive Directory ==="
hdfs dfs -mv /university/departments/ECE/ece_assignment1.txt /university/departments/Archive/
hdfs dfs -ls /university/departments/Archive

echo -e "\n=== 6. Deleting Temporary Draft File from CSE ==="
hdfs dfs -rm /university/departments/CSE/temp_draft.txt

echo -e "\n=== 7. Final HDFS Directory Structure ==="
hdfs dfs -ls -R /university
