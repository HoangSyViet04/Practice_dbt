# Từ điển câu lệnh dbt CLI (Cheat Sheet)

Tài liệu tra cứu nhanh các lệnh dbt Core thường dùng nhất trong quá trình phát triển và vận hành dự án Analytics Engineering.

---

## 1. Khởi tạo & Kiểm tra môi trường

| Câu lệnh | Ý nghĩa & Khi nào dùng |
| :--- | :--- |
| `dbt --version` | Kiểm tra phiên bản `dbt-core` và các adapter (như `duckdb`, `postgres`, `bigquery`) đã cài. |
| `dbt init <tên_dự_án>` | Khởi tạo bộ khung thư mục cho một dự án dbt mới. |
| `dbt debug` | Kiểm tra kết nối giữa dbt với Database/Data Warehouse (đọc từ `profiles.yml`). Hiện `All checks passed!` là thành công. |
| `dbt deps` | Tải và cài đặt các package mở rộng khai báo trong `packages.yml` (như `dbt_utils`, `dbt_expectations`, `codegen`). Cần chạy sau khi clone repo hoặc sau khi `dbt clean`. |
| `dbt clean` | Xóa các thư mục tạm (`target/`, `dbt_packages/`) khi cần dọn dẹp sạch dự án. |

---

## 2. Các lệnh chạy dữ liệu cốt lõi

| Câu lệnh | Ý nghĩa & Khi nào dùng |
| :--- | :--- |
| `dbt run` | Biên dịch và chạy toàn bộ các file `.sql` trong thư mục `models/` để tạo `view`/`table` trong DB. |
| `dbt test` | Chạy toàn bộ các bài kiểm thử dữ liệu (cả *Generic tests* trong `.yml` và *Singular tests* trong `tests/`). |
| `dbt seed` | Đọc các file `.csv` tĩnh trong thư mục `seeds/` và nạp thẳng thành bảng vật lý trong DB. |
| `dbt snapshot` | Chạy các file trong thư mục `snapshots/` để lưu lịch sử thay đổi dữ liệu theo thời gian (**SCD Type 2**). |
| `dbt build` | **Lệnh "tất cả trong một" (khuyên dùng hàng ngày):** Chạy tuần tự theo DAG gồm `seed` $\rightarrow$ `run` $\rightarrow$ `test` (và `snapshot`). Nếu test của bảng cha bị FAIL, dbt sẽ chặn (`SKIP`) không chạy các bảng con phía sau. |
| `dbt retry` | *(dbt 1.6+)* Tự động chạy lại đúng những model/test vừa bị `FAIL` hoặc `ERROR` ở lần chạy gần nhất, tiết kiệm thời gian debug. |
| `dbt compile` | Chỉ biên dịch code Jinja/SQL ra SQL thuần (lưu trong `target/compiled/`), **không** tạo bảng trong DB. Dùng để kiểm tra code nháp trong `analyses/` hoặc debug lỗi cú pháp. |
| `dbt show -s <model>` | Xem trước vài dòng dữ liệu kết quả ngay trên terminal (hoặc dùng `--inline "select ..."` để chạy thử câu SQL nhanh) mà không cần mở phần mềm DB. |
| `dbt ls` | Liệt kê danh sách các model/test sẽ chạy (hay dùng kèm `-s` để kiểm tra nháp cú pháp chọn lọc trước khi chạy thật). |
| `dbt source freshness` | Kiểm tra độ "tươi" của dữ liệu thô đầu vào dựa trên cột thời gian đã khai báo trong `_sources.yml`. |
| `dbt run-operation <macro>` | Chạy một macro độc lập (thường dùng để cấp quyền DB, dọn bảng tạm, hoặc dùng `codegen` tự sinh file `.yml`). |

---

## 3. Cú pháp chọn lọc (Selection Syntax)

Dùng cờ `--select` (viết tắt là `-s`) hoặc `--exclude` kết hợp với `dbt run`, `dbt test`, hoặc `dbt build` để chạy đúng phần dữ liệu cần thiết thay vì chạy lại cả dự án.

