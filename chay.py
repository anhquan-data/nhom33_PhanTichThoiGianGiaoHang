"""Diem vao duy nhat (Entry Point) dieu phoi toan bo quy trinh do an Nhom 33."""

import argparse
import json
import logging
import platform
import random
import sys
import time
from pathlib import Path

import pandas as pd

# Thiet lap duong dan goc va them src/ vao sys.path de nhap goi ma nguon cua nhom
ROOT_DIR = Path(__file__).resolve().parent
SRC_DIR = ROOT_DIR / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from nhom33_phan_tich_thoi_gian_giao_hang.bieu_do import ve_bieu_do
from nhom33_phan_tich_thoi_gian_giao_hang.cau_hinh import doc_cau_hinh
from nhom33_phan_tich_thoi_gian_giao_hang.lam_sach import (
    QuyTrinhLamSach,
    thong_ke_lam_sach,
)
from nhom33_phan_tich_thoi_gian_giao_hang.lop_co_so import DuLieuError
from nhom33_phan_tich_thoi_gian_giao_hang.nap import (
    BoHopNhatOlist,
    tai_du_lieu_neu_thieu,
)
from nhom33_phan_tich_thoi_gian_giao_hang.phan_tich import (
    tong_hop,
    tra_loi_cau_hoi,
)

logger = logging.getLogger(__name__)

_CAU_HOI_MAC_DINH = (
    "Thoi gian giao hang thuc te, ty le giao tre va phi van chuyen "
    "phan bo nhu the nao giua cac danh muc san pham va bien dong ra sao "
    "qua cac thang va cac quy tren du lieu Olist?"
)


def _lay_duong_dan_xuat_ban(cfg: dict[str, object]) -> dict[str, Path]:
    """Doc cac duong dan dau ra tu muc xuat_ban trong cau_hinh.yaml.

    Tham so:
        cfg: tu dien cau hinh da doc tu cau_hinh.yaml.

    Tra ve:
        Tu dien anh xa ten cau hinh toi doi tuong Path tuong ung.
    """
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


def _lay_nguon_du_lieu(cfg: dict[str, object]) -> list[dict[str, str]]:
    """Tao danh sach mo ta cac nguon du lieu dau vao tu cau_hinh.yaml.

    Tham so:
        cfg: tu dien cau hinh du an.

    Tra ve:
        Danh sach tu dien gom 3 khoa ten, loai, duong_dan cho tom_tat.json.
    """
    nap_cfg = cfg.get("nap_du_lieu", {})
    if not isinstance(nap_cfg, dict):
        return []
    thu_muc_raw = str(nap_cfg.get("thu_muc_raw", "data/raw")).rstrip("/\\")
    bang = nap_cfg.get("bang", {})
    ket_qua: list[dict[str, str]] = []
    if isinstance(bang, dict) and bang:
        for ten_bang, thong_tin in bang.items():
            if isinstance(thong_tin, dict) and "ten_tep" in thong_tin:
                ten_tep = str(thong_tin["ten_tep"])
                loai = Path(ten_tep).suffix.lstrip(".").lower() or "csv"
                ket_qua.append(
                    {
                        "ten": str(ten_bang),
                        "loai": loai,
                        "duong_dan": f"{thu_muc_raw}/{ten_tep}",
                    }
                )
        return ket_qua

    ds_tep = nap_cfg.get("file_can_lay", [])
    if isinstance(ds_tep, list):
        for ten_tep in ds_tep:
            tep_str = str(ten_tep)
            loai = Path(tep_str).suffix.lstrip(".").lower() or "csv"
            ket_qua.append(
                {
                    "ten": Path(tep_str).stem,
                    "loai": loai,
                    "duong_dan": f"{thu_muc_raw}/{tep_str}",
                }
            )
    return ket_qua


def thiet_lap_logging(tep_nhat_ky: Path) -> None:
    """Cau hinh ghi nhat ky chi tiet vao tep ket_qua/nhat_ky.log.

    Tham so:
        tep_nhat_ky: duong dan tep nhat ky can ghi.

    Tra ve:
        Khong co.
    """
    tep_nhat_ky.parent.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        handlers=[
            logging.FileHandler(tep_nhat_ky, mode="w", encoding="utf-8"),
        ],
        force=True,
    )


def _bao_xong(ten_giai_doan: str) -> None:
    """In dung mot dong thong bao hoan tat giai doan ra man hinh.

    Tham so:
        ten_giai_doan: ten giai doan vua chay xong (nap, lam-sach, ...).

    Tra ve:
        Khong co.
    """
    sys.stdout.write(f"[xong] {ten_giai_doan}\n")
    sys.stdout.flush()


