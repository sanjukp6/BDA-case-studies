CREATE DATABASE IF NOT EXISTS company_hr;
USE company_hr;

DROP TABLE IF EXISTS Employee;
CREATE EXTERNAL TABLE Employee (
  emp_id INT,
  emp_name STRING,
  department STRING,
  salary INT
)
ROW FORMAT DELIMITED
FIELDS TERMINATED BY ','
STORED AS TEXTFILE
LOCATION '/module4/hive/emp_input';

SELECT '=== ALL EMPLOYEES ===' AS info;
SELECT emp_id, emp_name, department, salary FROM Employee ORDER BY emp_id;

SELECT '=== EMPLOYEES EARNING > 50000 ===' AS info;
SELECT emp_id, emp_name, department, salary
FROM Employee
WHERE salary > 50000
ORDER BY salary DESC;
