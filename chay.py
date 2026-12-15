"""Diem vao duy nhat (Entry Point) dieu phoi toan bo quy trinh do an Nhom 33."""

import argparse
import json
import logging
import sys
from pathlib import Path

import pandas as pd

# 1. Thiết lập đường dẫn gốc và thêm src/ vào danh sách tìm kiếm thư viện (sys.path)
ROOT_DIR = Path(__file__).resolve().parent  # Lấy thư mục gốc chứa file chay.py
SRC_DIR = ROOT_DIR / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))  # Ưu tiên tìm module của nhóm trong src/ ở vị trí đầu tiên (0)

from nhom33_phan_tich_thoi_gian_giao_hang.bieu_do import ve_bieu_do  # noqa: E402 (bỏ qua cảnh báo import dưới sys.path)
from nhom33_phan_tich_thoi_gian_giao_hang.cau_hinh import doc_cau_hinh  # noqa: E402
from nhom33_phan_tich_thoi_gian_giao_hang.lam_sach import (  # noqa: E402
    lam_sach,
    thong_ke_lam_sach,
)
from nhom33_phan_tich_thoi_gian_giao_hang.nap import (  # noqa: E402
    BoHopNhatOlist,
    tai_du_lieu_neu_thieu,
)
from nhom33_phan_tich_thoi_gian_giao_hang.phan_tich import (  # noqa: E402
    tong_hop,
    tra_loi_cau_hoi,
)

# Các hằng số đường dẫn đầu ra cố định
KET_QUA_DIR = ROOT_DIR / "ket_qua"
HINH_DIR = KET_QUA_DIR / "hinh"
DU_LIEU_SACH_CSV = KET_QUA_DIR / "du_lieu_sach.csv"


def thiet_lap_logging() -> None:
    """Cấu hình ghi nhật ký đồng thời ra Terminal và file ket_qua/nhat_ky.log."""
    # parents=True: tự tạo thư mục cha nếu thiếu; exist_ok=True: không báo lỗi nếu thư mục đã có sẵn
    KET_QUA_DIR.mkdir(parents=True, exist_ok=True)
    log_file = KET_QUA_DIR / "nhat_ky.log"

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        handlers=[
            logging.FileHandler(log_file, mode="w", encoding="utf-8"),  # mode="w": ghi đè làm mới log mỗi lần chạy
            logging.StreamHandler(sys.stdout),  # Xuất đồng thời ra màn hình Terminal
        ],
    )


def buoc_nap() -> None:
    """Giai đoạn 1: Tải dữ liệu thô vào data/raw/ (tự bỏ qua nếu đã có sẵn)."""
    logging.info("=== GIAI DOAN 1: NAP DU LIEU ===")
    tai_du_lieu_neu_thieu()


def buoc_lam_sach() -> tuple[pd.DataFrame, dict[str, int]]:
    """Giai đoạn 2: Hợp nhất 3 bảng Olist và làm sạch dữ liệu."""
    logging.info("=== GIAI DOAN 2: HOP NHAT & LAM SACH DU LIEU ===")
    cfg = doc_cau_hinh()
    raw_dir = ROOT_DIR / cfg["nap_du_lieu"]["thu_muc_raw"]

    # Hợp nhất 3 bảng dữ liệu nguồn bằng BoHopNhatOlist (nối bảng trước rồi mới làm sạch)
    df_gop = BoHopNhatOlist.tu_thu_muc(raw_dir, cfg=cfg).hop_nhat()

    # Làm sạch dữ liệu và tính thống kê 4 loại khuyết tật
    df_sach = lam_sach(df_gop)
    tk_lam_sach = thong_ke_lam_sach(df_gop, df_sach)

    # Lưu bảng sạch ra CSV trung gian (index=False để không sinh thêm cột chỉ số thừa)
    KET_QUA_DIR.mkdir(parents=True, exist_ok=True)
    df_sach.to_csv(DU_LIEU_SACH_CSV, index=False)

    logging.info("Thong ke lam sach: %s", tk_lam_sach)
    return df_sach, tk_lam_sach


def _chuan_hoa_json(du_lieu: object) -> object:
    """Chuyển đổi DataFrame/Series/NumPy sang kiểu chuẩn Python để xuất được ra tom_tat.json."""
    if isinstance(du_lieu, pd.DataFrame):
        return du_lieu.to_dict(orient="records")  # Biến mỗi dòng thành 1 dict bên trong một list
    if isinstance(du_lieu, pd.Series):
        return du_lieu.to_dict()
    if isinstance(du_lieu, dict):
        return {str(k): _chuan_hoa_json(v) for k, v in du_lieu.items()}  # Ép khóa thành chuỗi & đệ quy làm sạch giá trị
    if isinstance(du_lieu, (list, tuple)):
        return [_chuan_hoa_json(v) for v in du_lieu]
    if hasattr(du_lieu, "item"):  # Rút trích số int/float thuần túy của Python từ kiểu số NumPy (np.int64, np.float64)
        return du_lieu.item()
    return du_lieu


