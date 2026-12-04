CREATE DATABASE IF NOT EXISTS retail_dw;
USE retail_dw;

SET hive.exec.dynamic.partition=true;
SET hive.exec.dynamic.partition.mode=nonstrict;
SET hive.vectorized.execution.enabled=false;

DROP TABLE IF EXISTS retail_transactions_stage;
CREATE EXTERNAL TABLE retail_transactions_stage (
  txn_id STRING,
  region STRING,
  product_category STRING,
  raw_items STRING,
  txn_date STRING,
  transaction_year INT,
  transaction_month INT
)
ROW FORMAT DELIMITED
FIELDS TERMINATED BY '|'
STORED AS TEXTFILE
LOCATION '/module4/hive/retail_stage_input';

DROP TABLE IF EXISTS retail_transactions_orc;
CREATE TABLE retail_transactions_orc (
  txn_id STRING,
  region STRING,
  product_category STRING,
  items ARRAY<STRUCT<item_id:INT, quantity:INT, price:DOUBLE>>,
  txn_date STRING,
  txn_total DOUBLE
)
PARTITIONED BY (transaction_year INT, transaction_month INT)
CLUSTERED BY (product_category) INTO 4 BUCKETS
STORED AS ORC
TBLPROPERTIES ('orc.compress'='SNAPPY');

DROP TABLE IF EXISTS retail_transactions_unbucketed_orc;
CREATE TABLE retail_transactions_unbucketed_orc (
  txn_id STRING,
  region STRING,
  product_category STRING,
  items ARRAY<STRUCT<item_id:INT, quantity:INT, price:DOUBLE>>,
  txn_date STRING,
  txn_total DOUBLE
)
PARTITIONED BY (transaction_year INT, transaction_month INT)
STORED AS ORC;

INSERT OVERWRITE TABLE retail_transactions_unbucketed_orc
PARTITION (transaction_year, transaction_month)
SELECT
  s.txn_id,
  s.region,
  s.product_category,
  COLLECT_LIST(
    NAMED_STRUCT(
      'item_id', CAST(SPLIT(itm, ':')[0] AS INT),
      'quantity', CAST(SPLIT(itm, ':')[1] AS INT),
      'price', CAST(SPLIT(itm, ':')[2] AS DOUBLE)
    )
  ) AS items,
  s.txn_date,
  SUM(CAST(SPLIT(itm, ':')[1] AS INT) * CAST(SPLIT(itm, ':')[2] AS DOUBLE)) AS txn_total,
  s.transaction_year,
  s.transaction_month
FROM retail_transactions_stage s
LATERAL VIEW EXPLODE(SPLIT(s.raw_items, ',')) exploded_tbl AS itm
GROUP BY
  s.txn_id,
  s.region,
  s.product_category,
  s.txn_date,
  s.transaction_year,
  s.transaction_month;

SELECT '=== TOP PRODUCT CATEGORIES (RANKED BY REVENUE) ===' AS report_section;
SELECT
  product_category,
  ROUND(SUM(txn_total), 2) AS total_revenue,
  COUNT(DISTINCT txn_id) AS total_orders,
  RANK() OVER (ORDER BY SUM(txn_total) DESC) AS revenue_rank
FROM retail_transactions_unbucketed_orc
GROUP BY product_category;

SELECT '=== MONTHLY ROLLING REVENUE & REGIONAL VELOCITY ===' AS report_section;
WITH monthly_regional AS (
  SELECT
    transaction_year,
    transaction_month,
    region,
    product_category,
    SUM(txn_total) AS period_revenue,
    COUNT(DISTINCT txn_id) AS order_count
  FROM retail_transactions_unbucketed_orc
  GROUP BY transaction_year, transaction_month, region, product_category
)
SELECT
  transaction_year,
  transaction_month,
  region,
  product_category,
  ROUND(period_revenue, 2) AS period_revenue,
  ROUND(
    SUM(period_revenue) OVER (
      PARTITION BY region
      ORDER BY transaction_year, transaction_month
      ROWS BETWEEN 1 PRECEDING AND CURRENT ROW
    ),
    2
  ) AS rolling_2m_region_revenue,
  ROUND(
    CAST(order_count AS DOUBLE) /
    SUM(order_count) OVER (PARTITION BY transaction_year, transaction_month),
    4
  ) AS monthly_order_velocity_share
FROM monthly_regional
ORDER BY transaction_year, transaction_month, region;
