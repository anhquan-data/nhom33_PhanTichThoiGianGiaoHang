# TỪ ĐIỂN DỮ LIỆU (DATA DICTIONARY)

Tài liệu này mô tả chi tiết cấu trúc, ý nghĩa, kiểu dữ liệu, đơn vị đo lường và miền giá trị hợp lệ của toàn bộ **22 trường dữ liệu** sau khi hợp nhất và làm sạch thuộc đề tài **Phân tích Thời gian Giao hàng (Nhóm 33)**.

---

## 1. Thông tin tổng quan về tập dữ liệu

* **Tên bộ dữ liệu gốc:** Brazilian E-Commerce Public Dataset by Olist (`olistbr/brazilian-ecommerce`).
* **Các tệp nguồn độc lập được hợp nhất (3 tệp):**
  1. `olist_orders_dataset.csv`: Thông tin chung của đơn hàng và các mốc thời gian xử lý/giao nhận (khóa nối: `order_id`).
  2. `olist_order_items_dataset.csv`: Chi tiết từng sản phẩm thuộc đơn hàng, giá bán và phí vận chuyển (khóa nối: `order_id`, `product_id`).
  3. `olist_products_dataset.csv`: Thuộc tính danh mục và kích thước vật lý của sản phẩm (khóa nối: `product_id`).
* **Quy mô dữ liệu sau hợp nhất & làm sạch:** **`108.643` bản ghi** và **`22` cột** (vượt mức tối thiểu `20.000` dòng theo yêu cầu đồ án).
* **Khóa chính sau hợp nhất:** Tổ hợp `(order_id, order_item_id)`.
* **Cam kết bảo mật (PII):** Dữ liệu đã được ẩn danh hoàn toàn từ nguồn gốc, không chứa tên thật, số điện thoại, email hay địa chỉ nhà riêng của khách hàng.

---

## 2. Chi tiết các trường dữ liệu (Data Fields)

### Nhóm A: Các trường định danh & Trạng thái đơn hàng (6 cột)

| STT | Tên cột | Kiểu dữ liệu (Pandas) | Ý nghĩa | Đơn vị | Miền giá trị thực tế & Quy tắc hợp lệ | Xử lý làm sạch |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 01 | `order_id` | `str` | Mã định danh duy nhất của đơn hàng (cột bắt buộc). | Không có | Chuỗi hex 32 ký tự viết thường, không rỗng (`Not Null`). | Cắt khoảng trắng, viết thường (`lower()`), dùng làm khóa hợp nhất. |
| 02 | `customer_id` | `str` | Mã định danh khách hàng phát sinh theo từng đơn hàng. | Không có | Chuỗi hex 32 ký tự viết thường, không rỗng. | Cắt khoảng trắng, chuyển chữ thường. |
| 03 | `order_status` | `str` | Trạng thái xử lý hiện tại của đơn hàng (cột bắt buộc). | Không có | Chuỗi viết thường đồng nhất sau lọc và chuẩn hóa: `delivered` (`7` dòng mang nhãn `canceled` nhưng đã có ngày giao thực tế được chuẩn hóa sang `delivered`). | Cắt khoảng trắng, chuyển chữ thường, áp dụng quy tắc `chuan_hoa_trang_thai_da_giao` từ `cau_hinh.yaml`. |
| 09 | `order_item_id` | `int64` | Số thứ tự của sản phẩm nằm trong cùng một đơn hàng. | Số thứ tự | Số nguyên dương từ `1` đến `21`. | Giữ nguyên kiểu số nguyên, loại bỏ dòng trùng tổ hợp khóa. |
| 10 | `product_id` | `str` | Mã định danh duy nhất của sản phẩm (khóa nối sang bảng sản phẩm). | Không có | Chuỗi hex 32 ký tự viết thường, không rỗng. | Cắt khoảng trắng, viết thường, dùng làm khóa nối. |
| 11 | `seller_id` | `str` | Mã định danh của nhà bán hàng (shop) cung cấp sản phẩm. | Không có | Chuỗi hex 32 ký tự viết thường, không rỗng. | Cắt khoảng trắng, chuyển chữ thường. |

---

### Nhóm B: Các mốc thời gian giao hàng (6 cột)

