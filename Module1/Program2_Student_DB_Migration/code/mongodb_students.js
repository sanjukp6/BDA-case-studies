db = db.getSiblingDB("college_db");
db.students.drop();

const insertResult = db.students.insertMany([
  { student_id: 101, name: "Aarav Sharma", department: "CSE", semester: 5, cgpa: 8.75, email: "aarav@college.edu", skills: ["Python", "SQL"] },
  { student_id: 102, name: "Priya Nair", department: "ISE", semester: 5, cgpa: 9.10, email: "priya@college.edu", skills: ["Java", "Cloud"] },
  { student_id: 103, name: "Rohan Verma", department: "ECE", semester: 3, cgpa: 7.85, email: "rohan@college.edu" },
  { student_id: 104, name: "Sneha Reddy", department: "CSE", semester: 7, cgpa: 8.95, email: "sneha@college.edu", skills: ["FastAPI", "Machine Learning"] }
]);

print("=== Insert Result ===");
printjson(insertResult);

print("\n=== All Students ===");
printjson(db.students.find().toArray());

print("\n=== CSE Students with CGPA > 8.5 ===");
printjson(db.students.find({ department: "CSE", cgpa: { $gt: 8.5 } }, { _id: 0, name: 1, cgpa: 1 }).toArray());
