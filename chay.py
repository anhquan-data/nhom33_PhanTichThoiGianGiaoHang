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

from nhom33_phan_tich_thoi_gian_giao_hang.bieu_do import ve_bieu_do
from nhom33_phan_tich_thoi_gian_giao_hang.cau_hinh import doc_cau_hinh
from nhom33_phan_tich_thoi_gian_giao_hang.lam_sach import (
    lam_sach,
    thong_ke_lam_sach,
)
from nhom33_phan_tich_thoi_gian_giao_hang.nap import (
    BoHopNhatOlist,
    tai_du_lieu_neu_thieu,
)
from nhom33_phan_tich_thoi_gian_giao_hang.phan_tich import (
    tong_hop,
    tra_loi_cau_hoi,
)

logger = logging.getLogger(__name__)


def _lay_duong_dan_xuat_ban(cfg: dict[str, object]) -> dict[str, Path]:
    """Doc cac duong dan dau ra tu muc xuat_ban trong cau_hinh.yaml."""
    xuat_ban = cfg.get("xuat_ban", {})
    if not isinstance(xuat_ban, dict):
        xuat_ban = {}
    return {
        "tep_du_lieu_sach": ROOT_DIR
        / str(
            xuat_ban.get(
                "tep_du_lieu_sach", "data/processed/olist_da_lam_sach.csv"
            )
        ),
        "thu_muc_hinh": ROOT_DIR
        / str(xuat_ban.get("thu_muc_hinh", "ket_qua/hinh")),
        "thu_muc_bang": ROOT_DIR
        / str(xuat_ban.get("thu_muc_bang", "ket_qua/bang")),
        "tep_tom_tat": ROOT_DIR
        / str(xuat_ban.get("tep_tom_tat", "ket_qua/tom_tat.json")),
        "tep_nhat_ky": ROOT_DIR
        / str(xuat_ban.get("tep_nhat_ky", "ket_qua/nhat_ky.log")),
    }


def thiet_lap_logging(tep_nhat_ky: Path) -> None:
    """Cấu hình ghi nhật ký đồng thời ra Terminal và tệp nhật ký trong cấu hình."""
    tep_nhat_ky.parent.mkdir(parents=True, exist_ok=True)

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        handlers=[
            logging.FileHandler(tep_nhat_ky, mode="w", encoding="utf-8"),
            logging.StreamHandler(sys.stdout),
        ],
    )


<<<<<<< HEAD
def buoc_nap(cfg: dict[str, object]) -> None:
    """Giai đoạn 1: Tải dữ liệu thô vào data/raw/ (tự bỏ qua nếu đã có sẵn)."""
    logger.info("=== GIAI DOAN 1: NAP DU LIEU ===")
    tai_du_lieu_neu_thieu(cfg=cfg)


def buoc_lam_sach(
    cfg: dict[str, object],
    tep_du_lieu_sach: Path,
) -> tuple[pd.DataFrame, dict[str, int]]:
    """Giai đoạn 2: Hợp nhất 3 bảng Olist và làm sạch dữ liệu."""
    logger.info("=== GIAI DOAN 2: HOP NHAT & LAM SACH DU LIEU ===")
    nap_cfg = cfg["nap_du_lieu"]
    raw_dir = ROOT_DIR / str(nap_cfg["thu_muc_raw"])  # type: ignore[index]
=======
def buoc_nap(cfg: dict[str, object] | None = None) -> None:
    """Giai đoạn 1: Tải dữ liệu thô vào data/raw/ (tự bỏ qua nếu đã có sẵn)."""
    logging.info("=== GIAI DOAN 1: NAP DU LIEU ===")
    cfg = cfg or doc_cau_hinh()
    tai_du_lieu_neu_thieu(cfg=cfg)


def buoc_lam_sach(cfg: dict[str, object] | None = None) -> tuple[pd.DataFrame, dict[str, int]]:
    """Giai đoạn 2: Hợp nhất 3 bảng Olist và làm sạch dữ liệu."""
    logging.info("=== GIAI DOAN 2: HOP NHAT & LAM SACH DU LIEU ===")
    cfg = cfg or doc_cau_hinh()
    raw_dir = ROOT_DIR / cfg["nap_du_lieu"]["thu_muc_raw"]
