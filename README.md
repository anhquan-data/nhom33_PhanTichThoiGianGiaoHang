# Phan tich Thoi gian Giao hang va Phi van chuyen tren Du lieu Thuong mai Dien tu Olist (Nhom 33)

## Cau hoi phan tich

Trong tap don hang thuong mai dien tu Olist (giai doan 2016–2018), **thoi gian giao hang thuc te** (trung binh, trung vi, phan vi P90) va **ty le giao tre so voi du kien** phan bo nhu the nao giua **73 nhom danh muc san pham** va bien dong ra sao qua **cac thang va cac quy**, dong thoi **phi van chuyen (`freight_value`)** co moi tuong quan ra sao voi thoi gian giao hang?

## Nguon du lieu

Bo du lieu cong khai **Brazilian E-Commerce Public Dataset by Olist** tren Kaggle (`olistbr/brazilian-ecommerce`), giay phep **CC BY-NC-SA 4.0** (cho phep su dung cho muc dich hoc tap va nghien cuu; du lieu da duoc an danh hoan toan, khong chua thong tin dinh danh ca nhan PII).

Chuong trinh hop nhat **3 nguon CSV doc lap** (tong dung luong `33.83 MB`):

| Tep du lieu (`data/raw/`) | So dong | So cot | Dung luong | Khoa lien ket | Vai tro |
| :--- | ---: | ---: | ---: | :--- | :--- |
| `olist_orders_dataset.csv` | 99.441 | 8 | 16,84 MB | `order_id` | Trang thai don hang va cac moc thoi gian dat/duyet/giao nhan |
| `olist_order_items_dataset.csv` | 112.650 | 7 | 14,72 MB | `order_id`, `product_id` | Chi tiet tung mat hang trong don, gia ban (`price`) va phi ship (`freight_value`) |
| `olist_products_dataset.csv` | 32.951 | 9 | 2,27 MB | `product_id` | Danh muc san pham (`product_category_name`) va kich thuoc/trong luong vat ly |

* Sau khi hop nhat 3 bang theo `order_id` va `product_id`: **`112.650` dong × `22` cot** (doi chieu phat hien `775` don hang trong bang don khong co dong mat hang tuong ung).
* Sau khi lam sach: **`108.643` dong × `22` cot** (mo ta chi tiet tung cot trong [tai_lieu/tu_dien_du_lieu.md](tai_lieu/tu_dien_du_lieu.md)).

## Cach chay

### 1. Chuan bi du lieu tho (`data/raw/`)

Khi chay `python chay.py --giai-doan nap` (hoac `tat-ca`), chuong trinh tu dong tai 3 tep tu `olistbr/brazilian-ecommerce` ve `data/raw/` neu chua co; cac lan chay sau doc truc tiep tu bo dem ngoai tuyen trong `data/raw/`.

### 2. Tao moi truong ao va cai dat thu vien

Tren **Windows (PowerShell)**:

```powershell
python -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
pip install -r requirements.txt
```

Tren **macOS / Linux**:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 3. Chay toan bo quy trinh va kiem thu

```bash
# Chay toan bo 4 giai doan (mac dinh --giai-doan tat-ca)
python chay.py --giai-doan tat-ca

# Hoac chay rieng tung giai doan
python chay.py --giai-doan nap
python chay.py --giai-doan lam-sach
python chay.py --giai-doan phan-tich
python chay.py --giai-doan bieu-do

# Chay bo kiem thu tu dong (khong can mang, khong can data/raw/)
pytest -q
```

Toan bo ket qua (bieu do PNG, bang CSV, `tom_tat.json`, `nhat_ky.log`) duoc sinh tu dong trong `ket_qua/` va du lieu sach trong `data/processed/`.

## Cau truc thu muc

```text
nhom33_PhanTichThoiGianGiaoHang/
|-- README.md
|-- PHAN_CONG.md
|-- requirements.txt
|-- cau_hinh.yaml
|-- chay.py
|-- .gitignore
|-- data/
|   |-- raw/
|   `-- processed/
|-- src/
|   `-- nhom33_phan_tich_thoi_gian_giao_hang/
|       |-- __init__.py
|       |-- cau_hinh.py
|       |-- lop_co_so.py
|       |-- nap.py
|       |-- lam_sach.py
|       |-- phan_tich.py
|       `-- bieu_do.py
|-- tests/
|   |-- du_lieu_mau/
|   |-- test_nap.py
|   |-- test_lam_sach.py
|   |-- test_phan_tich.py
|   `-- test_bieu_do.py
|-- notebooks/
|   `-- 1.0-khao-sat-ban-dau.ipynb
|-- ket_qua/
|   |-- hinh/
|   |-- bang/
|   |-- tom_tat.json
|   `-- nhat_ky.log
`-- tai_lieu/
    |-- tu_dien_du_lieu.md
    |-- BAO_CAO.pdf
    `-- SLIDE.pdf
```

