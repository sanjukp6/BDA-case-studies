# Big Data Analytics — Module 4 Case Studies (Apache Pig & Apache Hive)

This module covers distributed ETL pipelines in **Apache Pig** and relational data warehousing, partitioning, bucketing, and OLAP analytics in **Apache Hive**.

See [INSTALLATION.md](INSTALLATION.md) for Apache Pig, Apache Hive, Derby metastore, and Hadoop HDFS setup details.

## Repository Structure
```text
Module4/
├── README.md
├── INSTALLATION.md
├── Program1_Hive_Employee_Salary/
│   ├── input/employees.csv
│   ├── code/employee_salary.hql
│   └── output/program1_output.txt
├── Program2_Pig_Sales_Processing/
│   ├── input/daily_sales.csv
│   ├── code/sales_processing.pig
│   └── output/program2_output.txt
├── Project1_Clickstream_ETL/
│   ├── input/banking_clickstream.log
│   ├── code/clickstream_etl.pig
│   └── output/project1_output.txt
└── Project2_Retail_Data_Warehouse/
    ├── input/retail_transactions_stage.csv
    ├── code/retail_warehouse.hql
    └── output/project2_output.txt
```

---

## Program 1: Hive Employee Salary & Department Analytics
Creates a Hive table from `employees.csv`, filters high-earning employees, computes department-wise average and total salaries, and orders results.

**Run:**
```bash
hive -f Module4/Program1_Hive_Employee_Salary/code/employee_salary.hql
```

---

## Program 2: Pig Daily Sales Aggregation & Filtering
Loads `daily_sales.csv` using `PigStorage`, filters valid sales records, groups by product category, and computes total revenue and transaction counts.

**Run:**
```bash
pig -x local Module4/Program2_Pig_Sales_Processing/code/sales_processing.pig
```

---

## Project 1: Banking Clickstream Log ETL (Apache Pig)
Parses raw semi-structured `banking_clickstream.log` entries, strips malformed/bot records, normalizes timestamps and session events, and aggregates user funnel conversions.

**Run:**
```bash
pig -x local Module4/Project1_Clickstream_ETL/code/clickstream_etl.pig
```

---

## Project 2: Retail Enterprise Data Warehouse (Apache Hive)
Builds a partitioned and bucketed Hive warehouse from `retail_transactions_stage.csv` with dynamic partitioning and runs OLAP rollups across region, category, and payment channels.

**Run:**
```bash
hive -f Module4/Project2_Retail_Data_Warehouse/code/retail_warehouse.hql
```
