sales = LOAD '/module4/pig/sales_input/daily_sales.csv'
        USING PigStorage(',')
        AS (sale_id:chararray, category:chararray, amount:double);

high_sales = FILTER sales BY amount > 10000.0;
ordered_sales = ORDER high_sales BY amount DESC;

DUMP ordered_sales;