def buoc_nap(cfg: dict[str, object]) -> None:
    """Giai doan 1: Tai du lieu tho vao data/raw/ neu chua co san.

    Tham so:
        cfg: tu dien cau hinh du an.

    Tra ve:
        Khong co.
    """
    logger.info("=== GIAI DOAN 1: NAP DU LIEU ===")
    tai_du_lieu_neu_thieu(cfg=cfg)
    _bao_xong("nap")


def buoc_lam_sach(
    cfg: dict[str, object],
    tep_du_lieu_sach: Path,
) -> tuple[pd.DataFrame, int, dict[str, int]]:
    """Giai doan 2: Hop nhat 3 bang Olist va lam sach du lieu.

    Tham so:
        cfg: tu dien cau hinh du an.
        tep_du_lieu_sach: duong dan luu bang du lieu sach CSV.

    Tra ve:
        Bo ba gom (DataFrame sach, so dong tho sau hop nhat, thong ke lam sach).
    """
    logger.info("=== GIAI DOAN 2: HOP NHAT & LAM SACH DU LIEU ===")
    nap_cfg = cfg["nap_du_lieu"]
    raw_dir = ROOT_DIR / str(nap_cfg["thu_muc_raw"])  # type: ignore[index]

    df_gop = BoHopNhatOlist.tu_thu_muc(raw_dir, cfg=cfg).hop_nhat()
    so_dong_tho = len(df_gop)

    cfg_lam_sach = cfg.get("lam_sach")
    df_sach = QuyTrinhLamSach(
        df_gop,
        cau_hinh=cfg_lam_sach if isinstance(cfg_lam_sach, dict) else None,
    ).chay()
    tk_lam_sach = thong_ke_lam_sach(df_gop, df_sach)

    tep_du_lieu_sach.parent.mkdir(parents=True, exist_ok=True)
    df_sach.to_csv(tep_du_lieu_sach, index=False)
    logger.info(
        "Da luu du lieu sach tai: %s",
        tep_du_lieu_sach.relative_to(ROOT_DIR).as_posix(),
    )
    logger.info("Thong ke lam sach: %s", tk_lam_sach)
    _bao_xong("lam-sach")
    return df_sach, so_dong_tho, tk_lam_sach


def _chuan_hoa_json(du_lieu: object) -> object:
    """Chuyen doi DataFrame/Series/NumPy sang kieu chuan Python de xuat JSON.

    Tham so:
        du_lieu: gia tri bat ky can chuan hoa sang kieu tuan tu hoa JSON.

    Tra ve:
        Doi tuong Python tuong thich voi json.dump.
    """
    if isinstance(du_lieu, pd.DataFrame):
        return du_lieu.to_dict(orient="records")
    if isinstance(du_lieu, pd.Series):
        return du_lieu.to_dict()
    if isinstance(du_lieu, dict):
        return {str(k): _chuan_hoa_json(v) for k, v in du_lieu.items()}
    if isinstance(du_lieu, (list, tuple)):
        return [_chuan_hoa_json(v) for v in du_lieu]
    if hasattr(du_lieu, "item"):
        return du_lieu.item()
    return du_lieu


def buoc_phan_tich(
    df_sach: pd.DataFrame,
    thu_muc_bang: Path,
) -> tuple[dict[str, object], list[str]]:
    """Giai doan 3: Tinh toan thong ke, xuat bang CSV va tra loi cau hoi.

    Tham so:
        df_sach: bang du lieu da lam sach.
        thu_muc_bang: thu muc luu cac bang tong hop CSV.

    Tra ve:
        Cap gom (tu dien ket qua tra loi cau hoi, danh sach duong dan bang CSV).
    """
    logger.info("=== GIAI DOAN 3: PHAN TICH DU LIEU ===")

    kq_tong_hop_danh_muc = tong_hop(df_sach, theo=["product_category_name"])
    kq_tong_hop_quy = tong_hop(df_sach, theo=["quy_mua"])
    kq_tong_hop_thang = tong_hop(df_sach, theo=["thang_mua"])
    kq_cau_hoi = tra_loi_cau_hoi(df_sach)

    thu_muc_bang.mkdir(parents=True, exist_ok=True)
    tep_bang_dm = thu_muc_bang / "tong_hop_theo_danh_muc.csv"
    tep_bang_quy = thu_muc_bang / "tong_hop_theo_quy.csv"
    tep_bang_thang = thu_muc_bang / "tong_hop_theo_thang.csv"
    kq_tong_hop_danh_muc.to_csv(tep_bang_dm, index=False)
    kq_tong_hop_quy.to_csv(tep_bang_quy, index=False)
    kq_tong_hop_thang.to_csv(tep_bang_thang, index=False)

    ds_bang = [
        tep_bang_dm.relative_to(ROOT_DIR).as_posix(),
        tep_bang_quy.relative_to(ROOT_DIR).as_posix(),
        tep_bang_thang.relative_to(ROOT_DIR).as_posix(),
    ]
    for duong_dan in ds_bang:
        logger.info("Da xuat bang tong hop: %s", duong_dan)

    ket_qua_chuan = _chuan_hoa_json(kq_cau_hoi)
    ket_qua_dict = ket_qua_chuan if isinstance(ket_qua_chuan, dict) else {}
    _bao_xong("phan-tich")
    return ket_qua_dict, ds_bang


