Bài 1 (Hôm nay): Gốc rễ về Môi trường (Dev vs. Prod), giải phẫu từng dòng profiles.yml và xem tận mắt cách dbt biên dịch SQL.

Bài 2 (Lượt sau): Gốc rễ về Git & GitHub Actions (cách con robot kiểm duyệt code tự bật máy ảo chạy test mỗi lần bạn đẩy code).

Bài 3 (Cuối cùng): Gốc rễ về Apache Airflow (cách tự động hóa dây chuyền từ nạp dữ liệu thô 
→
→ chạy dbt 
→
→ báo lỗi).

Bài 1: Bên dưới Dev vs. Prod thực sự diễn ra chuyện gì?
1. Hiểu từ gốc: Schema là gì trong Database?
Khi mới học SQL cơ bản, nhiều người chỉ hình dung cấu trúc 2 tầng: Database 
→
→ Bảng (Table). Thực tế, các hệ quản trị CSDL chuẩn (DuckDB, PostgreSQL, SQL Server, Oracle, BigQuery...) luôn tổ chức theo 3 tầng:

Plaintext
warehouse.duckdb  (Database — Giống như cả Tòa nhà)
│
├── Schema: raw              (Phòng kho — Chứa dữ liệu gốc chưa đụng vào)
│   ├── customers
│   ├── orders
│   └── payments
│
├── Schema: dev_viet         (Phòng tập riêng của bạn — Môi trường DEV)
│   ├── stg_customers        (View)
│   ├── stg_orders           (View)
│   ├── stg_payments         (View)
│   └── dim_customers        (Table — Bản nháp để bạn thử nghiệm)
│
└── Schema: analytics_prod   (Phòng trưng bày cho sếp/Power BI — Môi trường PROD)
    ├── stg_customers        (View)
    ├── stg_orders           (View)
    ├── stg_payments         (View)
    └── dim_customers        (Table — Bản chính thức)
Điểm cốt lõi cần nhớ: dev_viet.dim_customers và analytics_prod.dim_customers có tên bảng giống hệt nhau, nhưng là 2 bảng vật lý hoàn toàn tách biệt nằm ở 2 phòng khác nhau. Bạn có thể đập đi xây lại, sửa công thức sai bét nhè ở phòng dev_viet, thì phòng analytics_prod (nơi Power BI đang nối vào) vẫn không hề sứt mẻ một dòng dữ liệu nào.

2. Giải phẫu từng dòng của profiles.yml (Không còn chỗ nào là "phép thuật")
Khi bạn viết file dim_customers.sql, trong code không hề có tên database hay tên schema nào cả. Vậy làm sao dbt biết phải ghi bảng vào đâu? Câu trả lời nằm ở file profiles.yml — nó đóng vai trò như một cái cầu dao chuyển mạch:

YAML
jaffle_shop:                # (1) Tên Profile
  target: dev               # (2) Cầu dao mặc định
  outputs:                  # (3) Danh sách các môi trường
    dev:                    # (4) Cấu hình môi trường 1 (tên tự đặt là 'dev')
      type: duckdb          #     Loại Database (duckdb, postgres, bigquery...)
      path: 'warehouse.duckdb'  # Đường dẫn file DB (trên server sẽ là host, port, user, pass)
      schema: dev_viet      #     Phòng đích mà dbt sẽ ghi bảng vào
      threads: 4            # (5) Số luồng chạy song song

    prod:                   # (6) Cấu hình môi trường 2 (tên tự đặt là 'prod')
      type: duckdb
      path: 'warehouse.duckdb'
      schema: analytics_prod
      threads: 4
Ý nghĩa thực sự của từng mục:

jaffle_shop: phải viết giống hệt dòng profile: 'jaffle_shop' nằm trong file dbt_project.yml. Khi bạn gõ lệnh dbt, nó đọc dbt_project.yml thấy tên profile này, rồi lập tức nhảy sang profiles.yml tra thông tin kết nối.

target: dev là vị trí cầu dao mặc định. Nếu bạn chỉ gõ dbt build, dbt nhìn thấy target: dev nên tự động lấy cấu hình bên dưới nhánh dev (ghi vào dev_viet). Nếu bạn gõ thêm cờ dbt build --target prod, bạn đang gạt cầu dao sang nhánh prod (ghi vào analytics_prod).

