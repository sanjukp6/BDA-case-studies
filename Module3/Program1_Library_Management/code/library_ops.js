const db = db.getSiblingDB("library_db");
db.Books.drop();
db.createCollection("Books");

const fs = require("fs");
const path = require("path");
const booksData = JSON.parse(
  fs.readFileSync(path.join(process.cwd(), "Module3/Program1_Library_Management/input/books.json"), "utf8")
);

print("=== 1. Inserting Book Records into Books Collection ===");
const insertRes = db.Books.insertMany(booksData);
printjson(insertRes);

print("\n=== 2. Updating Author Name for BK102 ===");
const updateRes = db.Books.updateOne(
  { book_id: "BK102" },
  { $set: { author: "Uncle Bob (Robert C. Martin)" } }
);
printjson(updateRes);

print("\n=== 3. Deleting Selected Book (BK104) ===");
const deleteRes = db.Books.deleteOne({ book_id: "BK104" });
printjson(deleteRes);

print("\n=== 4. Final Books Collection Records ===");
printjson(db.Books.find({}, { _id: 0 }).toArray());
