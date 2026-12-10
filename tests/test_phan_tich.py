"""Kiem thu cho lop BoPhanTich va hai ham cong khai tong_hop, tra_loi_cau_hoi."""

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
    tong_hop,
    tra_loi_cau_hoi,
)
from nhom33_phan_tich_thoi_gian_giao_hang.lop_co_so import (
    BangRongError,
    CotToanThieuError,
    DuLieuError,
    ThieuCotError,
)
from nhom33_phan_tich_thoi_gian_giao_hang.phan_tich import BoPhanTich

THU_MUC_MAU = Path(__file__).resolve().parent / "du_lieu_mau"


def _lay_bang_mau_sach() -> pd.DataFrame:
    """Nap va lam sach bo du lieu mau Olist 25 dong cho kiem thu."""
    return lam_sach(nap_du_lieu(THU_MUC_MAU))


def test_tong_hop_theo_danh_muc_hop_le() -> None:
    """Truong hop thuong: tong hop theo danh muc khong sua df goc."""
    df_sach = _lay_bang_mau_sach()
    ban_sao = df_sach.copy(deep=True)

    bang_kq = tong_hop(df_sach, ["product_category_name"])

    pd.testing.assert_frame_equal(df_sach, ban_sao)
    assert isinstance(bang_kq, pd.DataFrame)
    assert int(bang_kq["so_dong"].sum()) == 25
    for cot in [
        "product_category_name",
        "so_dong",
        "thoi_gian_tb_ngay",
        "thoi_gian_p90_ngay",
        "phi_ship_tb_brl",
        "ty_le_giao_tre_phan_tram",
    ]:
        assert cot in bang_kq.columns


def test_tong_hop_bang_rong() -> None:
    """Ca bien 1: Bang rong phai phat ngoai le BangRongError."""
    df_rong = _lay_bang_mau_sach().iloc[0:0].copy()
    with pytest.raises(BangRongError):
        tong_hop(df_rong, ["product_category_name"])


def test_tong_hop_thieu_cot_bat_buoc() -> None:
    """Ca bien 2: Bang thieu cot bat buoc phai phat ThieuCotError."""
    df_thieu = _lay_bang_mau_sach().drop(columns=["freight_value"])
    with pytest.raises(ThieuCotError):
        tong_hop(df_thieu, ["product_category_name"])


def test_tong_hop_cot_toan_gia_tri_thieu() -> None:
    """Ca bien 3: Cot bat buoc toan gia tri NaN phai phat CotToanThieuError."""
    df_nan = _lay_bang_mau_sach()
    df_nan["freight_value"] = float("nan")
    with pytest.raises(CotToanThieuError):
        tong_hop(df_nan, ["product_category_name"])


def test_tong_hop_cot_gom_nhom_khong_ton_tai() -> None:
    """Ca bien 4: Ten cot trong tham so theo khong co trong df."""
    df_sach = _lay_bang_mau_sach()
    with pytest.raises(ThieuCotError):
        tong_hop(df_sach, ["cot_khong_he_ton_tai"])