def buoc_bieu_do(df_sach: pd.DataFrame, thu_muc_hinh: Path) -> list[str]:
    """Giai doan 4: Xuat cac bieu do truc quan hoa (.png >= 150 dpi).

    Tham so:
        df_sach: bang du lieu da lam sach.
        thu_muc_hinh: thu muc luu cac tep anh PNG.

    Tra ve:
        Danh sach duong dan tuong doi toi cac tep bieu do PNG da tao.
    """
    logger.info("=== GIAI DOAN 4: VE BIEU DO ===")
    thu_muc_hinh.mkdir(parents=True, exist_ok=True)
    cac_anh = ve_bieu_do(df_sach, thu_muc_ra=thu_muc_hinh)

    ds_duong_dan = [p.relative_to(ROOT_DIR).as_posix() for p in cac_anh]
    for p in ds_duong_dan:
        logger.info("Da xuat bieu do: %s", p)
    _bao_xong("bieu-do")
    return ds_duong_dan


def phan_tich_tham_so() -> argparse.Namespace:
    """Doc va kiem tra tham so --giai-doan va --cau-hinh tu dong lenh.

    Tham so:
        Khong co.

    Tra ve:
        Doi tuong Namespace chua ten giai doan va duong dan tep cau hinh.
    """
    parser = argparse.ArgumentParser(
        description="Chuong trinh phan tich thoi gian giao hang - Nhom 33"
    )
    parser.add_argument(
        "--giai-doan",
        default="tat-ca",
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
    """Doc noi dung tom_tat.json cu (neu ton tai) de giu ket qua giai doan truoc.

    Tham so:
        duong_dan: duong dan toi tep tom_tat.json.

    Tra ve:
        Tu dien du lieu cu hoac tu dien rong neu tep chua ton tai/khong hop le.
    """
    if not duong_dan.exists():
        return {}
    try:
        with open(duong_dan, encoding="utf-8") as tep:
            du_lieu = json.load(tep)
        return du_lieu if isinstance(du_lieu, dict) else {}
    except (OSError, json.JSONDecodeError):
        return {}


def _doc_du_lieu_sach(tep_du_lieu_sach: Path) -> pd.DataFrame:
    """Doc bang du lieu sach tu duong dan cau hinh, bao loi ro neu chua tao.

    Tham so:
        tep_du_lieu_sach: duong dan toi tep CSV du lieu da lam sach.

    Tra ve:
        DataFrame doc tu tep du lieu sach.

    Ngoai le:
        FileNotFoundError: khi tep du lieu sach chua ton tai.
    """
    if not tep_du_lieu_sach.exists():
        thong_bao = (
            f"Khong tim thay tep du lieu sach tai '{tep_du_lieu_sach}'. "
            "Hay chay 'python chay.py --giai-doan lam-sach' "
            "(hoac 'tat-ca') truoc."
        )
        logger.error(thong_bao)
        raise FileNotFoundError(thong_bao)
    return pd.read_csv(tep_du_lieu_sach)


def _tao_khung_tom_tat(
    cfg: dict[str, object],
    cu: dict[str, object],
    seed: int,
) -> dict[str, object]:
    """Khoi tao tu dien tom_tat.json dung 13 khoa chuan theo Muc 5.4 de do an.

    Tham so:
        cfg: tu dien cau hinh du an.
        cu: du lieu tom_tat.json cu (rong neu chay --giai-doan tat-ca).
        seed: gia tri hat giong ngau nhien co dinh.

    Tra ve:
        Tu dien chua du 13 khoa cap ngoai cung theo dung thu tu chuan.
    """
    du_an = cfg.get("du_an", {})
    if not isinstance(du_an, dict):
        du_an = {}

    thanh_vien_cfg = du_an.get("thanh_vien", [])
    thanh_vien = (
        [str(x) for x in thanh_vien_cfg]
        if isinstance(thanh_vien_cfg, list)
        else []
    )
    return {
        "nhom": str(du_an.get("nhom", "33")),
        "thanh_vien": thanh_vien,
        "cau_hoi": str(du_an.get("cau_hoi", _CAU_HOI_MAC_DINH)),
        "nguon_du_lieu": _lay_nguon_du_lieu(cfg),
        "so_dong_tho": cu.get("so_dong_tho", 0),
        "so_dong_sach": cu.get("so_dong_sach", 0),
        "thong_ke_lam_sach": cu.get("thong_ke_lam_sach", {}),
        "ket_qua": cu.get("ket_qua", {}),
        "hinh": cu.get("hinh", []),
        "bang": cu.get("bang", []),
        "seed": seed,
        "phien_ban_python": platform.python_version(),
        "thoi_gian_chay_giay": 0.0,
    }


def _thuc_thi(args: argparse.Namespace) -> None:
    """Chay quy trinh xu ly theo tham so dong lenh va xuat tom_tat.json.

    Tham so:
        args: tham so dong lenh da phan tich (--giai-doan, --cau-hinh).

    Tra ve:
        Khong co.
    """
    bat_dau = time.perf_counter()
    cfg = doc_cau_hinh(args.cau_hinh)
    duong_dan = _lay_duong_dan_xuat_ban(cfg)
    thiet_lap_logging(duong_dan["tep_nhat_ky"])

    seed_raw = cfg.get("seed", 20262)
    seed = int(seed_raw) if isinstance(seed_raw, int | str) else 20262
    random.seed(seed)

    gd = args.giai_doan
    logger.info(
        "Bat dau chay chuong trinh: --giai-doan %s | --cau-hinh %s | seed=%d",
        gd,
        args.cau_hinh,
        seed,
    )

    tom_tat_path = duong_dan["tep_tom_tat"]
    du_lieu_cu = {} if gd == "tat-ca" else _doc_tom_tat_cu(tom_tat_path)
    tom_tat = _tao_khung_tom_tat(cfg, du_lieu_cu, seed)
    co_cap_nhat = False
    df_sach: pd.DataFrame | None = None

    if gd in ("nap", "tat-ca"):
        buoc_nap(cfg)

    if gd in ("lam-sach", "tat-ca"):
        df_sach, so_dong_tho, tk = buoc_lam_sach(
            cfg, duong_dan["tep_du_lieu_sach"]
        )
        tom_tat["so_dong_tho"] = so_dong_tho
        tom_tat["so_dong_sach"] = len(df_sach)
        tom_tat["thong_ke_lam_sach"] = tk
        co_cap_nhat = True

    if gd in ("phan-tich", "tat-ca"):
        if df_sach is None:
            df_sach = _doc_du_lieu_sach(duong_dan["tep_du_lieu_sach"])
        ket_qua_pt, ds_bang = buoc_phan_tich(
            df_sach, duong_dan["thu_muc_bang"]
        )
        tom_tat["ket_qua"] = ket_qua_pt
        tom_tat["bang"] = ds_bang
        co_cap_nhat = True

    if gd in ("bieu-do", "tat-ca"):
        if df_sach is None:
            df_sach = _doc_du_lieu_sach(duong_dan["tep_du_lieu_sach"])
        tom_tat["hinh"] = buoc_bieu_do(df_sach, duong_dan["thu_muc_hinh"])
        co_cap_nhat = True

    if co_cap_nhat:
        tom_tat["thoi_gian_chay_giay"] = round(
            time.perf_counter() - bat_dau, 2
        )
        tom_tat_path.parent.mkdir(parents=True, exist_ok=True)
        with open(tom_tat_path, "w", encoding="utf-8") as tep:
            json.dump(tom_tat, tep, ensure_ascii=False, indent=2, default=str)
        logger.info("Da xuat bao cao tom tat tai: %s", tom_tat_path)

    logger.info("HOAN TAT CHUONG TRINH!")


def main() -> None:
    """Dieu phoi thuc thi va xu ly ngoai le gon gang theo Muc 5.3 de do an.

    Tham so:
        Khong co.

    Tra ve:
        Khong co. Thoat voi ma 0 khi thanh cong va ma 1 khi gap loi.
    """
    args = phan_tich_tham_so()
    try:
        _thuc_thi(args)
    except (DuLieuError, FileNotFoundError, KeyError, ValueError, OSError) as loi:
        logger.error("Loi thuc thi chuong trinh: %s", loi)
        sys.stderr.write(f"[loi] {loi}\n")
        sys.exit(1)
    except Exception as loi:
        logger.exception("Loi khong mong doi.")
        sys.stderr.write(f"[loi] Loi khong mong doi: {loi}\n")
        sys.exit(1)


if __name__ == "__main__":
    main()
