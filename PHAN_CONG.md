# Phân công công việc — Nhóm 33

| MSSV | Họ tên | Các mô-đun và lớp phụ trách | Số commit |
| :--- | :--- | :--- | :---: |
| 24280100 | Trần Thanh Anh Quân | `cau_hinh.py` (`doc_cau_hinh`), `lop_co_so.py` (`LopNapCoSo`, `DuLieuError`, `CauHinhError`, `KhongTimThayTepError`, `BangRongError`, `ThieuCotError`, `CotToanThieuError`), `nap.py` (`NapCsv`, `NapJson`, `BoHopNhatOlist`, `TrinhDieuPhoiNap`, `tai_du_lieu_neu_thieu`, `nap_du_lieu`), dữ liệu mẫu `tests/du_lieu_mau/`, `tests/test_nap.py`, cấu hình nạp trong `cau_hinh.yaml`. | 12 |
| 24280051 | Đỗ Danh Bình | `phan_tich.py` (`BoPhanTich`, `tong_hop`, `tra_loi_cau_hoi`), `bieu_do.py` (`VeBieuDo`, `ve_bieu_do`), xuất 6 hàm công khai trong `__init__.py`, cấu hình phân tích/xuất bản trong `cau_hinh.yaml`, `tests/test_phan_tich.py`, `tests/test_bieu_do.py`. | 12 |
| 24280063 | Ngô Quốc Hào | `lam_sach.py` (`BoLamSach`, đồng bộ ngoại lệ từ `lop_co_so.py`), `tai_lieu/tu_dien_du_lieu.md`, khởi tạo khung điều phối `chay.py`, tối ưu `_luu_hinh` trong `bieu_do.py`, cập nhật `requirements.txt`. | 11 |
| 24280105 | Tống Văn Duy Thành | Khởi tạo cây thư mục hạ tầng (`.gitignore`, `requirements.txt`), `lam_sach.py` (`QuyTrinhLamSach`, `lam_sach`, `thong_ke_lam_sach`), `tests/test_lam_sach.py`, chuẩn hoá `chay.py` & khuôn `tom_tat.json` (13 khoá), cập nhật `cau_hinh.yaml`, kiểm soát chuẩn `ruff`/PEP 8, `README.md`, `notebooks/1.0-khao-sat-ban-dau.ipynb`, `PHAN_CONG.md`. | 13 |

*Ghi chú: Số commit được thống kê theo `git log --no-merges` trên nhánh `main` (không tính các commit gộp nhánh; đã gộp các biến thể tên tác giả cùng một thành viên trên Git như `Anh Quân` / `Trần Thanh Anh Quân` / `anhquan-data` và đã tính commit cập nhật `PHAN_CONG.md` này).*