| STT | Tên cột | Kiểu dữ liệu (Pandas) | Ý nghĩa | Đơn vị | Miền giá trị thực tế & Quy tắc hợp lệ | Xử lý làm sạch |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 04 | `order_purchase_timestamp` | `datetime64[us]` | Thời điểm khách hàng đặt mua đơn hàng trên hệ thống (cột bắt buộc). | Ngày giờ (`YYYY-MM-DD HH:MM:SS`) | Từ `2016-09-15 12:16:38` đến `2018-08-29 15:00:37`, không rỗng (`Not Null`). | Ép kiểu bằng `pd.to_datetime(..., errors="coerce")`, loại bỏ `NaT`. |
| 05 | `order_approved_at` | `datetime64[us]` | Thời điểm giao dịch thanh toán được phê duyệt. | Ngày giờ (`YYYY-MM-DD HH:MM:SS`) | Từ `2016-09-15 12:16:38` đến `2018-08-29 15:10:26` trong dữ liệu nguồn; dòng có giá trị thiếu/lỗi chuyển đổi bị loại ở bước `dropna()`. | Nhận diện nhờ từ khóa `_at`, ép kiểu bằng `pd.to_datetime(..., errors="coerce")`. |
| 06 | `order_delivered_carrier_date` | `datetime64[us]` | Thời điểm người bán bàn giao kiện hàng cho đơn vị vận chuyển. | Ngày giờ (`YYYY-MM-DD HH:MM:SS`) | Từ `2016-10-08 10:34:01` đến `2018-09-11 19:48:28`. | Ép kiểu `datetime64[us]`, loại bỏ giá trị khuyết/lỗi (`NaT`). |
| 07 | `order_delivered_customer_date` | `datetime64[us]` | Thời điểm khách hàng thực tế nhận được hàng. | Ngày giờ (`YYYY-MM-DD HH:MM:SS`) | Từ `2016-10-11 13:46:32` đến `2018-10-17 13:22:46`. | Ép kiểu `datetime64[us]`, loại bỏ giá trị khuyết/lỗi (`NaT`). |
| 08 | `order_estimated_delivery_date` | `datetime64[us]` | Ngày giao hàng dự kiến cam kết với khách hàng lúc đặt đơn. | Ngày giờ (`YYYY-MM-DD HH:MM:SS`) | Từ `2016-10-04 00:00:00` đến `2018-10-25 00:00:00`. | Ép kiểu `datetime64[us]`. |
| 12 | `shipping_limit_date` | `datetime64[us]` | Hạn chót người bán phải bàn giao hàng cho đơn vị vận chuyển. | Ngày giờ (`YYYY-MM-DD HH:MM:SS`) | Từ `2016-09-19 23:11:33` đến `2020-04-09 22:35:08`. | Ép kiểu `datetime64[us]`. |

---

### Nhóm C: Giá trị tài chính đơn hàng (2 cột)

| STT | Tên cột | Kiểu dữ liệu (Pandas) | Ý nghĩa | Đơn vị | Miền giá trị thực tế & Quy tắc hợp lệ | Xử lý làm sạch |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 13 | `price` | `float64` | Giá bán của một đơn vị sản phẩm (chưa bao gồm phí vận chuyển). | BRL (Real Brazil) | Số thực dương từ `0.85` đến `6735.00`. | Kiểm tra kiểu số, loại bỏ bản ghi thiếu (`NaN`). |
| 14 | `freight_value` | `float64` | Phí vận chuyển tính cho từng mục sản phẩm trong đơn hàng. | BRL (Real Brazil) | Số thực không âm từ `0.00` đến `409.68`. | Kiểm tra kiểu số, loại bỏ bản ghi thiếu (`NaN`). |

---

### Nhóm D: Đặc tính & Kích thước vật lý sản phẩm (8 cột)

| STT | Tên cột | Kiểu dữ liệu (Pandas) | Ý nghĩa | Đơn vị | Miền giá trị thực tế & Quy tắc hợp lệ | Xử lý làm sạch |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 15 | `product_category_name` | `str` | Tên nhóm danh mục của sản phẩm (tiếng Bồ Đào Nha gốc). | Không có | Chuỗi chữ thường có dấu gạch dưới (từ `agro_industria_e_comercio` đến `utilidades_domesticas`). | Chuẩn hóa chuỗi (viết thường, xóa khoảng trắng thừa), loại bỏ ô trống. |
| 16 | `product_name_lenght` | `float64` | Số lượng ký tự trong tên tiêu đề của sản phẩm. | Ký tự | Số thực từ `5.0` đến `76.0`. | Loại bỏ bản ghi thiếu (`NaN`). |
| 17 | `product_description_lenght` | `float64` | Số lượng ký tự trong phần mô tả chi tiết sản phẩm. | Ký tự | Số thực từ `4.0` đến `3992.0`. | Loại bỏ bản ghi thiếu (`NaN`). |
| 18 | `product_photos_qty` | `float64` | Số lượng hình ảnh minh họa được đăng tải cho sản phẩm. | Ảnh | Số thực từ `1.0` đến `20.0`. | Loại bỏ bản ghi thiếu (`NaN`). |
| 19 | `product_weight_g` | `float64` | Khối lượng thực tế của sản phẩm (dùng tính cước vận chuyển). | Gram (`g`) | Số thực không âm từ `0.0` đến `40425.0`. | Loại bỏ bản ghi thiếu (`NaN`). |
| 20 | `product_length_cm` | `float64` | Chiều dài kiện hàng của sản phẩm. | Centimet (`cm`) | Số thực dương từ `7.0` đến `105.0`. | Loại bỏ bản ghi thiếu (`NaN`). |
| 21 | `product_height_cm` | `float64` | Chiều cao kiện hàng của sản phẩm. | Centimet (`cm`) | Số thực dương từ `2.0` đến `105.0`. | Loại bỏ bản ghi thiếu (`NaN`). |
| 22 | `product_width_cm` | `float64` | Chiều rộng kiện hàng của sản phẩm. | Centimet (`cm`) | Số thực dương từ `6.0` đến `118.0`. | Loại bỏ bản ghi thiếu (`NaN`). |

