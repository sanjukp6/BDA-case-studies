# Big Data Analytics — Module 1 Case Studies

This repository contains the code, input datasets, generated outputs, installation steps, and analysis for **Module 1 Case Studies**.

## Repository Structure
```text
module1_lab/
├── README.md
├── INSTALLATION.md
├── Program1_Online_Shopping/
│   ├── input/
│   │   ├── customers.csv
│   │   ├── transactions.json
│   │   └── reviews.txt
│   ├── code/
│   │   └── analyze_ecommerce.py
│   └── output/
│       └── program1_output.txt
└── Program2_Student_DB_Migration/
    ├── input/
    │   ├── students.csv
    │   └── students.json
    ├── code/
    │   ├── mysql_students.sql
    │   └── mongodb_students.js
    └── output/
        ├── mysql_output.txt
        └── mongodb_output.txt
```

See [INSTALLATION.md](INSTALLATION.md) for environment setup instructions.

---

## Program 1: Online Shopping Website Data

An e-commerce company stores customer details in CSV files, product reviews in text files, and transaction records in JSON format.

### 1. Dataset Classification
* **Customer Details (`customers.csv`) — Structured Data:** Follows a rigid tabular schema with fixed rows, columns, and consistent data types.
* **Transaction Records (`transactions.json`) — Semi-Structured Data:** Does not follow a strict table format, but uses self-describing key-value pairs, nested arrays, and objects.
* **Product Reviews (`reviews.txt`) — Unstructured Data:** Free-form natural language text with no predefined schema or structural tags.

### 2. Storage Requirements Comparison
| Factor | Structured (CSV) | Semi-Structured (JSON) | Unstructured (Text) |
| :--- | :--- | :--- | :--- |
| **Storage Footprint** | Lowest; stores only values with minimal delimiter overhead. | Moderate to High; repeats key names in every record. | Variable to High; grows with text length and needs large search indexes. |
| **Typical Storage System** | RDBMS (MySQL, PostgreSQL), Data Warehouses. | NoSQL Document Stores (MongoDB, CouchDB). | Data Lakes, Object Storage (S3), HDFS. |
| **Schema Flexibility** | Rigid; schema changes affect all rows. | Flexible; records can have optional or nested fields. | None; accepts arbitrary text. |
| **Indexing & Compression** | High compression; fast B-Tree indexing. | Moderate compression; path/inverted indexes. | Requires full-text search engines (e.g., Elasticsearch). |

### 3. Which Data Type Is Easier to Analyze and Why?
**Structured data (`customers.csv`)** is the easiest to analyze:
* Loads directly into SQL databases, Excel, BI tools, or Python (`csv` / `pandas`) with minimal preprocessing.
* Consistent columns and types allow instant filtering, sorting, grouping, and aggregation.
* Semi-structured JSON often requires flattening nested arrays, while unstructured text requires Natural Language Processing (NLP), tokenization, and sentiment analysis to extract insights.

### How to Run Program 1
```bash
python3 Program1_Online_Shopping/code/analyze_ecommerce.py
```

---

## Program 2: College Student Database Migration (MySQL to MongoDB)

Demonstrates creating a sample student dataset, storing and querying it in both MySQL (relational) and MongoDB (NoSQL document store), and comparing their insertion and retrieval workflows.

### How to Run Program 2
**MySQL:**
```bash
sudo mysql -t < Program2_Student_DB_Migration/code/mysql_students.sql
```

**MongoDB:**
```bash
mongosh --quiet --file Program2_Student_DB_Migration/code/mongodb_students.js
```

### Comparison of Insertion and Retrieval Processes
| Aspect | MySQL (Relational / SQL) | MongoDB (NoSQL / Document) |
| :--- | :--- | :--- |
| **Schema Requirement** | **Strict schema-on-write.** Requires `CREATE TABLE` with fixed columns and data types before inserting rows. | **Dynamic / schema-less.** Database and collection are created automatically on insert. |
| **Insertion Process** | Uses `INSERT INTO ... VALUES (...)`. Rejects rows with mismatched types or undefined columns. | Uses `insertOne()` / `insertMany()`. Supports nested arrays (`skills`) and optional fields across documents. |
| **Bulk Write Behavior** | Enforces constraints, foreign keys, and table structure on every write. | Faster for nested/complex records since related data is embedded in one document without multi-table inserts. |
| **Retrieval Syntax** | Declarative SQL (`SELECT ... FROM ... WHERE ...`) with strong multi-table `JOIN` support. | JSON-based queries (`db.collection.find({ filter }, { projection })`) and Aggregation Pipelines. |
| **Retrieval Performance** | Fast for structured tabular queries and relational joins. | Fast for fetching complete object profiles in a single read without needing `JOIN`s. |
