"""Kiem thu cho lop VeBieuDo va ham cong khai ve_bieu_do."""

import sys
from pathlib import Path

import pandas as pd
import pytest

GOC_DU_AN = Path(__file__).resolve().parents[1]
DUONG_DAN_SRC = GOC_DU_AN / "src"
if str(DUONG_DAN_SRC) not in sys.path:
    sys.path.insert(0, str(DUONG_DAN_SRC))

from nhom33_phan_tich_thoi_gian_giao_hang import (
    lam_sach,
    nap_du_lieu,
    ve_bieu_do,
)
from nhom33_phan_tich_thoi_gian_giao_hang.bieu_do import VeBieuDo
from nhom33_phan_tich_thoi_gian_giao_hang.lop_co_so import (
    BangRongError,
    DuLieuError,
    ThieuCotError,
)

THU_MUC_MAU = Path(__file__).resolve().parent / "du_lieu_mau"


def _lay_bang_mau_sach() -> pd.DataFrame:
    """Nap va lam sach bo du lieu mau Olist 25 dong cho kiem thu."""
    return lam_sach(nap_du_lieu(THU_MUC_MAU))


def test_ve_bieu_do_tao_du_bay_tep_png(tmp_path: Path) -> None:
    """Truong hop thuong: xuat du 7 tep PNG hop le vao thu_muc_ra."""
    df_sach = _lay_bang_mau_sach()
    thu_muc_hinh = tmp_path / "hinh_kiem_thu"

    ds_tep = ve_bieu_do(df_sach, thu_muc_hinh)

    ten_mong_doi = [
        "h1_thoi_gian_giao_top_danh_muc.png",
        "h2_phi_ship_va_thoi_gian_giao.png",
        "h3_xu_huong_giao_hang_theo_quy.png",
        "h4_phan_bo_thoi_gian_va_chenh_lech.png",
        "h5_ty_le_tre_va_phi_ship_top_danh_muc.png",
        "h6_khoi_luong_phi_ship_va_thoi_gian_giao.png",
        "h7_xu_huong_giao_hang_theo_thang.png",
    ]
    assert len(ds_tep) == 7
    assert [tep.name for tep in ds_tep] == ten_mong_doi
    for tep in ds_tep:
        assert isinstance(tep, Path)
        assert tep.exists()
        assert tep.suffix == ".png"
        assert tep.stat().st_size > 1000
        assert tep.read_bytes()[:4] == b"\x89PNG"


def test_ve_bieu_do_xu_huong_theo_thang(tmp_path: Path) -> None:
    """Kiem tra bieu do bien dong theo thang duoc tao thanh cong va dung tep PNG."""
    df_sach = _lay_bang_mau_sach()
    bo_ve = VeBieuDo.tu_dataframe(df_sach, tmp_path / "hinh_thang")

    tep_thang = bo_ve.ve_xu_huong_theo_thang()

    assert tep_thang.name == "h7_xu_huong_giao_hang_theo_thang.png"
    assert tep_thang.exists()
    assert tep_thang.stat().st_size > 1000
    assert tep_thang.read_bytes()[:4] == b"\x89PNG"


def test_ve_bieu_do_bang_rong(tmp_path: Path) -> None:
    """Ca bien 1: Bang du lieu rong phai phat BangRongError."""
    df_rong = _lay_bang_mau_sach().iloc[0:0].copy()
    with pytest.raises(BangRongError):
        ve_bieu_do(df_rong, tmp_path / "hinh_rong")


def test_ve_bieu_do_thieu_cot_bat_buoc(tmp_path: Path) -> None:
    """Ca bien 2: Bang thieu cot bat buoc phai phat ThieuCotError."""
    df_thieu = _lay_bang_mau_sach().drop(columns=["product_category_name"])
    with pytest.raises(ThieuCotError):
        ve_bieu_do(df_thieu, tmp_path / "hinh_thieu")


def test_ve_bieu_do_quan_he_chua_kiem_tra_kieu(tmp_path: Path) -> None:
    """Ca bien 3: Truyen sai doi tuong vao VeBieuDo phai phat DuLieuError."""
    with pytest.raises(DuLieuError):
        VeBieuDo("khong_phai_bo_phan_tich", tmp_path)  # type: ignore[arg-type]


def test_ve_bieu_do_thieu_cot_khoi_luong(tmp_path: Path) -> None:
    """Ca bien 4: Bang thieu cot product_weight_g phai phat ThieuCotError."""
    df_thieu_kl = _lay_bang_mau_sach().drop(columns=["product_weight_g"])
    with pytest.raises(ThieuCotError):
        ve_bieu_do(df_thieu_kl, tmp_path / "hinh_thieu_kl")