## Danh sach lop

| Ten lop | Tep chua | Trach nhiem |
| :--- | :--- | :--- |
| `LopNapCoSo` | `src/nhom33_phan_tich_thoi_gian_giao_hang/lop_co_so.py` | Dinh nghia lop truu tuong (`ABC`) quy dinh giao dien doc du lieu va kiem tra rang buoc dau vao chung cho moi bo nap. |
| `NapCsv` | `src/nhom33_phan_tich_thoi_gian_giao_hang/nap.py` | Ke thua `LopNapCoSo` de doc va kiem tra du lieu tu tep CSV phang. |
| `NapJson` | `src/nhom33_phan_tich_thoi_gian_giao_hang/nap.py` | Ke thua `LopNapCoSo` de doc va kiem tra du lieu tu tep JSON. |
| `BoHopNhatOlist` | `src/nhom33_phan_tich_thoi_gian_giao_hang/nap.py` | Chua ba bo nap (`NapCsv`) va hop nhat ba bang Olist theo khoa `order_id` va `product_id` kem doi chieu khoa khong khop. |
| `TrinhDieuPhoiNap` | `src/nhom33_phan_tich_thoi_gian_giao_hang/nap.py` | Lua chon bo nap phu hop (`NapCsv`, `NapJson` hoac `BoHopNhatOlist`) dua tren duong dan tep hoac thu muc dau vao. |
| `BoLamSach` | `src/nhom33_phan_tich_thoi_gian_giao_hang/lam_sach.py` | Cung cap cac thao tac lam sach co ban (loc trung, xu ly thieu, ep kieu ngay, chuan hoa chuoi, noi bang) va thuoc tinh thong ke. |
| `QuyTrinhLamSach` | `src/nhom33_phan_tich_thoi_gian_giao_hang/lam_sach.py` | Ke thua `BoLamSach` de dieu phoi quy trinh lam sach theo `cau_hinh.yaml` va thong ke 4 loai khuyet tat. |
| `BoPhanTich` | `src/nhom33_phan_tich_thoi_gian_giao_hang/phan_tich.py` | Tinh cac bien thoi gian giao hang, `thang_mua`, `quy_mua` vector hoa bang NumPy, tong hop thong ke theo danh muc/thang/quy va tra loi cac cau hoi nghien cuu. |
| `VeBieuDo` | `src/nhom33_phan_tich_thoi_gian_giao_hang/bieu_do.py` | Nhan doi tuong `BoPhanTich` (quan he chua) va xuat 7 bieu do PNG do phan giai cao (>= 150 dpi) vao thu muc dich. |
| `DuLieuError` | `src/nhom33_phan_tich_thoi_gian_giao_hang/lop_co_so.py` | Dinh nghia lop ngoai le goc cho cac loi du lieu va cau hinh trong toan du an. |
| `CauHinhError` | `src/nhom33_phan_tich_thoi_gian_giao_hang/lop_co_so.py` | Phat ngoai le khi tep `cau_hinh.yaml` thieu hoac sai cau truc. |
| `KhongTimThayTepError` | `src/nhom33_phan_tich_thoi_gian_giao_hang/lop_co_so.py` | Phat ngoai le khi duong dan tep hoac thu muc du lieu dau vao khong ton tai. |
| `BangRongError` | `src/nhom33_phan_tich_thoi_gian_giao_hang/lop_co_so.py` | Phat ngoai le khi bang du lieu dau vao khong co dong nao. |
| `ThieuCotError` | `src/nhom33_phan_tich_thoi_gian_giao_hang/lop_co_so.py` | Phat ngoai le khi bang thieu mot hoac nhieu cot bat buoc theo cau hinh. |
| `CotToanThieuError` | `src/nhom33_phan_tich_thoi_gian_giao_hang/lop_co_so.py` | Phat ngoai le khi mot cot bat buoc chi chua toan gia tri thieu (`NaN`). |

## Quyet dinh lam sach du lieu