>>>>>>> qhao

    # Hợp nhất 3 bảng dữ liệu nguồn bằng BoHopNhatOlist (nối bảng trước rồi mới làm sạch)
    df_gop = BoHopNhatOlist.tu_thu_muc(raw_dir, cfg=cfg).hop_nhat()

    # Làm sạch dữ liệu và tính thống kê 4 loại khuyết tật
    df_sach = lam_sach(df_gop, cau_hinh=cfg.get("lam_sach") if isinstance(cfg.get("lam_sach"), dict) else None)
    tk_lam_sach = thong_ke_lam_sach(df_gop, df_sach)

    # Lưu bảng sạch ra đường dẫn quy định trong cau_hinh.yaml (mục xuat_ban)
    tep_du_lieu_sach.parent.mkdir(parents=True, exist_ok=True)
    df_sach.to_csv(tep_du_lieu_sach, index=False)
    logger.info(
        "Da luu du lieu sach tai: %s",
        tep_du_lieu_sach.relative_to(ROOT_DIR).as_posix(),
    )

    logger.info("Thong ke lam sach: %s", tk_lam_sach)
    return df_sach, tk_lam_sach


def _chuan_hoa_json(du_lieu: object) -> object:
    """Chuyển đổi DataFrame/Series/NumPy sang kiểu chuẩn Python để xuất được ra tom_tat.json."""
    if isinstance(du_lieu, pd.DataFrame):
        return du_lieu.to_dict(orient="records")  # Biến mỗi dòng thành 1 dict bên trong một list
    if isinstance(du_lieu, pd.Series):
        return du_lieu.to_dict()
    if isinstance(du_lieu, dict):
        # Ép khóa thành chuỗi và đệ quy làm sạch giá trị
        return {str(k): _chuan_hoa_json(v) for k, v in du_lieu.items()}
    if isinstance(du_lieu, (list, tuple)):
        return [_chuan_hoa_json(v) for v in du_lieu]
    if hasattr(du_lieu, "item"):
        # Rút trích số int/float thuần túy từ kiểu NumPy (np.int64, np.float64)
        return du_lieu.item()
    return du_lieu


def buoc_phan_tich(
    df_sach: pd.DataFrame,
    thu_muc_bang: Path,
) -> dict[str, object]:
    """Giai đoạn 3: Tính toán thống kê, xuất bảng CSV và trả lời câu hỏi nghiên cứu."""
    logger.info("=== GIAI DOAN 3: PHAN TICH DU LIEU ===")

    kq_tong_hop_danh_muc = tong_hop(df_sach, theo=["product_category_name"])
    kq_tong_hop_quy = tong_hop(df_sach, theo=["quy_mua"])
    kq_cau_hoi = tra_loi_cau_hoi(df_sach)

    thu_muc_bang.mkdir(parents=True, exist_ok=True)
    tep_bang_dm = thu_muc_bang / "tong_hop_theo_danh_muc.csv"
    tep_bang_quy = thu_muc_bang / "tong_hop_theo_quy.csv"
    kq_tong_hop_danh_muc.to_csv(tep_bang_dm, index=False)
    kq_tong_hop_quy.to_csv(tep_bang_quy, index=False)

    ds_bang = [
        tep_bang_dm.relative_to(ROOT_DIR).as_posix(),
        tep_bang_quy.relative_to(ROOT_DIR).as_posix(),
    ]
    for duong_dan in ds_bang:
        logger.info("Da xuat bang tong hop: %s", duong_dan)

    return {
        "bang_csv": ds_bang,
        "tong_hop_theo_danh_muc": _chuan_hoa_json(kq_tong_hop_danh_muc),
        "tong_hop_theo_quy": _chuan_hoa_json(kq_tong_hop_quy),
        "cau_hoi_nghien_cuu": _chuan_hoa_json(kq_cau_hoi),
    }


