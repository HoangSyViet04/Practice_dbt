# Từ điển câu lệnh dbt CLI (Cheat Sheet)

Tài liệu tra cứu nhanh các lệnh dbt Core thường dùng nhất trong quá trình phát triển và vận hành dự án Analytics Engineering.

---

## 1. Khởi tạo & Kiểm tra môi trường

| Câu lệnh | Ý nghĩa & Khi nào dùng |
| :--- | :--- |
| `dbt --version` | Kiểm tra phiên bản `dbt-core` và các adapter (như `duckdb`, `postgres`, `bigquery`) đã cài. |
| `dbt init <tên_dự_án>` | Khởi tạo bộ khung thư mục cho một dự án dbt mới. |
| `dbt debug` | Kiểm tra kết nối giữa dbt với Database/Data Warehouse (đọc từ `profiles.yml`). Hiện `All checks passed!` là thành công. |
| `dbt clean` | Xóa các thư mục tạm (`target/`, `dbt_packages/`) khi cần dọn dẹp sạch dự án. |

---

## 2. Các lệnh chạy dữ liệu cốt lõi

| Câu lệnh | Ý nghĩa & Khi nào dùng |
| :--- | :--- |
| `dbt run` | Biên dịch và chạy toàn bộ các file `.sql` trong thư mục `models/` để tạo `view`/`table` trong DB. |
| `dbt test` | Chạy toàn bộ các bài kiểm thử dữ liệu (cả *Generic tests* trong `.yml` và *Singular tests* trong `tests/`). |
| `dbt seed` | Đọc các file `.csv` tĩnh trong thư mục `seeds/` và nạp thẳng thành bảng vật lý trong DB. |
| `dbt build` | **Lệnh "tất cả trong một" (khuyên dùng hàng ngày):** Chạy tuần tự theo DAG gồm `seed` $\rightarrow$ `run` $\rightarrow$ `test` (và `snapshot`). Nếu test của bảng cha bị FAIL, dbt sẽ chặn (`SKIP`) không chạy các bảng con phía sau. |
| `dbt compile` | Chỉ biên dịch code Jinja/SQL ra SQL thuần (lưu trong `target/compiled/`), **không** tạo bảng trong DB. Dùng để kiểm tra code nháp trong `analyses/` hoặc debug lỗi cú pháp. |
| `dbt source freshness` | Kiểm tra độ "tươi" của dữ liệu thô đầu vào dựa trên cột thời gian đã khai báo trong `_sources.yml`. |

---

## 3. Cú pháp chọn lọc (Selection Syntax)

Dùng cờ `--select` (viết tắt là `-s`) hoặc `--exclude` kết hợp với `dbt run`, `dbt test`, hoặc `dbt build` để chạy đúng phần dữ liệu cần thiết thay vì chạy lại cả dự án.

| Câu lệnh ví dụ | Phạm vi thực thi |
| :--- | :--- |
| `dbt run -s stg_orders` | Chỉ chạy đúng **1 model** duy nhất là `stg_orders`. |
| `dbt run -s +dim_customers` | **Upstream (Ngược dòng):** Chạy `dim_customers` **và toàn bộ các bảng tổ tiên** tạo ra nó. |
| `dbt run -s stg_orders+` | **Downstream (Xuôi dòng):** Chạy `stg_orders` **và toàn bộ các bảng con cháu** phụ thuộc vào nó. |
| `dbt run -s +int_orders+` | Chạy cả ngược dòng lẫn xuôi dòng đi qua `int_orders`. |
| `dbt run -s staging` | Chạy tất cả các model nằm trong thư mục `models/staging/`. |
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

---

## 6. Nhắc nhanh 2 hàm Jinja xương sống trong SQL

* **`{{ source('tên_nhóm_nguồn', 'tên_bảng_thô') }}`**: Chỉ dùng ở tầng **Staging** để gọi bảng dữ liệu gốc đã khai báo trong `_sources.yml`.
* **`{{ ref('tên_model') }}`**: Dùng từ tầng **Intermediate / Mart** trở đi (hoặc trong `tests/`, `analyses/`) để gọi các model/seed khác và giúp dbt tự động vẽ cây phụ thuộc (DAG).