threads: 4 nghĩa là dbt được phép mở tối đa 4 kết nối song song xuống Database cùng lúc. Ở dự án của bạn, 3 file stg_customers, stg_orders, stg_payments không phụ thuộc nhau nên dbt chạy cả 3 file cùng một thời điểm cho nhanh, xong cả 3 mới chạy tiếp dim_customers.

3. Cơ chế "biến hình" của {{ source() }} và {{ ref() }}
Đây là điểm ăn tiền nhất giải thích tại sao bạn chỉ cần viết đúng 1 bộ code SQL duy nhất mà chạy được cho cả dev lẫn prod không cần sửa tay tên bảng.

Khi bạn gõ lệnh chạy, dbt sẽ đi qua bước biên dịch (Compile): nó thay thế các hàm {{ ... }} bằng tên schema thật tương ứng với cầu dao bạn đang bật:

Với {{ source('jaffle_raw', 'orders') }} trong file stg_orders.sql:
Vì trong _sources.yml bạn đã khóa cứng schema: raw, nên dù bạn bật cầu dao dev hay prod, đầu vào luôn đọc chung từ 1 nguồn gốc duy nhất (raw.orders), chỉ có nơi lưu đầu ra là khác nhau:

Khi chạy dbt build (cầu dao dev):

SQL
CREATE OR REPLACE VIEW "warehouse"."dev_viet"."stg_orders" AS (
    SELECT id AS order_id, ... FROM "warehouse"."raw"."orders"
);
Khi chạy dbt build --target prod (cầu dao prod):

SQL
CREATE OR REPLACE VIEW "warehouse"."analytics_prod"."stg_orders" AS (
    SELECT id AS order_id, ... FROM "warehouse"."raw"."orders"
);
Với {{ ref('stg_orders') }} trong file dim_customers.sql:
Hàm ref() thông minh ở chỗ nó tự động đi theo cầu dao hiện tại:

Ở dev, {{ ref('stg_orders') }} biến thành "warehouse"."dev_viet"."stg_orders" 
→
→ ghi kết quả ra "warehouse"."dev_viet"."dim_customers".

Ở prod, {{ ref('stg_orders') }} biến thành "warehouse"."analytics_prod"."stg_orders" 
→
→ ghi kết quả ra "warehouse"."analytics_prod"."dim_customers".

Nhờ cơ chế này, khi bạn đang sửa thử file stg_orders.sql trên máy, bản dim_customers ở phòng dev_viet sẽ đọc đúng file stg_orders mới sửa ở dev_viet, hoàn toàn không dính dáng gì tới analytics_prod.

4. Thực hành kiểm chứng tận mắt trên máy bạn (5 phút)
Để nhìn thấy tận mắt những câu SQL biên dịch ở trên (thay vì chỉ tin lời mình nói), bạn làm gọn 4 bước này trong D:\Hoc_Analytics_Engineering\jaffle_shop\:

Tạo file database chung warehouse.duckdb:
Mở setup_raw_data.py, đổi 'dev.duckdb' thành 'warehouse.duckdb' rồi chạy trên terminal:

PowerShell
python setup_raw_data.py
Cập nhật profiles.yml: Copy đúng đoạn YAML 2 môi trường (dev ghi vào dev_viet, prod ghi vào analytics_prod) ở mục 2 dán vào file jaffle_shop/profiles.yml rồi lưu lại.

Chạy thử cầu dao dev trước:

PowerShell
dbt build
Sau khi chạy xong, bạn mở thư mục target/run/jaffle_shop/models/marts/dim_customers.sql ngay trong VS Code. Bạn sẽ thấy tận mắt câu SQL thật mà dbt vừa gửi xuống DuckDB đang trỏ vào dev_viet.

Gạt cầu dao sang prod:

PowerShell
dbt build --target prod
Quay lại xem đúng file target/run/jaffle_shop/models/marts/dim_customers.sql vừa mở — bạn sẽ thấy toàn bộ chữ dev_viet bên trong đã tự động đổi thành analytics_prod mà bạn không hề sửa một chữ nào trong thư mục models/!

Bạn chạy thử 4 bước nhỏ này và mở file trong thư mục target/run/... xem tận mắt nhé. Bạn thấy rõ sự thay đổi từ dev_viet sang analytics_prod trong file SQL biên dịch đó chưa, hay có chỗ nào trong profiles.yml vẫn còn lấn cấn không?