---

### Nhóm E: Các biến dẫn xuất phục vụ phân tích (Feature Engineering)

*(Các cột được tính toán bổ sung trong khâu phân tích thời gian giao hàng)*

| Tên cột | Kiểu dữ liệu (Pandas) | Ý nghĩa | Đơn vị | Công thức tính & Miền giá trị |
| :--- | :--- | :--- | :--- | :--- |
| `thoi_gian_giao_thuc_te` | `float64` | Tổng thời gian thực tế từ lúc khách đặt đơn đến lúc nhận được hàng. | Ngày (`days`) | `(order_delivered_customer_date - order_purchase_timestamp).dt.total_seconds() / 86400`, giá trị `> 0`. |
| `thoi_gian_du_kien` | `float64` | Tổng thời gian giao hàng dự kiến ban đầu hệ thống thông báo. | Ngày (`days`) | `(order_estimated_delivery_date - order_purchase_timestamp).dt.total_seconds() / 86400`, giá trị `> 0`. |
| `chenh_lech_giao_hang` | `float64` | Chênh lệch giữa thời gian giao thực tế và thời gian dự kiến. | Ngày (`days`) | `(order_delivered_customer_date - order_estimated_delivery_date).dt.total_seconds() / 86400` (`< 0`: giao sớm, `> 0`: giao trễ). |
| `giao_tre` | `bool` / `int64` | Cờ đánh dấu đơn hàng có bị giao trễ so với ngày dự kiến. | Nhị phân (`True`/`False` hoặc `1`/`0`) | `True` (`1`) nếu `chenh_lech_giao_hang > 0`, ngược lại là `False` (`0`). |
| `thang_mua` | `str` | Tháng đặt mua đơn hàng dùng để phân tích biến động theo tháng. | Năm-Tháng (`YYYY-MM`) | `order_purchase_timestamp.dt.to_period("M").astype(str)` (từ `2016-09` đến `2018-08`). |
| `quy_mua` | `str` | Quý đặt mua đơn hàng dùng để phân tích xu hướng theo quý. | Năm-Quý (`YYYYQ#`) | `order_purchase_timestamp.dt.to_period("Q").astype(str)` (từ `2016Q3` đến `2018Q3`). |

---

## 3. Quy tắc kiểm soát chất lượng & Khuyết tật đã xử lý

1. **Ràng buộc cột bắt buộc (`cot_bat_buoc`):** Các cột `order_id`, `order_status`, `order_purchase_timestamp` bắt buộc tồn tại và không được rỗng toàn bộ; vi phạm sẽ kích hoạt ngoại lệ `DuLieuError`.
2. **Xử lý 4 nhóm khuyết tật dữ liệu:**
   * **Giá trị thiếu (`gia_tri_thieu`):** Loại bỏ các bản ghi thiếu dữ liệu (`dropna()`) trên bảng hợp nhất, giữ lại `108.643` bản ghi đầy đủ thông tin phục vụ phân tích thời gian giao nhận.
   * **Bản ghi trùng (`ban_ghi_trung`):** Loại bỏ các dòng trùng lặp hoàn toàn thông qua `drop_duplicates()`.
   * **Kiểu dữ liệu sai (`kieu_sai`):** Ép kiểu chuẩn `datetime64[us]` cho các cột có chứa từ khóa `_timestamp`, `_date`, `ngay` với chế độ `errors="coerce"`.
   * **Danh mục chưa chuẩn hóa (`danh_muc_chuan_hoa`):** Chuẩn hóa các cột chuỗi; chỉ số `danh_muc_chuan_hoa` hiện đếm ô cần chuẩn hóa trong cột `product_category_name`.