def buoc_phan_tich(df_sach: pd.DataFrame) -> dict[str, object]:
    """Giai đoạn 3: Tính toán thống kê và trả lời các câu hỏi nghiên cứu."""
    logging.info("=== GIAI DOAN 3: PHAN TICH DU LIEU ===")

    kq_tong_hop_danh_muc = tong_hop(df_sach, theo=["product_category_name"])
    kq_tong_hop_quy = tong_hop(df_sach, theo=["quy_mua"])
    kq_cau_hoi = tra_loi_cau_hoi(df_sach)

    return {
        "tong_hop_theo_danh_muc": _chuan_hoa_json(kq_tong_hop_danh_muc),
        "tong_hop_theo_quy": _chuan_hoa_json(kq_tong_hop_quy),
        "cau_hoi_nghien_cuu": _chuan_hoa_json(kq_cau_hoi),
    }


def buoc_bieu_do(df_sach: pd.DataFrame) -> list[str]:
    """Giai đoạn 4: Xuất các biểu đồ trực quan hóa (.png >= 150 dpi)."""
    logging.info("=== GIAI DOAN 4: VE BIEU DO ===")
    HINH_DIR.mkdir(parents=True, exist_ok=True)
    cac_anh = ve_bieu_do(df_sach, thu_muc_ra=HINH_DIR)

    # relative_to(ROOT_DIR): cắt bỏ đường dẫn ổ đĩa cá nhân; as_posix(): chuẩn hóa dấu gạch chéo '/'
    ds_duong_dan = [p.relative_to(ROOT_DIR).as_posix() for p in cac_anh]
    for p in ds_duong_dan:
        logging.info("Da xuat bieu do: %s", p)
    return ds_duong_dan


def phan_tich_tham_so() -> argparse.Namespace:
    """Doc va kiem tra tham so --giai-doan tu dong lenh.

    Tham so:
        Khong co.

    Tra ve:
        Doi tuong Namespace chua ten giai doan nguoi dung da chon.
    """
    parser = argparse.ArgumentParser(
        description="Chuong trinh phan tich thoi gian giao hang - Nhom 33"
    )
    parser.add_argument(
        "--giai-doan",
        default="tat-ca",  # Mặc định chạy trọn gói nếu không truyền cờ
        choices=["nap", "lam-sach", "phan-tich", "bieu-do", "tat-ca"],  # Chỉ cho phép 5 giá trị hợp lệ
        help="Chon giai doan chay (mac dinh: tat-ca)",
    )
    return parser.parse_args()


def _doc_tom_tat_cu(duong_dan: Path) -> dict[str, object]:
    """Doc noi dung tom_tat.json cu (neu ton tai va hop le) de giu lai ket qua truoc do."""
    if not duong_dan.exists():
        return {}
    try:
        with open(duong_dan, encoding="utf-8") as tep:
            du_lieu = json.load(tep)
        return du_lieu if isinstance(du_lieu, dict) else {}
    except (OSError, json.JSONDecodeError):
        return {}


def main() -> None:
    """Dieu phoi thuc thi quy trinh theo tham so dong lenh --giai-doan.

    Tham so:
        Khong co.

    Tra ve:
        Khong co. Xuat nhat ky ra ket_qua/nhat_ky.log va bao cao ket_qua/tom_tat.json.
    """
    args = phan_tich_tham_so()
    thiet_lap_logging()
    gd = args.giai_doan
    logging.info("Bat dau chay chuong trinh voi che do: --giai-doan %s", gd)

    tom_tat_path = KET_QUA_DIR / "tom_tat.json"
    # Khi chay le tung giai doan, giu lai ket qua cac giai doan truoc trong tom_tat.json
    tom_tat: dict[str, object] = (
        {} if gd == "tat-ca" else _doc_tom_tat_cu(tom_tat_path)
    )
    co_cap_nhat = False
    df_sach: pd.DataFrame | None = None

    if gd in ("nap", "tat-ca"):
        buoc_nap()

    if gd in ("lam-sach", "tat-ca"):
        df_sach, tk = buoc_lam_sach()
        tom_tat["so_dong_sach"] = len(df_sach)
        tom_tat["so_cot"] = len(df_sach.columns)
        tom_tat["lam_sach"] = tk
        co_cap_nhat = True

    if gd in ("phan-tich", "tat-ca"):
        if df_sach is None:  # Nếu chạy lẻ --giai-doan phan-tich thì đọc lại dữ liệu từ file CSV tạm
            df_sach = pd.read_csv(DU_LIEU_SACH_CSV)
        tom_tat["phan_tich"] = buoc_phan_tich(df_sach)
        co_cap_nhat = True

    if gd in ("bieu-do", "tat-ca"):
        if df_sach is None:  # Nếu chạy lẻ --giai-doan bieu-do thì đọc lại dữ liệu từ file CSV tạm
            df_sach = pd.read_csv(DU_LIEU_SACH_CSV)
        tom_tat["bieu_do"] = buoc_bieu_do(df_sach)
        co_cap_nhat = True

    if co_cap_nhat:
        with open(tom_tat_path, "w", encoding="utf-8") as f:
            # ensure_ascii=False: giữ nguyên tiếng Việt có dấu; indent=2: thụt lề dễ đọc
            json.dump(tom_tat, f, ensure_ascii=False, indent=2, default=str)
        logging.info("Da xuat bao cao tom tat tai: %s", tom_tat_path)

    logging.info("HOAN TAT CHUONG TRINH!")


if __name__ == "__main__":
    main()