Tren bo du lieu hop nhat, khau lam sach xu ly gia tri thieu, ban ghi trung lap, kieu du lieu va chuoi danh muc. Cac so dong dau vao/dau ra va bon chi so khuyet tat can doc tu `ket_qua/tom_tat.json` sau moi lan chay; khong nen dien lai so lieu cu vao README neu chua chay lai quy trinh tren bo du lieu hien tai:

| Khuyet tat gap phai | Cach xu ly | Ly do chon cach do |
| :--- | :--- | :--- |
| **Gia tri thieu (`NaN`)** — phat hien `10.147` o thieu (chu yeu o `order_delivered_customer_date`, `order_delivered_carrier_date`, `product_category_name` va kich thuoc san pham) | Loai bo cac dong chua gia tri thieu bang `dropna()` (mac dinh trong `cau_hinh.yaml`), loai `4.007` dong (`3,56%`). | Neu dien bu ngay giao hang bang gia tri trung binh hoac trung vi se lam sai lech truc tiep thoi gian giao hang thuc te va ty le giao tre; viec loai bo chi mat `3,56%` ban ghi nen bao toan du do tin cay thong ke. |
| **Khoa khong khop khi hop nhat** — `775` don hang trong bang `orders` khong co dong mat hang tuong ung trong `order_items` | Ghi nhan so luong khoa khong khop vao `nhat_ky.log`. `BoHopNhatOlist` su dung `LEFT JOIN`, lay bang chi tiet san pham (`order_items`) lam bang ben trai, sau do ghep voi bang don hang (`orders`) theo `order_id` va bang san pham (`products`) theo `product_id`. Vi vay, 775 don hang khong co dong mat hang khong xuat hien trong ket qua hop nhat ngay tu dau. | `LEFT JOIN` giup giu lai cac dong san pham lam co so phan tich, dong thoi bo sung thong tin don hang va san pham tuong ung. Cac don hang khong co dong san pham khong thuoc pham vi phan tich theo danh muc san pham nen khong duoc dua vao ket qua. Sau khi hop nhat, nhom tiep tuc xu ly cac gia tri thieu bang `dropna()` de bao dam du lieu day du cho cac buoc phan tich tiep theo. |
| **Ban ghi trung lap** — kiem tra toan bo `112.650` dong (du lieu goc Olist co `0` dong trung hoan toan; da kiem chung bang ca test cay trung lap) | Ap dung `drop_duplicates()` truoc khi xu ly thieu va ep kieu trong `QuyTrinhLamSach`. | Neu bo qua buoc loc trung khi nap them du lieu ky sau, mot don hang bi lap se bi dem hai lan, lam lech so don, phi ship trung binh va ty le giao tre. |
| **Kieu du lieu thoi gian / so sai dinh dang** — 6 cot moc thoi gian doc tu CSV ban dau o dang chuoi (`kieu_sai = 672.237` o duoc chuyen kieu) | Tu dong nhan dien cot ngay qua `tu_khoa_cot_ngay` (`_timestamp`, `_date`, `_at`, `ngay`) trong `cau_hinh.yaml`, ep kieu bang `pd.to_datetime(..., errors="coerce")` va loai bo dong co gia tri ngay khong chuyen doi duoc. | Neu de chuoi hoac dung `errors="raise"` thi khong tinh duoc hieu thoi gian theo ngay va chuong trinh se dung dot ngot khi gap du lieu moi co chuoi ngay loi. |
| **Danh muc va trang thai chua chuan hoa** — phat hien `7` dong mang trang thai `canceled` nhung da co day du ngay giao khach hang (`danh_muc_chuan_hoa = 7`); ten danh muc tieng Bo Dao Nha (ke ca cac cap `_2` khac phan khuc) duoc giu nguyen | Cat khoang trang 2 dau, chuyen chu thuong, gom khoang trang thua bang `regex=True`, ho tro `tu_dien_thay_the` va ap dung quy tac `chuan_hoa_trang_thai_da_giao` (`canceled` -> `delivered`) trong `cau_hinh.yaml`. | Don da co ngay giao thuc te toi khach hang khong the mang nhan `canceled` lam sai lech trang thai don; cac cap danh muc hau to `_2` duoc kiem tra thay khac han ve trong luong/gia/phi ship nen khong gop de tranh meo thong ke. |

## Ket qua chinh

Toan bo cac con so duoi day trung khop voi tep `ket_qua/tom_tat.json` sau khi chay `python chay.py --giai-doan tat-ca`:

