import duckdb

print(duckdb.connect('dev.duckdb').sql('SELECT * FROM dim_customers ORDER BY customer_id'))