def buoc_bieu_do(df_sach: pd.DataFrame, thu_muc_hinh: Path) -> list[str]:
    """Giai đoạn 4: Xuất các biểu đồ trực quan hóa (.png >= 150 dpi)."""
    logger.info("=== GIAI DOAN 4: VE BIEU DO ===")
    thu_muc_hinh.mkdir(parents=True, exist_ok=True)
    cac_anh = ve_bieu_do(df_sach, thu_muc_ra=thu_muc_hinh)

    # relative_to(ROOT_DIR): cắt bỏ đường dẫn ổ đĩa cá nhân; as_posix(): chuẩn hóa dấu gạch chéo '/'
    ds_duong_dan = [p.relative_to(ROOT_DIR).as_posix() for p in cac_anh]
    for p in ds_duong_dan:
        logger.info("Da xuat bieu do: %s", p)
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
        # Chỉ cho phép 5 chế độ giai đoạn hợp lệ
        choices=["nap", "lam-sach", "phan-tich", "bieu-do", "tat-ca"],
        help="Chon giai doan chay (mac dinh: tat-ca)",
    )
    parser.add_argument(
        "--cau-hinh",
        default=ROOT_DIR / "cau_hinh.yaml",
        type=Path,
        help="Duong dan toi tep cau hinh YAML (mac dinh: cau_hinh.yaml)",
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


def _doc_du_lieu_sach(tep_du_lieu_sach: Path) -> pd.DataFrame:
    """Doc bang du lieu sach tu duong dan cau hinh, bao loi ro neu chua duoc tao."""
    if not tep_du_lieu_sach.exists():
        thong_bao = (
            f"Khong tim thay tep du lieu sach tai '{tep_du_lieu_sach}'. "
            "Hay chay 'python chay.py --giai-doan lam-sach' (hoac 'tat-ca') truoc."
        )
        logger.error(thong_bao)
        raise FileNotFoundError(thong_bao)
    return pd.read_csv(tep_du_lieu_sach)


def main() -> None:
    """Dieu phoi thuc thi quy trinh theo tham so dong lenh --giai-doan.

    Tham so:
        Khong co.

    Tra ve:
        Khong co. Xuat nhat ky va bao cao tom tat theo duong dan trong cau_hinh.yaml.
    """
    args = phan_tich_tham_so()
<<<<<<< HEAD
    cfg = doc_cau_hinh()
    duong_dan = _lay_duong_dan_xuat_ban(cfg)
    thiet_lap_logging(duong_dan["tep_nhat_ky"])
=======
    thiet_lap_logging()
    cfg = doc_cau_hinh(args.cau_hinh)
>>>>>>> qhao
    gd = args.giai_doan
    logger.info("Bat dau chay chuong trinh voi che do: --giai-doan %s", gd)

    tom_tat_path = duong_dan["tep_tom_tat"]
    # Khi chay le tung giai doan, giu lai ket qua cac giai doan truoc trong tom_tat.json
    tom_tat: dict[str, object] = (
        {} if gd == "tat-ca" else _doc_tom_tat_cu(tom_tat_path)
    )
    co_cap_nhat = False
    df_sach: pd.DataFrame | None = None

    if gd in ("nap", "tat-ca"):
        buoc_nap(cfg)

    if gd in ("lam-sach", "tat-ca"):
<<<<<<< HEAD
        df_sach, tk = buoc_lam_sach(cfg, duong_dan["tep_du_lieu_sach"])
=======
        df_sach, tk = buoc_lam_sach(cfg)
>>>>>>> qhao
        tom_tat["so_dong_sach"] = len(df_sach)
        tom_tat["so_cot"] = len(df_sach.columns)
        tom_tat["lam_sach"] = tk
        co_cap_nhat = True

    if gd in ("phan-tich", "tat-ca"):
        if df_sach is None:
            df_sach = _doc_du_lieu_sach(duong_dan["tep_du_lieu_sach"])
        tom_tat["phan_tich"] = buoc_phan_tich(df_sach, duong_dan["thu_muc_bang"])
        co_cap_nhat = True

    if gd in ("bieu-do", "tat-ca"):
        if df_sach is None:
            df_sach = _doc_du_lieu_sach(duong_dan["tep_du_lieu_sach"])
        tom_tat["bieu_do"] = buoc_bieu_do(df_sach, duong_dan["thu_muc_hinh"])
        co_cap_nhat = True

    if co_cap_nhat:
        tom_tat_path.parent.mkdir(parents=True, exist_ok=True)
        with open(tom_tat_path, "w", encoding="utf-8") as f:
            json.dump(tom_tat, f, ensure_ascii=False, indent=2, default=str)
        logger.info("Da xuat bao cao tom tat tai: %s", tom_tat_path)

    logger.info("HOAN TAT CHUONG TRINH!")


if __name__ == "__main__":
    main()
