import duckdb

# Kết nối tới đúng file dev.duckdb đã khai báo trong profiles.yml
con = duckdb.connect('warehouse.duckdb')

# Tạo schema chứa dữ liệu thô (giả lập dữ liệu từ hệ thống vận hành đổ về)
con.execute("CREATE SCHEMA IF NOT EXISTS raw;")

# 1. Bảng khách hàng thô
con.execute("""
CREATE OR REPLACE TABLE raw.customers AS
SELECT * FROM (VALUES
    (1, 'Michael', 'P.'),
    (2, 'Shawn', 'M.'),
    (3, 'Kathleen', 'P.'),
    (4, 'Jimmy', 'C.'),
    (5, 'Katherine', 'R.')
) AS t(id, first_name, last_name);
""")

# 2. Bảng đơn hàng thô
con.execute("""
CREATE OR REPLACE TABLE raw.orders AS
SELECT * FROM (VALUES
    (101, 1, DATE '2024-01-01', 'returned'),
    (102, 3, DATE '2024-01-02', 'completed'),
    (103, 1, DATE '2024-01-05', 'completed'),
    (104, 2, DATE '2024-01-06', 'placed'),
    (105, 4, DATE '2024-01-08', 'completed')
) AS t(id, user_id, order_date, status);
""")

# 3. Bảng thanh toán thô (lưu ý: cột amount cố tình lưu theo đơn vị XU/cents như Stripe thực tế)
con.execute("""
CREATE OR REPLACE TABLE raw.payments AS
SELECT * FROM (VALUES
    (1, 101, 'credit_card', 'success', 1000),
    (2, 102, 'coupon',      'success', 2000),
    (3, 103, 'bank_transfer','success', 1500),
    (4, 104, 'credit_card', 'fail',    3000),
    (5, 105, 'credit_card', 'success', 2500)
) AS t(id, order_id, payment_method, status, amount);
""")

print("Đã tạo xong 3 bảng raw trong warehouse.duckdb!")
con.close()