| Câu lệnh ví dụ | Phạm vi thực thi |
| :--- | :--- |
| `dbt run -s stg_orders` | Chỉ chạy đúng **1 model** duy nhất là `stg_orders`. |
| `dbt run -s +dim_customers` | **Upstream (Ngược dòng):** Chạy `dim_customers` **và toàn bộ các bảng tổ tiên** tạo ra nó. |
| `dbt run -s stg_orders+` | **Downstream (Xuôi dòng):** Chạy `stg_orders` **và toàn bộ các bảng con cháu** phụ thuộc vào nó. |
| `dbt run -s +int_orders+` | Chạy cả ngược dòng lẫn xuôi dòng đi qua `int_orders`. |
| `dbt run -s @dim_customers` | Chạy `dim_customers`, toàn bộ con cháu **và toàn bộ tổ tiên của các con cháu đó** (dùng khi cần build đủ dữ liệu để test trọn vẹn một nhánh). |
| `dbt run -s staging` | Chạy tất cả các model nằm trong thư mục `models/staging/`. |
| `dbt run -s tag:daily` | Chạy tất cả các model/test được gắn tag `daily`. |
| `dbt run -s config.materialized:incremental` | Chỉ chạy các model có kiểu cấu hình `incremental` (tương tự cho `table`, `view`). |
| `dbt run --exclude dim_customers` | Chạy toàn bộ dự án, **trừ** model `dim_customers`. |
| `dbt build -s stg_orders+` | Chạy xuôi dòng từ `stg_orders` đồng thời **chạy test ngay trên từng bảng** thuộc nhánh đó. |

---

## 4. Tài liệu & Sơ đồ luồng dữ liệu (Docs & Lineage)

| Câu lệnh | Ý nghĩa & Khi nào dùng |
| :--- | :--- |
| `dbt docs generate` | Quét toàn bộ cấu trúc bảng, mô tả trong file `.yml` và cây phụ thuộc để sinh ra file tài liệu tĩnh. |
| `dbt docs serve` | Mở một web server cục bộ trên trình duyệt để xem Data Catalog và sơ đồ **Lineage Graph** trực quan. (Bấm `Ctrl + C` ở terminal để tắt). |

---

## 5. Cờ điều khiển môi trường & Xử lý nâng cao

| Cờ (Flag) | Ví dụ & Công dụng |
| :--- | :--- |
| `--target <tên_môi_trường>` | `dbt build --target prod`<br>Chỉ định chạy dự án vào môi trường cụ thể (ví dụ `prod` thay vì mặc định `dev`) đã khai báo trong `profiles.yml`. |
| `--full-refresh` | `dbt run -s fct_orders --full-refresh`<br>Ép dbt xóa và dựng lại toàn bộ bảng từ đầu (dùng cho các bảng `incremental` khi thay đổi logic hoặc cần đối chiếu lại dữ liệu). |
| `--vars '{...}'` | `dbt run --vars '{"run_date": "2026-01-01"}'`<br>Truyền biến động từ dòng lệnh vào SQL/Jinja (hay dùng khi chạy backfill theo ngày). |
| `--store-failures` | `dbt test --store-failures`<br>Lưu các dòng dữ liệu bị lỗi khi test vào một bảng trong DB để tiện query kiểm tra nguyên nhân. |
| `--fail-fast` (`-x`) | `dbt build -x`<br>Dừng ngay lập tức khi có bất kỳ model hoặc test nào bị lỗi thay vì chạy tiếp các nhánh khác. |

---

## 6. Nhắc nhanh các hàm & khối Jinja xương sống trong SQL

* **`{{ source('tên_nhóm_nguồn', 'tên_bảng_thô') }}`**: Chỉ dùng ở tầng **Staging** để gọi bảng dữ liệu gốc đã khai báo trong `_sources.yml`.
* **`{{ ref('tên_model') }}`**: Dùng từ tầng **Intermediate / Mart** trở đi (hoặc trong `tests/`, `analyses/`) để gọi các model/seed khác và giúp dbt tự động vẽ cây phụ thuộc (DAG).
* **`{{ config(materialized='...') }}`**: Khai báo ngay đầu file `.sql` để ghi đè kiểu vật lý của model (`view`, `table`, `incremental`, `ephemeral`).
* **`{% if is_incremental() %} ... {% endif %}`**: Khối điều kiện chỉ chạy khi model là `incremental` và bảng đích đã tồn tại (sẽ bị bỏ qua nếu chạy kèm `--full-refresh`), dùng để lọc chỉ lấy dữ liệu mới.
