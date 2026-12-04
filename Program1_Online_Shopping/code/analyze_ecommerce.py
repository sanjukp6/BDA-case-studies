import csv
import json
import os

base_dir = os.path.dirname(os.path.abspath(__file__))
input_dir = os.path.join(base_dir, "..", "input")

files = {
    "customers.csv": "Structured Data (Tabular CSV)",
    "transactions.json": "Semi-Structured Data (Key-Value JSON)",
    "reviews.txt": "Unstructured Data (Free-form Text)"
}

print("=== PROGRAM 1: ONLINE SHOPPING WEBSITE DATA ===\n")

print("1. Dataset Classification & Storage Footprint:")
for filename, category in files.items():
    path = os.path.join(input_dir, filename)
    size = os.path.getsize(path)
    print(f" - {filename:18s} | {category:38s} | Size: {size} bytes")

print("\n2. Analyzing Structured Data (customers.csv):")
with open(os.path.join(input_dir, "customers.csv"), "r") as f:
    customers = list(csv.DictReader(f))
    cities = {}
    for c in customers:
        cities[c["city"]] = cities.get(c["city"], 0) + 1
    print(f" Total Customers: {len(customers)}")
    print(f" Customers by City: {cities}")

print("\n3. Analyzing Semi-Structured Data (transactions.json):")
with open(os.path.join(input_dir, "transactions.json"), "r") as f:
    txns = json.load(f)
    total_revenue = sum(t["amount"] for t in txns)
    print(f" Total Transactions: {len(txns)} | Total Revenue: Rs. {total_revenue:.2f}")

print("\n4. Inspecting Unstructured Data (reviews.txt):")
with open(os.path.join(input_dir, "reviews.txt"), "r") as f:
    reviews = [line.strip() for line in f if line.strip()]
    word_count = sum(len(r.split()) for r in reviews)
    print(f" Total Reviews: {len(reviews)} | Total Words: {word_count} (Requires NLP for sentiment/insights)")

print("\nConclusion: Structured data (CSV) is easiest to analyze because its fixed schema enables direct filtering, grouping, and aggregation without complex parsing or NLP.")
