const db = db.getSiblingDB("college_performance_db");
db.Student.drop();
db.createCollection("Student");

const fs = require("fs");
const path = require("path");
const marksData = JSON.parse(
  fs.readFileSync(path.join(process.cwd(), "Module3/Program2_Student_Performance/input/students_marks.json"), "utf8")
);

print("=== 1. Inserting Student Marks Data ===");
const insertRes = db.Student.insertMany(marksData);
printjson(insertRes);

print("\n=== 2. Students Scoring Above 80 Marks (Sorted Descending by Marks) ===");
const topStudents = db.Student
  .find({ marks: { $gt: 80 } }, { _id: 0, student_id: 1, name: 1, department: 1, marks: 1 })
  .sort({ marks: -1, name: 1 })
  .toArray();
printjson(topStudents);