* **Quy mo phan tich:** **`108.643` dong** mat hang hoan tat tren **`73` nhom danh muc** va **`23` thang** co du lieu (`2016-09` den `2018-08`; lay truc tiep tu `ket_qua/tom_tat.json`).
* **Thoi gian giao hang thuc te:**
  * Trung binh: **`12,47` ngay**
  * Trung vi (Median): **`10,18` ngay**
  * Phan vi 90 (P90): **`22,91` ngay** *(90% don hang duoc giao trong vong 22,91 ngay; phan bo lech phai do mot so don keo dai)*
* **Ty le giao tre so voi du kien:** **`7,89%`** tong so dong mat hang; quy co ty le giao tre cao nhat la **`2016Q3`** (`100%` tren `3` dong thu nghiem; trong cac quy van hanh quy mo lon thi **`2018Q1`** cao nhat voi **`14,25%`**).
* **Bien dong theo thang (`tong_hop_theo_thang.csv`):**
  * Thang co nhieu don hang nhat: **`2017-11`** (**`8.356` dong** dip cao diem Black Friday), keo thoi gian giao trung binh tang tu `11,71` ngay (`2017-10`) len **`15,05` ngay** va ty le giao tre tang tu `5,01%` len **`13,76%`**.
  * Thang co thoi gian giao trung binh cham nhat va ty le giao tre cao nhat toan tap la **`2016-09`** (`54,81` ngay, tre `100%` tren `3` dong khoi chay). Xet giai doan van hanh chinh thuc (`2017-01` – `2018-08`), **`2018-02`** giao cham nhat (**`16,94` ngay**, tre **`15,86%`**) va **`2018-03`** co ty le giao tre dinh diem (**`20,47%`** tren `7.884` dong, TB **`16,05` ngay**), truoc khi rut ngan manh xuong **`7,70` ngay** vao `2018-08`.
  * Phi van chuyen trung binh theo thang on dinh quanh **`19,0 – 20,0` BRL** trong nam 2017 va tang len **`20,59 – 22,96` BRL** vao giua nam 2018 (cao nhat o `2018-07` voi **`22,96` BRL**).
* **Phi van chuyen va tuong quan voi thoi gian giao:**
  * Phi van chuyen trung binh: **`19,98` BRL**
  * He so tuong quan Pearson giua phi van chuyen va thoi gian giao hang: **`0,215`** *(tuong quan duong muc yeu — phi ship cao hon co xu huong giao lau hon do hang cong kenh hoac khoang cach xa, nhung khong phai yeu to quyet dinh duy nhat)*.
* **So sanh theo danh muc san pham:**
  * Danh muc co nhieu don nhat: **`cama_mesa_banho`** (thoi gian giao trung binh **`12,81` ngay**; duoc ghi trong JSON bang khoa `thoi_gian_tb_danh_muc_nhieu_don_nhat_ngay`).
  * Danh muc giao cham nhat: **`moveis_escritorio`** (thoi gian giao trung binh **`20,84` ngay**; duoc ghi trong JSON bang khoa `thoi_gian_tb_danh_muc_giao_cham_nhat_ngay`).
  * Danh muc co phi van chuyen trung binh cao nhat: **`pcs`**.
* **Cac san pham dau ra duoc tao tu dong:**
  * Bieu do (`ket_qua/hinh/`): `h1_thoi_gian_giao_top_danh_muc.png`, `h2_phi_ship_va_thoi_gian_giao.png`, `h3_xu_huong_giao_hang_theo_quy.png`, `h4_phan_bo_thoi_gian_va_chenh_lech.png`, `h5_ty_le_tre_va_phi_ship_top_danh_muc.png`, `h6_khoi_luong_phi_ship_va_thoi_gian_giao.png`, `h7_xu_huong_giao_hang_theo_thang.png`.
  * Bang tong hop (`ket_qua/bang/`): `tong_hop_theo_danh_muc.csv`, `tong_hop_theo_quy.csv`, `tong_hop_theo_thang.csv`.
  * Bo kiem thu hien co 29 ham `test_*`. Da chay `pytest -q` (`29 passed`) va `ruff check .` (`All checks passed!`).

## Moi truong

* **He dieu hanh:** `Windows 11`
* **Phien ban Python:** `Python 3.12.9`
* **Thu vien chinh (ghim phien ban trong `requirements.txt`):**
  * `pandas==3.1.2`
  * `numpy==2.5.5`
  * `matplotlib==3.11.2`
  * `PyYAML==6.0.4`
  * `kagglehub==1.0.3`
  * `pytest==9.2.0`
  * `ruff==0.17.6`
