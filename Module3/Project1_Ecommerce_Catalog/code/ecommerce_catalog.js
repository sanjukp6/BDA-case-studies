const db = db.getSiblingDB("ecommerce_catalog_db");
db.products.drop();
db.createCollection("products");

const fs = require("fs");
const path = require("path");
const productsData = JSON.parse(
  fs.readFileSync(path.join(process.cwd(), "Module3/Project1_Ecommerce_Catalog/input/catalog_seed.json"), "utf8")
);

print("=== 1. Polymorphic Seed Ingestion ===");
const seedRes = db.products.insertMany(productsData);
printjson(seedRes);

print("\n=== 2. Creating Compound & Wildcard Indexes ===");
db.products.createIndex({ department: 1, base_price: -1 }, { name: "idx_dept_price" });
db.products.createIndex({ "attributes.$**": 1 }, { name: "idx_wildcard_attributes" });
printjson(db.products.getIndexes().map(idx => ({ name: idx.name, key: idx.key })));

print("\n=== 3. Deep-Nested Query (warranty_period_months >= 12) ===");
const warrantyItems = db.products.find(
  { "attributes.warranty_period_months": { $gte: 12 } },
  { _id: 0, sku: 1, title: 1, department: 1, "attributes.warranty_period_months": 1 }
).toArray();
printjson(warrantyItems);

print("\n=== 4. Real-Time Inventory Valuation by Department ===");
const valuation = db.products.aggregate([
  {
    $group: {
      _id: "$department",
      total_stock_valuation: { $sum: { $multiply: ["$base_price", "$inventory_count"] } },
      total_units: { $sum: "$inventory_count" },
      sku_count: { $sum: 1 },
      avg_item_price: { $avg: "$base_price" }
    }
  },
  {
    $project: {
      _id: 0,
      department: "$_id",
      sku_count: 1,
      total_units: 1,
      avg_item_price: { $round: ["$avg_item_price", 2] },
      total_stock_valuation: { $round: ["$total_stock_valuation", 2] }
    }
  },
  { $sort: { total_stock_valuation: -1 } }
]).toArray();
printjson(valuation);
