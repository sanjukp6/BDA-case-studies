# Big Data Analytics — Module 3 Case Studies (MongoDB)

This module covers MongoDB CRUD operations, indexing strategies, the Bucket Pattern for time-series telemetry, aggregation pipelines, and multi-document ACID transactions.

See [INSTALLATION.md](INSTALLATION.md) for MongoDB and replica set setup instructions.

## Repository Structure
```text
Module3/
├── README.md
├── INSTALLATION.md
├── Program1_Library_Management/
│   ├── input/books.json
│   ├── code/library_ops.js
│   └── output/program1_output.txt
├── Program2_Student_Performance/
│   ├── input/students_marks.json
│   ├── code/student_performance.js
│   └── output/program2_output.txt
├── Project1_Ecommerce_Catalog/
│   ├── input/catalog_seed.json
│   ├── code/ecommerce_catalog.js
│   └── output/project1_output.txt
├── Project2_IoT_Telemetry/
│   ├── input/telemetry_stream.json
│   ├── code/iot_telemetry.js
│   └── output/project2_output.txt
└── Project3_ACID_Asset_Ledger/
    ├── input/portfolios_seed.json
    ├── code/acid_asset_ledger.py
    └── output/project3_output.txt
```

---

## Program 1: Library Management System
Creates the `Books` collection in `library_db`, inserts book records from `books.json`, updates an author's name (`updateOne`), and deletes a selected book (`deleteOne`).

**Run:**
```bash
mongosh --quiet --file Module3/Program1_Library_Management/code/library_ops.js
```

---

## Program 2: Student Performance Analysis
Creates the `Student` collection in `college_performance_db`, inserts marks data from `students_marks.json`, and queries students scoring above 80 marks (`$gt: 80`) sorted descending by marks.

**Run:**
```bash
mongosh --quiet --file Module3/Program2_Student_Performance/code/student_performance.js
```

---

## Project Blueprint 1: Dynamic E-Commerce Product Catalog Platform
* **Polymorphic Seed Ingestion:** Stores contrasting categories (`Electronics`, `Apparel`, `Fresh Groceries`) inside a single `products` collection with shared top-level fields and dynamic `attributes` sub-documents.
* **Compound & Wildcard Indexing:** Creates `{ department: 1, base_price: -1 }` and wildcard index `{ "attributes.$**": 1 }`.
* **MQL Query & Aggregation Pipeline:** Filters products with `attributes.warranty_period_months >= 12` and computes total stock valuation, total units, SKU count, and average item price per department.

**Run:**
```bash
mongosh --quiet --file Module3/Project1_Ecommerce_Catalog/code/ecommerce_catalog.js
```

---

## Project Blueprint 2: IoT Telemetry & Analytics Platform
* **Hourly Bucket Pattern:** Groups sensor telemetry (`DEV-101`, `DEV-102`, `DEV-201`) into hourly `sensor_buckets` documents using `$push`, `$inc`, `$min`, and `$max` with `upsert: true`.
* **Compound Index Tuning:** Deploys `{ device_id: 1, start_time: 1 }` for time-windowed queries.
* **Real-Time Analytics Pipeline:** Filters the time window (`$match`), unwinds `metrics` (`$unwind`), aggregates temperature/vibration/voltage stats per device and factory, and flags thermal/vibration threshold alerts.

**Run:**
```bash
mongosh --quiet --file Module3/Project2_IoT_Telemetry/code/iot_telemetry.js
```

---

## Project Blueprint 3: Multi-Document ACID Asset Management System
* **Polymorphic Portfolios Schema:** Stores multi-tier holdings (`EQUITY`, `BOND`, `OPTION`) with custom asset metadata alongside `cash_balance` inside `portfolios`.
* **Atomic Multi-Document Settlement:** Executes a `pymongo` `session.with_transaction()` settlement (`PF-1001` -> `PF-1002` for 100 `AAPL` units at `$190.00` = `$19,000`) with `snapshot` read concern and `majority` write concern.
* **Append-Only Audit Trail:** Records a SHA-256 transaction hash, compliance tag, and UTC timestamp in `ledger_logs` within the same ACID transaction.

**Run:**
```bash
python3 Module3/Project3_ACID_Asset_Ledger/code/acid_asset_ledger.py
```
